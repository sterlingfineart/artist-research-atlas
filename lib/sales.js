'use strict';
/*
 * lib/sales.js — the protected serving layer for the deep sales corpora.
 *
 * The Historic Art Sales tab used to download its corpora as bulk JSON
 * from public/data/sales/; the whole corpus could be (and was) lifted
 * wholesale. Under the owner's decision of Nov 28, 2026 the corpora are
 * served ONLY through this module's paginated, rate-limited API —
 * free to use page by page, never bulk. See SERVING-LAYER-BUILD.md.
 *
 * Storage (built by scripts/build-sales-store.js; SHARDED so every
 * file is ≤ 19 MB for the GitHub web-upload deploy route — see the
 * "Sharding" section of SERVING-LAYER-BUILD.md):
 *   data/sales/index.json          manifest (server-side only); each
 *                                  source entry names its artistsFile
 *                                  and its parts, in record order
 *   data/sales/store/<id>.artists.json
 *                                  the source's artist dictionary
 *   data/sales/store/<id>.part-NNN.jsonl
 *                                  a sequential slice of the records
 *   data/sales/store/<id>.part-NNN.idx.json
 *                                  {count, offsets, lengths, years,
 *                                  artistIdx, hay} for that slice;
 *                                  offsets are relative to the part
 * Record bodies stay ON DISK; memory holds only the index (per record:
 * part number, byte offset/length within the part, sale year, artist
 * dictionary id, and a lowercase search haystack). A page fetch reads
 * at most pageSize records from disk. That keeps the whole
 * 818,928-record corpus servable on the Render instance.
 *
 * Record shape: the sales tab's compact arrays (see the build script),
 * modern records as objects. Records are served exactly as normalised
 * from the parses — this layer maps and fetches, it does not edit.
 */
const fs = require('fs');
const path = require('path');
const { parseName } = require('./wire');

const DATA = path.join(__dirname, '..', 'data', 'sales');
const STORE = path.join(DATA, 'store');
const PIC_FILE = path.join(__dirname, '..', 'public', 'data', 'sales', 'picture-matches.json');

const PAGE_MAX = 50;
let readyFlag = false;
let manifest = null;
const sources = new Map(); // id -> source index object
const order = []; // source ids in manifest order

/* ------------------------------------------------------------ loading */
function loadSource(entry) {
  const artists = JSON.parse(fs.readFileSync(path.join(STORE, entry.artistsFile), 'utf8'));
  let count = 0;
  for (const p of entry.parts) count += p.count;
  const years = new Int32Array(count);
  const artistOf = new Uint32Array(count);
  const off = new Uint32Array(count);
  const len = new Uint32Array(count);
  const partOf = new Uint16Array(count);
  const hay = new Array(count);
  const fds = [];
  let base = 0;
  entry.parts.forEach((p, pi) => {
    const idx = JSON.parse(fs.readFileSync(path.join(STORE, p.idx), 'utf8'));
    if (idx.count !== p.count) throw new Error(`sales store: ${entry.id} part ${pi} count mismatch (${idx.count} != ${p.count})`);
    fds.push(fs.openSync(path.join(STORE, p.jsonl), 'r'));
    for (let i = 0; i < idx.count; i++) {
      const g = base + i;
      years[g] = idx.years[i] == null ? -1 : idx.years[i];
      artistOf[g] = idx.artistIdx[i];
      off[g] = idx.offsets[i];
      len[g] = idx.lengths[i];
      partOf[g] = pi;
      hay[g] = idx.hay[i];
    }
    base += idx.count;
  });
  if (base !== count) throw new Error(`sales store: ${entry.id} parts sum to ${base}, manifest says ${count}`);
  return {
    id: entry.id, meta: entry, kind: entry.kind, count,
    artists, years, artistOf, off, len, partOf, hay, fds,
  };
}

const MONTHS = { jan: 1, feb: 2, mar: 3, apr: 4, may: 5, jun: 6, jul: 7, aug: 8, sep: 9, sept: 9, oct: 10, nov: 11, dec: 12, january: 1, february: 2, march: 3, april: 4, june: 6, july: 7, august: 8, september: 9, october: 10, november: 11, december: 12 };
const CUM = [0, 31, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335];
function parseFullDate(sd) {
  const m = /^(\d{4}) ([A-Za-z]+)\.? (\d{1,2})$/.exec(String(sd || '').trim());
  if (!m) return null;
  const mo = MONTHS[m[2].toLowerCase()];
  return mo ? { y: +m[1], m: mo, d: +m[3] } : null;
}
const decOf = (w) => (w[9] == null ? null : w[9] + (w[10] || 0) / 20 + (w[11] || 0) / 240);
const picKey = (id, w) => [id, w[0], w[2], w[4], String(w[3]), w[15]].join('|');

let picMap = new Map();
let gamePool = []; // [{src, i}] eligible Graves vol 1–2 records
let gamePicPool = [];
let todayDays = new Map(); // 'm-d' -> {m, d, n, src, rec, dec}
let segIndex = new Map(); // surname -> [{heading, givens, idxs:[record indices]}]
let knoedIndex = new Map(); // surname -> [{heading, givens, idxs:[record indices]}]
let goupilIndex = new Map(); // surname -> [{heading, givens, idxs:[record indices]}]
let germanIndex = new Map(); // surname -> [{heading, givens, idxs:[record indices]}]
let benezitIndex = new Map(); // surname -> [{heading, givens, idxs:[record indices]}]

function buildPools() {
  try {
    const doc = JSON.parse(fs.readFileSync(PIC_FILE, 'utf8'));
    // Key mirrors the old client's salesPicFor match exactly:
    // source + artist + subject + saleDate + String(lot) + page.
    for (const m of doc.matches || []) {
      picMap.set([m.source, m.artist, m.subject, m.saleDate, String(m.lot), m.page].join('|'), m);
    }
  } catch (e) { /* picture matches are an enhancement, never a dependency */ }
  for (const id of ['graves-vol1', 'graves-vol2']) {
    const recs = allRecords(id);
    recs.forEach((w, i) => {
      // "Sold on this day" pool — mirrors the old client pickSalesToday.
      const p = parseFullDate(w[4]);
      const dec = decOf(w);
      if (p && dec != null) {
        const key = p.m + '-' + p.d;
        const cur = todayDays.get(key);
        if (!cur) todayDays.set(key, { m: p.m, d: p.d, n: 1, src: id, rec: w, dec });
        else { cur.n++; if (dec > cur.dec) { cur.src = id; cur.rec = w; cur.dec = dec; } }
      }
      // Price-game pool — mirrors the old client salesGamePool filters.
      if (w[13] !== 'GBP' || w[9] == null || w[9] <= 0) return;
      if (w[10] == null || w[11] == null) return;
      if (w[17] & 1) return;
      if (!w[8] || !String(w[8]).trim()) return;
      if (!w[2] || String(w[2]).trim().length < 6) return;
      if (w[5] == null) return;
      gamePool.push({ src: id, i });
      if (picMap.has(picKey(id, w))) gamePicPool.push({ src: id, i });
    });
  }
}

/* Descriptor tokens distinguish same-name artists inside a heading's
 * given names ("TENIERS, DAVID, the Elder" vs "the Younger").
 * Honorifics, post-nominals and name particles are not descriptors. */
const DESCRIPTOR_STOP = new Set(['sir', 'dame', 'mr', 'mrs', 'miss', 'dr', 'esq', 'ra', 'pra', 'rha', 'ara', 'mp', 'bart', 'lord', 'lady', 'hon', 'rev', 'st', 'the', 'van', 'von', 'de', 'der', 'da', 'di', 'del']);
const descriptorsOf = (givens) => (givens || []).slice(1).map((g) => g[0]).filter((t) => t && !DESCRIPTOR_STOP.has(t)).sort();

