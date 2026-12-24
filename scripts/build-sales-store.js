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
 *   data/sales/collector-sales.json     {source,label,records:[objects]}
 *                                        The Collector and Art Critic
 *                                        “Sales” columns 1899–1907,
 *                                        verified against the page
 *                                        images (built by
 *                                        ~/workspace/collector-and-art-critic/release/build_atlas_release.py)
 *   data/sales/collector-dealer.json    {source,label,records:[objects]}
 *                                        the same journal's dealer
 *                                        offerings & advertisements
 *   data/sales/apc-all.json             [records]  (Art Prices Current)
 *   data/sales/aaa-all.json             [records]  (American Art Annual
 *                                        "Art Sales" sections, vols.
 *                                        12–13 and 15–27; vol. 14 held
 *                                        out — see normAAA)
 *   data/sales/mireur-all.json          [records]  (Mireur)
 *   data/sales/seguier-1870.json        [records]  (Seguier 1870)
 *   data/sales/roberts-all.json         [records]  (Roberts, Memorials
 *                                        of Christie's, 1897)
 *   data/sales/millington-all.json      {meta, sales[]} with lots
 *                                        nested per sale (Millington-era
 *                                        picture sales, 1675–1692)
 *   data/sales/knoedler.csv             the Getty Provenance Index CSV
 *                                        release of the M. Knoedler & Co.
 *                                        stock books (CC0 1.0)
 *   data/sales/goupil.csv               the Getty Provenance Index CSV
 *                                        release of the Goupil & Cie /
 *                                        Boussod, Valadon & Cie stock
 *                                        books (CC0 1.0)
 *   data/sales/german-sales.csv         the German Sales 1930–1945
 *                                        segment of the Getty
 *                                        Provenance Index Sales
 *                                        Catalogs CSV release (CC0
 *                                        1.0): the subset extraction
 *                                        (contents rows joined with
 *                                        their catalogue descriptions)
 *                                        built by
 *                                        ~/workspace/getty-german-sales/build/extract_subset.py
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
 *                                 Mireur, Seguier, Roberts,
 *                                 Millington, Knoedler and Goupil),
 *                                 counts verified;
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
  'redford-vol2': 23957, modern: 68, apc: 180071, mireur: 173134,
  'seguier-1870': 9005, 'roberts-memorials': 6396, millington: 34735,
  knoedler: 40253, goupil: 43755, 'german-sales': 264864,
  'benezit-1924': 17133, 'poland-spring-1968': 8,
  'collector-sales': 3460, 'collector-dealer': 19,
  'american-art-annual': 32227,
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
 * Millington, Knoedler, Goupil).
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
    { id: 'knoedler', file: 'knoedler.csv', label: 'Knoedler stock books (1871–1970)', short: 'Knoedler', count: 40253, years: [1871, 1985], blurb: 'The stock books of M. Knoedler & Co., New York, transcribed by the Getty Provenance Index and published under CC0: each work\'s passage through the gallery\'s stock — the seller it came from and the price paid for it, the buyer and the sale price where it sold, joint owners and their shares, and where the work is now, where that is recorded. About a third of the entries never sold; they are inventory history, not completed sales.', kind: 'historic', wire: false },
    { id: 'goupil', file: 'goupil.csv', label: 'Goupil stock books (1846–1919)', short: 'Goupil', count: 43755, years: [1846, 1921], blurb: 'The stock books of Goupil & Cie, Paris — later Boussod, Valadon & Cie — transcribed by the Getty Provenance Index and published under CC0: each work\'s passage through the gallery\'s stock — the seller it came from, the price paid for it and the dealer\'s cost of preparing it, the buyer and the sale price where it sold, and joint owners and their shares where the picture was held in partnership. About a quarter of the entries never sold; they are inventory history, not completed sales.', kind: 'historic', wire: false },
    { id: 'german-sales', file: 'german-sales.csv', label: 'German Sales 1930–1945 (Getty Provenance Index)', short: 'German Sales', count: 264864, years: [1930, 1945], blurb: 'The German, Austrian and Swiss auction sales of 1930–1945 recorded by the Getty Provenance Index (Getty Research Institute®, “CSV exports of the Getty Provenance Index®”, 1 June 2022; published under CC0): 264,864 lots from 1,770 catalogues — the Dorotheum, Helbing, Lempertz, Lepke and their contemporaries — every lot dated to the day, with the consignor as printed and the price evidence the published results lists preserved: the hammer price where one was reported, and the catalogue’s estimate and start price beside it, each labelled as what it is. Buyers are almost never named in this source. The Getty’s export describes a further 1,320 catalogues of these years for which it publishes no lot contents; those sales are not in this store. Each record carries its catalogue’s scan link at Heidelberg University Library — the scans are Heidelberg’s and are linked, never reproduced.', kind: 'historic', wire: false },
    { id: 'benezit-1924', file: 'benezit-1924.json', label: 'Bénézit, Dictionnaire critique et documentaire des peintres (première édition, 1924) — Prix', short: 'Bénézit 1924', count: 17133, years: null, blurb: 'Emmanuel Bénézit, “Dictionnaire critique et documentaire des peintres, sculpteurs, dessinateurs et graveurs” — première édition (Ernest Gründ, 1924), tomes 1–3: the Prix sections, the sale prices Bénézit gathered under each artist\u2019s entry, as printed — the sale place and date, the sale or collection named where he prints one, and the price in francs, pounds or dollars as it stands. The text is OCR-derived from the printed page; records the extraction flagged carry their caveat with them, and flagged records whose entry attribution is unresolved are held out of artist reports. The first volume of this dictionary also circulates in the 1966 Nouvelle Édition; nothing from that edition is included here.', kind: 'historic', wire: false },
    { id: 'modern', file: 'modern.json', label: 'Modern landmark sales', short: 'Modern', count: 68, years: [1990, 2026], blurb: 'Ten landmark sales, each verified against public sources and cited on the record, together with the documented-prices corpus: auction prices published openly by the houses and in the press, each record carrying its source, its price basis (with premium or reported hammer) and its standing (documented or reported). Hammer and price-with-premium are separate fields throughout.', kind: 'modern', wire: true },
    { id: 'poland-spring-1968', file: 'poland-spring-1968.json', label: 'Poland Spring, 1968 — the Morrill dispersal', short: 'Poland Spring 1968', count: 8, years: [1968, 1968], blurb: 'The dispersal of the Poland Spring collection — the contents of the Maine State Building (Hiram Ricker Museum) at South Poland, Maine — by Gardner R. Morrill of Harrison, at the Poland Town Hall, 27–30 August 1968. These records rest on newspaper sources, not a sale catalogue (source class: newspaper report / clipping): the sale advertisements and the Portland Press Herald’s report of the first day. One record carries a reported price — $2,600 for Abbott Graves’s “Dividing the Shares”, the top price of the first day; the other pictures advertised for the sale, among them D. D. Coombs’s two large pastorals of Poland Spring itself, are carried as offered, sales result unknown, with their Poland Spring provenance and no price.', kind: 'modern', wire: true },
    { id: 'collector-sales', file: 'collector-sales.json', label: 'The Collector and Art Critic — Sales columns (1899–1907)', short: 'Collector Sales', count: 3460, years: [1864, 1906], blurb: 'The “Sales” columns of The Collector and Art Critic (New York, 1899–1907): 3,460 priced sale reports — the New York, London and Paris salerooms as the journal reported them, issue by issue. Every figure was verified against the printed page image in December 2026: 3,088 as printed and 372 corrected, the corrected records carrying their first-pass reading in the data. Prices stand as the journal reported them, in the currency printed — dollars, francs, pounds, shillings or guineas — as reported prices, not hammer records. Two further entries could not be verified against the page image and are held out: a Jongkind whose price stands on a leaf the Internet Archive item does not include, and a Jan Beerstraaten withdrawn after a $450 bid — a bid on a withdrawn lot is not a price, and it is not carried as one.', kind: 'modern', wire: false },
    { id: 'collector-dealer', file: 'collector-dealer.json', label: 'The Collector and Art Critic — Dealer offerings & advertisements (1899–1905)', short: 'Collector Offerings', count: 19, years: [1899, 1905], blurb: 'Dealer offerings and advertisements in The Collector and Art Critic (New York, 1899–1905): 19 specific works offered in the journal’s advertising and classified pages, 13 of them in J. W. Bouton’s list of February 1900. Offerings, not sales — no result is recorded for any of them. Only one carries an asking price: the Berlin Photographic Co.’s $5 photogravure of Rembrandt’s “Polish Rider”, a reproduction, and recorded as one.', kind: 'modern', wire: false },
    { id: 'american-art-annual', file: 'aaa-all.json', label: 'American Art Annual — Art Sales (1915–1930)', short: 'Am. Art Annual', count: 32227, years: [1910, 1930], blurb: 'The “Art Sales” sections of the American Art Annual, vols. 12–13 and 15–27 (the seasons 1914–15 to 1929–30): the American saleroom’s results as the Annual compiled them from the monthly bulletin American Art Sales — artist, work, size, buyer and price as printed, in dollars; the earlier volumes list the sales alphabetically by artist, the later ones grouped by gallery. The text is OCR-derived from the printed volumes; the minority of records whose fields the extraction could not separate cleanly carry that caveat on the record. Vol. 14 (1917) is not in this release: its scan’s text layer is severely column-interleaved and the volume awaits re-OCR.', kind: 'historic', wire: false },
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

