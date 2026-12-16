'use strict';
/* Artist Research Atlas — zero-dependency Node.js server (Node 18+). */
const http = require('http');
const fs = require('fs');
const path = require('path');
const { search, localOnly } = require('./lib/search');
const { browse, warmCountryFacets, warmBrowseCache } = require('./lib/browse');
const { degrees } = require('./lib/degrees');
const report = require('./lib/report');
const attested = require('./lib/attested');
const ai = require('./lib/ai');
const mail = require('./lib/mail');
const sales = require('./lib/sales');
const works = require('./lib/works');
const guiffrey = require('./lib/guiffrey');
const thieme = require('./lib/thieme-becker');

const PORT = parseInt(process.env.PORT || '3000', 10);
const PUBLIC = path.join(__dirname, 'public');
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.ico': 'image/x-icon', '.json': 'application/json' };

function send(res, status, obj) {
  const body = JSON.stringify(obj);
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
  res.end(body);
}

const QID = /^Q\d+$/;
const ULAN = /^\d{9}$/;
function params(url) {
  const p = Object.fromEntries(url.searchParams);
  const out = {
    wd: QID.test(p.wd || '') ? p.wd : null,
    ulan: ULAN.test(p.ulan || '') ? p.ulan : null,
    att: /^att-\d{4}$/.test(p.att || '') ? p.att : null,
    name: (p.name || '').slice(0, 150),
    by: p.by && /^-?\d{1,4}$/.test(p.by) ? p.by : null,
    dy: p.dy && /^-?\d{1,4}$/.test(p.dy) ? p.dy : null,
    variants: (p.variants || '').split('|').map((s) => s.trim()).filter(Boolean).slice(0, 8),
  };
  return out;
}

// simple per-IP rate limiting for API routes
const hits = new Map();
function limited(ip) {
  const now = Date.now();
  const h = (hits.get(ip) || []).filter((t) => now - t < 60000);
  h.push(now);
  hits.set(ip, h);
  return h.length > 120;
}

/* Stricter budget for the sales archive: the deep corpora are served
 * page by page (at most 50 records per request) and must not be
 * harvestable at bulk speed. 60 requests/minute/IP on top of the
 * global API limit — a determined harvester is slowed to at most
 * ~3,000 records a minute, and the counts/search endpoints expose
 * nothing beyond what one page shows. */
const SALES_WINDOW = 60000;
const SALES_MAX = 60;
const salesHits = new Map();
function salesLimited(ip) {
  const now = Date.now();
  const h = (salesHits.get(ip) || []).filter((t) => now - t < SALES_WINDOW);
  h.push(now);
  salesHits.set(ip, h);
  return h.length > SALES_MAX;
}

/* The works search reads the same protected sales layer (through
 * lib/works.js -> lib/sales.js fetchByRef), so it carries the same
 * per-IP budget as the sales API: page-by-page use, never bulk. */
const worksHits = new Map();
function worksLimited(ip) {
  const now = Date.now();
  const h = (worksHits.get(ip) || []).filter((t) => now - t < SALES_WINDOW);
  h.push(now);
  worksHits.set(ip, h);
  return h.length > SALES_MAX;
}

