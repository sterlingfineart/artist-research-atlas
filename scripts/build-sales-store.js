'use strict';
/*
 * scripts/build-sales-store.js — build the server-side serving store for
 * the Historic Art Sales corpora.
 *
 * WHY: until Nov 2026 the sales tab was fed by bulk JSON files under
 * public/data/sales/, which anyone could download wholesale (and did).
 * Under the owner's decision of Nov 28, 2026 the deep sales corpora are
 * served ONLY through the paginated, rate-limited API in lib/sales.js —
 * never as bulk files. This script builds that store from the canonical
 * corpus files, which now live server-side in data/sales/:
 *
 *   data/sales/graves-vol{1,2,3}.json   {source,label,records:[arrays]}
 *   data/sales/redford-vol2.json        {source,label,records:[arrays]}
 *   data/sales/modern.json              {source,label,records:[objects]}
 *   data/sales/apc-all.json             [records]  (Art Prices Current)
 *   data/sales/mireur-all.json          [records]  (Mireur)
 *   data/sales/seguier-1870.json        [records]  (Seguier 1870)
 *   data/sales/roberts-all.json         [records]  (Roberts, Memorials
 *                                        of Christie's, 1897)
 *   data/sales/millington-all.json      {meta, sales[]} with lots
 *                                        nested per sale (Millington-era
 *                                        picture sales, 1675–1692)
 *
 * Output (SHARDED — every file ≤ 19 MB so the store can be deployed
 * through the GitHub web-upload route, which rejects files >100 MB
 * and is practical only ≤ ~20 MB; see the "Sharding" section of
 * SERVING-LAYER-BUILD.md):
 *   data/sales/store/<id>.artists.json
 *        the source's artist dictionary (one JSON array of strings)
 *   data/sales/store/<id>.part-NNN.jsonl
 *        a sequential slice of the normalised records, one per line
 *   data/sales/store/<id>.part-NNN.idx.json
 *        {count, offsets, lengths, years, artistIdx, hay} for that
 *        slice only — flat arrays (cheap to parse, little transient
 *        garbage at server startup): offsets[i]/lengths[i] locate
 *        record i WITHIN the part file, years[i] is its sale year
 *        (or null), artistIdx[i] its artist in the dictionary,
 *        hay[i] its lowercase search haystack. A record's global
 *        reference is (part, offset, length).
 *   data/sales/index.json         the manifest (extended with APC,
 *                                 Mireur, Seguier, Roberts and
 *                                 Millington), counts verified;
 *                                 each source entry names its
 *                                 artistsFile and its parts in order
 *
 * THE COMMON SHAPE. Historic records are the sales tab's compact arrays
 * (see scripts/build-sales-data.py and public/app.js):
 *   [artist, artistDates, subject, lot, saleDate, saleYear, auctioneer,
 *    owner, buyer, pricePounds, priceShillings, pricePence,
 *    priceAsPrinted, currency, francAmount, page, note, flags]
 * extended with two trailing slots:
 *   [18] dimensions (string|null) — printed dimensions where the source
 *        carries them as their own field (APC, Mireur); Graves/Redford
 *        print dimensions inside the subject string, so theirs is null.
 *   [19] x (object|null) — source-specific fields under their original
 *        names, values verbatim (APC: volume, season, section,
 *        sale_heading, description, notes; Mireur: sequence, section,
 *        source; Seguier: page_pdf, kind). Graves/Redford: null.
 * Modern records stay objects, exactly as published before.
 *
 * Normalisation MAPS fields; it never alters a value. The only coercions
 * (all documented in SERVING-LAYER-BUILD.md): null text fields become ""
 * (the tab shape's convention for absent text), APC's decimal
 * price_pounds is split back into £sd by total-pence rounding (the
 * decimal is the parse's own rounded representation of the printed £sd;
 * verified against price_printed across Seguier and by pence-integrality
 * across APC), and Mireur's single string year "1884" becomes 1884.
 *
 * Run:  node scripts/build-sales-store.js
 * Zero dependencies; plain Node 18+.
 */
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const DATA = path.join(ROOT, 'data', 'sales');
const STORE = path.join(DATA, 'store');

