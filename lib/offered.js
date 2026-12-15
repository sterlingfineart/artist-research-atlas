'use strict';
/*
 * lib/offered.js — the "offered references" feed for artist reports.
 *
 * The daily Internet Archive sale-catalogue releases (from
 * 2026-12-10) publish each catalogue lot by lot on its own page
 * (public/data/ia-sales/). Those lots are OFFERINGS in a pre-sale
 * catalogue: no price is recorded against them here, no buyer is
 * named, and whether any lot sold is unknown. John's ruling
 * (2026-12-15): the lots must also surface on the matched artist's
 * profile, in the Auction & art sales section, under the exact
 * label "Offered — sales result unknown" — as a reference thread
 * that the work was offered there, never as a sale.
 *
 * This module loads the canonical record files
 * (data/sales/ia-catalogues-*.json, compact-array shape, the x
 * field carrying ia_identifier, section and catalogue_page) at
 * startup and resolves each record's PRINTED artist string to a
 * report artist through the same conservative name machinery the
 * sales-store supplements use (lib/sales.js, Seguier pattern):
 * the wire's name parser, given-name compatibility (an initial
 * answers to the full name it abbreviates), and WITHHOLDING —
 * with a stated reason — when the printed headings under a surname
 * fit more than one artist of that name, or divide by a descriptor
 * (the Elder / the Younger) the query name does not carry.
 *
 * A record's identity key is catalogue + section + lot number:
 * several of these catalogues restart their lot numbering in every
 * section, so a bare lot number does not identify a lot.
 *
 * Nothing here is merged into the sales layer: the records are
 * served only to lib/report.js's market section, in their own
 * field (atlasOffered), and rendered in their own block. The
 * renderer must never describe them as sold.
 */
const fs = require('fs');
const path = require('path');
const { parseName } = require('./wire');

const DATA = path.join(__dirname, '..', 'data', 'sales');
const IA_INDEX = path.join(__dirname, '..', 'public', 'data', 'ia-sales', 'index.json');

let stats = { files: 0, records: 0, named: 0, headings: 0 };
let byKey = new Map();      // identity key -> offered record
let headIndex = new Map();  // surname -> [heading entries]
let readyFlag = false;

/* ------------------------------------------------------------ loading */
function buildIndex() {
  let files = [];
  try { files = fs.readdirSync(DATA).filter((f) => /^ia-catalogues-\d{4}-\d{2}-\d{2}\.json$/.test(f)).sort(); }
  catch (e) { return; }
  let catMeta = new Map();
  try {
    const idx = JSON.parse(fs.readFileSync(IA_INDEX, 'utf8'));
    for (const e of idx) catMeta.set(e.id, { title: e.title || '', label: e.label || '' });
  } catch (e) { /* catalogue titles are a display extra, never a dependency */ }

  const headings = new Map(); // printed heading (one artist part) -> entry
  let records = 0; let named = 0;
  for (const f of files) {
    let doc;
    try { doc = JSON.parse(fs.readFileSync(path.join(DATA, f), 'utf8')); } catch (e) { continue; }
    for (const w of doc.records || []) {
      records++;
      const x = w[19] || {};
      const page = x.catalogue_page || '';
      const catId = page.split('/').pop() || '';
      const key = [catId, x.section || '', String(w[3] == null ? '' : w[3])].join('|');
      const rec = {
        key,
        date: w[4] || (w[5] != null ? String(w[5]) : ''), year: w[5],
        title: w[2] || '', lot: w[3] == null ? '' : String(w[3]),
        section: x.section || '',
        house: w[6] || '', sale: w[7] || '',
        cataloguePage: page, catalogueId: catId,
        catalogueTitle: (catMeta.get(catId) || {}).title || '',
        catalogueLabel: (catMeta.get(catId) || {}).label || '',
        iaIdentifier: x.ia_identifier || '',
        asPrinted: w[0] || '',
      };
      byKey.set(key, rec);
      /* A joint printed heading ("L. Vorstermans & P. Pontius",
       * "Rubens and Van Dyck") files the lot under each named
       * artist. */
      const parts = String(w[0] || '').split(/&|\s+and\s+/i).map((s) => s.trim()).filter(Boolean);
      if (!parts.length) continue;
      named++;
      for (const part of parts) {
        let h = headings.get(part);
        if (!h) {
          const p = parseName(part);
          if (!p.surname) continue;
          h = { heading: part, surname: p.surname, givens: p.givens, descriptors: descriptorsOf(p.givens), keys: [] };
          headings.set(part, h);
          const fileUnder = (k) => {
            if (!k) return;
            if (!headIndex.has(k)) headIndex.set(k, []);
            if (!headIndex.get(k).includes(h)) headIndex.get(k).push(h);
          };
          fileUnder(p.surname);
          fileUnder(p.surname.replace(/^(van|von|de|der|den|ten|ter|da|di|du|le)\s+/, ''));
        }
        h.keys.push(key);
      }
    }
  }
  stats = { files: files.length, records, named, headings: headings.size };
  readyFlag = true;
}