const routes = {
  '/api/health': async () => ({ ok: true }),
  '/api/config': async () => ({ ai: ai.enabled(), aiModel: ai.enabled() ? ai.model : null }),
  '/api/search': async (u) => {
    const q = (u.searchParams.get('q') || '').trim();
    if (q.length < 2) return { query: q, candidates: [], errors: ['Please enter at least two characters.'] };
    /* Overall deadline on the authority pipeline (Dec 15, 2026): the
     * Wikidata/Getty phases run sequentially and each carries its own
     * retry, so in a slow patch at the Wikidata SPARQL endpoint a name
     * that walks every phase (e.g. "Allston", which has ULAN records)
     * could hold the search for minutes while the purely local groups
     * below were ready instantly. Cap the whole pipeline at 20 seconds:
     * past the cap, answer from the Atlas's own identity index with an
     * honest note. The authority promise is left running — a late
     * success still lands in the getJSON cache, so a retry is fast.
     * Same philosophy as the 5-second Getty cap in lib/search.js. */
    const SEARCH_CAP_MS = 20000;
    let r;
    try {
      r = await new Promise((resolve, reject) => {
        const t = setTimeout(() => reject(new Error('authority search deadline')), SEARCH_CAP_MS);
        search(q).then(
          (val) => { clearTimeout(t); resolve(val); },
          (err) => { clearTimeout(t); reject(err); }
        );
      });
    } catch (e) {
      r = localOnly(q);
      r.errors = ['Wikidata and Getty ULAN took too long to answer, so this search shows the Atlas’s own records only. Searching again usually brings the full authority results.'];
    }
    /* Attested Artists (lib/attested.js): artists attested by primary
     * sources in the Atlas's own databases but holding no authority
     * record are returned in their OWN group, `attested`, labelled as
     * such — the authority `candidates` are exactly as before. */
    const att = attested.searchAttested(q);
    if (att.length) r.attested = att;
    /* Thieme-Becker (lib/thieme-becker.js): entries from the
     * public-domain lexicon layer matching the name, returned in
     * their own group, `thiemeBecker` — linked and unlinked alike,
     * each carrying its own link state. A failure in the lexicon
     * layer must never break the name search itself. */
    try {
      const tb = thieme.searchEntries(q);
      if (tb.length) r.thiemeBecker = tb;
    } catch (e) { /* the lexicon layer is additive only */ }
    return r;
  },
  '/api/browse': async (u) => browse({ facet: u.searchParams.get('facet') || null, value: u.searchParams.get('value') || null, century: u.searchParams.get('century') || null, country: u.searchParams.get('country') || null, movement: u.searchParams.get('movement') || null, role: u.searchParams.get('role') || null }),
  '/api/degrees': async (u) => degrees(u.searchParams.get('from'), u.searchParams.get('to')),
  '/api/report/profile': async (u) => {
    const p = params(u);
    if (!p.wd && !p.ulan && !p.att) throw Object.assign(new Error('Missing artist identifier'), { status: 400 });
    return report.profile(p);
  },
  '/api/report/exhibitions': async (u) => report.exhibitions(need(params(u))),
  '/api/report/academic': async (u) => report.academic(need(params(u))),
  '/api/report/market': async (u) => report.market(need(params(u))),
  '/api/report/collections': async (u) => report.collections(need(params(u))),
  '/api/report/catalogue': async (u) => report.catalogue(need(params(u))),
  /* Guiffrey / Prud'hon catalogue-raisonné spine (lib/guiffrey.js).
   * The summary hangs off the report like the other sections; the
   * browse and work endpoints are paginated / single-record, on the
   * same protected terms as the sales layer — no bulk route exists. */
  '/api/report/guiffrey': async (u) => {
    const p = params(u);
    if (!guiffrey.isPrudhon(p)) return { present: false };
    return guiffrey.summary();
  },
  '/api/guiffrey/browse': async (u) => guiffrey.browse({
    part: u.searchParams.get('part') || null,
    sub: u.searchParams.get('sub') || null,
    page: u.searchParams.get('page'),
    pageSize: u.searchParams.get('pageSize'),
  }),
  '/api/guiffrey/find': async (u) => guiffrey.find(u.searchParams.get('q') || ''),
  '/api/guiffrey/work': async (u) => {
    const w = guiffrey.work(u.searchParams.get('n') || '');
    if (!w) throw Object.assign(new Error('No such Guiffrey number'), { status: 404 });
    return w;
  },
  /* Thieme-Becker vols 1–24 (lib/thieme-becker.js) — the
   * public-domain printed source layer. The section summary hangs
   * off the report like Guiffrey's; the entry endpoint serves one
   * entry at a time, on the same protected terms as the sales
   * layer — no bulk route exists. */
  '/api/report/thieme-becker': async (u) => thieme.forArtist(params(u)),
  '/api/thieme-becker/entry': async (u) => {
    const e = thieme.entry(u.searchParams.get('id') || '');
    if (!e) throw Object.assign(new Error('No such Thieme-Becker entry'), { status: 404 });
    return e;
  },
  '/api/report/lifetime': async (u) => report.lifetime(need(params(u))),
  '/api/report/synthesis': async (u) => ai.synthesize(params(u)),
  /* Historic Art Sales — the protected serving layer (lib/sales.js).
   * pageSize is hard-capped at 50 in the store; no endpoint returns an
   * unbounded result set, and no corpus file is statically served. */
  '/api/sales/search': async (u) => sales.search({
    q: u.searchParams.get('q') || '',
    source: u.searchParams.get('source') || 'all',
    page: u.searchParams.get('page'),
    pageSize: u.searchParams.get('pageSize'),
  }),
  '/api/sales/counts': async () => sales.counts(),
  '/api/sales/today': async (u) => {
    const m = parseInt(u.searchParams.get('m') || '', 10);
    const d = parseInt(u.searchParams.get('d') || '', 10);
    if (!(m >= 1 && m <= 12 && d >= 1 && d <= 31)) throw Object.assign(new Error('Bad date'), { status: 400 });
    return sales.today(m, d);
  },
  '/api/sales/random': async (u) => sales.random({
    pic: u.searchParams.get('pic') === '1',
    avoid: u.searchParams.get('avoid') || null,
  }),
  /* Search-by-work (phase 1) — lib/works.js. One work-level search
   * over the wire's exhibition records and the sales layer; results
   * are works with appearances beneath. The index lives server-side
   * in data/works/ and bodies resolve only through lib/wire.js and
   * lib/sales.js, so nothing here is bulk-downloadable. */
  '/api/works/search': async (u) => works.search({
    q: u.searchParams.get('q') || '',
    page: u.searchParams.get('page'),
    from: u.searchParams.get('from'),
    to: u.searchParams.get('to'),
    dim: u.searchParams.get('dim'),
    type: u.searchParams.get('type'),
    minband: u.searchParams.get('minband'),
  }),
  '/api/works/group': async (u) => works.groupDetail(u.searchParams.get('id')),
};
function need(p) {
  if (!p.name) throw Object.assign(new Error('Missing name'), { status: 400 });
  return p;
}