function buildSeguierIndex() {
  const recs = allRecords('seguier-1870');
  const byHeading = new Map();
  recs.forEach((w, i) => {
    const heading = w[0];
    if (!heading) return;
    if (!byHeading.has(heading)) byHeading.set(heading, []);
    byHeading.get(heading).push(i);
  });
  for (const [heading, idxs] of byHeading) {
    /* Seguier prints alternate spellings inside the heading —
     * "RUYSDAEL (or RUISDAEL), JACOB". The printed heading is kept
     * verbatim for display; for INDEXING the parenthetical is removed
     * before parsing and the "(or X)" alternate becomes its own key. */
    const alt = /\bor\s+([^)]+)\)/i.exec(heading);
    const p = parseName(heading.replace(/\s*\([^)]*\)/g, '').trim());
    if (!p.surname) continue;
    const entry = { heading, surname: p.surname, givens: p.givens, descriptors: descriptorsOf(p.givens), idxs };
    const fileUnder = (key) => {
      if (!key) return;
      if (!segIndex.has(key)) segIndex.set(key, []);
      if (!segIndex.get(key).includes(entry)) segIndex.get(key).push(entry);
    };
    fileUnder(p.surname);
    /* Also file under the particle-stripped surname ("van ruysdael"
     * -> "ruysdael"): queries arrive in both forms. */
    fileUnder(p.surname.replace(/^(van|von|de|der|den|ten|ter|da|di|du|le)\s+/, ''));
    if (alt) fileUnder(parseName(alt[1]).surname);
  }
}

/* The Knoedler report index, on the same pattern as Seguier's: the
 * stock books were transcribed after the wire's shards were built, so
 * their records are resolved here through the store. The index key is
 * the PSCP AUTHORITY heading carried in each record's x (the verbatim
 * artist stands in the record itself and is what the report shows as
 * printed); authority headings are dictionary forms, so the wire's
 * own name parser and the Seguier guards apply unchanged. */
function buildKnoedlerIndex() {
  const recs = allRecords('knoedler');
  const byHeading = new Map();
  recs.forEach((w, i) => {
    const x = w[19] || {};
    const heading = x.artist_authority || w[0];
    if (!heading) return;
    if (!byHeading.has(heading)) byHeading.set(heading, []);
    byHeading.get(heading).push(i);
  });
  for (const [heading, idxs] of byHeading) {
    const alt = /\bor\s+([^)]+)\)/i.exec(heading);
    /* PSCP writes the Elder/Younger distinction as a parenthetical —
     * "CRANACH, LUCAS (THE ELDER)" — where Seguier prints it in the
     * heading body. Extract it as a descriptor before the
     * parenthetical is stripped for parsing, or the two headings of
     * a pair would parse identically and merge. Other parentheticals
     * (dates, alternate names) keep the Seguier treatment. */
    const desc = /\((?:the\s+)?(elder|younger|older|senior|junior)\)/i.exec(heading);
    const p = parseName(heading.replace(/\s*\([^)]*\)/g, '').trim());
    if (!p.surname) continue;
    const entry = {
      heading, surname: p.surname, givens: p.givens, idxs,
      descriptors: [...descriptorsOf(p.givens), ...(desc ? [desc[1].toLowerCase()] : [])].sort(),
    };
    const fileUnder = (key) => {
      if (!key) return;
      if (!knoedIndex.has(key)) knoedIndex.set(key, []);
      if (!knoedIndex.get(key).includes(entry)) knoedIndex.get(key).push(entry);
    };
    fileUnder(p.surname);
    fileUnder(p.surname.replace(/^(van|von|de|der|den|ten|ter|da|di|du|le)\s+/, ''));
    if (alt) fileUnder(parseName(alt[1]).surname);
  }
}

/* The Goupil report index, on the same pattern as Knoedler's: the
 * Paris stock books were transcribed by the same PSCP programme, so
 * their records are resolved here through the store on the authority
 * heading carried in each record's x, and the same adaptations apply
 * — the Elder/Younger parenthetical is extracted before stripping
 * (Goupil's headings carry it too: "TENIERS, DAVID (THE YOUNGER)"),
 * and the remaining parentheticals (birth years, alternate names)
 * keep the Seguier treatment. */
function buildGoupilIndex() {
  const recs = allRecords('goupil');
  const byHeading = new Map();
  recs.forEach((w, i) => {
    const x = w[19] || {};
    const heading = x.artist_authority || w[0];
    if (!heading) return;
    if (!byHeading.has(heading)) byHeading.set(heading, []);
    byHeading.get(heading).push(i);
  });
  for (const [heading, idxs] of byHeading) {
    const alt = /\bor\s+([^)]+)\)/i.exec(heading);
    const desc = /\((?:the\s+)?(elder|younger|older|senior|junior)\)/i.exec(heading);
    const p = parseName(heading.replace(/\s*\([^)]*\)/g, '').trim());
    if (!p.surname) continue;
    const entry = {
      heading, surname: p.surname, givens: p.givens, idxs,
      descriptors: [...descriptorsOf(p.givens), ...(desc ? [desc[1].toLowerCase()] : [])].sort(),
    };
    const fileUnder = (key) => {
      if (!key) return;
      if (!goupilIndex.has(key)) goupilIndex.set(key, []);
      if (!goupilIndex.get(key).includes(entry)) goupilIndex.get(key).push(entry);
    };
    fileUnder(p.surname);
    fileUnder(p.surname.replace(/^(van|von|de|der|den|ten|ter|da|di|du|le)\s+/, ''));
    if (alt) fileUnder(parseName(alt[1]).surname);
  }
}

/* The German Sales report index, on the same pattern as Knoedler's
 * and Goupil's — the same PSCP programme transcribed the segment —
 * with one guard this segment forces. Its authority field carries
 * the programme's NON-person values alongside the dictionary
 * headings: the bracketed anonymous and school/century headings
 * ('[ANONYMOUS]', '[GERMAN - 18TH C.]' — 70,639 records) and the
 * status token 'NEW' (36,962 records whose artists were never
 * authority-controlled). Neither is a person, so neither enters
 * the index, and there is NO fallback to the verbatim artist name:
 * the 26,519 uncontrolled 'NEW' name forms are thick with
 * initials-only entries, exactly what the resolution discipline
 * exists to keep away from named artists. The supplement therefore
 * covers the segment's 157,260 authority-controlled records; the
 * rest stand as printed in the sales tab, searchable there. (The
 * 'MASTER OF …' notnames, ~110 records, are genuine dictionary
 * headings for anonymous masters and index like any other heading;
 * they cannot be chosen for a named artist's report.) */
function germanHeadingIsPlaceholder(heading) {
  return !heading || heading === 'NEW' || heading.startsWith('[');
}

function buildGermanIndex() {
  const recs = allRecords('german-sales');
  const byHeading = new Map();
  recs.forEach((w, i) => {
    const x = w[19] || {};
    const heading = x.artist_authority || '';
    if (germanHeadingIsPlaceholder(heading)) return;
    if (!byHeading.has(heading)) byHeading.set(heading, []);
    byHeading.get(heading).push(i);
  });
  for (const [heading, idxs] of byHeading) {
    const alt = /\bor\s+([^)]+)\)/i.exec(heading);
    const desc = /\((?:the\s+)?(elder|younger|older|senior|junior)\)/i.exec(heading);
    const p = parseName(heading.replace(/\s*\([^)]*\)/g, '').trim());
    if (!p.surname) continue;
    const entry = {
      heading, surname: p.surname, givens: p.givens, idxs,
      descriptors: [...descriptorsOf(p.givens), ...(desc ? [desc[1].toLowerCase()] : [])].sort(),
    };
    const fileUnder = (key) => {
      if (!key) return;
      if (!germanIndex.has(key)) germanIndex.set(key, []);
      if (!germanIndex.get(key).includes(entry)) germanIndex.get(key).push(entry);
    };
    fileUnder(p.surname);
    fileUnder(p.surname.replace(/^(van|von|de|der|den|ten|ter|da|di|du|le)\s+/, ''));
    if (alt) fileUnder(parseName(alt[1]).surname);
  }
}