const EXPECTED = {
  'graves-vol1': 14621, 'graves-vol2': 14607, 'graves-vol3': 13520,
  'redford-vol2': 23957, modern: 10, apc: 180071, mireur: 173134,
  'seguier-1870': 9005, 'roberts-memorials': 6396, millington: 34735,
};

/* Sharding caps. A part is closed when the next record would push its
 * .jsonl OR its .idx.json past these byte caps; every finished store
 * file is then asserted ≤ HARD_LIMIT. 19,000,000 bytes is under both
 * readings of "20 MB" (decimal and MiB) with margin, and far under
 * GitHub's 100 MB hard rejection. */
const PART_CAP = 17000000;
const HARD_LIMIT = 19000000;

/* The manifest: the five original entries verbatim from the published
 * index.json, plus the gated corpora (APC, Mireur, Seguier, Roberts,
 * Millington).
 * Counts and year spans are verified against the data below before
 * anything is written. */
const MANIFEST = {
  sources: [
    { id: 'redford-vol2', file: 'redford-vol2.json', label: 'Redford, Art Sales, Vol. II (1888)', short: 'Redford II', count: 23957, years: [1505, 1889], blurb: 'George Redford, “Art Sales” (1888), Vol. II — sales records as printed, parsed from the published volume.', kind: 'historic', wire: true },
    { id: 'graves-vol1', file: 'graves-vol1.json', label: 'Graves, Art Sales, Vol. I (1918)', short: 'Graves I', count: 14621, years: [1314, 1910], blurb: 'Algernon Graves, “Art Sales”, Vol. I (A–G) — every record verified against the page image.', kind: 'historic', wire: true },
    { id: 'graves-vol2', file: 'graves-vol2.json', label: 'Graves, Art Sales, Vol. II (1921)', short: 'Graves II', count: 14607, years: [1709, 1913], blurb: 'Algernon Graves, “Art Sales”, Vol. II (H–REME) — every record verified against the page image.', kind: 'historic', wire: true },
    { id: 'graves-vol3', file: 'graves-vol3.json', label: 'Graves, Art Sales, Vol. III (1921)', short: 'Graves III', count: 13520, years: [1709, 1913], blurb: 'Algernon Graves, “Art Sales”, Vol. III (REYNOLDS–ZURBARAN) — every record verified against the page image.', kind: 'historic', wire: true },
    { id: 'apc', file: 'apc-all.json', label: 'Art Prices Current (1907–1929)', short: 'APC', count: 180071, years: [1907, 1929], blurb: 'Art Prices Current — the London saleroom record published season by season: Vols I–IX (1907–1916) and New Series II–VIII (1922–1929). New Series Vol. I (1921–22) has not been traced.', kind: 'historic', wire: false },
    { id: 'mireur', file: 'mireur-all.json', label: 'Mireur, Dictionnaire des ventes d\'art (1901–1912)', short: 'Mireur', count: 173134, years: null, blurb: 'Hippolyte Mireur, “Dictionnaire des ventes d\'art faites en France et à l\'étranger” — sales with the seller named and prices in francs, as printed.', kind: 'historic', wire: false },
    { id: 'seguier-1870', file: 'seguier-1870.json', label: 'Seguier, A Critical and Commercial Dictionary of the Works of Painters (1870)', short: 'Seguier', count: 9005, years: [1760, 1869], blurb: 'Frederick Peter Seguier (1870) — works with their sale year, the seller or collection dispersed, and the price, as printed. Seller-side provenance witnesses for sales of 1760–1869.', kind: 'historic', wire: false },
    { id: 'roberts-memorials', file: 'roberts-all.json', label: 'Roberts, Memorials of Christie\'s (1897)', short: 'Roberts', count: 6396, years: [1693, 1896], blurb: 'William Roberts, “Memorials of Christie\'s” (1897) — a record of art sales from 1766 to 1896, as printed: the works Roberts names, with the seller or collection, the buyer where he prints one, and the price, mostly in guineas. The earliest records reach back to 1693.', kind: 'historic', wire: false },
    { id: 'millington', file: 'millington-all.json', label: 'Millington-era sales catalogues (1675–1692)', short: 'Millington', count: 34735, years: [1675, 1692], blurb: 'The earliest English picture-auction catalogues, as printed — Edward Millington, John Bullord, Ferdinando Verryck and their contemporaries selling pictures in London\'s coffee houses in 1686–1692, with John Overton\'s trade catalogue of 1675. These are pre-sale catalogues and print no prices; lot texts and artists\' names stand exactly as printed, in the printers\' own spellings.', kind: 'historic', wire: false },
    { id: 'modern', file: 'modern.json', label: 'Modern landmark sales', short: 'Modern', count: 10, years: [1990, 2026], blurb: 'Ten landmark sales, each verified against public sources and cited on the record. Hammer and price-with-premium are separate fields throughout.', kind: 'modern', wire: true },
  ],
  conversionsBaseYear: 2025,
};