/* ---------------------------------------------------------- feedback */
// The Feedback page posts here. Submissions are emailed to the editor
// (lib/mail.js); nothing is stored on the server.
const FB_WINDOW = 60 * 60 * 1000; // one hour
const FB_MAX = 5; // submissions per IP per window
const fbHits = new Map();
function feedbackLimited(ip) {
  const now = Date.now();
  const h = (fbHits.get(ip) || []).filter((t) => now - t < FB_WINDOW);
  h.push(now);
  fbHits.set(ip, h);
  return h.length > FB_MAX;
}

function readBody(req, limit = 65536) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    let size = 0;
    req.on('data', (c) => {
      size += c.length;
      if (size > limit) {
        reject(Object.assign(new Error('That message is too long to send.'), { status: 413 }));
        req.destroy();
        return;
      }
      chunks.push(c);
    });
    req.on('end', () => resolve(Buffer.concat(chunks).toString('utf8')));
    req.on('error', reject);
  });
}

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

async function handleFeedback(req, res, ip) {
  let data;
  try {
    data = JSON.parse(await readBody(req));
  } catch (e) {
    return send(res, e.status || 400, { error: e.status ? e.message : 'Could not read your message — please try again.' });
  }
  if (!data || typeof data !== 'object') return send(res, 400, { error: 'Could not read your message — please try again.' });
  // Honeypot: the form carries a "website" field no human visitor ever
  // sees or fills. If it arrives filled, the submission is a bot's —
  // discard it silently, answering exactly as if it had been accepted.
  if (typeof data.website === 'string' && data.website.trim() !== '') return send(res, 200, { ok: true });
  if (feedbackLimited(ip)) return send(res, 429, { error: 'Too many messages from this connection in the last hour — please try again later.' });
  const text = (v, n) => (typeof v === 'string' ? v.replace(/\r\n?/g, '\n').replace(/\r/g, '\n').trim().slice(0, n) : '');
  const comments = text(data.comments, 5000);
  const wishes = text(data.wishes, 5000);
  const name = (typeof data.name === 'string' ? data.name : '').replace(/[\r\n]+/g, ' ').trim().slice(0, 120);
  const email = (typeof data.email === 'string' ? data.email : '').trim().slice(0, 254);
  if (!comments && !wishes) return send(res, 400, { error: 'Please write something in one of the two boxes before sending.' });
  if (email && !EMAIL_RE.test(email)) return send(res, 400, { error: 'That email address does not look complete — please check it, or leave it blank.' });
  if (!mail.configured()) {
    // Log the fact only — never the content of a submission.
    console.log('feedback: submission received, but mail is not configured — not sent');
    return send(res, 503, { error: 'Feedback mail is not configured on the server yet, so your message has not been sent. Please try again another time.', code: 'mail_not_configured' });
  }
  try {
    await mail.sendFeedback({ name, email, comments, wishes });
  } catch (e) {
    console.log(`feedback: send failed (${e.message})`);
    return send(res, 502, { error: 'Your message could not be sent just now. Please try again later — your text is still in the form.' });
  }
  console.log('feedback: message sent');
  return send(res, 200, { ok: true });
}