/* ------------------------------------------- name matching (Seguier pattern) */
/* Descriptor tokens distinguish same-name artists inside a heading's
 * given names ("Teniers, David, the Elder" vs "the Younger"). Only
 * true descriptor words count here: these catalogues print natural-
 * order names, and treating every second given name as a descriptor
 * would split "Peter Paul Rubens" (descriptor "paul") away from the
 * bare printed heading "Rubens" and withhold it wrongly. */
const DESCRIPTOR_TOKENS = new Set(['elder', 'younger', 'older', 'junior', 'senior', 'jnr', 'snr', 'ii', 'iii', 'iv']);
const descriptorsOf = (givens) => (givens || []).slice(1).map((g) => g[0]).filter((t) => t && DESCRIPTOR_TOKENS.has(t)).sort();

function givensCompatible(a, b) {
  if (!a || !a.length || !b || !b.length) return true;
  const [an, ai] = a[0]; const [bn, bi] = b[0];
  if (an === bn) return true;
  if (ai && bn.startsWith(an)) return true;
  if (bi && an.startsWith(bn)) return true;
  return false;
}

const TRAILING_DESCRIPTOR_RX = /\s+(the\s+(?:elder|younger|older)|junior|senior|jnr|snr|ii|iii|iv)$/i;

/* Resolve ONE name form to offered headings: {chosen} or {withheld}. */
function offeredResolveOne(name) {
  let core = String(name || '').trim();
  let trailing = null;
  if (!core.includes(',')) {
    const tm = TRAILING_DESCRIPTOR_RX.exec(core);
    if (tm) { trailing = tm[1].replace(/^the\s+/i, '').toLowerCase(); core = core.slice(0, tm.index).trim(); }
  }
  const q = parseName(core);
  if (!q.surname) return { chosen: [] };
  const qDescriptors = [...descriptorsOf(q.givens), ...(trailing ? [trailing] : [])].sort();
  const bySurname = new Map();
  for (const h of headIndex.get(q.surname) || []) bySurname.set(h, true);
  const qStripped = q.surname.replace(/^(van|von|de|der|den|ten|ter|da|di|du|le)\s+/, '');
  if (qStripped !== q.surname) {
    for (const h of headIndex.get(qStripped) || []) if (!bySurname.has(h)) bySurname.set(h, true);
  }
  const compat = [...bySurname.keys()].filter((h) => givensCompatible(q.givens, h.givens));
  if (!compat.length) return { chosen: [] };
  const fullNames = new Set(compat.filter((h) => h.givens.length && !h.givens[0][1]).map((h) => h.givens[0][0]));
  if (fullNames.size > 1) {
    const n = compat.reduce((a, h) => a + h.keys.length, 0);
    return {
      chosen: [],
      withheld: [{
        reason: `Sale-catalogue offerings under the surname “${q.surname}” were withheld: the catalogues' printed headings fit more than one artist of that name (${[...fullNames].join(', ')}), and the printed name does not distinguish them.`,
        count: n, sources: ['ia-catalogues'],
      }],
    };
  }
  let chosen = compat;
  const groups = new Map();
  for (const h of compat) {
    const k = h.descriptors.join(' ');
    if (!groups.has(k)) groups.set(k, []);
    groups.get(k).push(h);
  }
  if (groups.size > 1) {
    const qk = qDescriptors.join(' ');
    if (qk && groups.has(qk)) {
      chosen = groups.get(qk);
    } else {
      const n = compat.reduce((a, h) => a + h.keys.length, 0);
      return {
        chosen: [],
        withheld: [{
          reason: `Sale-catalogue offerings under “${compat[0].heading}” and its same-name neighbours were withheld: the catalogues distinguish them by description (${[...groups.keys()].filter(Boolean).join(' vs ')}), and the name as given does not say which.`,
          count: n, sources: ['ia-catalogues'],
        }],
      };
    }
  }
  return { chosen };
}

/* Offered references for an artist report. Accepts the report name
 * plus any authority variants (the same forms the other supplements
 * receive): each form is resolved strictly, records are merged and
 * deduped by identity key (catalogue + section + lot), and a form's
 * withholding is reported only when no form produced records. */
function offeredForArtist(names) {
  if (!readyFlag) return { records: [], withheld: [] };
  const forms = (Array.isArray(names) ? names : [names]).filter(Boolean);
  const seen = new Set();
  const out = [];
  let firstWithheld = null;
  for (const form of forms) {
    const r = offeredResolveOne(form);
    if (r.withheld && r.withheld.length && !firstWithheld) firstWithheld = r.withheld;
    for (const h of r.chosen || []) {
      for (const key of h.keys) {
        if (seen.has(key)) continue;
        seen.add(key);
        const rec = byKey.get(key);
        if (rec) out.push({ ...rec, asPrinted: h.heading });
      }
    }
  }
  if (!out.length) return { records: [], withheld: firstWithheld || [] };
  out.sort((a, b) => (a.year || 9999) - (b.year || 9999) || String(a.date).localeCompare(String(b.date)) || String(a.catalogueId).localeCompare(String(b.catalogueId)) || String(a.section).localeCompare(String(b.section)) || (parseFloat(a.lot) || 0) - (parseFloat(b.lot) || 0));
  return { records: out.slice(0, 300), total: out.length, withheld: [] };
}

buildIndex();

module.exports = { offeredForArtist, stats: () => ({ ...stats }), ready: () => readyFlag };