const S = (v) => (v == null ? '' : String(v));
const joinParts = (a, b) => [a, b].map((x) => (x == null ? '' : String(x))).filter((x) => x.trim()).join(' — ');
function lsdFromDecimal(dec) {
  if (dec == null) return [null, null, null];
  const tp = Math.round(dec * 240);
  return [Math.floor(tp / 240), Math.floor((tp % 240) / 12), tp % 12];
}

/* ---------------------------------------------------------- normalisers */
const legacyAnomalies = { n: 0 };
function normLegacy(recs) {
  return recs.map((r) => {
    if (!Array.isArray(r) || r.length !== 18) legacyAnomalies.n++;
    const w = Array.isArray(r) ? r.slice(0, 18) : [];
    while (w.length < 18) w.push(null);
    w.push(null, null); // dimensions, x
    return w;
  });
}

function normAPC(recs) {
  return recs.map((r) => {
    const [p, s, d] = lsdFromDecimal(r.price_pounds);
    return [
      S(r.artist), '', S(r.title), null, S(r.sale_date),
      r.sale_date ? +String(r.sale_date).slice(0, 4) : null,
      S(r.house), '', S(r.buyer),
      p, s, d, S(r.price_text), 'GBP', null,
      r.printed_page == null ? null : r.printed_page,
      '', 0,
      r.dimensions ? String(r.dimensions) : null,
      {
        volume: r.volume, season: r.season, section: r.section,
        sale_heading: r.sale_heading, description: r.description,
        notes: r.notes || [],
      },
    ];
  });
}

function normMireur(recs) {
  return recs.map((r) => {
    const y = Number.isInteger(r.sale_year) ? r.sale_year
      : (/^\d{4}$/.test(String(r.sale_year || '')) ? +r.sale_year : null);
    return [
      S(r.artist), '', S(r.description), null, S(r.sale_date_text), y,
      '', S(r.seller), '',
      null, null, null, S(r.price_text), 'FRF',
      r.price_francs == null ? null : r.price_francs,
      r.printed_page == null ? null : r.printed_page,
      joinParts(r.notes, r.artist_heading_note), 0,
      r.dimensions ? String(r.dimensions) : null,
      { sequence: r.sequence, section: r.section, source: r.source },
    ];
  });
}

/* Seguier mapping follows ~/workspace/historic-sales/data/seguier/
 * BUILD-NOTE.md ("Incorporation") exactly. */
function normSeguier(recs) {
  return recs.map((r) => {
    const [p, s, d] = lsdFromDecimal(r.price_decimal_gbp);
    const flags = /BRACED|BRACE_GROUP|PAIRED_PRICE/.test(r.notes || '') ? 1 : 0;
    return [
      S(r.artist_printed), '', S(r.work_title), null, '',
      Number.isInteger(r.sale_year) ? r.sale_year : null,
      '', S(r.seller_or_collection), '',
      p, s, d, S(r.price_printed), 'GBP', null,
      r.page_printed == null ? null : r.page_printed,
      joinParts(r.notes, r.artist_gloss), flags,
      null,
      { page_pdf: r.page_pdf == null ? null : r.page_pdf, kind: r.kind || 'sale' },
    ];
  });
}

