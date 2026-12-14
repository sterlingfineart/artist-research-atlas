'use strict';
/*
 * lib/works.js — search-by-work (phase 1): one work-level search over
 * the wire's exhibition records and the protected sales layer.
 *
 * The index (built by scripts/build-work-index.py into data/works/,
 * server-side only, never under public/) holds token postings, a
 * person directory, and precomputed work groups formed under the
 * LINKING-DESIGN doctrine (artist as gate; dimensions strongest;
 * lender/owner chains and date logic strong; titles weakest, weighted
 * by token rarity). This module only READS that index and resolves
 * appearance bodies through lib/wire.js and lib/sales.js — sales
 * bodies therefore surface only through this paginated, rate-limited
 * API, exactly as through /api/sales/* (the protected-serving rule).
 *
 * Query partition (§4.1 of the spec): query tokens found in the
 * artist-token dictionary are artist tokens, the rest are title
 * tokens; a token that is both is a title token unless every token
 * matches an artist. When the artist interpretation finds no person,
 * or an artist-only query would hide sitter-named works (the sitter
 * case: a portrait findable by the sitter's name alone), title
 * matches are appended after artist matches and the response says so.
 */
const fs = require('fs');
const path = require('path');
const wire = require('./wire');
const sales = require('./sales');

const DATA = path.join(__dirname, '..', 'data', 'works');
const PAGE_MAX = 50;
const APP_CAP = 50;
const BAND_RANK = { possible: 1, probable: 2, confirmed: 3 };

/* ------------------------------------------------- title tokeniser
 * Mirror of scripts/build-work-index.py (shared fixtures:
 * scripts/work-tokeniser-fixtures.json). */