/* The Thieme-Becker entry endpoint reads the same protected layer
 * (one entry per request), so it carries the same per-IP budget as
 * the sales and works APIs. */
const tbHits = new Map();
function tbLimited(ip) {
  const now = Date.now();
  const h = (tbHits.get(ip) || []).filter((t) => now - t < SALES_WINDOW);
  h.push(now);
  tbHits.set(ip, h);
  return h.length > SALES_MAX;
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host || 'localhost'}`);
  if (url.pathname.startsWith('/api/')) {
    const ip = req.headers['x-forwarded-for']?.split(',')[0] || req.socket.remoteAddress;
    if (limited(ip)) return send(res, 429, { error: 'Too many requests — please wait a minute.' });
    if (url.pathname.startsWith('/api/sales/') && salesLimited(ip)) {
      return send(res, 429, { error: 'Too many sales requests — please wait a minute.' });
    }
    if (url.pathname.startsWith('/api/works/') && worksLimited(ip)) {
      return send(res, 429, { error: 'Too many works requests — please wait a minute.' });
    }
    if (url.pathname.startsWith('/api/thieme-becker/') && tbLimited(ip)) {
      return send(res, 429, { error: 'Too many Thieme-Becker requests — please wait a minute.' });
    }
    if (url.pathname === '/api/feedback') {
      if (req.method !== 'POST') return send(res, 405, { error: 'Method not allowed' });
      return handleFeedback(req, res, ip);
    }
    const fn = routes[url.pathname];
    if (!fn) return send(res, 404, { error: 'Not found' });
    const t0 = Date.now();
    try {
      const data = await fn(url);
      send(res, 200, data);
    } catch (e) {
      send(res, e.status || 500, { error: e.message || 'Server error' });
    } finally {
      console.log(`${req.method} ${url.pathname}${url.search.slice(0, 80)} ${Date.now() - t0}ms`);
    }
    return;
  }
  // The removed bulk sales corpora must answer a plain 404, not the
  // SPA fallback page: only the reference files that stayed public
  // (conversions, picture matches) may be served from /data/sales/.
  if (url.pathname.startsWith('/data/sales/') && (url.pathname.endsWith('.json') || url.pathname.endsWith('.csv'))
    && !['conversions.json', 'picture-matches.json'].includes(path.basename(url.pathname))) {
    return send(res, 404, { error: 'Not found' });
  }
  // The works index is server-side only, on the same terms: a plain
  // 404, never the SPA fallback and never the file.
  if (url.pathname.startsWith('/data/works/')) {
    return send(res, 404, { error: 'Not found' });
  }
  // The Thieme-Becker corpus files are server-side only, on the same
  // terms: a plain 404, never the SPA fallback and never the file.
  if (url.pathname.startsWith('/data/thieme-becker/')) {
    return send(res, 404, { error: 'Not found' });
  }
  // static files
  let file = path.normalize(path.join(PUBLIC, url.pathname === '/' ? 'index.html' : url.pathname));
  if (!file.startsWith(PUBLIC)) return send(res, 403, { error: 'Forbidden' });
  fs.readFile(file, (err, buf) => {
    if (err) {
      fs.readFile(path.join(PUBLIC, 'index.html'), (e2, html) => {
        if (e2) return send(res, 404, { error: 'Not found' });
        res.writeHead(200, { 'Content-Type': TYPES['.html'] });
        res.end(html);
      });
      return;
    }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream', 'Cache-Control': 'public, max-age=300' });
    res.end(buf);
  });
});

server.listen(PORT, '0.0.0.0', () => {
  console.log(`Artist Research Atlas running at http://localhost:${PORT}  (AI synthesis: ${ai.enabled() ? 'on, ' + ai.model : 'off'})`);
  // Warm the Browse country list and result cache in the background
  // (never blocks startup).
  warmCountryFacets();
  warmBrowseCache();
  // Load the sales serving store (indexes only; record bodies stay on
  // disk). Sales routes answer 503 until this finishes — a few seconds.
  sales.init().catch((e) => console.error('sales store failed to load:', e));
  // Load the works index (manifest + artist dictionary; the token,
  // group and person shards load lazily and stay cached).
  try { works.init(); } catch (e) { console.error('works index failed to load:', e); }
});