/* Roberts mapping follows ~/workspace/historic-sales/data/roberts/
 * BUILD-NOTE.md: artist_printed→artist, work_title→subject,
 * seller_or_collection→owner, £sd split from price_decimal_gbp (the
 * parse's own decimals: guineas × 1.05, £sd converted; verified in
 * the parse audit by recomputation from the printed form). The
 * auctioneer slot is "Christie's" — the book is a record of that
 * house — except where the parse flags another auctioneer in the
 * notes (the pre-Christie's sales by Cock, Langford and others that
 * Roberts quotes), in which case the flagged name is used. The
 * plate_images/plate_labels fields are deliberately NOT carried into
 * the store: the sales tab renders no record images, and the bare
 * filenames are not live paths. The canonical data keeps them; the
 * plates themselves stay in the local archive with plates.json. */
function normRoberts(recs) {
  return recs.map((r) => {
    const [p, s, d] = lsdFromDecimal(r.price_decimal_gbp);
    const auc = /AUCTIONEER:\s*([^;]+)/.exec(r.notes || '');
    return [
      S(r.artist_printed), '', S(r.work_title), null, S(r.sale_date),
      Number.isInteger(r.sale_year) ? r.sale_year : null,
      auc ? auc[1].trim() : "Christie's", S(r.seller_or_collection), S(r.buyer),
      p, s, d, S(r.price_printed), 'GBP', null,
      r.page_printed == null ? null : r.page_printed,
      S(r.notes), 0,
      null,
      {
        volume: r.volume, page_pdf: r.page_pdf == null ? null : r.page_pdf,
        kind: r.kind || 'sale', sale_name: r.sale_name || '',
      },
    ];
  });
}

/* Millington mapping follows ~/workspace/historic-sales/data/
 * millington/BUILD-NOTE.md. The canonical file nests lots under their
 * sales; the normaliser flattens them in sale order, carrying the sale
 * context on every record. artist_as_printed→artist (the name stands
 * as printed, always); description→subject, verbatim; lot_no→lot, as
 * printed; printed_date→saleDate with the year taken from date_iso;
 * auctioneer as printed ('' where the title page names none — 76 of
 * 123 sales); consignor→owner; buyer is null throughout, and these
 * pre-sale catalogues print no prices, so the price slots are null
 * and price_status rides in x to say why. There is no printed page:
 * the film page (page_pdf) rides in x and slot 15 stays null. The
 * sale's full title, venue, ISO date, date precision and date_note
 * (the Old Style caveats live there) ride in x; the sale's prose
 * notes stay in the canonical data only, as Roberts' plate fields
 * did. The 8 SPEC §8 name corrections ride in x under their parse
 * names (artist_reading_raw, artist_reading_corrected,
 * correction_basis, confidence_band) — the record's artist stays the
 * printed reading, and how (or whether) the tab displays a correction
 * is a separate UI decision, not made here. reading_uncertain rides
 * in x as a boolean; flags stays 0 (bit 1 is the braced-price badge,
 * which this is not). */
function normMillington(doc) {
  const out = [];
  for (const sale of doc.sales || []) {
    const year = /^\d{4}/.test(String(sale.date_iso || '')) ? +String(sale.date_iso).slice(0, 4) : null;
    for (const lot of sale.lots || []) {
      const x = {
        sale_id: sale.sale_id, sale_title: S(sale.title), venue: S(sale.venue),
        sale_type: sale.sale_type || '', date_iso: S(sale.date_iso),
        date_precision: sale.date_precision || '', date_note: S(sale.date_note),
        section: S(lot.section), page_pdf: lot.page_pdf == null ? null : lot.page_pdf,
        price_status: S(lot.price_status), reading_uncertain: !!lot.reading_uncertain,
        ia_identifier: S(sale.ia_identifier),
      };
      if (lot.artist_reading_corrected != null) {
        x.artist_reading_raw = lot.artist_reading_raw;
        x.artist_reading_corrected = lot.artist_reading_corrected;
        x.correction_basis = lot.correction_basis;
        x.confidence_band = lot.confidence_band;
      }
      out.push([
        S(lot.artist_as_printed), '', S(lot.description),
        lot.lot_no == null ? null : String(lot.lot_no),
        S(sale.printed_date), year,
        S(sale.auctioneer), S(sale.consignor), '',
        null, null, null, '', 'GBP', null,
        null, '', 0, null, x,
      ]);
    }
  }
  return out;
}