/* Minimal RFC-4180 CSV reader (quoted fields, "" escapes, CRLF) —
 * zero dependencies, like the rest of this script. */
function parseCSV(text) {
  const src = String(text).replace(/^\uFEFF/, '');
  const rows = [];
  let row = []; let field = ''; let inQ = false;
  for (let i = 0; i < src.length; i++) {
    const c = src[i];
    if (inQ) {
      if (c === '"') { if (src[i + 1] === '"') { field += '"'; i++; } else inQ = false; }
      else field += c;
    } else if (c === '"') inQ = true;
    else if (c === ',') { row.push(field); field = ''; }
    else if (c === '\n') { row.push(field); field = ''; rows.push(row); row = []; }
    else if (c !== '\r') field += c;
  }
  if (field.length || row.length) { row.push(field); rows.push(row); }
  return rows;
}

const KMONTHS = ['January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December'];
/* Partial dates as the source gives them: a missing (or zero) month or
 * day simply drops out of the text — "6 November 1928", "November
 * 1928", "1928". Nothing is inferred. */
function kDateText(y, m, d) {
  if (y == null) return '';
  const parts = [];
  if (d) parts.push(String(d));
  if (m) parts.push(KMONTHS[m - 1]);
  parts.push(String(y));
  return parts.join(' ');
}
function kIsoDate(y, m, d) {
  if (y == null) return '';
  let s = String(y);
  if (m) s += '-' + String(m).padStart(2, '0');
  if (m && d) s += '-' + String(d).padStart(2, '0');
  return s;
}
const kNum = (v) => (/^-?\d+(\.\d+)?$/.test(v || '') ? Number(v) : null);

/* Knoedler mapping follows ~/workspace/knoedler/INVENTORY.md. The
 * canonical source is the Getty Provenance Index CSV release of the
 * M. Knoedler & Co. stock books (CC0 1.0), held build-time only at
 * data/sales/knoedler.csv. One row is one work's PASSAGE through
 * stock, not an auction lot: the stock (Knoedler) number takes the
 * lot slot, the stock-book page the page slot, and the house is
 * Knoedler itself. The artist (Artist Name 1) stands verbatim as
 * transcribed — the Getty text is already a transcription, and no
 * normalisation is applied here; the PSCP authority form rides in x
 * (variant spellings ride there too) and feeds the artist-report
 * supplement in lib/sales.js. The sale date takes the date slots;
 * where a passage never sold, the entry date stands in their place —
 * both dates ride in x in full, so the data itself is never
 * ambiguous. Prices: the SALE price fills the price slots where the
 * tab's shape carries it faithfully — sterling split into £sd by the
 * same total-pence rounding as APC/Seguier/Roberts, francs into the
 * franc amount — with the currency carried as its code (GBP/FRF/USD).
 * A dollar figure in the sterling slots would print as pounds, so
 * dollars and every other currency leave the amount slots null and
 * ride in x in full, as written; the raw amount-and-currency pair
 * also stands in the priceAsPrinted slot. The purchase price,
 * Knoedler's own share of both prices, joint owners and their
 * shares, the outcome (Transaction), consignor, second and third
 * sellers, second buyer, previous owners, post owner, present
 * location, the entry's prose (Description, Verbatim Notes) and the
 * Rosetta Handle link to the stock-book page image all ride in x
 * under source-faithful names. Re-entries of the same work (same
 * Knoedler number, several passages) stay separate records, linked
 * only by the number in x. Nothing is corrected and nothing merged. */
function normKnoedler(recs) {
  const CUR = { dollars: 'USD', pounds: 'GBP', francs: 'FRF' };
  return recs.map((r) => {
    const g = (k) => (r[k] == null ? '' : String(r[k]).trim());
    const gi = (k) => { const v = parseInt(g(k), 10); return Number.isInteger(v) && v > 0 ? v : null; };
    const entryY = gi('Entry Date-Year'); const entryM = gi('Entry Date-Month'); const entryD = gi('Entry Date-Day');
    const saleY = gi('Sale Date-Year'); const saleM = gi('Sale Date-Month'); const saleD = gi('Sale Date-Day');
    const saleAmt = kNum(g('Price Amount'));
    const saleCurWord = g('Price Currency');
    const saleCode = CUR[saleCurWord] || '';
    let pounds = null; let shillings = null; let pence = null; let francAmount = null;
    if (saleAmt != null && saleCode === 'GBP') [pounds, shillings, pence] = lsdFromDecimal(saleAmt);
    if (saleAmt != null && saleCode === 'FRF') francAmount = saleAmt;
    const priceAsPrinted = [g('Price Amount'), saleCurWord].filter(Boolean).join(' ');
    const party = (name, auth, loc) => {
      const p = {};
      if (name) p.name = name;
      if (auth) p.authority = auth;
      if (loc) p.loc = loc;
      return Object.keys(p).length ? p : null;
    };
    const money = (amt, cur, note) => {
      if (!amt && !cur && !note) return null;
      const m = {};
      const n = kNum(amt);
      if (amt) { if (n != null) m.amount = n; else m.amount_raw = amt; }
      if (cur) m.currency = cur;
      if (note) m.note = note;
      return m;
    };
    const x = {
      pi_record_no: g('PI Record No.'),
      transaction: g('Transaction'),
      rosetta_handle: g('Rosetta Handle'),
    };
    const put = (k, v) => { if (v !== '' && v != null && !(Array.isArray(v) && !v.length)) x[k] = v; };
    put('knoedler_number', g('Knoedler Number'));
    put('stock_book_no', g('Stock Book No.'));
    put('stock_book_page', g('Page Number'));
    put('stock_book_row', g('Row Number'));
    put('artist_authority', g('Art. Authority 1'));
    put('artist_nationality', g('Nationality 1'));
    put('attrib_mod', g('Attrib Mod 1'));
    put('attrib_mod_auth', g('Attrib Mod Auth1'));
    const a2 = party(g('Artist Name 2'), g('Art. Authority 2'), '');
    if (a2) {
      if (g('Attrib Mod 2')) a2.attrib_mod = g('Attrib Mod 2');
      if (g('Nationality 2')) a2.nationality = g('Nationality 2');
      x.artist_2 = a2;
    }
    put('object_type', g('Object Type'));
    put('materials', g('Materials'));
    put('subject', g('Subject'));
    put('genre', g('Genre'));
    put('entry_date', kIsoDate(entryY, entryM, entryD));
    put('sale_date', kIsoDate(saleY, saleM, saleD));
    put('purchase_price', money(g('Purch. Amount'), g('Purch. Currency'), g('Purch. Note')));
    put('knoedler_purchase', money(g('KnoedPurch Amt.'), g('KnoedPurch Curr.'), g('KnoedPurch Note')));
    put('sale_price', money(g('Price Amount'), g('Price Currency'), g('Price Note')));
    put('knoedler_sale', money(g('KnoedSale Amt.'), g('KnoedSale Curr.'), g('KnoedSale Note')));
    put('seller_authority', g('Sell Auth Name 1'));
    put('seller_loc', g('Seller Loc 1'));
    put('seller_auth_loc', g('Sell Auth Loc 1'));
    put('seller_mod', g('Sell Auth Mod 1'));
    const sellersX = [2, 3].map((n) => party(g(`Seller Name ${n}`), g(`Sell Auth Name ${n}`), g(`Seller Loc ${n}`))).filter(Boolean);
    if (sellersX.length) x.sellers_additional = sellersX;
    put('buyer_authority', g('Buy Auth Name 1'));
    put('buyer_loc', g('Buyer Loc 1'));
    put('buyer_addr', g('Buy Auth Addr 1'));
    put('buyer_mod', g('Buy Auth Mod 1'));
    const buyersX = [2].map((n) => party(g(`Buyer Name ${n}`), g(`Buy Auth Name ${n}`), g(`Buyer Loc ${n}`))).filter(Boolean);
    if (buyersX.length) x.buyers_additional = buyersX;
    const cons = party(g('Consign. Name'), g('Consign. Auth'), g('Consign. Loc.'));
    if (cons) {
      if (g('Consign. No.')) cons.consignment_no = g('Consign. No.');
      x.consignor = cons;
    } else put('consignment_no', g('Consign. No.'));
    const joint = [];
    for (let n = 1; n <= 3; n++) {
      const p = party(g(`Joint Own ${n}`), g(`Joint Own Auth ${n}`), '');
      if (p) { const sh = g(`Joint Own Sh ${n}`); if (sh) p.share = sh; joint.push(p); }
    }
    if (joint.length) x.joint_owners = joint;
    const prev = [];
    for (let n = 1; n <= 9; n++) {
      const p = party(g(`prev own ${n}`), g(`prev own auth${n}`), g(`prev own loc${n}`));
      if (p) prev.push(p);
    }
    if (prev.length) x.previous_owners = prev;
    const post = party(g('post owner'), g('post own auth'), '');
    if (post) x.post_owner = post;
    const pl = {};
    if (g('Present Loc Geog')) pl.geog = g('Present Loc Geog');
    if (g('Present Loc Inst')) pl.inst = g('Present Loc Inst');
    if (g('Present Loc Acc')) pl.acc = g('Present Loc Acc');
    if (g('Present Loc Note')) pl.note = g('Present Loc Note');
    if (Object.keys(pl).length) x.present_location = pl;
    put('folio', g('Folio'));
    put('description', g('Description'));
    put('verbatim_notes', g('Verbatim Notes'));
    put('main_heading', g('Main Heading'));
    put('subheading', g('Subheading'));
    return [
      g('Artist Name 1'), '', g('Title'),
      g('Knoedler Number') || null,
      saleY != null ? kDateText(saleY, saleM, saleD) : kDateText(entryY, entryM, entryD),
      saleY != null ? saleY : entryY,
      'M. Knoedler & Co.', g('Seller Name 1'), g('Buyer Name 1'),
      pounds, shillings, pence, priceAsPrinted, saleCode, francAmount,
      gi('Page Number'), '', 0,
      g('Dimensions') || null,
      x,
    ];
  });
}

