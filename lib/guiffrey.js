'use strict';
/* Guiffrey's catalogue raisonné of Pierre-Paul Prud'hon (1924), held by
 * the Atlas as a structured spine.
 *
 * The dataset (data/guiffrey/guiffrey.json) is the pilot parse of Jean
 * Guiffrey, "L'Œuvre de Pierre-Paul Prud'hon", Archives de l'art français,
 * Nouvelle période Tome XIII (Paris: Armand Colin, 1924): 1,311 numbered
 * entries in one sequence, records as printed. It is served only through
 * these paginated endpoints — never as a bulk file (the static layer
 * never sees data/guiffrey/).
 *
 * Overlay files, when present in data/guiffrey/, are layered over the
 * spine without altering it:
 *   identity-links.json  — sitter/owner/buyer resolutions into the Atlas
 *                          identity layer, graded Certified / Possible /
 *                          Exploratory with the basis attached.
 *   sales-matches.json   — graded reconciliation of Guiffrey's sale
 *                          segments against the Atlas sales sources.
 *   filet-groups.json    — study groups recovered from the printed
 *                          rules (filets) in the page images.
 * Later-scholarship side notes live in LATER_NOTES below: a note exists
 * only where a real published argument exists, and always carries its
 * source (John's caveat rule, Dec 14 2026). */
const fs = require('fs');
const path = require('path');
const { norm } = require('./util');

const DATA_DIR = path.join(__dirname, '..', 'data', 'guiffrey');
const PAGE_MAX = 50;

let D = null; // { records, byKey, albumChildren, exclusions, parts, source }
let IDX = null; // overlays

function readJson(name) {
  try { return JSON.parse(fs.readFileSync(path.join(DATA_DIR, name), 'utf8')); }
  catch (e) { return null; }
}

function keyOf(n) { return String(n).replace(/\s+/g, '').toLowerCase(); }

function load() {
  if (D) return D;
  const raw = readJson('guiffrey.json');
  if (!raw) throw new Error('Guiffrey dataset not loaded');
  const byKey = new Map();
  for (const r of raw.records || []) byKey.set(keyOf(r.number), r);
  const albumChildren = new Map();
  for (const c of raw.album_children || []) {
    if (!albumChildren.has(c.parent_number)) albumChildren.set(c.parent_number, []);
    albumChildren.get(c.parent_number).push(c);
  }
  for (const c of raw.album_children_recovered || []) {
    if (!albumChildren.has(c.parent_number)) albumChildren.set(c.parent_number, []);
    albumChildren.get(c.parent_number).push({ ...c, recovered: true });
  }
  // Part / subdivision structure in catalogue order.
  const parts = [];
  const seenPart = new Map();
  for (const r of raw.records || []) {
    if (!seenPart.has(r.part)) { const p = { part: r.part, count: 0, subdivisions: [] }; seenPart.set(r.part, p); parts.push(p); }
    const p = seenPart.get(r.part);
    p.count += 1;
    let s = p.subdivisions.find((x) => x.name === r.subdivision);
    if (!s) { s = { name: r.subdivision, count: 0, from: r.number, to: r.number }; p.subdivisions.push(s); }
    s.count += 1; s.to = r.number;
  }
  D = { raw, byKey, albumChildren, parts, source: raw.source || '' };
  return D;
}

function overlays() {
  if (IDX) return IDX;
  const idl = readJson('identity-links.json');
  const sm = readJson('sales-matches.json');
  const fg = readJson('filet-groups.json');
  const identityByNumber = new Map();
  for (const l of (idl && idl.links) || []) {
    const k = keyOf(l.guiffrey_number);
    if (!identityByNumber.has(k)) identityByNumber.set(k, []);
    identityByNumber.get(k).push(l);
  }
  const SRC_LABELS = { 'mireur': 'Mireur, Dictionnaire des ventes d’art', 'benezit-1924': 'Bénézit 1924 — Prix', 'apc': 'Art Prices Current', 'graves-vol1': 'Graves, Art Sales I', 'graves-vol2': 'Graves, Art Sales II', 'graves-vol3': 'Graves, Art Sales III', 'redford-vol2': 'Redford, Art Sales II', 'seguier-1870': 'Seguier (1870)' };
  const salesByKey = new Map(); // "number|saleIndex|segmentPart" -> [matches]
  for (const m of (sm && sm.matches) || []) {
    m.atlas_source_label = SRC_LABELS[m.atlas_source] || m.atlas_source;
    const k = `${keyOf(m.guiffrey_number)}|${m.sale_index}|${m.segment_part || 0}`;
    if (!salesByKey.has(k)) salesByKey.set(k, []);
    salesByKey.get(k).push(m); // a sale can be corroborated by >1 Atlas record
  }
  const filetByNumber = new Map();
  for (const g of (fg && fg.groups) || []) {
    /* Display discipline (from the filet pass's own verification report):
     * only true multi-entry groups bounded by filets are surfaced. The
     * book's long filet-free stretches come back from the segmenter as
     * giant runs (up to 53 numbers) — those are absences of ruling, not
     * ensembles, and are never shown as groups. Singletons likewise. */
    if (g.kind !== 'group') continue;
    const nums = g.numbers || [];
    if (nums.length < 2 || nums.length > 24) continue;
    for (const n of nums) filetByNumber.set(keyOf(n), g);
  }
  IDX = { identityByNumber, salesByKey, filetByNumber, hasIdentity: !!idl, hasSales: !!sm, hasFilet: !!fg, identityUnresolved: (idl && idl.unresolved || []).length };
  return IDX;
}