/* ------------------------------------------------------------- haystack */
function haystack(id, w) {
  if (id === 'modern') {
    return [w.artist, w.work_title, w.house, w.city, w.sale_date].map(S).join(' ').toLowerCase();
  }
  if (id === 'apc') {
    const x = w[19] || {};
    return [w[0], w[2], x.description, w[6], w[8], x.sale_heading].map(S).join(' ').toLowerCase();
  }
  if (id === 'mireur') return [w[0], w[2], w[7]].map(S).join(' ').toLowerCase();
  if (id === 'roberts-memorials') {
    const x = w[19] || {};
    return [w[0], w[2], w[6], w[7], w[8], x.sale_name].map(S).join(' ').toLowerCase();
  }
  if (id === 'millington') {
    /* The venue is half the identity of a coffee-house sale, and the
     * corrected reading of a corrected name should find its lot even
     * though the record's artist stands as printed. */
    const x = w[19] || {};
    return [w[0], x.artist_reading_corrected, w[2], w[6], w[7], x.venue].map(S).join(' ').toLowerCase();
  }
  return [w[0], w[2], w[6], w[7], w[8]].map(S).join(' ').toLowerCase();
}
const yearOf = (id, w) => (id === 'modern'
  ? (w.sale_date && /^\d{4}/.test(w.sale_date) ? +w.sale_date.slice(0, 4) : null)
  : (Number.isInteger(w[5]) ? w[5] : null));
const artistOf = (id, w) => (id === 'modern' ? S(w.artist) : S(w[0]));