/* Goupil mapping follows ~/workspace/goupil/INVENTORY.md. The
 * canonical source is the Getty Provenance Index CSV release of the
 * Goupil & Cie / Boussod, Valadon & Cie stock books (CC0 1.0), held
 * build-time only at data/sales/goupil.csv. One row is one EVENT in
 * one work's passage through stock (the Getty's goupil_object_ID
 * groups a work's events; goupil_event_ord orders them), not an
 * auction lot: the Goupil stock number (stock_book_gno_1) takes the
 * lot slot, the first citation's page the page slot, and the house
 * is Goupil itself. The artist (Artist Name 1) stands verbatim as
 * transcribed — no normalisation; the PSCP authority form and the
 * ULAN ID ride in x and feed the artist-report supplement in
 * lib/sales.js. The sale date takes the date slots; where an entry
 * never sold, the entry date stands in their place — both dates
 * ride in x in full, so the data is never ambiguous. A sale year
 * recorded as 0 is no year (gi's > 0 rule, as elsewhere). Prices:
 * the first sale price fills the price slots where the tab's shape
 * carries it faithfully — sterling split into £sd by the same
 * total-pence rounding as APC/Seguier/Roberts/Knoedler, francs into
 * the franc amount — with the currency carried as its code
 * (GBP/FRF/USD). Dollars, florins and every other currency leave
 * the amount slots null and ride in x in full, as written; the raw
 * amount-and-currency pair also stands in the priceAsPrinted slot.
 * The money Goupil PAID (Purch. fields) and the dealer's cost of
 * preparing the work (the Cost fields — Cost Translation is the
 * translated amount of the coded Cost Code) ride in x as two
 * further money objects, Knoedler-style. The second sale price, the
 * price codes, all eight stock-book citations, joint owners and
 * their shares, the outcome (Transaction, in the books' French:
 * Vendu, Non vendu, Repris...), second artist/seller/buyer,
 * previous and post owners and sales (prose fields in this source),
 * the sale location, present location, the entry's prose
 * (Description, Verbatim Notes, Editor's Notes, No Name Notes) and
 * the Rosetta Handle link to the stock-book page image all ride in
 * x under source-faithful names. Two of the source's own header
 * spellings are preserved as read: the third joint-owner share is
 * headed 'Joint Own Sh 33' and the second buyer's authority address
 * 'Buy Auth Addr 12'. Events of the same work stay separate
 * records, linked only by the object ID in x. Nothing is corrected
 * and nothing merged. */