/* Later scholarship, entry by entry. A note is shown ONLY where a real
 * published later argument exists, in the quiet side-note register, with
 * its source linked — never as a banner or badge on the entry's face. */
const LATER_NOTES = {
  '774': {
    text: 'Modern scholarship suggests the hands may be divided otherwise: Sylvain Laveissière, discussing this painting, treats the finished canvas as executed by Constance Mayer from Prud’hon’s preparatory drawings (the studies grouped with it here), while also confirming the attribution on examination.',
    sourceLabel: 'Didier Aaron, Paris — Pierre-Paul Prud’hon, “La Toilette”',
    url: 'https://www.didieraaron.com/art/pierre-paul-prudhon/?lang=en',
  },
};

const PRUDHON_WD = 'Q469056'; // Pierre-Paul Prud'hon, Wikidata (verified via wbsearchentities)
function isPrudhon({ wd, name }) {
  if (wd && wd === PRUDHON_WD) return true;
  const n = norm(name || '');
  return n.includes('prudhon') || n.includes("prud'hon");
}

function rowOf(r) {
  return {
    number: r.number,
    recordType: r.record_type,
    jointNotice: r.joint_notice || null,
    jointRange: r.joint_range || null,
    part: r.part,
    subdivision: r.subdivision,
    title: r.title_display || r.title_as_printed || '',
    titleAsPrinted: r.title_as_printed || '',
    medium: r.medium_display || r.medium_support || '',
    dimensions: r.dimensions_display || r.dimensions_as_printed || '',
    collection: r.collection_1924_filled || r.collection_location_1924 || '',
    printedPage: r.printed_page || null,
    plateRef: r.plate_ref || '',
    salesCount: (r.sales || []).length + (r.sales_split ? r.sales_split.reduce((a, s) => a + Math.max(0, (s.sub_sales || []).length - 1), 0) : 0),
    hasCaveats: !!(r.guiffrey_caveats && r.guiffrey_caveats.length),
    hasAddenda: !!(r.addenda_corrections && r.addenda_corrections.length),
    attributedSection: /attribuées/.test(r.subdivision || ''),
  };
}

function summary() {
  const d = load();
  const o = overlays();
  const recs = d.raw.records || [];
  const identityLinked = o.hasIdentity ? [...o.identityByNumber.values()].reduce((a, v) => a + v.length, 0) : 0;
  return {
    present: true,
    artist: 'Pierre-Paul Prud’hon (1758–1823)',
    source: d.source,
    citation: 'Jean Guiffrey, L’Œuvre de Pierre-Paul Prud’hon (Archives de l’art français, Nouv. période XIII, Paris, 1924)',
    total: recs.length,
    sequence: d.raw.sequence || '',
    notices: recs.filter((r) => r.record_type === 'notice').length,
    salesSegments: recs.reduce((a, r) => a + (r.sales || []).length, 0),
    parts: d.parts,
    exclusions: (d.raw.exclusions || []).map((x) => ({ id: x.id, work: x.work, position: x.guiffrey_position, sourceNote: x.source })),
    addendaNotes: (d.raw.addenda_page_notes || []).length,
    identityLinked,
    identityConsidered: identityLinked + (o.identityUnresolved || 0),
    laterNotes: Object.keys(LATER_NOTES).length,
    overlays: {
      identityLinks: o.hasIdentity ? [...o.identityByNumber.values()].reduce((a, v) => a + v.length, 0) : 0,
      salesMatches: o.hasSales ? [...o.salesByKey.values()].reduce((a, v) => a + v.length, 0) : 0,
      filetGroups: o.hasFilet ? new Set([...o.filetByNumber.values()]).size : 0,
    },
  };
}

