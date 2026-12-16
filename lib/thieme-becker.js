'use strict';
/* Thieme-Becker, Allgemeines Lexikon der bildenden Künstler von der
 * Antike bis zur Gegenwart, vols 1–24 (Leipzig: Engelmann / E. A.
 * Seemann, 1907–1930) — held by the Atlas as a printed source layer.
 *
 * These volumes are public domain (published 1907–1930) and are
 * incorporated as printed records in their own right, under John's
 * Dec 15 2026 amendment to the biographical-sources rule. In-copyright
 * lexicons (Thieme-Becker vols 25–37, Vollmer, Bénézit 2006) are NOT
 * part of this layer and remain private, facts-only sources.
 *
 * The dataset (data/thieme-becker/) is the digitised text of the
 * printed volumes, divided at the printed headwords: 51,707 entries.
 * Entry bodies live in sharded files and are served one entry at a
 * time through these endpoints — never as bulk files (the static
 * layer never sees data/thieme-becker/), on the same protected terms
 * as the sales layer.
 *
 * Identity links (data/thieme-becker/links.json) tie an entry to an
 * Atlas identity only where the evidence carries it: strict surname +
 * given-name attestation, graded Certified / Possible with the basis
 * attached, printed life dates used to separate namesakes. Entries
 * the evidence cannot separate are withheld from linking, never
 * guessed; unlinked entries still stand as printed and are findable
 * through search. */
const fs = require('fs');
const path = require('path');
const { norm } = require('./util');

const DATA_DIR = path.join(__dirname, '..', 'data', 'thieme-becker');

let IDX = null;   // index.json: { volumes, totalEntries, shards, entries: [[id, hw, vol, pf, pt, shardNo]] }
let META = null;  // id -> meta row
let LINKS = null; // links.json: { counts, byEntry, byIdentity, byName }
const shardCache = new Map(); // shard file -> Map(id -> entry)
const SHARD_CACHE_MAX = 4;

function readJson(name) {
  try { return JSON.parse(fs.readFileSync(path.join(DATA_DIR, name), 'utf8')); }
  catch (e) { return null; }
}

function loadIndex() {
  if (IDX) return IDX;
  const raw = readJson('index.json');
  if (!raw) throw new Error('Thieme-Becker dataset not loaded');
  META = new Map();
  for (const row of raw.entries || []) META.set(row[0], row);
  IDX = raw;
  return IDX;
}

function loadLinks() {
  if (LINKS) return LINKS;
  LINKS = readJson('links.json') || { counts: {}, byEntry: {}, byIdentity: {}, byName: {} };
  return LINKS;
}

function shardMap(file) {
  const hit = shardCache.get(file);
  if (hit) { shardCache.delete(file); shardCache.set(file, hit); return hit; }
  const raw = readJson(file);
  const m = new Map();
  for (const e of (raw && raw.entries) || []) m.set(e.id, e);
  shardCache.set(file, m);
  if (shardCache.size > SHARD_CACHE_MAX) shardCache.delete(shardCache.keys().next().value);
  return m;
}

function metaOf(id) {
  loadIndex();
  return META.get(id) || null;
}

function rowOf(id) {
  const m = metaOf(id);
  if (!m) return null;
  const links = loadLinks();
  const link = links.byEntry[id] || null;
  return {
    id,
    headword: m[1],
    volume: m[2],
    year: (IDX.volumes[String(m[2])] || {}).year || null,
    pageFrom: m[3],
    pageTo: m[4],
    linked: !!link,
    identityName: link ? link.name : null,
    grade: link ? link.grade : null,
  };
}

function citation(row) {
  const pages = row.pageFrom
    ? (row.pageTo && row.pageTo !== row.pageFrom ? `pp. ${row.pageFrom}–${row.pageTo}` : `p. ${row.pageFrom}`)
    : 'page span not yet established';
  return `Thieme-Becker, Allgemeines Lexikon der bildenden Künstler, vol. ${row.volume} (${row.year}), ${pages}, s.v. “${row.headword}”`;
}