function normGoupil(recs) {
  const CUR = { dollars: 'USD', pounds: 'GBP', francs: 'FRF' };
  return recs.map((r) => {
    const g = (k) => (r[k] == null ? '' : String(r[k]).trim());
    const gi = (k) => { const v = parseInt(g(k), 10); return Number.isInteger(v) && v > 0 ? v : null; };
    const entryY = gi('Entry Date-Year'); const entryM = gi('Entry Date-Month'); const entryD = gi('Entry Date-Day');
    const saleY = gi('Sale Date-Year'); const saleM = gi('Sale Date-Month'); const saleD = gi('Sale Date-Day');
    const saleAmt = kNum(g('Price Amount 1'));
    const saleCurWord = g('Price Currency 1');
    const saleCode = CUR[saleCurWord] || '';
    let pounds = null; let shillings = null; let pence = null; let francAmount = null;
    if (saleAmt != null && saleCode === 'GBP') [pounds, shillings, pence] = lsdFromDecimal(saleAmt);
    if (saleAmt != null && saleCode === 'FRF') francAmount = saleAmt;
    const priceAsPrinted = [g('Price Amount 1'), saleCurWord].filter(Boolean).join(' ');
    const party = (name, auth, loc) => {
      const p = {};
      if (name) p.name = name;
      if (auth) p.authority = auth;
      if (loc) p.loc = loc;
      return Object.keys(p).length ? p : null;
    };
    const money = (amt, cur, note) => {
      if (!amt && !cur && !note) return null;
      const m = {};
      const n = kNum(amt);
      if (amt) { if (n != null) m.amount = n; else m.amount_raw = amt; }
      if (cur) m.currency = cur;
      if (note) m.note = note;
      return m;
    };
    const x = {
      pi_record_no: g('PI Record No.'),
      transaction: g('Transaction'),
      rosetta_handle: g('Rosetta Handle'),
    };
    const put = (k, v) => { if (v !== '' && v != null && !(Array.isArray(v) && !v.length)) x[k] = v; };
    put('goupil_number', g('stock_book_gno_1'));
    const cites = [];
    for (let n = 1; n <= 8; n++) {
      const b = g(`stock_book_no_${n}`);
      if (!b) continue;
      const c = { book: b };
      const gn = g(`stock_book_gno_${n}`); if (gn) c.number = gn;
      const pg = g(`stock_book_pg_${n}`); if (pg) c.page = pg;
      const rw = g(`stock_book_row_${n}`); if (rw) c.row = rw;
      cites.push(c);
    }
    if (cites.length) {
      x.stock_citations = cites;
      x.stock_book_no = cites[0].book;
      if (cites[0].page) x.stock_book_page = cites[0].page;
      if (cites[0].row) x.stock_book_row = cites[0].row;
    }
    put('goupil_object_id', g('goupil_object_ID'));
    put('goupil_event_ord', g('goupil_event_ord'));
    put('artist_authority', g('Art. Authority 1'));
    put('artist_ulan_id', g('Artist ULAN ID 1'));
    put('star_rec_no', g('STAR Rec No 1'));
    put('artist_nationality', g('Nationality 1'));
    put('attrib_mod', g('Attrib Mod 1'));
    put('attrib_mod_auth', g('Attrib Mod Auth 1'));
    const a2 = party(g('Artist Name 2'), g('Art. Authority 2'), '');
    if (a2) {
      if (g('Attrib Mod 2')) a2.attrib_mod = g('Attrib Mod 2');
      if (g('Nationality 2')) a2.nationality = g('Nationality 2');
      if (g('Artist ULAN ID 2')) a2.ulan_id = g('Artist ULAN ID 2');
      x.artist_2 = a2;
    }
    put('object_type', g('Object Type'));
    put('materials', g('Materials'));
    put('subject', g('Subject'));
    put('genre', g('Genre'));
    put('entry_date', kIsoDate(entryY, entryM, entryD));
    put('sale_date', kIsoDate(saleY, saleM, saleD));
    put('purchase_price', money(g('Purch. Amount'), g('Purch. Currency'), g('Purch. Note')));
    put('purchase_code', g('Purch. Code'));
    put('purchase_frame', g('Purch. Frame'));
    put('purchase_ques', g('Purch. Ques'));
    put('purchase_location', g('Purch. Location'));
    put('purchase_loc_note', g('Purch. Loc. Note'));
    put('dealer_cost', money(g('Cost Translation'), g('Cost Currency'), g('Cost Description')));
    put('cost_code', g('Cost Code'));
    put('cost_frame', g('Cost Frame'));
    put('cost_number', g('Cost Number'));
    put('sale_price', money(g('Price Amount 1'), g('Price Currency 1'), g('Price Note 1')));
    put('sale_price_code', g('Price Code 1'));
    put('sale_price_2', money(g('Price Amount 2'), g('Price Currency 2'), g('Price Note 2')));
    put('sale_price_2_code', g('Price Code 2'));
    put('seller_authority', g('Sell Auth Name 1'));
    put('seller_loc', g('Seller Loc 1'));
    put('seller_auth_loc', g('Sell Auth Loc 1'));
    put('seller_mod', g('Sell Auth Mod 1'));
    const s2 = {};
    if (g('Seller Name 2')) s2.name = g('Seller Name 2');
    if (g('Sell Auth Name 2')) s2.authority = g('Sell Auth Name 2');
    if (g('Sell Auth Loc 2')) s2.authority_loc = g('Sell Auth Loc 2');
    if (g('Sell Auth Mod 2')) s2.mod = g('Sell Auth Mod 2');
    if (Object.keys(s2).length) x.sellers_additional = [s2];
    put('buyer_authority', g('Buy Auth Name 1'));
    put('buyer_loc', g('Buyer Loc 1'));
    put('buyer_addr', g('Buy Auth Addr 1'));
    put('buyer_mod', g('Buyer Mod 1'));
    const b2 = {};
    if (g('Buyer Name 2')) b2.name = g('Buyer Name 2');
    if (g('Buy Auth Name 2')) b2.authority = g('Buy Auth Name 2');
    if (g('Buy Auth Addr 12')) b2.authority_addr = g('Buy Auth Addr 12');
    if (g('Buyer Mod 2')) b2.mod = g('Buyer Mod 2');
    if (Object.keys(b2).length) x.buyers_additional = [b2];
    const joint = [];
    const shKeys = ['Joint Own Sh 1', 'Joint Own Sh 2', 'Joint Own Sh 33'];
    for (let n = 1; n <= 3; n++) {
      const p = party(g(`Joint Own ${n}`), '', '');
      if (p) { const sh = g(shKeys[n - 1]); if (sh) p.share = sh; joint.push(p); }
    }
    if (joint.length) x.joint_owners = joint;
    put('previous_owner', g('Previous Owner'));
    put('previous_sales', g('Previous Sales'));
    put('post_sales', g('Post Sales'));
    put('post_owner', g('Post Owner'));
    put('sale_location', g('Sale Location'));
    const pl = {};
    if (g('Present Loc Geog')) pl.geog = g('Present Loc Geog');
    if (g('Present Loc Inst')) pl.inst = g('Present Loc Inst');
    if (g('Present Loc Acc')) pl.acc = g('Present Loc Acc');
    if (g('Present Loc Note')) pl.note = g('Present Loc Note');
    if (Object.keys(pl).length) x.present_location = pl;
    put('description', g('Description'));
    put('verbatim_notes', g('Verbatim Notes'));
    put('editors_notes', g("Editor's Notes"));
    put('no_name_notes', g('No Name Notes'));
    return [
      g('Artist Name 1'), '', g('Title'),
      g('stock_book_gno_1') || null,
      saleY != null ? kDateText(saleY, saleM, saleD) : kDateText(entryY, entryM, entryD),
      saleY != null ? saleY : entryY,
      'Goupil & Cie', g('Seller Name 1'), g('Buyer Name 1'),
      pounds, shillings, pence, priceAsPrinted, saleCode, francAmount,
      gi('stock_book_pg_1'), '', 0,
      g('Dimensions') || null,
      x,
    ];
  });
}

/* German Sales mapping follows ~/workspace/getty-german-sales/
 * INVENTORY.md and FIELD-MAP.md. The canonical source is the German
 * Sales 1930–1945 segment of the Getty Provenance Index Sales
 * Catalogs CSV release (v3, 1 June 2022; CC0 1.0): the 264,864 lot
 * rows of the 3,090 'D-' catalogues whose description record begins
 * in 1930–1945 (1,770 of them carry lots; the 1,320 content-less
 * catalogues are omitted from the store by the owner's decision of
 * Dec 3, 2026 and named in the manifest blurb), extracted from the
 * 13 contents files with their sales_descriptions fields joined on
 * catalog_number (the joined fields ride under a desc_ prefix in
 * the canonical CSV, build-time only at data/sales/german-sales.csv).
 * One row is one auction lot. The artist (artist_name_1) stands
 * verbatim as printed, anonymous placeholders and all; the PSCP
 * authority heading and the ULAN ID ride in x and feed the
 * artist-report supplement in lib/sales.js. Every lot is dated to
 * the day, so the sale date takes the date slots outright. Prices
 * are the segment's three channels, none of them sterling or
 * francs: the hammer (price_amount_1, on 17.4% of lots, largely
 * harvested from published results lists — its source and citation
 * ride in the money object) fills priceAsPrinted and rides in x as
 * sale_price; the estimate (est_price, 36.0%) and the start price
 * (start_price, 31.8%) ride in x as their own money objects and are
 * DISPLAYED beside the hammer, labelled as what they are (owner's
 * decision, Dec 3, 2026). Amounts that are not plain numbers —
 * ranges ('3000-4000'), the German '40.-' form, bracketed
 * alternatives, 'Preis fehlt', illegibility marks — ride as
 * amount_raw, never coerced. (The segment's fourth channel,
 * ask_price, is empty on every row.) The consignor stands as
 * printed — the dominant value is the formula 'aus Privatbesitz',
 * and it stands too. Buyers are effectively absent (0.6%). The
 * export's own header spellings are read as printed, including
 * 'sell auth_mod_2' (with a space, the second seller's authority
 * modifier) and 'buy_auth_nameQ_1' (capital Q). Records are keyed
 * by position: 220 (catalogue, lot) pairs are duplicated in the
 * export with different works, so the lot number is a display
 * field, never an identifier. The joined sale block (city, house
 * authority forms, experts, Lugt numbers, the Heidelberg scan
 * link — linked, never republished) rides in x under source-
 * faithful names. Nothing is corrected and nothing merged. */