/* ----------------------------------------------------------------- main */
function main() {
  fs.mkdirSync(STORE, { recursive: true });
  /* The store is generated output: clear it so a rebuild can never
   * leave stale (e.g. unsharded) files behind. */
  for (const f of fs.readdirSync(STORE)) fs.rmSync(path.join(STORE, f), { recursive: true, force: true });
  const load = (f) => JSON.parse(fs.readFileSync(path.join(DATA, f), 'utf8'));
  const jobs = [
    ['redford-vol2', () => normLegacy(load('redford-vol2.json').records)],
    ['graves-vol1', () => normLegacy(load('graves-vol1.json').records)],
    ['graves-vol2', () => normLegacy(load('graves-vol2.json').records)],
    ['graves-vol3', () => normLegacy(load('graves-vol3.json').records)],
    ['apc', () => normAPC(load('apc-all.json'))],
    ['mireur', () => normMireur(load('mireur-all.json'))],
    ['seguier-1870', () => normSeguier(load('seguier-1870.json'))],
    ['roberts-memorials', () => normRoberts(load('roberts-all.json'))],
    ['millington', () => normMillington(load('millington-all.json'))],
    ['modern', () => load('modern.json').records],
  ];
  let total = 0;
  const problems = [];
  for (const [id, build] of jobs) {
    const t0 = Date.now();
    const recs = build();
    const count = recs.length;
    total += count;
    if (count !== EXPECTED[id]) problems.push(`${id}: count ${count} != expected ${EXPECTED[id]}`);
    // year span over plausible years, for the manifest check
    let lo = null; let hi = null;
    for (const w of recs) {
      const y = yearOf(id, w);
      if (y != null && y >= 1000 && y <= 2026) { if (lo === null || y < lo) lo = y; if (hi === null || y > hi) hi = y; }
    }
    const artists = [];
    const artistIdx = new Map();
    /* Sharded emission: walk the records once, closing a part when
     * the next record would push the part's .jsonl or its .idx.json
     * past PART_CAP bytes. The index byte size is accounted exactly
     * as the flat arrays serialise (digits + comma per number, the
     * haystack as its JSON string), plus a fixed skeleton allowance.
     * Offsets are relative to the start of the part file. */
    const parts = [];
    let part = null;
    const openPart = () => {
      part = {
        n: parts.length, chunks: [], jsonlBytes: 0, idxBytes: 200,
        offsets: [], lengths: [], years: [], artistIdx: [], hay: [],
      };
      parts.push(part);
    };
    openPart();
    for (let i = 0; i < count; i++) {
      const w = recs[i];
      const a = artistOf(id, w);
      let ai = artistIdx.get(a);
      if (ai === undefined) { ai = artists.length; artists.push(a); artistIdx.set(a, ai); }
      const line = JSON.stringify(w);
      const lineBytes = Buffer.byteLength(line);
      const y = yearOf(id, w);
      const h = haystack(id, w);
      const idxBytes = (String(part.jsonlBytes).length + 1) + (String(lineBytes).length + 1)
        + (y === null ? 5 : String(y).length + 1) + (String(ai).length + 1)
        + (JSON.stringify(h).length + 1);
      if (part.chunks.length && (part.jsonlBytes + lineBytes + 1 > PART_CAP || part.idxBytes + idxBytes > PART_CAP)) openPart();
      part.offsets.push(part.jsonlBytes);
      part.lengths.push(lineBytes);
      part.years.push(y);
      part.artistIdx.push(ai);
      part.hay.push(h);
      part.chunks.push(line + '\n');
      part.jsonlBytes += lineBytes + 1;
      part.idxBytes += idxBytes;
    }
    const partName = (n, ext) => `${id}.part-${String(n).padStart(3, '0')}.${ext}`;
    const partEntries = parts.map((p) => {
      fs.writeFileSync(path.join(STORE, partName(p.n, 'jsonl')), p.chunks.join(''));
      fs.writeFileSync(path.join(STORE, partName(p.n, 'idx.json')), JSON.stringify({
        id, part: p.n, count: p.chunks.length, offsets: p.offsets, lengths: p.lengths,
        years: p.years, artistIdx: p.artistIdx, hay: p.hay,
      }));
      return { jsonl: partName(p.n, 'jsonl'), idx: partName(p.n, 'idx.json'), count: p.chunks.length };
    });
    fs.writeFileSync(path.join(STORE, id + '.artists.json'), JSON.stringify(artists));
    const entry = MANIFEST.sources.find((s) => s.id === id);
    entry.artistsFile = id + '.artists.json';
    entry.parts = partEntries;
    if (entry.years === null) entry.years = [lo, hi];
    else if (entry.years[0] !== lo || entry.years[1] !== hi) {
      console.log(`  note: ${id} manifest years ${JSON.stringify(entry.years)} vs data span [${lo}, ${hi}] (manifest kept — spans as published may include out-of-range printed years)`);
    }
    console.log(`${id}: ${count.toLocaleString()} records in ${parts.length} part(s), span ${lo}–${hi}, ${artists.length.toLocaleString()} distinct artists, ${Date.now() - t0}ms`);
  }
  if (legacyAnomalies.n) console.log(`note: ${legacyAnomalies.n} legacy records did not have exactly 18 slots (padded/truncated to the shape)`);
  MANIFEST.totalRecords = total;
  fs.writeFileSync(path.join(DATA, 'index.json'), JSON.stringify(MANIFEST, null, 1));
  console.log(`manifest written: ${total.toLocaleString()} records in all`);
  if (problems.length) { console.error('COUNT PROBLEMS:\n' + problems.join('\n')); process.exit(1); }
  console.log('all counts match expectations');
  const oversize = fs.readdirSync(STORE)
    .map((f) => [f, fs.statSync(path.join(STORE, f)).size])
    .filter(([, sz]) => sz > HARD_LIMIT);
  if (oversize.length) {
    console.error('OVERSIZE STORE FILES (deploy limit ' + HARD_LIMIT + ' bytes):\n'
      + oversize.map(([f, sz]) => `${f}: ${sz}`).join('\n'));
    process.exit(1);
  }
  console.log(`all store files ≤ ${HARD_LIMIT.toLocaleString('en-GB')} bytes (shard limit)`);
}

main();