const NOTES = {
  ocr: 'The text is the digitised (OCR) text of the printed volume, with line breaks removed; it has not been proofread. Sight-check the printed page before relying on a reading.',
  coverage: 'Coverage is vols 1–24 (Aa–Möhl), 1907–1930, only. The lexicon continues to vol. 37 (1950); those volumes are not included here.',
  capture: 'Entries are divided at the printed headwords; the machine capture is audited at about 93% — a few entries are merged into a neighbour’s text by the digitisation, and a few headwords are lost.',
  dating: 'Entries stand as printed between 1907 and 1930, and present their authors’ scholarship of that date.',
  years: 'The year cited for a volume is the year printed on its title page. A few volumes were issued in parts across a year boundary and are sometimes cited by their completion year instead (vol. 12, for instance, prints 1916 and is often cited 1919).',
};

/** The report section: the artist's Thieme-Becker entries, where the
 * identity layer carries the link. Name forms (the report name and its
 * variants) resolve to candidate identities through the links file's
 * name index; life dates, when both sides carry them, gate the match
 * (±3 years, the report's own namesake rule). If the evidence leaves
 * more than one identity standing, the section stays absent rather
 * than guess — the entries remain reachable through search, each
 * carrying its own link and basis. */
function forArtist({ name, by, dy, variants }) {
  const links = loadLinks();
  const forms = [name, ...((variants || []))].filter(Boolean);
  const ids = new Set();
  for (const f of forms) {
    const hit = links.byName[norm(f)];
    if (hit) for (const id of hit) ids.add(id);
  }
  const byN = by ? parseInt(by, 10) : null;
  const dyN = dy ? parseInt(dy, 10) : null;
  const survivors = [...ids].filter((wid) => {
    const slot = links.byIdentity[wid];
    if (!slot) return false;
    if (byN && slot.by && Math.abs(byN - slot.by) > 3) return false;
    if (dyN && slot.dy && Math.abs(dyN - slot.dy) > 3) return false;
    return true;
  });
  /* Duplicate records of one person (same name, same life dates —
   * the link layer's cluster case) count as one identity; their
   * entries merge. Survivors that differ in name or dates stay
   * ambiguous and the section stays absent. (Fix, Dec 16
   * verification: cluster-linked artists such as Edwin Austin Abbey
   * otherwise never presented.) */
  let pool = survivors.map((wid) => links.byIdentity[wid]);
  if (pool.length > 1) {
    const sig = (s) => `${s.name}|${s.by || ''}|${s.dy || ''}`;
    if (pool.every((s) => sig(s) === sig(pool[0]))) {
      pool = [{
        name: pool[0].name, by: pool[0].by, dy: pool[0].dy,
        entries: [...new Set(pool.flatMap((s) => s.entries))],
      }];
    }
  }
  if (pool.length !== 1) return { present: false };
  const slot = pool[0];
  const entries = slot.entries.map((id) => {
    const r = rowOf(id);
    const link = links.byEntry[id];
    return { ...r, basis: link ? link.basis : null, citation: citation(r) };
  }).filter(Boolean);
  if (!entries.length) return { present: false };
  entries.sort((a, b) => a.volume - b.volume || a.id.localeCompare(b.id, undefined, { numeric: true }));
  return {
    present: true,
    identity: { name: slot.name, by: slot.by, dy: slot.dy },
    entries,
    totalEntries: loadIndex().totalEntries,
    linkedEntries: links.counts.entriesLinked || 0,
    notes: NOTES,
  };
}

/** One entry in full, text as printed. */
function entry(id) {
  if (!/^tb-\d{1,2}-\d{1,6}$/.test(String(id || ''))) return null;
  const m = metaOf(id);
  if (!m) return null;
  const idx = loadIndex();
  const file = idx.shards[m[5] - 1];
  if (!file) return null;
  const body = shardMap(file).get(id);
  if (!body) return null;
  const links = loadLinks();
  const link = links.byEntry[id] || null;
  const row = rowOf(id);
  return {
    ...row,
    text: body.text,
    citation: citation(row),
    link: link ? { name: link.name, by: link.by, dy: link.dy, grade: link.grade, basis: link.basis } : null,
    notes: NOTES,
  };
}

/* ---- search -------------------------------------------------------
 * Headword matching for the site search, on the attested layer's
 * conservative terms: an exact full-name match in either name order,
 * or surname + given name (or initial) strict under umlaut variants.
 * A different given name never matches. */