function normGermanSales(recs) {
  return recs.map((r) => {
    const g = (k) => (r[k] == null ? '' : String(r[k]).trim());
    const gi = (k) => { const v = parseInt(g(k), 10); return Number.isInteger(v) && v > 0 ? v : null; };
    const saleY = gi('lot_sale_year'); const saleM = gi('lot_sale_month'); const saleD = gi('lot_sale_day');
    const priceAsPrinted = [g('price_amount_1'), g('price_currency_1')].filter(Boolean).join(' ');
    const money = (amt, cur, note, source, citation) => {
      if (!amt && !cur && !note && !source && !citation) return null;
      const m = {};
      const n = kNum(amt);
      if (amt) { if (n != null) m.amount = n; else m.amount_raw = amt; }
      if (cur) m.currency = cur;
      if (note) m.note = note;
      if (source) m.source = source;
      if (citation) m.citation = citation;
      return m;
    };
    const party = (fields) => {
      const p = {};
      for (const [k, v] of Object.entries(fields)) if (v) p[k] = v;
      return Object.keys(p).length ? p : null;
    };
    const x = {
      catalog_number: g('catalog_number'),
      transaction: g('transaction'),
    };
    const put = (k, v) => { if (v !== '' && v != null && !(Array.isArray(v) && !v.length)) x[k] = v; };
    put('sale_code', g('sale_code'));
    put('sale_date', kIsoDate(saleY, saleM, saleD));
    put('lot_sale_mod', g('lot_sale_mod'));
    put('pg', g('pg'));
    put('ppg', g('ppg'));
    put('artist_authority', g('art_authority_1'));
    put('artist_ulan_id', g('artist_ulan_1'));
    put('artist_nationality', g('nationality_1'));
    put('attrib_mod', g('attrib_mod_1'));
    put('attrib_mod_auth', g('attrib_mod_auth_1'));
    put('artist_info', g('artist_info_1'));
    for (let n = 2; n <= 5; n++) {
      const a = party({
        name: g(`artist_name_${n}`), authority: g(`art_authority_${n}`),
        ulan_id: g(`artist_ulan_${n}`), nationality: g(`nationality_${n}`),
        attrib_mod: g(`attrib_mod_${n}`), attrib_mod_auth: g(`attrib_mod_auth_${n}`),
        info: g(`artist_info_${n}`),
      });
      if (a) x[`artist_${n}`] = a;
    }
    put('object_type', g('object_type'));
    put('materials', g('materials'));
    put('genre', g('genre'));
    put('subject', g('subject'));
    put('title_modifier', g('title_modifier'));
    put('format', g('format'));
    put('inscription', g('inscription'));
    put('formatted_dimens', g('formatted_dimens'));
    const handNotes = [];
    for (let n = 1; n <= 7; n++) {
      const hn = party({ note: g(`hand_note_${n}`), source: g(`hand_note_so_${n}`) });
      if (hn) handNotes.push(hn);
    }
    if (handNotes.length) x.hand_notes = handNotes;
    const experts = [];
    for (let n = 1; n <= 4; n++) {
      const e = party({ authority: g(`expert_auth_${n}`), ulan_id: g(`expert_ulan_${n}`) });
      if (e) experts.push(e);
    }
    if (experts.length) x.experts = experts;
    const commissaires = [];
    for (let n = 1; n <= 4; n++) {
      const c = party({ name: g(`commissaire_pr_${n}`), ulan_id: g(`comm_ulan_${n}`) });
      if (c) commissaires.push(c);
    }
    if (commissaires.length) x.commissaires = commissaires;
    const housesX = [];
    for (let n = 2; n <= 4; n++) {
      const h = party({ name: g(`auction_house_${n}`), ulan_id: g(`house_ulan_${n}`) });
      if (h) housesX.push(h);
    }
    if (housesX.length) x.auction_houses_additional = housesX;
    put('sale_price', money(g('price_amount_1'), g('price_currency_1'), g('price_note_1'), g('price_source_1'), g('price_citation_1')));
    put('sale_price_2', money(g('price_amount_2'), g('price_currency_2'), g('price_note_2'), g('price_source_2'), g('price_citation_2')));
    put('sale_price_3', money(g('price_amount_3'), g('price_currency_3'), g('price_note_3'), g('price_source_3'), g('price_citation_3')));
    put('estimate', money(g('est_price'), g('est_price_curr'), g('est_price_desc'), g('est_price_so'), ''));
    put('start_price', money(g('start_price'), g('start_price_curr'), g('start_price_desc'), g('start_price_so'), ''));
    put('ask_price', money(g('ask_price'), g('ask_price_curr'), g('ask_price_desc'), g('ask_price_so'), ''));
    put('transaction_source', g('transaction_so'));
    put('transaction_citation', g('transaction_cite'));
    put('seller_authority', g('sell_auth_name_1'));
    put('seller_auth_nameq', g('sell_auth_nameq_1'));
    put('seller_mod', g('sell_mod_1'));
    put('seller_auth_mod', g('sell_auth_mod_1'));
    put('seller_auth_mod_a', g('sell_auth_mod_a_1'));
    put('seller_ulan_id', g('sell_ulan_1'));
    put('seller_name_source', g('sell_name_so_1'));
    put('seller_name_ques', g('sell_name_ques_1'));
    const sellersX = [];
    for (let n = 2; n <= 7; n++) {
      const s = party({
        name: g(`sell_name_${n}`), authority: g(`sell_auth_name_${n}`),
        authority_nameq: g(`sell_auth_nameq_${n}`),
        /* The export heads the second seller's authority modifier
         * 'sell auth_mod_2' — with a space; read as printed. */
        auth_mod: g(n === 2 ? 'sell auth_mod_2' : `sell_auth_mod_${n}`),
        auth_mod_a: g(`sell_auth_mod_a_${n}`), ulan_id: g(`sell_ulan_${n}`),
        name_source: g(`sell_name_so_${n}`), mod: g(`sell_mod_${n}`),
        name_ques: g(`sell_name_ques_${n}`),
      });
      if (s) sellersX.push(s);
    }
    if (sellersX.length) x.sellers_additional = sellersX;
    put('buyer_authority', g('buy_auth_name_1'));
    /* The buyer authority fields are headed with a capital Q in the
     * export ('buy_auth_nameQ_1') where the seller's use a lowercase
     * q; read as printed. */
    put('buyer_auth_nameq', g('buy_auth_nameQ_1'));
    put('buyer_mod', g('buy_mod_1'));
    put('buyer_auth_mod', g('buy_auth_mod_1'));
    put('buyer_auth_mod_a', g('buy_auth_mod_a_1'));
    put('buyer_ulan_id', g('buy_ulan_1'));
    put('buyer_name_source', g('buy_name_so_1'));
    put('buyer_name_ques', g('buy_name_ques_1'));
    put('buyer_name_cite', g('buy_name_cite_1'));
    const buyersX = [];
    for (let n = 2; n <= 4; n++) {
      const b = party({
        name: g(`buy_name_${n}`), authority: g(`buy_auth_name_${n}`),
        authority_nameq: g(`buy_auth_nameQ_${n}`),
        auth_mod: g(`buy_auth_mod_${n}`), auth_mod_a: g(`buy_auth_mod_a_${n}`),
        ulan_id: g(`buy_ulan_${n}`), name_source: g(`buy_name_so_${n}`),
        mod: g(`buy_mod_${n}`), name_ques: g(`buy_name_ques_${n}`),
        name_cite: g(`buy_name_cite_${n}`),
      });
      if (b) buyersX.push(b);
    }
    if (buyersX.length) x.buyers_additional = buyersX;
    const prevOwners = [];
    for (let n = 1; n <= 9; n++) {
      const p = party({
        name: g(`prev_owner_${n}`), ques: g(`prev_own_ques_${n}`), source: g(`prev_own_so_${n}`),
        authority: g(`prev_own_auth_${n}`), auth_d: g(`prev_own_auth_D_${n}`),
        auth_e: g(`prev_own_auth_E_${n}`), auth_p: g(`prev_own_auth_P_${n}`),
        auth_l: g(`prev_own_auth_L_${n}`), auth_q: g(`prev_own_auth_Q_${n}`),
        ulan_id: g(`prev_own_ulan_${n}`),
      });
      if (p) prevOwners.push(p);
    }
    if (prevOwners.length) x.previous_owners = prevOwners;
    const prevSales = [];
    for (let n = 1; n <= 7; n++) {
      const s = party({
        year: g(`prev_sale_year_${n}`), month: g(`prev_sale_mo_${n}`), day: g(`prev_sale_day_${n}`),
        loc: g(`prev_sale_loc_${n}`), lot: g(`prev_sale_lot_${n}`),
        ques: g(`prev_sale_ques_${n}`), cat: g(`prev_sale_cat_${n}`),
      });
      if (s) prevSales.push(s);
    }
    if (prevSales.length) x.previous_sales = prevSales;
    const postSales = [];
    for (let n = 1; n <= 9; n++) {
      const s = party({
        year: g(`post_sale_year_${n}`), month: g(`post_sale_mo_${n}`), day: g(`post_sale_day_${n}`),
        loc: g(`post_sale_loc_${n}`), lot: g(`post_sale_lot_${n}`),
        ques: g(`post_sale_q_${n}`), cat: g(`post_sale_cat_${n}`),
      });
      if (s) postSales.push(s);
    }
    if (postSales.length) x.post_sales = postSales;
    const postOwners = [];
    for (let n = 1; n <= 6; n++) {
      const p = party({
        name: g(`post_own_${n}`), ques: g(`post_own_q_${n}`), source: g(`post_own_so_${n}`),
        authority: g(`post_own_auth_${n}`), auth_d: g(`post_own_auth_D_${n}`),
        auth_e: g(`post_own_auth_E_${n}`), auth_p: g(`post_own_auth_P_${n}`),
        auth_l: g(`post_own_auth_L_${n}`), auth_q: g(`post_own_auth_Q_${n}`),
        ulan_id: g(`post_own_ulan_${n}`),
      });
      if (p) postOwners.push(p);
    }
    if (postOwners.length) x.post_owners = postOwners;
    for (let n = 1; n <= 2; n++) {
      const pl = party({
        geog: g(`pres_loc_geog_${n}`), inst: g(`pres_loc_inst_${n}`),
        insq: g(`pres_loc_insq_${n}`), insi: g(`pres_loc_insi_${n}`),
        acc: g(`pres_loc_acc_${n}`), accq: g(`pres_loc_accq_${n}`),
        note: g(`pres_loc_note_${n}`),
      });
      if (pl) x[n === 1 ? 'present_location' : 'present_location_2'] = pl;
    }
    /* The joined sale block, from sales_descriptions on
     * catalog_number (desc_ columns in the canonical CSV). */
    put('house_authority', g('desc_auc_house_auth_1'));
    put('house_ulan_id', g('desc_auc_house_ulan_1'));
    put('heidelberg_link', g('desc_heidelberg_link'));
    const sale = {};
    const sput = (k, v) => { if (v !== '' && v != null) sale[k] = v; };
    sput('city', g('desc_city_of_sale'));
    sput('location', g('desc_sale_location'));
    sput('country', g('desc_country_auth'));
    sput('specific_loc', g('desc_specific_loc'));
    sput('begin', kIsoDate(gi('desc_sale_begin_year'), gi('desc_sale_begin_month'), gi('desc_sale_begin_day')));
    sput('end', kIsoDate(gi('desc_sale_end_year'), gi('desc_sale_end_month'), gi('desc_sale_end_day')));
    sput('end_mod', g('desc_sale_end_mod'));
    const sHouses = [];
    for (let n = 1; n <= 4; n++) {
      const h = party({ name: g(`desc_auc_house_name_${n}`), authority: g(`desc_auc_house_auth_${n}`), ulan_id: g(`desc_auc_house_ulan_${n}`) });
      if (h) sHouses.push(h);
    }
    if (sHouses.length) sale.houses = sHouses;
    const sExperts = [];
    for (let n = 1; n <= 4; n++) {
      const e = party({ name: g(`desc_expert_${n}`), authority: g(`desc_expert_auth_${n}`), ulan_id: g(`desc_expert_ulan_${n}`) });
      if (e) sExperts.push(e);
    }
    if (sExperts.length) sale.experts = sExperts;
    const sComm = [];
    for (let n = 1; n <= 4; n++) {
      const c = party({ name: g(`desc_comm_pr_${n}`), authority: g(`desc_comm_pr_auth_${n}`), ulan_id: g(`desc_comm_pr_ulan_${n}`) });
      if (c) sComm.push(c);
    }
    if (sComm.length) sale.commissaires = sComm;
    const tpSellers = [];
    for (let n = 1; n <= 2; n++) if (g(`desc_title_pg_sell_${n}`)) tpSellers.push(g(`desc_title_pg_sell_${n}`));
    for (let n = 1; n <= 4; n++) if (g(`desc_auc_copy_seller_${n}`)) tpSellers.push(g(`desc_auc_copy_seller_${n}`));
    for (let n = 1; n <= 3; n++) if (g(`desc_other_seller_${n}`)) tpSellers.push(g(`desc_other_seller_${n}`));
    if (tpSellers.length) sale.title_page_sellers = tpSellers;
    const sSellAuth = [];
    for (let n = 1; n <= 5; n++) {
      const s = party({ authority: g(`desc_sell_auth_name_${n}`), q: g(`desc_sell_auth_q_${n}`) });
      if (s) sSellAuth.push(s);
    }
    if (sSellAuth.length) sale.seller_authorities = sSellAuth;
    const lugt = [1, 2, 3].map((n) => g(`desc_lugt_number_${n}`)).filter(Boolean);
    if (lugt.length) sale.lugt_numbers = lugt;
    sput('no_of_ptgs_lots', g('desc_no_of_ptgs_lots'));
    sput('page', g('desc_page'));
    sput('notes', g('desc_notes'));
    sput('photocopies', g('desc_photocopies'));
    sput('art_sales_cats_online', g('desc_art_sales_cats_online'));
    sput('art_world_in_britain', g('desc_art_world_in_britain'));
    sput('hoet_link', g('desc_hoet_link'));
    if (Object.keys(sale).length) x.sale = sale;
    return [
      g('artist_name_1'), '', g('title'),
      g('lot_number') || null,
      kDateText(saleY, saleM, saleD),
      saleY,
      g('auction_house_1'), g('sell_name_1'), g('buy_name_1'),
      null, null, null, priceAsPrinted, '', null,
      gi('pg'), g('lot_notes'), 0,
      g('dimensions') || null,
      x,
    ];
  });
}