/* The Bénézit 1924 report index, on the same pattern as Seguier's:
 * the Prix records of the première édition were mined after the
 * wire's shards were built, so they are resolved here through the
 * store. The index is built from the printed headword's name segment
 * (the store's artist slot); the givens come from inside the heading's
 * parentheses, where Bénézit puts them ("HALS (Frans)"), and a
 * heading whose parentheses hold only a school tag ("(Ec. Fr.)")
 * contributes no givens. "X ou Y" surname alternates are filed under
 * both surnames. Records the mining flagged with an unresolved entry
 * attribution — the family-cluster and suspect-headword flags, unless
 * the feed's repair pass sight-corrected or heading-verified them —
 * are quarantined out of this index (they remain in sales search,
 * flags and caveats attached); so is the whole of one defective page
 * (tome 1, PDF p. 594, the Berckheyde page). */
function benezitQuarantined(w) {
  const x = w[19] || {};
  const flags = x.flags || [];
  const feed = x.feed_flags || [];
  if (x.volume === 1 && x.pdf_page === 594) return true;
  const sight = feed.includes('sight_corrected');
  if (flags.includes('family_cluster_ambiguity') && !sight) return true;
  if (flags.includes('attribution_headword_suspect') && !sight && !feed.includes('heading_sight_verified')) return true;
  return false;
}

function buildBenezitIndex() {
  const recs = allRecords('benezit-1924');
  const byHeading = new Map();
  recs.forEach((w, i) => {
    if (benezitQuarantined(w)) return;
    const heading = w[0];
    if (!heading) return;
    if (!byHeading.has(heading)) byHeading.set(heading, []);
    byHeading.get(heading).push(i);
  });
  for (const [heading, idxs] of byHeading) {
    let surnamePart = heading;
    let givensStr = '';
    const pi = heading.indexOf('(');
    if (pi >= 0) {
      surnamePart = heading.slice(0, pi).trim();
      const pj = heading.indexOf(')', pi);
      const inside = pj > pi ? heading.slice(pi + 1, pj) : '';
      if (!/^ec\./i.test(inside.trim())) givensStr = inside.split(',')[0].trim();
    } else if (heading.includes(',')) {
      const ci = heading.indexOf(',');
      surnamePart = heading.slice(0, ci).trim();
      givensStr = heading.slice(ci + 1).split(',')[0].trim();
    }
    for (const sn of surnamePart.split(/\s+ou\s+/i).map((s) => s.trim()).filter(Boolean)) {
      const p = parseName(givensStr ? `${sn}, ${givensStr}` : sn);
      if (!p.surname) continue;
      /* Some parentheticals parse to malformed given entries (a bare
       * "?" or punctuation) — keep only real name tokens so the
       * resolvers never read an empty given name. */
      const givens = (p.givens || []).filter((g) => Array.isArray(g) && typeof g[0] === 'string' && g[0].length > 0);
      const entry = { heading, surname: p.surname, givens, descriptors: descriptorsOf(givens), idxs };
      const fileUnder = (key) => {
        if (!key) return;
        if (!benezitIndex.has(key)) benezitIndex.set(key, []);
        if (!benezitIndex.get(key).includes(entry)) benezitIndex.get(key).push(entry);
      };
      fileUnder(p.surname);
      fileUnder(p.surname.replace(/^(van|von|de|der|den|ten|ter|da|di|du|le)\s+/, ''));
    }
  }
}

async function init() {
  const t0 = Date.now();
  manifest = JSON.parse(fs.readFileSync(path.join(DATA, 'index.json'), 'utf8'));
  for (const entry of manifest.sources) {
    sources.set(entry.id, loadSource(entry));
    order.push(entry.id);
  }
  buildPools();
  buildSeguierIndex();
  buildKnoedlerIndex();
  buildGoupilIndex();
  buildGermanIndex();
  buildBenezitIndex();
  readyFlag = true;
  const total = order.reduce((a, id) => a + sources.get(id).count, 0);
  const rss = Math.round(process.memoryUsage().rss / 1048576);
  console.log(`sales store ready: ${total.toLocaleString()} records across ${order.length} sources, game pool ${gamePool.length.toLocaleString()} (${gamePicPool.length} with pictures), ${todayDays.size} sale days, in ${Date.now() - t0}ms (rss ${rss} MB)`);
}

const ready = () => readyFlag;
function needReady() {
  if (!readyFlag) throw Object.assign(new Error('The sales archive is still loading — try again in a few seconds.'), { status: 503 });
}

/* ------------------------------------------------------------- fetch */
function fetchRecord(src, i) {
  const buf = Buffer.alloc(src.len[i]);
  fs.readSync(src.fds[src.partOf[i]], buf, 0, src.len[i], src.off[i]);
  return JSON.parse(buf.toString('utf8'));
}

/* All records of one loaded source, in order (startup pools only:
 * the Graves game/today pools and the Seguier report index). */
function allRecords(id) {
  const src = sources.get(id);
  const out = new Array(src.count);
  for (let i = 0; i < src.count; i++) out[i] = fetchRecord(src, i);
  return out;
}

/* ------------------------------------------------------------- search */
const wordsOf = (q) => String(q || '').toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
const matchCache = new Map(); // wordsKey -> Map(sourceId -> Int32Array)
function matchedFor(src, words) {
  const out = [];
  const { hay, years, kind } = src;
  for (let i = 0; i < src.count; i++) {
    const h = hay[i];
    let ok = true;
    for (const word of words) {
      if (h.includes(word)) continue;
      if (kind !== 'modern' && word === (years[i] === -1 ? 'null' : String(years[i]))) continue;
      ok = false; break;
    }
    if (ok) out.push(i);
  }
  return Int32Array.from(out);
}

function search({ q, source, page, pageSize }) {
  needReady();
  const words = wordsOf(q);
  const srcId = source || 'all';
  if (srcId !== 'all' && !sources.has(srcId)) throw Object.assign(new Error('Unknown sales source'), { status: 400 });
  const ps = Math.min(PAGE_MAX, Math.max(1, parseInt(pageSize, 10) || PAGE_MAX));
  const pg = Math.max(1, parseInt(page, 10) || 1);

  const cacheKey = words.join(' ');
  let perSource = matchCache.get(cacheKey);
  if (!perSource) {
    perSource = new Map();
    for (const id of order) perSource.set(id, matchedFor(sources.get(id), words));
    const totalMatched = [...perSource.values()].reduce((a, a2) => a + a2.length, 0);
    if (totalMatched <= 150000) {
      matchCache.set(cacheKey, perSource);
      if (matchCache.size > 40) matchCache.delete(matchCache.keys().next().value);
    }
  }
  const counts = {};
  for (const id of order) counts[id] = perSource.get(id).length;

  const yearKey = (src, i) => (src.years[i] === -1 ? 9999 : src.years[i]);
  const artistKey = (src, i) => src.artists[src.artistOf[i]];
  let total; let pageIdx;
  if (srcId !== 'all') {
    const src = sources.get(srcId);
    const matched = [...perSource.get(srcId)];
    total = matched.length;
    if (src.kind === 'modern') {
      const recs = matched.map((i) => ({ i, rec: fetchRecord(src, i) }));
      recs.sort((a, b) => String(a.rec.sale_date).localeCompare(String(b.rec.sale_date)) || a.i - b.i);
      pageIdx = recs.slice((pg - 1) * ps, pg * ps).map((x) => ({ src, i: x.i }));
    } else {
      matched.sort((a, b) => (yearKey(src, a) - yearKey(src, b)) || artistKey(src, a).localeCompare(artistKey(src, b)) || a - b);
      pageIdx = matched.slice((pg - 1) * ps, pg * ps).map((i) => ({ src, i }));
    }
  } else {
    const all = [];
    for (const id of order) {
      const src = sources.get(id);
      for (const i of perSource.get(id)) all.push({ src, i });
    }
    total = all.length;
    all.sort((a, b) => (yearKey(a.src, a.i) - yearKey(b.src, b.i))
      || artistKey(a.src, a.i).localeCompare(artistKey(b.src, b.i))
      || (order.indexOf(a.src.id) - order.indexOf(b.src.id)) || a.i - b.i);
    pageIdx = all.slice((pg - 1) * ps, pg * ps);
  }
  const records = pageIdx.map(({ src, i }) => ({ source: src.id, kind: src.kind, rec: fetchRecord(src, i) }));
  return { total, page: pg, pageSize: ps, counts, records };
}