function variantsOf(s) {
  const base = String(s || '').toLowerCase();
  const out = new Set();
  for (const v of [base.replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue').replace(/ß/g, 'ss'),
                   base.replace(/ä/g, 'a').replace(/ö/g, 'o').replace(/ü/g, 'u').replace(/ß/g, 'ss')]) {
    out.add(v.normalize('NFKD').replace(/[^a-z]/g, ''));
  }
  return out;
}

function splitHeadword(hw) {
  const i = hw.indexOf(',');
  if (i === -1) return { sur: hw.trim(), giv: '' };
  return { sur: hw.slice(0, i).trim(), giv: hw.slice(i + 1).trim() };
}

function firstGiven(giv) {
  const toks = String(giv || '').trim().split(/\s+/).filter(Boolean);
  if (toks.length >= 3 && toks.slice(0, 3).every((t) => t.replace(/[^A-Za-zÀ-ÿ]/g, '').length <= 2)) {
    let j = 0;
    while (j < toks.length && toks[j].replace(/[^A-Za-zÀ-ÿ]/g, '').length <= 2) j += 1;
    return toks.slice(0, j).join('');
  }
  return (toks[0] || '').replace(/[.,()]/g, '');
}

let surnameIndex = null; // variant surname key -> [entry ids]
function buildSurnameIndex() {
  if (surnameIndex) return surnameIndex;
  loadIndex();
  surnameIndex = new Map();
  for (const row of IDX.entries) {
    const { sur } = splitHeadword(row[1]);
    for (const k of variantsOf(sur)) {
      if (!surnameIndex.has(k)) surnameIndex.set(k, []);
      surnameIndex.get(k).push(row[0]);
    }
  }
  return surnameIndex;
}

function parseQuery(q) {
  const s = String(q || '').trim();
  if (s.includes(',')) {
    const [sur, giv] = s.split(',', 2);
    return { sur: sur.trim(), giv: (giv || '').trim() };
  }
  const toks = s.split(/\s+/).filter(Boolean);
  if (toks.length < 2) return { sur: s, giv: '' };
  const particles = new Set(['van', 'von', 'de', 'der', 'den', 'ten', 'ter', 'le', 'la', 'di', 'da', 'del', 'della', 'du', 'des', 'zu', 'zum', 'zur']);
  let i = toks.length - 1;
  let sur = toks[i];
  while (i > 1 && particles.has(toks[i - 1].toLowerCase())) { i -= 1; sur = toks[i] + ' ' + sur; }
  return { sur, giv: toks.slice(0, i).join(' ') };
}

function searchEntries(q) {
  loadIndex();
  const idx = buildSurnameIndex();
  const { sur, giv } = parseQuery(q);
  if (!sur) return [];
  const qGivenTok = firstGiven(giv);
  const qGivenVars = qGivenTok ? variantsOf(qGivenTok) : new Set();
  const pool = new Set();
  for (const k of variantsOf(sur)) for (const id of idx.get(k) || []) pool.add(id);
  const out = [];
  for (const id of pool) {
    const m = metaOf(id);
    const { sur: esur, giv: egiv } = splitHeadword(m[1]);
    void esur;
    if (qGivenTok) {
      const eTok = firstGiven(egiv);
      if (!eTok) continue;
      const eVars = variantsOf(eTok);
      const hit = [...qGivenVars].some((v) => eVars.has(v))
        || [...qGivenVars].some((v) => v.length === 1 && [...eVars].some((e) => e.startsWith(v)))
        || [...eVars].some((v) => v.length === 1 && [...qGivenVars].some((e) => e.startsWith(v)));
      if (!hit) continue;
    }
    out.push(rowOf(id));
    if (out.length >= 40) break;
  }
  out.sort((a, b) => a.volume - b.volume || a.id.localeCompare(b.id, undefined, { numeric: true }));
  return out.slice(0, 12).map((r) => ({ ...r, citation: citation(r) }));
}

function summary() {
  const idx = loadIndex();
  const links = loadLinks();
  return {
    totalEntries: idx.totalEntries,
    volumes: idx.volumes,
    linkedEntries: links.counts.entriesLinked || 0,
    linkedIdentities: links.counts.identitiesLinked || 0,
    notes: NOTES,
  };
}

module.exports = { forArtist, entry, searchEntries, summary, NOTES };