/* ------------------------------------------------------------- haystack */
function haystack(id, w) {
  if (id === 'modern' || id === 'poland-spring-1968' || id === 'collector-sales' || id === 'collector-dealer') {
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
  if (id === 'knoedler') {
    /* The authority forms of the artist's and buyer's names, and the
     * stock and PI numbers, are findable text alongside the verbatim
     * fields — "Mellon" finds the buyer as written, "A409" the stock
     * number, "K-27454" the Getty record number. */
    const x = w[19] || {};
    return [w[0], x.artist_authority, w[2], w[6], w[7], w[8], x.buyer_authority, x.knoedler_number, x.pi_record_no].map(S).join(' ').toLowerCase();
  }
  if (id === 'goupil') {
    /* As Knoedler: the authority forms of the artist's and buyer's
     * names, and the stock and PI numbers, are findable text
     * alongside the verbatim fields. */
    const x = w[19] || {};
    return [w[0], x.artist_authority, w[2], w[6], w[7], w[8], x.buyer_authority, x.goupil_number, x.pi_record_no].map(S).join(' ').toLowerCase();
  }
  if (id === 'german-sales') {
    /* As Knoedler: the authority form of the artist's name and the
     * catalogue number are findable text alongside the verbatim
     * fields — "liebermann" finds the heading's records, "d-689"
     * the catalogue's. */
    const x = w[19] || {};
    return [w[0], x.artist_authority, w[2], w[6], w[7], w[8], x.buyer_authority, x.catalog_number].map(S).join(' ').toLowerCase();
  }
  if (id === 'millington') {
    /* The venue is half the identity of a coffee-house sale, and the
     * corrected reading of a corrected name should find its lot even
     * though the record's artist stands as printed. */
    const x = w[19] || {};
    return [w[0], x.artist_reading_corrected, w[2], w[6], w[7], x.venue].map(S).join(' ').toLowerCase();
  }
  if (id === 'american-art-annual') {
    const x = w[19] || {};
    return [w[0], w[1], w[2], w[6], w[7], w[8], x.control_description].map(S).join(' ').toLowerCase();
  }
  return [w[0], w[2], w[6], w[7], w[8]].map(S).join(' ').toLowerCase();
}
/* Bénézit 1924 mapping. The canonical file (data/sales/benezit-1924.json,
 * build-time only) is the genuine première édition (Gründ, 1924) Prix
 * corpus: the mining records of ~/workspace/benezit-1924/mining filtered
 * to the 1924 edition (the set's "vol 1" in the Drive copy is the 1966
 * Nouvelle Édition and is NOT fed), plus the sight-verified repair pass
 * of 13–14 Dec 2026 (~/workspace/benezit-1924/feed/build_feed_corpus.py;
 * repair log alongside it). One record is one printed price item under
 * an artist's entry. The artist slot carries the printed headword's name
 * segment (the full entry heading rides in x); title, place, date and
 * price stand exactly as printed. Prices: francs fill the franc slots,
 * sterling the £sd slots, dollars ride in x as sale_price; anything else
 * (florins, marks, unparseable) stands as printed text only. The mining
 * flags and the feed's own flags ride in x and set flag bit 2; the note
 * carries the medium and, for flagged records, the OCR caveat. Records
 * whose entry attribution is unresolved (family-cluster or suspect-
 * headword flags, not sight-corrected) are held out of artist reports
 * by the supplement in lib/sales.js; they remain in sales search. */
function normBenezit(recs) {
  return recs.map((r) => {
    const d = r.derived || {};
    const [p, s, dp] = lsdFromDecimal(d.price_gbp_decimal != null ? d.price_gbp_decimal : null);
    const venue = S(r.venue_or_sale_name_as_printed);
    const owner = /^Vte\s+\p{L}/u.test(venue) || /^Vente\s+\p{L}/u.test(venue) ? venue : '';
    const flags = Array.isArray(r.flags) ? r.flags : [];
    const feedFlags = Array.isArray(r.feed_flags) ? r.feed_flags : [];
    const noteParts = [];
    if (r.medium_as_printed) noteParts.push(S(r.medium_as_printed));
    if (feedFlags.includes('sight_corrected')) noteParts.push('Sight-checked against the printed page for this release');
    else if (feedFlags.includes('heading_sight_verified')) noteParts.push('Entry heading sight-checked against the printed page; item text is OCR-derived');
    else if (flags.length || feedFlags.length) noteParts.push('OCR-derived text — the extraction flags on this record mean it should be checked against the printed page');
    const x = {
      volume: r.volume, pdf_page: r.pdf_page, printed_page: r.printed_page,
      medium: S(r.medium_as_printed), sale_name: venue,
      headword: S(r.artist_headword_as_printed),
      flags, feed_flags: feedFlags,
    };
    if (d.sale_price) x.sale_price = d.sale_price;
    return [
      S(d.artist_segment), 'Bénézit 1924', S(r.work_title_as_printed), null,
      S(r.sale_date_as_printed), Number.isInteger(d.year) ? d.year : null,
      S(r.sale_place_as_printed), owner, '',
      p, s, dp, S(r.price_as_printed),
      d.franc_amount != null ? 'FRF' : (d.price_gbp_decimal != null ? 'GBP' : ''),
      d.franc_amount != null ? d.franc_amount : null,
      r.printed_page == null ? null : r.printed_page,
      noteParts.join('; '), (flags.length || feedFlags.length) ? 2 : 0,
      null, x,
    ];
  });
}

/* American Art Annual mapping. The canonical file
 * (data/sales/aaa-all.json, build-time only) is the sales-section
 * build of ~/workspace/american-art-annual (parse_aaa.py over the
 * volumes' OCR text layers; STATUS.md there is the build record):
 * one record per lot in the Annual's "Art Sales" sections, vols.
 * 12–13 and 15–27 (seasons 1914–15 to 1929–30). VOL. 14 IS HELD
 * OUT of this release on the Dec 2026 QA gate: its scan's text
 * layer is severely column-interleaved (the build captured ~72% of
 * the volume's stated count, and 38% of its records carry
 * field-separation garble against 11% corpus-wide) and it awaits
 * re-OCR; the volume's records stay in the workspace corpus
 * untouched.
 *
 * The mapping MAPS fields; values stand as the build extracted
 * them, with three documented normalisations, all of OCR-layer
 * artefacts rather than of the printed page:
 *  (1) Whitespace: the text layers space their tokens ("Bega ,
 *      Cornelius : 1620-1664 , Dutch"); runs are collapsed and the
 *      space before punctuation removed, restoring the printed
 *      reading. No character is added, dropped or reordered.
 *  (2) Homoglyphs: the UC/IA text layers encode some Latin letters
 *      as Greek/Cyrillic look-alike codepoints (an artist heading
 *      with Greek capitals where the page prints Latin); the
 *      unambiguous look-alikes are mapped back to the Latin
 *      letters the page prints, so the names search and sort as
 *      printed. 719 artist fields and 434 titles carried them.
 *  (3) Title leaders: lot lines carry leader/rule fragments at
 *      the head of the title in the text layer ("/ Navahjo
 *      Weaver", "..... Morning"); a leading run of [/.;:,)] and
 *      spaces is stripped. Nothing after the first letter is
 *      touched.
 * The artist heading is split at its first ':' or ';' into the
 * name (slot 0) and the remainder — dates, nationality,
 * qualifiers — (slot 1); headings printed without a separator
 * stand whole in slot 0. Prices are dollars: the amount rides in
 * x as sale_price (the Bénézit dollar route), priceAsPrinted
 * carries the price column's figure exactly as the build took
 * it, and the £sd/franc slots stay null. Dimensions are the
 * build's flagged fraction repair where one was made
 * (size_repaired; the as-extracted string and the repair basis
 * ride in x), else the size as extracted; a size string that
 * swallowed neighbouring text in the interleave (>45 chars) is
 * not displayed — it rides in x as size_as_extracted and the
 * record is flagged. Records whose fields the extraction could
 * not separate cleanly (garble markers: an unsplit size in the
 * title, a lifespan range in the title, an over-long title or
 * size, a digit-led title) and records whose size the build
 * marked suspect or unclosed carry flag bit 2 and the caveat in
 * the note, on the Bénézit pattern. The sale identity is the
 * build's: the canonical gallery from the volume's printed List
 * of Sales where the control matched, else the parsed gallery,
 * else (alphabetical vols. 12–20) the lot line's printed sale
 * short name; the control fields ride in x. */
const AAA_HOMO = {
  'Α': 'A', 'Β': 'B', 'Ε': 'E', 'Η': 'H', 'Ι': 'I', 'Κ': 'K',
  'Μ': 'M', 'Ν': 'N', 'Ο': 'O', 'Ρ': 'P', 'Τ': 'T', 'Χ': 'X',
  'Υ': 'Y', 'Ζ': 'Z',
  'α': 'a', 'ε': 'e', 'ι': 'i', 'κ': 'k', 'ν': 'v', 'ο': 'o',
  'ρ': 'p', 'τ': 't', 'χ': 'x', 'υ': 'u', 'π': 'n',
  'А': 'A', 'В': 'B', 'С': 'C', 'Е': 'E', 'Н': 'H', 'К': 'K',
  'М': 'M', 'О': 'O', 'Р': 'P', 'Т': 'T', 'Х': 'X',
  'а': 'a', 'с': 'c', 'е': 'e', 'о': 'o', 'р': 'p', 'х': 'x', 'у': 'y',
};
function aaaClean(v) {
  if (v == null) return '';
  let t = String(v).replace(/[\u202A-\u202E\u2060]/g, '');
  t = t.replace(/[\u0391-\u03C9\u0400-\u04FF]/g, (c) => AAA_HOMO[c] || c);
  t = t.replace(/\s+/g, ' ');
  t = t.replace(/\s+([,.;:!?%])/g, '$1');
  t = t.replace(/\s+([)\]])/g, '$1');
  t = t.replace(/([(])\s+/g, '$1');
  return t.trim();
}
function aaaTitle(v) {
  return aaaClean(v).replace(/^[/\s.;:,)]+/, '');
}
function aaaHeading(v) {
  const h = aaaClean(v);
  const m = /[:;]/.exec(h);
  if (m && m.index >= 2 && m.index <= 70) {
    const name = h.slice(0, m.index).trim();
    const rest = h.slice(m.index + 1).trim();
    if (name && /[A-Za-z]/.test(name)) return [name, rest];
  }
  return [h, ''];
}
function aaaGarble(r) {
  const t = r.title || ''; const s = r.size || '';
  return (/\d+\s*[x×]\s*\d/.test(t) && !r.size)
    || /\b\d{3,4}\s*[-–]\s*\d{3,4}\b/.test(t)
    || t.length > 110 || s.length > 45
    || /^[/\.,\);:\s]*\d/.test(t)
    || !!r.size_suspect || !!r.size_paren_unclosed;
}
const AAA_CAVEAT = 'OCR-derived text — the extraction could not separate all of this record’s fields cleanly in the source text layer; check against the printed page';
function normAAA(recs) {
  const pageNum = (v) => (/^\d+$/.test(String(v == null ? '' : v)) ? parseInt(v, 10) : null);
  return recs.map((r) => {
    const [name, rest] = aaaHeading(r.artist);
    const garble = aaaGarble(r);
    let dims = null; let sizeExtracted = null;
    const rawSize = r.size || '';
    if (r.size_repaired) { dims = aaaClean(r.size_repaired); sizeExtracted = aaaClean(rawSize); }
    else if (rawSize && rawSize.length <= 45) dims = aaaClean(rawSize);
    else if (rawSize) sizeExtracted = aaaClean(rawSize);
    const yrs = (r.sale_date || '').match(/(?:18|19)\d\d/g);
    const year = yrs ? +yrs[yrs.length - 1] : null;
    const priceStr = r.price == null ? '' : String(r.price).trim();
    const amount = priceStr ? Number(priceStr.replace(/,/g, '')) : null;
    const auctioneer = aaaClean(r.gallery) || aaaClean(r.sale_name) || aaaClean(r.gallery_parsed);
    let owner = aaaClean(r.collection);
    if (!owner && r.volume >= 21 && r.sale_tag) owner = aaaClean(r.sale_tag);
    const page = pageNum(r.folio) != null ? pageNum(r.folio) : pageNum(r.control_page);
    const noteParts = [];
    if (r.category && r.category !== 'Paintings') noteParts.push(r.category);
    if (garble) noteParts.push(AAA_CAVEAT);
    const x = { volume: r.volume, season: r.season, category: r.category };
    if (r.sale_name) x.sale_name = aaaClean(r.sale_name);
    if (r.sale_tag) x.sale_tag = aaaClean(r.sale_tag);
    if (r.gallery_parsed) x.gallery_parsed = aaaClean(r.gallery_parsed);
    if (r.sale_date_parsed && r.sale_date_parsed !== r.sale_date) x.sale_date_parsed = aaaClean(r.sale_date_parsed);
    if (r.control_match) x.control_match = r.control_match;
    if (r.control_description) x.control_description = aaaClean(r.control_description);
    if (r.control_page != null) x.control_page = r.control_page;
    if (r.sale_total_as_printed) x.sale_total_as_printed = r.sale_total_as_printed;
    if (r.lot_collection_tag) x.lot_collection_tag = aaaClean(r.lot_collection_tag);
    if (r.collection) x.collection = aaaClean(r.collection);
    x.pdf_page = r.pdf_page;
    if (sizeExtracted) x.size_as_extracted = sizeExtracted;
    if (r.size_repaired) x.size_repaired = aaaClean(r.size_repaired);
    if (Array.isArray(r.size_repairs) && r.size_repairs.length) x.size_repairs = r.size_repairs;
    if (r.size_suspect) x.size_suspect = true;
    if (amount != null && isFinite(amount)) x.sale_price = { amount, currency: 'USD' };
    return [
      name, rest, aaaTitle(r.title), r.lot == null ? null : String(r.lot),
      aaaClean(r.sale_date), year,
      auctioneer, owner, aaaClean(r.buyer),
      null, null, null, priceStr, '', null,
      page, noteParts.join(' — '), garble ? 2 : 0,
      dims, x,
    ];
  });
}