/* -------------------------------------------------------------- misc */
function counts() {
  needReady();
  return {
    sources: order.map((id) => {
      const s = sources.get(id);
      return { id, label: s.meta.label, short: s.meta.short, count: s.count, years: s.meta.years, blurb: s.meta.blurb, kind: s.kind };
    }),
    totalRecords: order.reduce((a, id) => a + sources.get(id).count, 0),
    conversionsBaseYear: manifest.conversionsBaseYear,
  };
}

function today(m, d) {
  needReady();
  const exact = todayDays.get(m + '-' + d);
  if (exact) return { exact: true, m, d, n: exact.n, pick: { id: exact.src, w: exact.rec } };
  const target = CUM[m - 1] + d;
  let best = null;
  for (const day of todayDays.values()) {
    const dd = Math.abs(CUM[day.m - 1] + day.d - target);
    const dist = Math.min(dd, 366 - dd);
    if (!best || dist < best.dist || (dist === best.dist && day.dec > best.dec)) {
      best = { exact: false, m: day.m, d: day.d, n: day.n, pick: { id: day.src, w: day.rec }, dist, dec: day.dec };
    }
  }
  if (!best) return null;
  const { dist, dec, ...out } = best;
  return out;
}

function random({ pic, avoid }) {
  needReady();
  const pool = pic && gamePicPool.length ? gamePicPool : gamePool;
  if (!pool.length) return null;
  let pick = null; let rec = null; let key = null;
  for (let tries = 0; tries < 10; tries++) {
    pick = pool[Math.floor(Math.random() * pool.length)];
    rec = fetchRecord(sources.get(pick.src), pick.i);
    key = picKey(pick.src, rec);
    if (!avoid || key !== avoid || pool.length === 1) break;
  }
  return { source: pick.src, rec, pic: picMap.get(key) || null };
}

/* ------------------------------------------- Seguier on artist reports */
/* The wire (lib/wire.js) serves Graves/Redford/modern sales to artist
 * reports from its prebuilt shards. Seguier was parsed after those
 * shards were built, so — following the incorporation mapping in
 * ~/workspace/historic-sales/data/seguier/BUILD-NOTE.md (records as
 * dated seller-side provenance witnesses, matched on the printed
 * heading) — this function resolves Seguier headings to a report artist
 * with the wire's own name parser and a conservative given-name rule,
 * withholding the surname's records when two distinct full given names
 * both fit (the printed name does not distinguish them). */
function fmtLSD(p, s, d) {
  let out = '£' + Number(p).toLocaleString('en-GB');
  if (s != null) out += ' ' + s + 's';
  if (d != null) out += ' ' + d + 'd';
  return out;
}
function formatPrice(w) {
  if (w[13] === 'FRF') return (w[14] != null ? Number(w[14]).toLocaleString('en-GB') : '') + ' francs';
  if (w[9] == null) return 'No price printed';
  return fmtLSD(w[9], w[10], w[11]);
}
function givensCompatible(a, b) {
  if (!a || !a.length || !b || !b.length) return true;
  const [an, ai] = a[0]; const [bn, bi] = b[0];
  if (an === bn) return true;
  if (ai && bn.startsWith(an)) return true;
  if (bi && an.startsWith(bn)) return true;
  return false;
}

const TRAILING_DESCRIPTOR_RX = /\s+(the\s+(?:elder|younger|older)|junior|senior|jnr|snr|ii|iii|iv)$/i;

/* Small Levenshtein gate (the wire's levWithin is not exported). */
function levWithinSales(a, b, maxD) {
  if (a === b) return true;
  const la = a.length; const lb = b.length;
  if (Math.abs(la - lb) > maxD) return false;
  let prev = new Array(lb + 1); let cur = new Array(lb + 1);
  for (let j = 0; j <= lb; j++) prev[j] = j;
  for (let i = 1; i <= la; i++) {
    cur[0] = i;
    let rowMin = cur[0];
    for (let j = 1; j <= lb; j++) {
      cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      rowMin = Math.min(rowMin, cur[j]);
    }
    if (rowMin > maxD) return false;
    [prev, cur] = [cur, prev];
  }
  return prev[lb] <= maxD;
}

/* The first-token route files a mononym heading ("REMBRANDT, VAN RYN")
 * under the Christian name, and the heading's own surname rides in its
 * givens. A query may take such a heading only when the query's surname
 * is accounted for among those givens, spelling-tolerant (the printed
 * "ryn" answers to "rijn"). Without this, any artist whose first name
 * coincides with a mononym inherits the mononym's records — Rembrandt
 * Peale took van Rijn's 94 Seguier rows this way (found 2026-12-02).
 * A bare mononym heading carries no surname material to check against
 * and is left to the withholding rules below. */
function mononymSurnameAccounted(q, h) {
  if (!h.givens || !h.givens.length) return true;
  const qToks = (q.surname || '').replace(/^(van|von|de|der|den|ten|ter|da|di|du|le)\s+/, '').split(' ').filter(Boolean);
  const hToks = h.givens.map((g) => g[0]);
  return qToks.some((t) => hToks.some((u) => u === t || (Math.min(t.length, u.length) >= 3 && levWithinSales(t, u, 1))));
}