function browse({ part, sub, page, pageSize }) {
  const d = load();
  let rows = d.raw.records || [];
  if (part) rows = rows.filter((r) => r.part === part);
  if (sub) rows = rows.filter((r) => r.subdivision === sub);
  const total = rows.length;
  const ps = Math.min(Math.max(parseInt(pageSize, 10) || 25, 1), PAGE_MAX);
  const pg = Math.max(parseInt(page, 10) || 1, 1);
  const slice = rows.slice((pg - 1) * ps, pg * ps).map(rowOf);
  return { total, page: pg, pageSize: ps, pages: Math.ceil(total / ps), rows: slice };
}

function find(q) {
  const d = load();
  const s = String(q || '').trim();
  if (!s) return { rows: [] };
  const asNum = s.replace(/\s+/g, '').toLowerCase();
  if (/^\d+(bis)?$/.test(asNum) && d.byKey.has(asNum)) return { rows: [rowOf(d.byKey.get(asNum))] };
  const nq = norm(s);
  const rows = (d.raw.records || [])
    .filter((r) => norm(r.title_as_printed || '').includes(nq) || norm(r.title_display || '').includes(nq))
    .slice(0, 25).map(rowOf);
  return { rows };
}

function work(n) {
  const d = load();
  const o = overlays();
  const r = d.byKey.get(keyOf(n));
  if (!r) return null;
  // Joint-notice members point at the notice that carries their text.
  let notice = r;
  if (r.record_type === 'joint_notice_member' && r.joint_notice != null) {
    notice = d.byKey.get(keyOf(r.joint_notice)) || r;
  }
  const groupLinks = (notice.group_links || []).map((g) => {
    const t = d.byKey.get(keyOf(g.target));
    return { target: g.target, relation: g.relation_as_printed || '', context: g.context || '', targetTitle: t ? (t.title_display || t.title_as_printed || '') : '' };
  });
  const filet = o.filetByNumber.get(keyOf(notice.number)) || null;
  const sales = (notice.sales || []).map((s, i) => {
    const split = (notice.sales_split || []).find((x) => x.segment_index === i);
    const parts = split ? split.sub_sales : [s];
    return {
      asPrinted: s.as_printed || '',
      parts: parts.map((p, j) => ({
        venue: p.venue_or_seller || '', date: p.date || '', lot: p.lot || '', price: p.price || '', buyer: p.buyer || '',
        matches: o.salesByKey.get(`${keyOf(notice.number)}|${i}|${j}`) || [],
      })),
    };
  });
  return {
    number: r.number,
    noticeNumber: notice.number,
    recordType: r.record_type,
    jointRange: notice.joint_range || null,
    part: notice.part,
    subdivision: notice.subdivision,
    title: notice.title_display || notice.title_as_printed || '',
    titleAsPrinted: notice.title_as_printed || '',
    description: notice.description_as_printed || '',
    medium: notice.medium_display || notice.medium_support || '',
    mediumAsParsed: notice.medium_support || '',
    dimensions: notice.dimensions_display || notice.dimensions_as_printed || '',
    dimensionsAsPrinted: notice.dimensions_as_printed || '',
    provenance: notice.provenance_chain || [],
    collection: notice.collection_1924_filled || notice.collection_location_1924 || '',
    exhibitions: notice.exhibitions || [],
    sales,
    engravings: notice.engravings || [],
    plateRef: notice.plate_ref || '',
    references: notice.references || {},
    caveats: notice.guiffrey_caveats || [],
    addenda: notice.addenda_corrections || [],
    noticeText: notice.notice_text_as_printed || '',
    printedPage: notice.printed_page || null,
    groupLinks,
    filetGroup: filet ? { numbers: filet.numbers, corroborated: !!filet.corroborated_by_printed_refs, grade: filet.grade || null, verified: filet.grade === 'Verified' } : null,
    identityLinks: (o.identityByNumber.get(keyOf(notice.number)) || []).map((l) => {
      const r = { ...(l.resolved || {}) };
      if (r.kind === 'wire' && typeof r.label === 'string') r.label = r.label.replace(/,\s*None$/, '');
      if (r.kind === 'wikidata' && r.id) r.url = `https://www.wikidata.org/wiki/${r.id}`;
      return { ...l, resolved: r };
    }),
    laterNote: LATER_NOTES[keyOf(notice.number)] || null,
    albumChildren: d.albumChildren.get(notice.number) || [],
    parseCorrections: notice.parse_corrections || [],
    attributedSection: /attribuées/.test(notice.subdivision || ''),
  };
}

module.exports = { isPrudhon, summary, browse, find, work, PAGE_MAX };