const OBJECT_SOURCES = ['modern', 'poland-spring-1968', 'collector-sales', 'collector-dealer'];
const yearOf = (id, w) => (OBJECT_SOURCES.includes(id)
  ? (w.sale_date && /^\d{4}/.test(w.sale_date) ? +w.sale_date.slice(0, 4) : null)
  : (Number.isInteger(w[5]) ? w[5] : null));
const artistOf = (id, w) => (OBJECT_SOURCES.includes(id) ? S(w.artist) : S(w[0]));

/* ----------------------------------------------------------------- main */
function main() {
  fs.mkdirSync(STORE, { recursive: true });
  /* The store is generated output: clear it so a rebuild can never
   * leave stale (e.g. unsharded) files behind. */
  for (const f of fs.readdirSync(STORE)) fs.rmSync(path.join(STORE, f), { recursive: true, force: true });
  const load = (f) => JSON.parse(fs.readFileSync(path.join(DATA, f), 'utf8'));
  const loadCSV = (f) => {
    const rows = parseCSV(fs.readFileSync(path.join(DATA, f), 'utf8'));
    let head = rows[0];
    /* The Goupil export is wide and ragged: after the named schema
     * (through 'Rosetta Handle') it pads every row with ~875 unnamed
     * overflow columns ('Column4', 'Column5', ...) that carry no data
     * on any row (verified in ~/workspace/goupil/INVENTORY.md).
     * Truncate header and rows at the first such column before
     * objectifying — materialising 995 keys per row would exhaust
     * the heap for no information. Knoedler's export has no such
     * columns and is unaffected. */
    const cut = head.findIndex((h) => /^Column\d+$/.test(h));
    if (cut > 0) head = head.slice(0, cut);
    return rows.slice(1)
      .filter((r) => r.length > 1 || (r[0] || '') !== '')
      .map((r) => {
        const o = {};
        head.forEach((h, i) => { o[h] = r[i] == null ? '' : r[i]; });
        return o;
      });
  };
  /* German Sales loads differently from every other source. The
   * canonical CSV (264,864 rows × 592 columns, 405 MB) cannot be
   * materialised whole by parseCSV inside this machine's heap —
   * parse-then-objectify peaks past the limit. The extraction
   * pipeline therefore also writes a sparse JSONL twin
   * (~/workspace/getty-german-sales/build/csv_to_rows_jsonl.py):
   * one JSON object per row carrying only the non-empty cells —
   * the normalizer's accessors treat a missing key exactly as an
   * empty string. This loader streams that file in chunks and
   * normalizes row by row, so peak memory is the normalized
   * records alone. */
  const loadGerman = () => {
    const { StringDecoder } = require('node:string_decoder');
    const dec = new StringDecoder('utf8');
    const fd = fs.openSync(path.join(DATA, 'german-sales.rows.jsonl'), 'r');
    const CH = 1 << 26;
    const buf = Buffer.alloc(CH);
    const out = [];
    let tail = '';
    let pos = 0;
    for (;;) {
      const n = fs.readSync(fd, buf, 0, CH, pos);
      if (!n) break;
      pos += n;
      const lines = (tail + dec.write(buf.subarray(0, n))).split('\n');
      tail = lines.pop();
      for (const line of lines) {
        if (line) out.push(normGermanSales([JSON.parse(line)])[0]);
      }
    }
    fs.closeSync(fd);
    tail += dec.end();
    if (tail.trim()) out.push(normGermanSales([JSON.parse(tail)])[0]);
    return out;
  };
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
    ['knoedler', () => normKnoedler(loadCSV('knoedler.csv'))],
    ['goupil', () => normGoupil(loadCSV('goupil.csv'))],
    ['german-sales', () => loadGerman()],
    ['benezit-1924', () => normBenezit(load('benezit-1924.json').records)],
    ['modern', () => load('modern.json').records],
    ['poland-spring-1968', () => load('poland-spring-1968.json').records],
    ['collector-sales', () => load('collector-sales.json').records],
    ['collector-dealer', () => load('collector-dealer.json').records],
    ['american-art-annual', () => normAAA(load('aaa-all.json'))],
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