/* Resolve ONE name form to Seguier headings: {chosen} or {withheld}. */
function seguierResolveOne(name) {
  /* A trailing descriptor ("David Teniers the Younger") defeats the
   * surname parser, which would take "Younger" as the surname; strip
   * it to a descriptor and parse the core name. */
  let core = String(name || '').trim();
  let trailing = null;
  if (!core.includes(',')) {
    const tm = TRAILING_DESCRIPTOR_RX.exec(core);
    if (tm) { trailing = tm[1].replace(/^the\s+/i, '').toLowerCase(); core = core.slice(0, tm.index).trim(); }
  }
  const q = parseName(core);
  if (!q.surname) return { chosen: [] };
  const qDescriptors = [...descriptorsOf(q.givens), ...(trailing ? [trailing] : [])].sort();
  /* Candidate surnames: the parsed surname, plus — for natural-order
   * names — the first token, which is where Seguier files artists
   * known by a mononym or a first name ("REMBRANDT, VAN RYN" for
   * Rembrandt van Rijn). Headings found via the first token are
   * marked: their "given names" may be the rest of the surname. */
  const bySurname = new Map(); // heading object -> viaFirstToken
  for (const h of segIndex.get(q.surname) || []) bySurname.set(h, false);
  const qStripped = q.surname.replace(/^(van|von|de|der|den|ten|ter|da|di|du|le)\s+/, '');
  if (qStripped !== q.surname) {
    for (const h of segIndex.get(qStripped) || []) if (!bySurname.has(h)) bySurname.set(h, false);
  }
  const toks = core.replace(/,/g, ' ').split(/\s+/).filter(Boolean);
  if (toks.length > 1 && !core.includes(',')) {
    const first = parseName(toks[0]).surname;
    if (first && first !== q.surname) {
      for (const h of segIndex.get(first) || []) if (!bySurname.has(h)) bySurname.set(h, true);
    }
  }
  const compat = [...bySurname.entries()]
    .filter(([h, viaFirst]) => givensCompatible(q.givens, h.givens)
      || (viaFirst && q.givens.length && q.givens[0][0] === h.surname && mononymSurnameAccounted(q, h)))
    .map(([h]) => h);
  if (!compat.length) return { chosen: [] };
  const fullNames = new Set(compat.filter((h) => h.givens.length && !h.givens[0][1]).map((h) => h.givens[0][0]));
  if (fullNames.size > 1) {
    const n = compat.reduce((a, h) => a + h.idxs.length, 0);
    return {
      chosen: [],
      withheld: [{
        reason: `Seguier (1870) records under the surname “${q.surname}” were withheld: the dictionary's headings fit more than one artist of that name (${[...fullNames].join(', ')}), and the printed name does not distinguish them.`,
        count: n, sources: ['seguier-1870'],
      }],
    };
  }
  /* Descriptor split (the Elder / the Younger problem): if compatible
   * headings divide by descriptor, only an exact descriptor match in
   * the query name may take one group; a query without the descriptor
   * cannot distinguish them, so those records are withheld. */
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
      const n = compat.reduce((a, h) => a + h.idxs.length, 0);
      return {
        chosen: [],
        withheld: [{
          reason: `Seguier (1870) records under “${compat[0].heading}” and its same-name neighbours were withheld: the dictionary distinguishes them by description (${[...groups.keys()].filter(Boolean).join(' vs ')}), and the name as given does not say which.`,
          count: n, sources: ['seguier-1870'],
        }],
      };
    }
  }
  return { chosen };
}

/* Seguier witnesses for an artist report. Accepts the report name
 * plus any authority variants (the same variants the wire is given):
 * each form is resolved strictly, records are merged and deduped by
 * record, and a form's withholding is reported only when no form
 * produced records. */
function seguierForArtist(names) {
  if (!readyFlag) return { records: [], withheld: [] };
  const src = sources.get('seguier-1870');
  if (!src) return { records: [], withheld: [] };
  const forms = (Array.isArray(names) ? names : [names]).filter(Boolean);
  const seen = new Set();
  const out = [];
  let firstWithheld = null;
  for (const form of forms) {
    const r = seguierResolveOne(form);
    if (r.withheld && r.withheld.length && !firstWithheld) firstWithheld = r.withheld;
    for (const h of r.chosen || []) {
      for (const i of h.idxs) {
        if (seen.has(i)) continue;
        seen.add(i);
        const w = fetchRecord(src, i);
        out.push({
          date: w[4] || (w[5] != null ? String(w[5]) : ''), year: w[5],
          house: w[6] || '', title: w[2] || '', lot: '',
          price: formatPrice(w), buyer: '', owner: w[7] || '',
          source: 'seguier-1870', sourceLabel: 'Seguier (1870)', asPrinted: h.heading,
        });
      }
    }
  }
  if (!out.length) return { records: [], withheld: firstWithheld || [] };
  out.sort((a, b) => (a.year || 9999) - (b.year || 9999) || String(a.date).localeCompare(String(b.date)));
  return { records: out.slice(0, 300), total: out.length, withheld: [] };
}

/* ------------------------------------------ Knoedler on artist reports */
/* The Knoedler stock books join artist reports as dated dealer-stock
 * witnesses: a work's passage through the gallery — in from a named
 * seller at a recorded price, out to a named buyer where it sold.
 * Resolution follows the Seguier supplement (same parser, same
 * given-name compatibility, same withholding when the authority
 * headings fit more than one artist of the name, same descriptor
 * split), because the authority headings are the same kind of
 * dictionary form — with three Knoedler-specific adaptations, each
 * documented at its code: the Elder/Younger distinction is extracted
 * from its PSCP parenthetical; initials-only headings are guarded
 * against full-name queries; and there is no first-token
 * (mononym-filing) route. Records are never merged with or
 * de-duplicated against the auction records of the same work. */
function knoedlerPriceText(w) {
  const x = w[19] || {};
  const sp = x.sale_price;
  if (sp && sp.amount != null) {
    const a = Number(sp.amount).toLocaleString('en-GB');
    if (sp.currency === 'dollars') return '$' + a;
    if (sp.currency === 'pounds') return '£' + a;
    if (sp.currency === 'francs') return a + ' francs';
    return a + ' ' + sp.currency;
  }
  if (sp && sp.amount_raw) return sp.amount_raw + (sp.currency ? ' ' + sp.currency : '');
  if (x.transaction && x.transaction !== 'Sold') return x.transaction;
  return 'No price recorded';
}

/* The wire's parser drops initials-only given names ("REYNOLDS,
 * W.S." parses to no givens at all), which on the Seguier rule would
 * make such a heading "compatible" with every artist of the surname.
 * The heading does distinguish, though: a query carrying a full
 * given name whose first letter contradicts the heading's first
 * initial is a positive mismatch, and the heading is not taken. (A
 * bare-surname form, and a query whose own first given is an
 * initial, are unaffected — initials remain non-distinguishing
 * there, as elsewhere in the wire.) */
function knoedlerHeadingInitials(heading) {
  const after = String(heading || '').replace(/\s*\([^)]*\)/g, ' ').split(',').slice(1).join(' ');
  const toks = after.split(/[\s.]+/).filter(Boolean);
  if (!toks.length || !toks.every((t) => t.length === 1)) return null;
  return toks.map((t) => t.toLowerCase());
}

/* Resolve ONE name form to Knoedler authority headings: {chosen} or
 * {withheld} — the Seguier discipline, word for word. */