const STOPWORDS = new Set([
  'the', 'a', 'an', 'of', 'with', 'from', 'near', 'and', 'in', 'on',
  'le', 'la', 'les', 'de', 'des', 'du', 'et', 'sur', 'au', 'aux',
  'un', 'une', 'by', 'for', 'to',
]);
function normBase(s) {
  let t = String(s || '').replace(/ſ/g, 's').normalize('NFKD');
  t = t.replace(/[\u0300-\u036f]/g, '');
  t = t.toLowerCase();
  t = t.replace(/[^\w\s'-]/g, ' ');
  t = t.replace(/['’]/g, '');
  return t.replace(/\s+/g, ' ').trim();
}
function titleTokensRaw(title) {
  const words = normBase(title).split(' ').filter(Boolean);
  const out = [];
  for (let i = 0; i < words.length; i++) {
    let word = words[i];
    if (word.endsWith('-') && word.length > 1 && i + 1 < words.length) {
      word = word.slice(0, -1) + words[i + 1];
      i++;
    }
    const subs = word.split('-').filter(Boolean);
    out.push(...subs);
    if (subs.length >= 2) out.push(subs.join(''));
  }
  return out;
}
function titleTokens(title) {
  const base = titleTokensRaw(title).filter((t) => !STOPWORDS.has(t));
  // a spaced apostrophe ("Val d' Aosta") leaves a one-letter token
  // before its word; index the joined form too. Computed on the
  // stopword-filtered list, so "Portrait of a Lady" gains no phantom
  // "alady" token.
  const extra = [];
  for (let j = 0; j < base.length - 1; j++) {
    if (base[j].length === 1) extra.push(base[j] + base[j + 1]);
  }
  return base.concat(extra);
}

/* ------------------------------------------------------------- index */
let manifest = null;
let artistsDict = null;
let mergedMap = null;
/* Shard cache with a BYTE budget, not a file count: a parsed shard
 * costs roughly 4–5× its disk size in V8 (measured: a 10.5 MB token
 * file parses to ~31 MB), so sixteen cached files could add ~450 MB
 * and burst the 512 MB instance. The budget below (~15 MB of disk
 * size, ~70 MB parsed) keeps the whole service inside the instance
 * alongside the sales store; the trade is re-reads on cache misses
 * when a workload churns across many letters. */
const SHARD_BUDGET = 15 * 1024 * 1024;
const fileCache = new Map(); // file name -> {v, cost}
let fileCacheBytes = 0;
function loadFile(name) {
  if (fileCache.has(name)) {
    const e = fileCache.get(name);
    fileCache.delete(name); fileCache.set(name, e);
    return e.v;
  }
  let v = null;
  let cost = 0;
  try {
    const p = path.join(DATA, name);
    cost = fs.statSync(p).size;
    v = JSON.parse(fs.readFileSync(p, 'utf8'));
  } catch (e) { /* missing shard = empty */ }
  fileCache.set(name, { v, cost });
  fileCacheBytes += cost;
  while (fileCacheBytes > SHARD_BUDGET && fileCache.size > 1) {
    const k = fileCache.keys().next().value;
    fileCacheBytes -= fileCache.get(k).cost;
    fileCache.delete(k);
  }
  return v;
}
function init() {
  if (manifest) return;
  manifest = JSON.parse(fs.readFileSync(path.join(DATA, 'index.json'), 'utf8'));
  artistsDict = JSON.parse(fs.readFileSync(path.join(DATA, 'artists.json'), 'utf8'));
  try { mergedMap = JSON.parse(fs.readFileSync(path.join(DATA, 'merged.json'), 'utf8')); } catch (e) { mergedMap = {}; }
}
const ready = () => !!manifest;

function tokenFileFor(token) {
  const letter = /^[a-z]$/.test(token[0]) ? token[0] : '0';
  return manifest.tokenShards && manifest.tokenShards[letter] === 2
    ? `tokens-${token.slice(0, 2)}.json`
    : `tokens-${letter}.json`;
}
function postingsFor(token) {
  const f = loadFile(tokenFileFor(token));
  const s = f ? f[token] : null;
  return s ? s.split(' ') : [];
}
function personEntry(personKey) {
  const letter = personKey.split(':')[1];
  const f = loadFile(`idents-${letter}.json`);
  return f ? f[personKey] : null;
}
function groupById(gid) {
  const f = loadFile(`groups-${gid[1]}.json`);
  return f ? f[gid] : null;
}

/* ------------------------------------------------------- appearances */
function splitRef(r) {
  const at = r.indexOf('@');
  return at === -1 ? { ref: r, gid: null } : { ref: r.slice(0, at), gid: r.slice(at + 1) };
}

function wireBody(ref) {
  const [, shardKey, , pos] = ref.split(':');
  const got = wire.recordByRef(shardKey, parseInt(pos, 10));
  if (!got) return null;
  const { rec, ident, group } = got;
  const artistName = ident && ident.raw && ident.raw[0] ? ident.raw[0] : '';
  const base = {
    ref, artist: artistName, title: rec.t || '', year: rec.y != null ? rec.y : null,
    report: { name: artistName },
  };
  if (rec.s === 'sales') {
    return {
      ...base, kind: 'sold',
      detail: { house: rec.h || '', lot: rec.lot || '', owner: rec.ow || '', buyer: rec.pb || '' },
      priceText: rec.p || null, dims: rec.d || null, medium: null,
      sourceLabel: rec.sl || 'Historic art sales',
      href: `#/sales?q=${encodeURIComponent(rec.t || '')}&source=${encodeURIComponent(rec.sid || '')}`,
    };
  }
  const out = {
    ...base, kind: 'exhibited',
    detail: {
      groupTitle: group ? group.title : '', venue: group ? group.venue : '',
      dates: group ? group.dates : '', catNo: rec.no || '', lender: rec.l || '',
      section: rec.sec || '',
    },
    priceText: null, dims: rec.d || null, medium: rec.m || null,
    sourceLabel: group ? (group.sourceLabel || group.source || '') : '',
    href: group ? group.url : '',
    plate: rec.img ? { img: rec.img, pl: rec.pl || '' } : null,
  };
  if (mergedMap && mergedMap[ref]) out.sources = ['record', 'loan'];
  return out;
}

function salesBody(ref) {
  const [, sid, idxS] = ref.split(':');
  const idx = parseInt(idxS, 10);
  const w = sales.fetchByRef(sid, idx);
  if (!w) return null;
  const meta = sales.sourceMeta(sid) || {};
  const x = w[19] || {};
  const priceText = x.sale_price ? sales.knoedlerPriceText(w) : sales.formatPrice(w);
  return {
    ref, kind: sid === 'knoedler' ? 'stock' : 'sold',
    artist: sales.artistHeadingOf(sid, idx) || w[0] || '',
    title: w[2] || '', year: w[5] != null ? w[5] : null,
    detail: {
      house: w[6] || '', date: w[4] || '',
      owner: w[7] || '', buyer: w[8] || '',
      // Knoedler's lot slot carries its stock number; show it once,
      // as the stock number it is
      ...(sid === 'knoedler' ? {
        stockNo: x.knoedler_number || '', transaction: x.transaction || '',
      } : { lot: w[3] || '' }),
    },
    priceText, dims: w[18] || null, medium: null,
    sourceLabel: meta.label || sid,
    href: `#/sales?q=${encodeURIComponent(w[2] || '')}&source=${encodeURIComponent(sid)}`,
    report: { name: w[0] || '' },
  };
}

function appearanceBody(ref) {
  return ref[0] === 'w' ? wireBody(ref) : salesBody(ref);
}

/* ------------------------------------------------------------ search */
function parseDimParam(s) {
  const m = /^(\d+(?:\.\d+)?)\s*x\s*(\d+(?:\.\d+)?)$/.exec(String(s || '').trim());
  return m ? [parseFloat(m[1]), parseFloat(m[2])] : null;
}
function dimsAgreeStr(dimsStr, want) {
  if (!dimsStr || !want) return false;
  const m = /(\d+(?:\.\d+)?)\s*x\s*(\d+(?:\.\d+)?)/.exec(String(dimsStr).replace(/(\d)([¼½¾])/g, (x, d, f) => d + '.' + ({ '¼': '25', '½': '5', '¾': '75' }[f])));
  if (!m) return false;
  const a = [parseFloat(m[1]), parseFloat(m[2])];
  const close = (x, y) => Math.abs(x - y) <= 0.6;
  return (close(a[0], want[0]) && close(a[1], want[1])) || (close(a[0], want[1]) && close(a[1], want[0]));
}

function collectWorks(refsWithGid, covMap) {
  const works = new Map(); // workKey -> {gid, refs: [], cov}
  for (const r of refsWithGid) {
    const { ref, gid } = splitRef(r);
    const key = gid || ref;
    if (!works.has(key)) works.set(key, { gid, refs: [], cov: covMap ? 0 : 1 });
    const w = works.get(key);
    w.refs.push(ref);
    if (covMap) w.cov = Math.max(w.cov, covMap.get(r) || 0);
  }
  return works;
}

function search(params) {
  init();
  const q = String(params.q || '').trim();
  if (!q) throw Object.assign(new Error('q is required'), { status: 400 });
  const toks = [...new Set(titleTokens(q))];
  if (!toks.length) throw Object.assign(new Error('Nothing searchable in that query — try a name or title words.'), { status: 400 });
  /* Partition (§4.1, with one refinement the spec's rule needs in
   * practice): a token found in the artist dictionary is an artist
   * token — but tokens matching DIFFERENT artists are not all artist
   * tokens. The artist reading is the one a single person makes
   * coherent: the person covering the most query tokens lends their
   * tokens to the artist side, and the rest are title words. ("madox
   * brown last of england": Ford Madox Brown covers two tokens; the
   * artists named Last and England cover one each and lose.) Ties
   * break by earliest token, then by the smaller person set. */
  let artistToks = [];
  let titleToks = toks;
  let personKeys = [];
  let bestCover = 0;
  {
    let best = null; // {cover, tokIdx, personCount, keys, covered}
    toks.forEach((t, ti) => {
      const keys = artistsDict[t];
      if (!keys) return;
      for (const k of keys) {
        const e = personEntry(k);
        if (!e) continue;
        const covered = toks.filter((x) => (artistsDict[x] || []).includes(k));
        const cand = { cover: covered.length, tokIdx: ti, personCount: keys.length, keys: [k], covered };
        if (!best || cand.cover > best.cover
          || (cand.cover === best.cover && cand.tokIdx < best.tokIdx)
          || (cand.cover === best.cover && cand.tokIdx === best.tokIdx && cand.personCount < best.personCount)) {
          best = cand;
        }
      }
    });
    if (best && best.cover >= 1) {
      // all persons covering exactly the winning token set are the
      // artist reading (e.g. the 178 Browns for "brown england")
      bestCover = best.cover;
      const coveredSet = new Set(best.covered);
      artistToks = toks.filter((t) => coveredSet.has(t));
      titleToks = toks.filter((t) => !coveredSet.has(t));
      personKeys = intersectPersons(artistToks);
    }
  }
  const from = params.from ? parseInt(params.from, 10) : null;
  const to = params.to ? parseInt(params.to, 10) : null;
  const wantDim = params.dim ? parseDimParam(params.dim) : null;
  const type = params.type || '';
  const minRank = params.minband ? (BAND_RANK[String(params.minband).toLowerCase()] || 0) : 0;

  let interpretation = 'title';
  if (artistToks.length && titleToks.length) interpretation = 'mixed';
  else if (artistToks.length) interpretation = 'artist';

  const artistWorks = new Map();
  if (personKeys.length) {
    const refs = [];
    // batched by idents file: one load per letter, not one lookup
    // per person through the small cache
    const byLetter = new Map();
    for (const pk of personKeys) {
      const L = pk.split(':')[1];
      if (!byLetter.has(L)) byLetter.set(L, []);
      byLetter.get(L).push(pk);
    }
    for (const [L, keys] of byLetter) {
      const f = loadFile(`idents-${L}.json`);
      if (!f) continue;
      for (const pk of keys) {
        const e = f[pk];
        if (e && e.refs) refs.push(...e.refs.split(' '));
      }
    }
    let cand = collectWorks(refs);
    if (interpretation === 'mixed') {
      cand = filterByTitleCoverage(cand, titleToks);
    }
    for (const [k, v] of cand) artistWorks.set(k, v);
  }

  let works = artistWorks;
  let appended = false;
  /* Title matches join the result when: the reading is title-only;
   * the artist reading found nobody or nothing; the query is
   * artist-only (the sitter case — a sitter's name may also be an
   * artist's, and the portrait must still surface); or the artist
   * reading rests on a single token's cover, which is weak evidence
   * the words were meant as names at all ("england last" is a title
   * before it is an artist named England). Appended works sort by
   * the same rules as everything else. */
  if (interpretation === 'title' || !personKeys.length || artistWorks.size === 0
      || interpretation === 'artist' || bestCover < 2) {
    const titleWorks = titleSearch(toks);
    if (interpretation === 'title' || !personKeys.length || artistWorks.size === 0) {
      works = titleWorks;
      if (interpretation !== 'title') interpretation = 'title-fallback';
    } else if (titleWorks.size) {
      for (const [k, v] of titleWorks) if (!works.has(k)) works.set(k, v);
      appended = true;
    }
  }

  // high-frequency guard: a title-only reading whose every token is
  // a very common word, with no date/dimension narrowing, names a
  // class of pictures, not a work (§4.1)
  const hf = manifest.highFrequency || {};
  if (toks.every((t) => hf[t]) && !from && !to && !wantDim) {
    const counts = toks.map((t) => `${t}: ${Number(hf[t]).toLocaleString('en-GB')} appearances`).join(' · ');
    return {
      q, interpretation, totalWorks: 0, page: 1, pageSize: PAGE_MAX, works: [],
      notice: `Those words are too common to name a work (${counts}). Add the artist's name, a rarer title word, or narrow by year or dimensions.`,
    };
  }

  // Filter and rank from the per-appearance meta (year / kind /
  // dimensions) the build ships — NOT by resolving bodies. Resolving
  // a body pulls the record through the wire or sales store, and a
  // broad query matches thousands of works: bodying them all fans
  // out into both stores' caches and bursts the instance's memory.
  // Bodies are resolved only for the page actually returned.
  //
  // The shard loads are BATCHED by file: every group file and
  // meta file this result set needs is loaded once, up front.
  // Random access through the small LRU cache instead re-read and
  // re-parsed multi-megabyte files thousands of times on a broad
  // query (a two-letter query took 42 s that way).
  const groupMap = new Map();
  {
    const byLetter = new Map();
    for (const { gid } of works.values()) {
      if (!gid) continue;
      const L = gid[1];
      if (!byLetter.has(L)) byLetter.set(L, []);
      byLetter.get(L).push(gid);
    }
    for (const [L, gids] of byLetter) {
      const f = loadFile(`groups-${L}.json`);
      if (!f) continue;
      for (const gid of gids) if (f[gid]) groupMap.set(gid, f[gid]);
    }
  }
  const metaMap = new Map();
  {
    const byLetter = new Map();
    const addRef = (rawRef) => {
      const ref = splitRef(rawRef).ref;
      const L = ref.split(':')[1][0];
      if (!byLetter.has(L)) byLetter.set(L, []);
      byLetter.get(L).push(ref);
    };
    for (const { gid, refs } of works.values()) {
      const g = gid ? groupMap.get(gid) : null;
      const all = g ? g.appearances : refs;
      for (const r of all) addRef(r);
    }
    for (const [L, list] of byLetter) {
      const f = loadFile(`app-${L}.json`);
      if (!f) continue;
      for (const ref of list) {
        const e = f[ref];
        if (e) metaMap.set(ref, { year: e[0], kind: KIND_BY_CODE[e[1]] || 'sold', dims: e[2] });
      }
    }
  }
  const resolved = [];
  let appearancesMatched = 0;
  for (const { gid, refs, cov } of works.values()) {
    const group = gid ? groupMap.get(gid) : null;
    const band = group ? group.band : null;
    if (minRank && (!band || BAND_RANK[band] < minRank)) continue;
    // a grouped work lists all its appearances, not only the ones
    // whose title words happened to match the query
    const allRefs = group ? group.appearances : refs;
    const kept = [];
    let earliest = 9999;
    for (const rawRef of allRefs) {
      const ref = splitRef(rawRef).ref;
      const m = metaMap.get(ref);
      if (!m) continue;
      if (from != null && (m.year == null || m.year < from)) continue;
      if (to != null && (m.year == null || m.year > to)) continue;
      if (type === 'exhibitions' && m.kind !== 'exhibited') continue;
      if (type === 'sales' && m.kind === 'exhibited') continue;
      if (wantDim && !(m.dims && dimsAgreeStr(m.dims, wantDim))) continue;
      kept.push(ref);
      if (m.year != null && m.year < earliest) earliest = m.year;
    }
    if (!kept.length) continue;
    appearancesMatched += kept.length;
    resolved.push({
      gid, group, band, kept, cov: cov != null ? cov : 1,
      total: group ? group.appearances.length : 1,
      earliest,
      title: group ? group.displayTitle : '',
    });
  }
  resolved.sort((a, b) =>
    (BAND_RANK[b.band] || 0) - (BAND_RANK[a.band] || 0)
    || b.cov - a.cov
    || b.kept.length - a.kept.length
    || a.earliest - b.earliest
    || String(a.title).localeCompare(String(b.title)));

  const page = Math.max(1, parseInt(params.page, 10) || 1);
  const pageWorks = resolved.slice((page - 1) * PAGE_MAX, page * PAGE_MAX);
  const outWorks = [];
  for (const w of pageWorks) {
    const bodies = [];
    for (const ref of w.kept) {
      const b = appearanceBody(ref);
      if (b) bodies.push(b);
    }
    if (!bodies.length) continue;
    bodies.sort((x, y) => (x.year || 9999) - (y.year || 9999));
    outWorks.push({
      id: w.gid || bodies[0].ref,
      band: w.band,
      basis: w.group ? w.group.basis : null,
      identity: w.group ? w.group.identity : null,
      title: w.group ? w.group.displayTitle : bodies[0].title,
      appearancesTotal: w.kept.length,
      appearances: bodies.slice(0, APP_CAP),
      attach: w.group ? w.group.attach : null,
      appearanceRefs: w.group ? w.group.appearances : undefined,
    });
  }
  return {
    q, interpretation, appendedTitleMatches: appended || undefined,
    totalWorks: resolved.length, appearancesMatched,
    page, pageSize: PAGE_MAX,
    works: outWorks,
  };
}

const KIND_BY_CODE = ['exhibited', 'sold', 'stock'];
function appMeta(ref) {
  const letter = ref.split(':')[1][0];
  const f = loadFile(`app-${letter}.json`);
  const e = f ? f[ref] : null;
  if (!e) return null;
  return { year: e[0], kind: KIND_BY_CODE[e[1]] || 'sold', dims: e[2] };
}

function intersectPersons(artistToks) {
  let keys = null;
  for (const t of artistToks) {
    const list = artistsDict[t] || [];
    keys = keys === null ? new Set(list) : new Set([...keys].filter((k) => list.includes(k)));
    if (!keys.size) break;
  }
  return keys ? [...keys] : [];
}

function filterByTitleCoverage(cand, titleToks) {
  if (!titleToks.length) return cand;
  const matchCount = new Map(); // bare ref -> matched tokens
  for (const t of titleToks) {
    for (const r of postingsFor(t)) {
      const { ref } = splitRef(r);
      matchCount.set(ref, (matchCount.get(ref) || 0) + 1);
    }
  }
  // forgiving matching: short queries (1–2 title words) must match
  // every word — half of two words is one, and one common word names
  // nothing; longer queries qualify on at least half the words (OCR
  // run-togethers like "Canoesinafog" cost a word), and the work's
  // coverage fraction then ranks full matches first
  const need = titleToks.length <= 2 ? titleToks.length : Math.ceil(titleToks.length / 2);
  const out = new Map();
  for (const [k, v] of cand) {
    const kept = v.refs.filter((ref) => (matchCount.get(ref) || 0) >= need);
    if (kept.length) {
      const cov = Math.max(...kept.map((ref) => (matchCount.get(ref) || 0) / titleToks.length));
      out.set(k, { gid: v.gid, refs: kept, cov });
    }
  }
  return out;
}

function titleSearch(toks) {
  const matchCount = new Map(); // ref-with-gid -> matched tokens
  for (const t of toks) {
    for (const r of postingsFor(t)) {
      matchCount.set(r, (matchCount.get(r) || 0) + 1);
    }
  }
  const need = toks.length <= 2 ? toks.length : Math.ceil(toks.length / 2);
  const refs = [];
  const covMap = new Map();
  for (const [r, c] of matchCount) {
    if (c >= need) { refs.push(r); covMap.set(r, c / toks.length); }
  }
  return collectWorks(refs, covMap);
}

function groupDetail(gid) {
  init();
  const g = groupById(gid);
  if (!g) throw Object.assign(new Error('Unknown work group'), { status: 404 });
  return {
    id: g.id, band: g.band, basis: g.basis, identity: g.identity,
    title: g.displayTitle, appearancesTotal: g.appearances.length,
    appearances: g.appearances.slice(0, 200).map(appearanceBody).filter(Boolean),
    pairs: g.pairs, attach: g.attach,
  };
}

/* Person lookup by name over the same index search() resolves
 * against — exported for lib/search.js, whose local fallback uses it
 * when the authority services (Wikidata / Getty ULAN) are
 * unreachable or return nobody. A person qualifies only when their
 * printed headings cover every query token (the artist reading of
 * §4.1, applied to the whole query); results are ordered by
 * recorded appearances, most first. */
function personsForName(q) {
  init();
  const toks = [...new Set(titleTokens(q))];
  if (!toks.length) return [];
  const out = [];
  for (const k of intersectPersons(toks)) {
    const e = personEntry(k);
    if (!e) continue;
    out.push({
      key: k, name: e.name, headings: e.headings || [],
      appearances: e.refs ? e.refs.split(' ').length : 0,
    });
  }
  out.sort((a, b) => b.appearances - a.appearances);
  return out.slice(0, 60);
}

module.exports = { init, ready, search, groupDetail, titleTokens, personsForName, PAGE_MAX };