function knoedlerResolveOne(name) {
  let core = String(name || '').trim();
  let trailing = null;
  if (!core.includes(',')) {
    const tm = TRAILING_DESCRIPTOR_RX.exec(core);
    if (tm) { trailing = tm[1].replace(/^the\s+/i, '').toLowerCase(); core = core.slice(0, tm.index).trim(); }
  }
  const q = parseName(core);
  if (!q.surname) return { chosen: [] };
  const qDescriptors = [...descriptorsOf(q.givens), ...(trailing ? [trailing] : [])].sort();
  /* Candidate headings: the parsed surname's key, plus the
   * particle-stripped key. Unlike Seguier, there is NO first-token
   * (mononym-filing) route: that route exists for a dictionary that
   * files "REMBRANDT, VAN RYN" under the Christian name, and on
   * authority headings it misfires — a query's first name is often
   * someone else's surname ("David Teniers" would otherwise drag in
   * every heading under DAVID and be withheld on the strength of
   * Jacques-Louis David's given name). PSCP authority headings file
   * under their own surnames, so nothing the data contains is lost. */
  const bySurname = new Map();
  for (const h of knoedIndex.get(q.surname) || []) bySurname.set(h, false);
  const qStripped = q.surname.replace(/^(van|von|de|der|den|ten|ter|da|di|du|le)\s+/, '');
  if (qStripped !== q.surname) {
    for (const h of knoedIndex.get(qStripped) || []) if (!bySurname.has(h)) bySurname.set(h, false);
  }
  const compat = [...bySurname.entries()]
    .filter(([h]) => {
      const inits = knoedlerHeadingInitials(h.heading);
      if (inits && q.givens.length && !q.givens[0][1] && q.givens[0][0][0] !== inits[0]) return false;
      return givensCompatible(q.givens, h.givens);
    })
    .map(([h]) => h);
  if (!compat.length) return { chosen: [] };
  const fullNames = new Set(compat.filter((h) => h.givens.length && !h.givens[0][1]).map((h) => h.givens[0][0]));
  if (fullNames.size > 1) {
    const n = compat.reduce((a, h) => a + h.idxs.length, 0);
    return {
      chosen: [],
      withheld: [{
        reason: `Knoedler stock-book records under the surname “${q.surname}” were withheld: the stock books' authority headings fit more than one artist of that name (${[...fullNames].join(', ')}), and the name does not distinguish them.`,
        count: n, sources: ['knoedler'],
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
      const n = compat.reduce((a, h) => a + h.idxs.length, 0);
      return {
        chosen: [],
        withheld: [{
          reason: `Knoedler stock-book records under “${compat[0].heading}” and its same-name neighbours were withheld: the headings distinguish them by description (${[...groups.keys()].filter(Boolean).join(' vs ')}), and the name as given does not say which.`,
          count: n, sources: ['knoedler'],
        }],
      };
    }
  }
  return { chosen };
}

/* Knoedler witnesses for an artist report. Accepts the report name
 * plus any authority variants, on the Seguier terms: each form is
 * resolved strictly, records are merged and deduped by record, and a
 * form's withholding is reported only when no form produced records. */
function knoedlerForArtist(names) {
  if (!readyFlag) return { records: [], withheld: [] };
  const src = sources.get('knoedler');
  if (!src) return { records: [], withheld: [] };
  const forms = (Array.isArray(names) ? names : [names]).filter(Boolean);
  const seen = new Set();
  const out = [];
  let firstWithheld = null;
  for (const form of forms) {
    const r = knoedlerResolveOne(form);
    if (r.withheld && r.withheld.length && !firstWithheld) firstWithheld = r.withheld;
    for (const h of r.chosen || []) {
      for (const i of h.idxs) {
        if (seen.has(i)) continue;
        seen.add(i);
        const w = fetchRecord(src, i);
        out.push({
          date: w[4] || (w[5] != null ? String(w[5]) : ''), year: w[5],
          house: 'M. Knoedler & Co.', title: w[2] || '', lot: w[3] || '',
          price: knoedlerPriceText(w), buyer: w[8] || '', owner: w[7] || '',
          source: 'knoedler', sourceLabel: 'Knoedler stock books', asPrinted: w[0] || h.heading,
        });
      }
    }
  }
  if (!out.length) return { records: [], withheld: firstWithheld || [] };
  out.sort((a, b) => (a.year || 9999) - (b.year || 9999) || String(a.date).localeCompare(String(b.date)));
  return { records: out.slice(0, 300), total: out.length, withheld: [] };
}

/* ------------------------------------------- Goupil on artist reports */
/* The Goupil stock books join artist reports as dated dealer-stock
 * witnesses, on exactly the Knoedler terms: a work's passage through
 * the Paris gallery — in from a named seller at a recorded price,
 * out to a named buyer where it sold. Resolution follows the
 * Knoedler supplement (same parser, same given-name compatibility,
 * same initials guard — the guard function is heading-generic and
 * is shared — same withholding when the authority headings fit more
 * than one artist of the name, same descriptor split, and no
 * first-token route), because the authority headings are the same
 * PSCP dictionary form. Records are never merged with or
 * de-duplicated against the auction records of the same work. */
function goupilPriceText(w) {
  const x = w[19] || {};
  const sp = x.sale_price;
  if (sp && sp.amount != null) {
    const a = Number(sp.amount).toLocaleString('en-GB');
    if (sp.currency === 'dollars') return '$' + a;
    if (sp.currency === 'pounds') return '£' + a;
    if (sp.currency === 'francs') return a + ' francs';
    return a + ' ' + sp.currency;
  }
  if (sp && sp.amount_raw) return sp.amount_raw + (sp.currency ? ' ' + sp.currency : '');
  if (x.transaction && x.transaction !== 'Vendu') return x.transaction;
  return 'No price recorded';
}

/* Resolve ONE name form to Goupil authority headings: {chosen} or
 * {withheld} — the Knoedler discipline, word for word. */
function goupilResolveOne(name) {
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
  for (const h of goupilIndex.get(q.surname) || []) bySurname.set(h, false);
  const qStripped = q.surname.replace(/^(van|von|de|der|den|ten|ter|da|di|du|le)\s+/, '');
  if (qStripped !== q.surname) {
    for (const h of goupilIndex.get(qStripped) || []) if (!bySurname.has(h)) bySurname.set(h, false);
  }
  const compat = [...bySurname.entries()]
    .filter(([h]) => {
      const inits = knoedlerHeadingInitials(h.heading);
      if (inits && q.givens.length && !q.givens[0][1] && q.givens[0][0][0] !== inits[0]) return false;
      return givensCompatible(q.givens, h.givens);
    })
    .map(([h]) => h);
  if (!compat.length) return { chosen: [] };
  const fullNames = new Set(compat.filter((h) => h.givens.length && !h.givens[0][1]).map((h) => h.givens[0][0]));
  if (fullNames.size > 1) {
    const n = compat.reduce((a, h) => a + h.idxs.length, 0);
    return {
      chosen: [],
      withheld: [{
        reason: `Goupil stock-book records under the surname “${q.surname}” were withheld: the stock books' authority headings fit more than one artist of that name (${[...fullNames].join(', ')}), and the name does not distinguish them.`,
        count: n, sources: ['goupil'],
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
      const n = compat.reduce((a, h) => a + h.idxs.length, 0);
      return {
        chosen: [],
        withheld: [{
          reason: `Goupil stock-book records under “${compat[0].heading}” and its same-name neighbours were withheld: the headings distinguish them by description (${[...groups.keys()].filter(Boolean).join(' vs ')}), and the name as given does not say which.`,
          count: n, sources: ['goupil'],
        }],
      };
    }
  }
  return { chosen };
}

/* Goupil witnesses for an artist report. Accepts the report name
 * plus any authority variants, on the Seguier/Knoedler terms: each
 * form is resolved strictly, records are merged and deduped by
 * record, and a form's withholding is reported only when no form
 * produced records. */
function goupilForArtist(names) {
  if (!readyFlag) return { records: [], withheld: [] };
  const src = sources.get('goupil');
  if (!src) return { records: [], withheld: [] };
  const forms = (Array.isArray(names) ? names : [names]).filter(Boolean);
  const seen = new Set();
  const out = [];
  let firstWithheld = null;
  for (const form of forms) {
    const r = goupilResolveOne(form);
    if (r.withheld && r.withheld.length && !firstWithheld) firstWithheld = r.withheld;
    for (const h of r.chosen || []) {
      for (const i of h.idxs) {
        if (seen.has(i)) continue;
        seen.add(i);
        const w = fetchRecord(src, i);
        out.push({
          date: w[4] || (w[5] != null ? String(w[5]) : ''), year: w[5],
          house: 'Goupil & Cie', title: w[2] || '', lot: w[3] || '',
          price: goupilPriceText(w), buyer: w[8] || '', owner: w[7] || '',
          source: 'goupil', sourceLabel: 'Goupil stock books', asPrinted: w[0] || h.heading,
        });
      }
    }
  }
  if (!out.length) return { records: [], withheld: firstWithheld || [] };
  out.sort((a, b) => (a.year || 9999) - (b.year || 9999) || String(a.date).localeCompare(String(b.date)));
  return { records: out.slice(0, 300), total: out.length, withheld: [] };
}

/* ---------------------------------------- German Sales on artist reports */
/* The German Sales 1930–1945 join artist reports as dated AUCTION
 * witnesses — a lot in a named house on a named day, the consignor
 * as printed — on the Knoedler/Goupil resolution terms (same
 * parser, same given-name compatibility, same shared initials
 * guard, same withholding, same descriptor split, no first-token
 * route; the index itself carries the segment's placeholder guard,
 * see buildGermanIndex). The price text is the segment's own: the
 * hammer where a results list reported one, with the catalogue's
 * estimate and start price beside it, each labelled as what it is
 * (the owner's decision of Dec 3, 2026 — an estimate is never
 * presented as a price realised). Amounts the export does not give
 * as plain numbers ride as printed. Where no money figure survives
 * at all, an informative transaction stands in its place —
 * 'Unbekannt' (unknown, 83.7% of the segment) says nothing and is
 * never printed as a price. Records are never merged with or
 * de-duplicated against the other witnesses of the same work. */
function germanMoneyText(m) {
  if (!m) return '';
  const a = m.amount != null ? Number(m.amount).toLocaleString('en-GB') : (m.amount_raw || '');
  if (!a) return '';
  return a + (m.currency ? ' ' + m.currency : '');
}

function germanPriceText(w) {
  const x = w[19] || {};
  const bits = [];
  const hammer = germanMoneyText(x.sale_price);
  if (hammer) bits.push(hammer);
  const est = germanMoneyText(x.estimate);
  if (est) bits.push('Estimate: ' + est);
  const start = germanMoneyText(x.start_price);
  if (start) bits.push('Start price: ' + start);
  if (bits.length) return bits.join(' · ');
  if (x.transaction && x.transaction !== 'Unbekannt') return x.transaction;
  return 'No price recorded';
}

/* Resolve ONE name form to German Sales authority headings:
 * {chosen} or {withheld} — the Knoedler discipline, word for word. */
function germanResolveOne(name) {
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
  for (const h of germanIndex.get(q.surname) || []) bySurname.set(h, false);
  const qStripped = q.surname.replace(/^(van|von|de|der|den|ten|ter|da|di|du|le)\s+/, '');
  if (qStripped !== q.surname) {
    for (const h of germanIndex.get(qStripped) || []) if (!bySurname.has(h)) bySurname.set(h, false);
  }
  const compat = [...bySurname.entries()]
    .filter(([h]) => {
      const inits = knoedlerHeadingInitials(h.heading);
      if (inits && q.givens.length && !q.givens[0][1] && q.givens[0][0][0] !== inits[0]) return false;
      return givensCompatible(q.givens, h.givens);
    })
    .map(([h]) => h);
  if (!compat.length) return { chosen: [] };
  const fullNames = new Set(compat.filter((h) => h.givens.length && !h.givens[0][1]).map((h) => h.givens[0][0]));
  if (fullNames.size > 1) {
    const n = compat.reduce((a, h) => a + h.idxs.length, 0);
    return {
      chosen: [],
      withheld: [{
        reason: `German Sales records under the surname “${q.surname}” were withheld: the Getty authority headings fit more than one artist of that name (${[...fullNames].join(', ')}), and the name does not distinguish them.`,
        count: n, sources: ['german-sales'],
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
      const n = compat.reduce((a, h) => a + h.idxs.length, 0);
      return {
        chosen: [],
        withheld: [{
          reason: `German Sales records under “${compat[0].heading}” and its same-name neighbours were withheld: the headings distinguish them by description (${[...groups.keys()].filter(Boolean).join(' vs ')}), and the name as given does not say which.`,
          count: n, sources: ['german-sales'],
        }],
      };
    }
  }
  return { chosen };
}

/* German Sales witnesses for an artist report. Accepts the report
 * name plus any authority variants, on the Seguier/Knoedler terms:
 * each form is resolved strictly, records are merged and deduped by
 * record, and a form's withholding is reported only when no form
 * produced records. The house is the record's own — this segment
 * holds hundreds of houses, not one dealer. */
function germanForArtist(names) {
  if (!readyFlag) return { records: [], withheld: [] };
  const src = sources.get('german-sales');
  if (!src) return { records: [], withheld: [] };
  const forms = (Array.isArray(names) ? names : [names]).filter(Boolean);
  const seen = new Set();
  const out = [];
  let firstWithheld = null;
  for (const form of forms) {
    const r = germanResolveOne(form);
    if (r.withheld && r.withheld.length && !firstWithheld) firstWithheld = r.withheld;
    for (const h of r.chosen || []) {
      for (const i of h.idxs) {
        if (seen.has(i)) continue;
        seen.add(i);
        const w = fetchRecord(src, i);
        out.push({
          date: w[4] || (w[5] != null ? String(w[5]) : ''), year: w[5],
          house: w[6] || '', title: w[2] || '', lot: w[3] || '',
          price: germanPriceText(w), buyer: w[8] || '', owner: w[7] || '',
          source: 'german-sales', sourceLabel: 'German Sales 1930–1945', asPrinted: w[0] || h.heading,
        });
      }
    }
  }
  if (!out.length) return { records: [], withheld: firstWithheld || [] };
  out.sort((a, b) => (a.year || 9999) - (b.year || 9999) || String(a.date).localeCompare(String(b.date)));
  return { records: out.slice(0, 300), total: out.length, withheld: [] };
}

/* ------------------------------------------ Bénézit on artist reports */
/* The Prix sections of Bénézit's première édition (1924) join artist
 * reports as dated sale witnesses gathered under the artist's own
 * dictionary entry: the place and day as printed, the sale or
 * collection where Bénézit names one, and the price as it stands.
 * Resolution follows the Seguier supplement — the same parser, the
 * same first-token mononym route with its surname-accounted guard
 * (Bénézit files Rembrandt under RIJN), the same withholding when
 * the headings fit more than one artist of the name. The report
 * index above already excludes the quarantined records, so nothing
 * resolved here carries an unresolved entry attribution. */
function benezitPriceText(w) {
  if (w[13] === 'FRF') return formatPrice(w);
  if (w[9] != null) return fmtLSD(w[9], w[10], w[11]);
  const x = w[19] || {};
  if (x.sale_price && x.sale_price.amount != null) {
    return (x.sale_price.currency === 'USD' ? '$' : '')
      + Number(x.sale_price.amount).toLocaleString('en-GB')
      + (x.sale_price.currency && x.sale_price.currency !== 'USD' ? ' ' + x.sale_price.currency : '');
  }
  if (w[12]) return w[12];
  return 'No price printed';
}

/* Resolve ONE name form to Bénézit headings: {chosen} or {withheld}.
 * The Seguier discipline, with Bénézit's labels. */
function benezitResolveOne(name) {
  let core = String(name || '').trim();
  let trailing = null;
  if (!core.includes(',')) {
    const tm = TRAILING_DESCRIPTOR_RX.exec(core);
    if (tm) { trailing = tm[1].replace(/^the\s+/i, '').toLowerCase(); core = core.slice(0, tm.index).trim(); }
  }
  const q = parseName(core);
  if (!q.surname) return { chosen: [] };
  const qDescriptors = [...descriptorsOf(q.givens), ...(trailing ? [trailing] : [])].sort();
  /* Bénézit headings are always surname-first, so — unlike Seguier —
   * there is no first-token route: a heading whose surname happens to
   * equal the query's first name (JOHN (A. E.) for "John Absolon") is
   * a different artist, never a mononym filing. Mononyms stand as
   * surnames in this dictionary and are reached by the surname route. */
  const bySurname = new Map();
  for (const h of benezitIndex.get(q.surname) || []) bySurname.set(h, false);
  const qStripped = q.surname.replace(/^(van|von|de|der|den|ten|ter|da|di|du|le)\s+/, '');
  if (qStripped !== q.surname) {
    for (const h of benezitIndex.get(qStripped) || []) if (!bySurname.has(h)) bySurname.set(h, false);
  }
  let compat = [...bySurname.keys()].filter((h) => givensCompatible(q.givens, h.givens));
  if (!compat.length && q.givens.length && q.givens[0] && !q.givens[0][1]) {
    /* Spelling-tolerant fallback for the first given name alone
     * (Bénézit prints "Eugen" for Eugène Verboeckhoven): full names
     * at Levenshtein distance 1, taken only when a single distinct
     * first name answers — otherwise the surname's records stay
     * unresolved rather than risk a wrong artist. */
    const near = [...bySurname.keys()].filter((h) => h.givens.length && !h.givens[0][1]
      && levWithinSales(q.givens[0][0], h.givens[0][0], 1));
    const distinct = new Set(near.map((h) => h.givens[0][0]));
    if (distinct.size === 1) compat = near;
  }
  if (!compat.length) return { chosen: [] };
  const fullNames = new Set(compat.filter((h) => h.givens.length && !h.givens[0][1]).map((h) => h.givens[0][0]));
  if (fullNames.size > 1) {
    const n = compat.reduce((a, h) => a + h.idxs.length, 0);
    return {
      chosen: [],
      withheld: [{
        reason: `Bénézit (1924) records under the surname “${q.surname}” were withheld: the dictionary's headings fit more than one artist of that name (${[...fullNames].join(', ')}), and the printed name does not distinguish them.`,
        count: n, sources: ['benezit-1924'],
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
      const n = compat.reduce((a, h) => a + h.idxs.length, 0);
      return {
        chosen: [],
        withheld: [{
          reason: `Bénézit (1924) records under “${compat[0].heading}” and its same-name neighbours were withheld: the dictionary distinguishes them by description (${[...groups.keys()].filter(Boolean).join(' vs ')}), and the name as given does not say which.`,
          count: n, sources: ['benezit-1924'],
        }],
      };
    }
  }
  return { chosen };
}

/* Bénézit witnesses for an artist report. Accepts the report name
 * plus any authority variants, on the Seguier terms: each form is
 * resolved strictly, records are merged and deduped by record, and
 * a form's withholding is reported only when no form produced
 * records. */
function benezitForArtist(names) {
  if (!readyFlag) return { records: [], withheld: [] };
  const src = sources.get('benezit-1924');
  if (!src) return { records: [], withheld: [] };
  const forms = (Array.isArray(names) ? names : [names]).filter(Boolean);
  const seen = new Set();
  const out = [];
  let firstWithheld = null;
  for (const form of forms) {
    const r = benezitResolveOne(form);
    if (r.withheld && r.withheld.length && !firstWithheld) firstWithheld = r.withheld;
    for (const h of r.chosen || []) {
      for (const i of h.idxs) {
        if (seen.has(i)) continue;
        seen.add(i);
        const w = fetchRecord(src, i);
        out.push({
          date: w[4] || (w[5] != null ? String(w[5]) : ''), year: w[5],
          house: w[6] || '', title: w[2] || '', lot: '',
          price: benezitPriceText(w), buyer: '', owner: w[7] || '',
          source: 'benezit-1924', sourceLabel: 'Bénézit 1924', asPrinted: h.heading,
          note: w[16] || '',
        });
      }
    }
  }
  if (!out.length) return { records: [], withheld: firstWithheld || [] };
  out.sort((a, b) => (a.year || 9999) - (b.year || 9999) || String(a.date).localeCompare(String(b.date)));
  return { records: out.slice(0, 300), total: out.length, withheld: [] };
}

/* --------------------------------- Documented prices on artist reports */
/* The documented-prices corpus lives inside the modern source: the
 * landmark records plus the auction prices published openly by the
 * houses and in the press, collected record by record (each corpus
 * record carries corpus: 'documented-prices'). The wire's modern rows
 * reach reports through the prebuilt shards, which predate the
 * corpus, so — on the offered-references pattern — these records are
 * resolved here and carried in their OWN report field, never merged
 * into atlasSales and never de-duplicated against wire rows of the
 * same sales. A record is taken only when its artist heading matches
 * a report name form under the wire's name parser with the
 * supplements' given-name compatibility rule. Rows are most recent
 * first (the owner's ruling, 2026-12-18): the price exactly as
 * published, its basis (with premium / reported hammer), its
 * standing (documented / reported), the hammer where a source
 * published one, the Wildenstein number where a source states one,
 * and every source citation on the record. */
const DOC_CUR = { USD: '$', GBP: '£', EUR: '€', HKD: 'HK$' };
function docMoney(amount, currency) {
  if (amount == null) return '';
  const a = Number(amount).toLocaleString('en-GB');
  return (DOC_CUR[currency] || (currency ? currency + ' ' : '')) + a;
}

function documentedForArtist(names) {
  if (!readyFlag) return { records: [], total: 0 };
  const src = sources.get('modern');
  if (!src) return { records: [], total: 0 };
  const forms = (Array.isArray(names) ? names : [names]).filter(Boolean);
  const parsed = forms.map((f) => parseName(f)).filter((p) => p.surname);
  if (!parsed.length) return { records: [], total: 0 };
  const out = [];
  for (let i = 0; i < src.count; i++) {
    const w = fetchRecord(src, i);
    if (!w || w.corpus !== 'documented-prices') continue;
    const p = parseName(w.artist || '');
    if (!p.surname) continue;
    if (!parsed.some((q) => q.surname === p.surname && givensCompatible(q.givens, p.givens))) continue;
    out.push({
      date: w.sale_date || '', year: w.sale_date && /^\d{4}/.test(w.sale_date) ? +w.sale_date.slice(0, 4) : null,
      title: w.work_title || '', workYear: w.work_year || '', lot: w.lot != null ? String(w.lot) : '',
      house: w.house || '', city: w.city || '', saleName: w.sale_name || '',
      price: w.price_with_premium != null ? docMoney(w.price_with_premium, w.currency) : (w.price_as_reported || ''),
      basis: w.price_basis || '', status: w.status || '',
      hammer: w.hammer != null ? docMoney(w.hammer, w.currency) : '',
      currency: w.currency || '',
      wNumber: w.w_number || '', medium: w.medium || '', dimensions: w.dimensions_cm || '',
      image: w.image_url || '', imageSource: w.image_source || '',
      note: w.note || '',
      sources: (w.sources && w.sources.length) ? w.sources : (w.source_url ? [{ name: w.source_name || w.source_url, url: w.source_url }] : []),
      source: 'modern', sourceLabel: 'Documented prices (open sources)',
    });
  }
  out.sort((a, b) => String(b.date).localeCompare(String(a.date)) || String(a.title).localeCompare(String(b.title)));
  return { records: out.slice(0, 300), total: out.length };
}

/* Fetch one record body by (source id, global record index) — the
 * works index (lib/works.js) resolves its appearance refs through
 * this, so sales bodies reach the works API only, never a file. */
function fetchByRef(sourceId, index) {
  needReady();
  const src = sources.get(sourceId);
  if (!src || index < 0 || index >= src.count) return null;
  return fetchRecord(src, index);
}

/* The artist heading a record is filed under in its source. */
function artistHeadingOf(sourceId, index) {
  const src = sources.get(sourceId);
  if (!src || index < 0 || index >= src.count) return null;
  return src.artists[src.artistOf[index]];
}

/* A source's display metadata (label/short) for appearance rows. */
function sourceMeta(sourceId) {
  const src = sources.get(sourceId);
  return src ? { label: src.meta.label, short: src.meta.short, kind: src.kind } : null;
}

module.exports = { init, ready, search, counts, today, random, seguierForArtist, knoedlerForArtist, goupilForArtist, germanForArtist, benezitForArtist, documentedForArtist, formatPrice, PAGE_MAX, fetchByRef, artistHeadingOf, sourceMeta, knoedlerPriceText, goupilPriceText, germanPriceText, benezitPriceText };
