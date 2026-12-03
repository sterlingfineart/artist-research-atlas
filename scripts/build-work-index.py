#!/usr/bin/env python3
"""Build the search-by-work index (~/workspace/search-by-work/SPEC.md).

Reads the wire shards (data/wire/) and the sales store (data/sales/store/,
wire:false sources only — the wire:true sources are indexed from their
wire copies, so nothing is counted twice) and writes a server-side work
index under data/works/:

  index.json          manifest: counts, thresholds, high-frequency tokens
  artists.json        artist-token dictionary: token -> [person keys]
  tokens-<letter>.json  inverted title index: token -> "ref ref ..." where
                      a grouped appearance's ref carries "@<groupId>"
  idents-<letter>.json  person directory: key -> {name, headings, refs,
                      tokens} (drives artist-only queries)
  groups-<letter>.json  precomputed work groups with band + basis
  audit.json          rejections with reasons, generic-title census,
                      dimension-parse coverage, ambiguity withholdings,
                      the 25-group hand-check sample

Records stay as printed; grouping is the LINKING-DESIGN identity layer
applied at build time: the artist is a gate, dimensions are the strongest
evidence, lender/owner chains and date logic strong, titles weakest.
Rejections are stored with reasons so the work is never redone, and
scripts/work-link-review.json overrides the scorer in both directions.

Run:  python3 scripts/build-work-index.py [--fixtures]
"""
import importlib.util
import json
import os
import re
import sys
import unicodedata
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
WIRE = os.path.join(ROOT, 'data', 'wire')
SALES = os.path.join(ROOT, 'data', 'sales')
STORE = os.path.join(SALES, 'store')
OUT = os.path.join(ROOT, 'data', 'works')

_spec = importlib.util.spec_from_file_location(
    'wirebuild', os.path.join(HERE, 'build-wire-index.py'))
_wb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_wb)
parse_artist = _wb.parse_artist
wb_norm = _wb.norm

# ------------------------------------------------------------ tokeniser
# Mirror of lib/works.js tokeniseTitle — the two are fixture-tested
# against scripts/work-tokeniser-fixtures.json (spec §2.2, step 1).
STOPWORDS = {
    'the', 'a', 'an', 'of', 'with', 'from', 'near', 'and', 'in', 'on',
    'le', 'la', 'les', 'de', 'des', 'du', 'et', 'sur', 'au', 'aux',
    'un', 'une', 'by', 'for', 'to',
}
GENERIC_BASE = {'landscape', 'portrait', 'study', 'head', 'view',
                'with', 'from', 'near'}


def _norm_base(s):
    s = str(s or '').replace('ſ', 's').replace('’', "'")
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not (0x0300 <= ord(c) <= 0x036F))
    s = s.lower()
    s = re.sub(r"[^\w\s'-]", ' ', s)
    s = s.replace("'", '').replace('’', '')
    return re.sub(r'\s+', ' ', s).strip()


def title_tokens_raw(title):
    """All tokens of a title (stopwords kept). A hyphen splits a word
    into indexed fragments AND contributes the joined form; a hyphen at
    a line break (end of one word, start of the next) joins the two
    fragments across the break (spec §2.2.2)."""
    words = [w for w in _norm_base(title).split(' ') if w]
    out = []
    i = 0
    while i < len(words):
        word = words[i]
        if word.endswith('-') and len(word) > 1 and i + 1 < len(words):
            word = word[:-1] + words[i + 1]
            i += 1
        subs = [t for t in word.split('-') if t]
        out.extend(subs)
        if len(subs) >= 2:
            out.append(''.join(subs))
        i += 1
    return out


def title_tokens(title):
    """Content tokens (stopwords dropped) — index and grouping form."""
    base = [t for t in title_tokens_raw(title) if t not in STOPWORDS]
    # an apostrophe the printer spaced ("Val d' Aosta") leaves a
    # one-letter token before its word; index the joined form too, so
    # the spaced and unspaced printings of a name meet. Computed on the
    # stopword-filtered list, so "Portrait of a Lady" gains no phantom
    # "alady" token.
    extra = []
    for j in range(len(base) - 1):
        if len(base[j]) == 1:
            extra.append(base[j] + base[j + 1])
    return base + extra


def norm_title(title):
    return ' '.join(title_tokens(title))


# ------------------------------------------------------------ sizeDims
# Port of lib/wire.js sizeDims — same fixtures, not reinvented (§3.3).
_FRAC = {'¼': '25', '½': '5', '¾': '75'}


def size_dims(s):
    if not s:
        return None
    st = str(s).replace('×', 'x')
    st = re.sub(r'(\d)\s*([¼½¾])', lambda m: m.group(1) + '.' + _FRAC[m.group(2)], st)
    st = re.sub(r'([¼½¾])', lambda m: '0.' + _FRAC[m.group(1)], st)

    def _fix(m):
        def f(v):
            return str(int(v[:2])) + '.5' if len(v) == 3 and v.endswith('4') and int(v[:2]) >= 10 else v
        return f(m.group(1)) + 'x' + f(m.group(2))
    st = re.sub(r'(\d{2,3})\s*x\s*(\d{2,3})(?!\d|\.)', _fix, st)
    m = re.search(r'(\d+(?:\.\d+)?)\s*x\s*(\d+(?:\.\d+)?)', st)
    return (float(m.group(1)), float(m.group(2))) if m else None


def dims_agree(a, b):
    if not a or not b:
        return False
    close = lambda x, y: abs(x - y) <= 0.6
    return (close(a[0], b[0]) and close(a[1], b[1])) or \
           (close(a[0], b[1]) and close(a[1], b[0]))


def dims_conflict(a, b):
    return bool(a and b and not dims_agree(a, b))


# ------------------------------------------------------------ names
def lender_key(raw):
    if not raw:
        return None
    p = parse_artist(str(raw))
    return p['surname'] or wb_norm(raw) or None


def given_compatible(a_gv, b_gv):
    """Wire matchForm semantics, symmetric: could these two given-name
    lists denote the same person? (Full first names must be the same
    name; initials are compatible with a matching full name; a missing
    list is compatible with anything.)"""
    if not a_gv or not b_gv:
        return True
    (an, ai), (bn, bi) = a_gv[0], b_gv[0]
    if not ai and not bi:
        if an != bn and not _same_given(an, bn):
            return False
    elif not ai and bi:
        if an[0] != bn:
            return False
    elif ai and not bi:
        if bn[0] != an:
            return False
    else:
        if an != bn:
            return False
    if len(a_gv) > 1 and len(b_gv) > 1:
        (a1, a1i), (b1, b1i) = a_gv[1], b_gv[1]
        if not a1i and not b1i and len(a1) >= 4 and len(b1) >= 4 \
                and not _same_given(a1, b1):
            return False
    return True


def _lev(a, b, maxd):
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > maxd:
        return False
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        cur = [i] + [0] * lb
        rowmin = cur[0]
        for j in range(1, lb + 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1,
                         prev[j - 1] + (0 if a[i - 1] == b[j - 1] else 1))
            rowmin = min(rowmin, cur[j])
        if rowmin > maxd:
            return False
        prev = cur
    return prev[lb] <= maxd


def _same_given(a, b):
    """Port of the wire's sameGiven: exact, prefix, or a small edit."""
    if a == b:
        return True
    if min(len(a), len(b)) >= 4 and (a.startswith(b) or b.startswith(a)):
        return True
    if min(len(a), len(b)) >= 5 and _lev(a, b, 1):
        return True
    if min(len(a), len(b)) >= 7 and _lev(a, b, 2):
        return True
    return False


def dates_compatible(a, b):
    """The wire's dateGate tolerance: printed life dates within 3 years.
    Accepts unit dicts and Person objects alike."""
    def _get(x, k):
        return x.get(k) if isinstance(x, dict) else getattr(x, k, None)
    for k in ('by', 'dy'):
        va, vb = _get(a, k), _get(b, k)
        if va is not None and vb is not None and abs(va - vb) > 3:
            return False
    return True


BUCKET_RX = re.compile(
    r'school|anonym|ecole|école|unknown painter|unknown artist', re.I)


def is_bucket(heading, parsed):
    """An attribution bucket (a school, an anonymous master) is not a
    person: its clusters stay inside their own source and never merge
    with a named artist — the artist gate of the sitter case. Accepts
    a parse_artist result ('givens'/'surname') or a build unit dict
    ('gv'/'sn')."""
    gv = parsed.get('givens') or parsed.get('gv') or []
    if gv and not gv[0][1]:
        return False
    surname = parsed.get('surname') or parsed.get('sn') or ''
    return bool(BUCKET_RX.search(heading or '')) or \
        surname in ('school', 'anonymes', 'anonyme', 'anonymous')


class DSU:
    def __init__(self):
        self.p = {}

    def find(self, x):
        p = self.p
        while p.get(x, x) != x:
            p[x] = p.get(p[x], p[x])
            x = p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[rb] = ra


# ------------------------------------------------------------ persons
class Person:
    __slots__ = ('key', 'surname', 'display', 'headings', 'tokens',
                 'by', 'dy', 'bucket', 'units', 'apps', 'gv')

    def __init__(self, key, surname):
        self.key = key
        self.surname = surname
        self.display = ''
        self.headings = []
        self.tokens = set()
        self.by = None
        self.dy = None
        self.bucket = False
        self.units = []
        self.apps = []
        self.gv = []


def _nuclei_merge(units, audit):
    """Two-phase person building over name units of ONE surname in ONE
    space (a wire shard, or one sales source). units: list of dicts with
    gv/by/dy + payload. Returns a list of unit-groups (persons-to-be).
    Phase 1 merges full-first-given nuclei; phase 2 attaches an
    initials-only or bare unit to the single nucleus it fits — if it
    fits two, it stays alone and the ambiguity is audited (the Seguier
    withholding discipline, §3.2)."""
    nuclei = []       # each: {members:[], gv, by, dy}
    loose = []
    for u in units:
        if u['gv'] and not u['gv'][0][1]:
            placed = False
            for n in nuclei:
                if given_compatible(u['gv'], n['gv']) and \
                        dates_compatible(u, n):
                    n['members'].append(u)
                    placed = True
                    break
            if not placed:
                nuclei.append({'members': [u], 'gv': u['gv'],
                               'by': u.get('by'), 'dy': u.get('dy')})
        else:
            loose.append(u)
    groups = [n['members'] for n in nuclei]
    for u in loose:
        fits = [n for n in nuclei
                if given_compatible(u['gv'], n['gv']) and dates_compatible(u, n)]
        if len(fits) == 1:
            fits[0]['members'].append(u)
        elif len(fits) > 1:
            audit.append(u)
            groups.append([u])
        else:
            # no nucleus at all: merge with other loose units it fits
            placed = False
            for g in groups:
                if g and not (g[0]['gv'] and not g[0]['gv'][0][1]) and \
                        given_compatible(u['gv'], g[0]['gv']) and \
                        dates_compatible(u, g[0]):
                    g.append(u)
                    placed = True
                    break
            if not placed:
                groups.append([u])
    return groups


def build_persons(audit):
    """Returns (persons, unit_to_person). Persons are built wire-first,
    then sales heading clusters attach to a wire person when exactly
    one fits; sales clusters of two sources unify through a shared
    (surname, full first given) when no wire person takes them.
    Attribution buckets never leave their own source."""
    persons = []
    unit_person = {}
    by_surname = defaultdict(list)   # surname -> [Person] (named only)
    sales_standalone = {}            # (surname, first given) -> Person

    def new_person(surname):
        letter = surname[0] if surname and surname[0].isalpha() else '0'
        p = Person(f'p:{letter}:{len(persons)}', surname)
        persons.append(p)
        return p

    def absorb(p, unit, headings, parsed):
        p.units.append(unit)
        unit_person[unit] = p
        for heading in headings or []:
            if heading and heading not in p.headings:
                p.headings.append(heading)
        if p.by is None and parsed.get('by') is not None:
            p.by = parsed['by']
        if p.dy is None and parsed.get('dy') is not None:
            p.dy = parsed['dy']
        gv = parsed['givens']
        if gv and (not p.gv or (not gv[0][1] and (p.gv[0][1] or len(gv) > len(p.gv)))):
            p.gv = gv
        toks = set(p.surname.split())
        for t, _init in gv:
            toks.add(t)
        p.tokens |= {t for t in toks if len(t) >= 2}

    # ---- wire identities: stream one letter file at a time and
    # build each shard's persons before discarding it (the parsed
    # shards are far too large to hold all at once)
    groups_meta = json.load(open(os.path.join(WIRE, 'groups.json')))
    for lf in sorted(os.listdir(WIRE)):
        if not lf.startswith('shard-'):
            continue
        data = json.load(open(os.path.join(WIRE, lf)))
        for shard_key, shard in data.items():
            units = [{
                'unit': ('W', shard_key, int(local_s)),
                'gv': [tuple(g) for g in ident['gv']],
                'by': ident.get('by'), 'dy': ident.get('dy'),
                'sn': ident['sn'], 'raw': ident['raw'],
            } for local_s, ident in shard['artists'].items()]
            # nuclei form WITHIN one surname — never across surnames
            by_sn = defaultdict(list)
            for u in units:
                by_sn[u['sn']].append(u)
            for sn, sunits in by_sn.items():
                amb = []
                for g in _nuclei_merge(sunits, amb):
                    p = new_person(g[0]['sn'])
                    for u in g:
                        parsed = {'givens': u['gv'], 'by': u['by'], 'dy': u['dy']}
                        absorb(p, u['unit'], u['raw'], parsed)
                    if not p.bucket:
                        by_surname[p.surname].append(p)
                    for u in amb:
                        audit['ambiguous_units'].append({
                            'space': 'wire', 'shard': shard_key,
                            'heading': u['raw'][0] if u['raw'] else '',
                            'reason': 'initials-only or bare heading fits two '
                                      'artists of the surname; kept separate',
                        })
        del data
    # ---- sales heading clusters, per source
    manifest = json.load(open(os.path.join(SALES, 'index.json')))
    sales_sources = [s for s in manifest['sources'] if not s.get('wire')]
    sales_clusters = []   # {source, units:[(source,artistIdx)], parsed...}
    for src in sales_sources:
        artists = json.load(open(os.path.join(STORE, src['artistsFile'])))
        # Knoedler clusters on its PSCP authority headings (the
        # lib/sales.js precedent): scan the bodies once for the modal
        # authority heading per printed artist string.
        parse_heading = {}
        if src['id'] == 'knoedler':
            from collections import Counter
            counts = defaultdict(Counter)
            for part in src['parts']:
                idx = json.load(open(os.path.join(STORE, part['idx'])))
                with open(os.path.join(STORE, part['jsonl']),
                          encoding='utf8') as fh:
                    for i, line in enumerate(fh):
                        w = json.loads(line)
                        auth = (w[19] or {}).get('artist_authority')
                        if auth:
                            counts[idx['artistIdx'][i]][auth] += 1
            for ai, c in counts.items():
                parse_heading[ai] = c.most_common(1)[0][0]
        units = []
        for ai, heading in enumerate(artists):
            parsed = parse_artist(parse_heading.get(ai) or heading or '')
            units.append({
                'unit': ('S', src['id'], ai), 'gv': [tuple(g) for g in parsed['givens']],
                'by': parsed['by'], 'dy': parsed['dy'],
                'sn': parsed['surname'], 'raw': [heading],
                'heading': heading,
            })
        # nuclei form WITHIN one surname — never across surnames
        by_sn = defaultdict(list)
        for u in units:
            by_sn[u['sn']].append(u)
        for sn, sunits in by_sn.items():
            amb = []
            for g in _nuclei_merge(sunits, amb):
                sales_clusters.append({
                    'source': src['id'], 'members': g,
                    'sn': g[0]['sn'],
                    'gv': g[0]['gv'], 'by': g[0]['by'], 'dy': g[0]['dy'],
                    'bucket': any(is_bucket(u['heading'], u) for u in g),
                })
                for u in amb:
                    audit['ambiguous_units'].append({
                        'space': src['id'], 'heading': u['heading'],
                        'reason': 'initials-only or bare heading fits two '
                                  'artists of the surname; kept at heading level',
                    })
    # ---- attach sales clusters
    for c in sales_clusters:
        target = None
        if not c['bucket'] and c['gv'] and not c['gv'][0][1]:
            fits = [p for p in by_surname.get(c['sn'], [])
                    if given_compatible(c['gv'], _person_gv(p))
                    and dates_compatible(c, p)]
            if len(fits) == 1:
                target = fits[0]
            elif len(fits) > 1:
                audit['ambiguous_units'].append({
                    'space': c['source'], 'heading': c['members'][0]['heading'],
                    'reason': 'sales heading fits two wire artists of the '
                              'surname; left unattached',
                })
        if target is None:
            # unify with an earlier standalone sales person on
            # (surname, full first given), or stand alone
            if not c['bucket'] and c['gv'] and not c['gv'][0][1]:
                cand = sales_standalone.get((c['sn'], c['gv'][0][0]))
                if cand is not None and dates_compatible(c, cand):
                    target = cand
            if target is None:
                target = new_person(c['sn'])
                target.bucket = c['bucket']
                if not target.bucket:
                    by_surname[target.surname].append(target)
                    if c['gv'] and not c['gv'][0][1]:
                        sales_standalone.setdefault(
                            (target.surname, c['gv'][0][0]), target)
        for u in c['members']:
            parsed = {'givens': u['gv'], 'by': u['by'], 'dy': u['dy']}
            absorb(target, u['unit'], [u['heading']], parsed)
    # display names
    for p in persons:
        p.display = _display_name(p)
    return persons, unit_person, groups_meta, sales_sources


def _person_gv(p):
    """The fullest given-name list absorbed into the person."""
    return p.gv or []


def _display_name(p):
    best = None
    for h in p.headings:
        parsed = parse_artist(h or '')
        if parsed['givens'] and not parsed['givens'][0][1]:
            cand = ' '.join(t for t, _ in parsed['givens']) + ' ' + p.surname
            if best is None or len(cand) > len(best):
                best = cand
    if best:
        return ' '.join(w.capitalize() for w in best.split())
    for h in p.headings:
        if h and not BUCKET_RX.search(h):
            return h.strip().rstrip('.')
    return p.headings[0].strip() if p.headings else p.surname


# ------------------------------------------------------------ appearances
def collect_appearances(persons, unit_person, groups_meta,
                        sales_sources, audit):
    """Every appearance in the phase-1 estate, attached to its person.
    Returns (appearances, merged) where merged maps a kept record ref
    to the loan ref it absorbed (the §3.1.1 same-event dedupe)."""
    apps = []
    by_person = defaultdict(list)

    def add(app):
        app['idx'] = len(apps)
        apps.append(app)
        by_person[app['person']].append(app)

    # ---- wire side: stream one letter file at a time
    for lf in sorted(os.listdir(WIRE)):
        if not lf.startswith('shard-'):
            continue
        data = json.load(open(os.path.join(WIRE, lf)))
        for shard_key, shard in data.items():
            recs = shard['records']
            for pos, r in enumerate(recs):
                unit = ('W', shard_key, r['i'])
                p = unit_person.get(unit)
                if p is None:
                    audit['unassigned'] += 1
                    continue
                title = r.get('t') or ''
                dims = size_dims(r.get('d')) if r.get('d') else size_dims(title)
                chain = set()
                prim = lender_key(r.get('l') or r.get('ow'))
                if prim:
                    chain.add(prim)
                sec = lender_key(r.get('pb'))
                app = {
                    'ref': f'w:{shard_key}:{r["i"]}:{pos}',
                    'person': p, 'kind': 'sold' if r['s'] == 'sales' else 'exhibited',
                    'src': r['s'], 'year': r.get('y'), 'title': title,
                    'dims': dims, 'dimsRaw': r.get('d') or '',
                    'chainPrim': prim, 'chainSec': sec,
                    'chainRaw': r.get('l') or r.get('ow') or '',
                    'medium': r.get('m') or '',
                    'group': r.get('g'), 'stockNo': None,
                    'no': str(r.get('no')) if r.get('no') is not None else None,
                }
                if sec:
                    chain.add(sec)
                app['chain'] = chain
                add(app)
        del data
    # ---- sales-only side (bodies streamed from the store)
    for src in sales_sources:
        sid = src['id']
        artists = json.load(open(os.path.join(STORE, src['artistsFile'])))
        base = 0
        for part in src['parts']:
            idx = json.load(open(os.path.join(STORE, part['idx'])))
            with open(os.path.join(STORE, part['jsonl']), encoding='utf8') as fh:
                for i, line in enumerate(fh):
                    w = json.loads(line)
                    unit = ('S', sid, idx['artistIdx'][i])
                    p = unit_person.get(unit)
                    if p is None:
                        audit['unassigned'] += 1
                        continue
                    title = w[2] or ''
                    dims = size_dims(w[18]) if w[18] else size_dims(title)
                    if w[18]:
                        audit['dimSlot18'][sid] += 1
                    elif dims:
                        audit['dimParsed'][sid] += 1
                    prim = lender_key(w[7])
                    sec = lender_key(w[8])
                    chain = {c for c in (prim, sec) if c}
                    x = w[19] or {}
                    add({
                        'ref': f's:{sid}:{base + i}',
                        'person': p,
                        'kind': 'stock' if sid == 'knoedler' else 'sold',
                        'src': sid, 'year': w[5], 'title': title,
                        'dims': dims, 'dimsRaw': w[18] or '',
                        'chainPrim': prim, 'chainSec': sec,
                        'chainRaw': w[7] or '', 'chain': chain,
                        'medium': '', 'group': None,
                        'stockNo': x.get('knoedler_number') if sid == 'knoedler' else None,
                    })
            base += part['count']
    # ---- §3.1.1 same-event dedupe: a Loan appearance that duplicates a
    # Record appearance (same person, year, catalogue number, and the
    # loan venue named in the Record exhibition) merges into it.
    merged = {}
    slug = lambda s: re.sub(r'[^a-z0-9]+', '', str(s or '').lower())
    for p, plist in by_person.items():
        # index this person's Record appearances by (year, catalogue no.)
        rec_idx = {}
        for a in plist:
            if a['src'] != 'record':
                continue
            meta = groups_meta.get(a['group']) or {}
            rec_idx.setdefault((a['year'], a['no']), []).append((a, meta))
        if not rec_idx:
            continue
        for a in plist:
            if a['src'] != 'loan':
                continue
            meta_l = groups_meta.get(a['group']) or {}
            venue_slug = slug(meta_l.get('venue'))
            if not venue_slug:
                continue
            for cand, meta_r in rec_idx.get((a['year'], a['no']), []):
                hay_r = slug((meta_r.get('venue') or '') + ' ' +
                             (meta_r.get('title') or '') + ' ' + (cand['group'] or ''))
                if venue_slug in hay_r:
                    if not cand['dims'] and a['dims']:
                        cand['dims'] = a['dims']
                        cand['dimsRaw'] = a['dimsRaw']
                    if not cand['chainPrim'] and a['chainPrim']:
                        cand['chainPrim'] = a['chainPrim']
                        cand['chainRaw'] = a['chainRaw']
                    cand.setdefault('sources', ['record'])
                    if 'loan' not in cand['sources']:
                        cand['sources'].append('loan')
                    merged[cand['ref']] = a['ref']
                    a['deduped'] = True
                    audit['deduped'] += 1
                    break
    apps = [a for a in apps if not a.get('deduped')]
    return apps, merged


# ------------------------------------------------------------ grouping
# The link-layer doctrine mechanised (spec §3.2–3.3, LINKING-DESIGN):
# the artist is a gate (pairs only ever form inside one person);
# dimensions are the strongest evidence; lender/owner chains and date
# logic strong; titles weakest — EXCEPT that a long, specific title is
# itself strong evidence, weighted by token rarity (John's
# inscribed-title case): rare words (place names above all) count for
# much, formula words for nothing.
RARE_MAX_TITLES = 25          # a token in <=25 distinct titles is rare
GENERIC_PERSON_TITLES = 5     # spec §3.2 default: >=5 distinct titles
GENERIC_ESTATE_TITLES = 200   # spec §3.2 default: >=200 distinct titles
FORMULA_PERSONS = 10          # a title borne by >10 artists is a formula
GENERIC_NOUNS = {
    'lady', 'gentleman', 'man', 'woman', 'girl', 'boy', 'child',
    'children', 'mother', 'father', 'family', 'figure', 'figures',
    'nude', 'mrs', 'miss', 'mr',
}
BAND_RANK = {'possible': 1, 'probable': 2, 'confirmed': 3}

_WDATE_KW = re.compile(
    r'(?:dated|painted|executed|signed|inscribed|daté|date)\D{0,12}(\d{4})', re.I)
_YEAR = re.compile(r'\b(1[4-9]\d\d|20[0-2]\d)\b')


def work_date(title, event_year):
    """A work's OWN date as printed in a record's title/description
    (John's date case, point 3): a keyword-adjacent year ('dated
    1874'), or a year closing the title. Subject years inside long
    descriptive texts are not work dates and are not taken."""
    if not title:
        return None
    m = _WDATE_KW.search(title)
    cands = []
    if m:
        cands.append(int(m.group(1)))
    tail = title.rstrip(' .)')
    m2 = re.search(r'[,\s]\s*(1[4-9]\d\d|20[0-2]\d)\s*$', tail)
    if m2:
        cands.append(int(m2.group(1)))
    for y in cands:
        if event_year is None or y <= event_year + 1:
            return y
    return None


def _fmt_dims(d):
    return f'{d[0]:g} x {d[1]:g}'


class Scorer:
    def __init__(self, apps, audit):
        self.audit = audit
        # estate-wide census: token -> distinct titles (capped)
        census = {}
        # and title -> distinct persons (capped): a title borne by
        # many different artists is a formula, whatever its words are
        title_persons = {}
        for a in apps:
            nt = a['normTitle']
            for t in a['tokens']:
                s = census.get(t)
                if s is None:
                    census[t] = {nt}
                elif len(s) <= GENERIC_ESTATE_TITLES:
                    s.add(nt)
            if nt:
                s = title_persons.get(nt)
                if s is None:
                    title_persons[nt] = {a['person'].key}
                elif len(s) <= FORMULA_PERSONS:
                    s.add(a['person'].key)
        self.census_counts = {t: len(s) for t, s in census.items()}
        self.rare = {t for t, c in self.census_counts.items()
                     if c <= RARE_MAX_TITLES}
        self.generic_estate = {t for t, c in self.census_counts.items()
                               if c > GENERIC_ESTATE_TITLES}
        self.formula_titles = {nt for nt, s in title_persons.items()
                               if len(s) > FORMULA_PERSONS}
        audit['genericCensus'] = {
            'tokensClassedGeneric': len(self.generic_estate),
            'tokensClassedRare': len(self.rare),
            'formulaTitles': len(self.formula_titles),
            'ladyDistinctTitles': self.census_counts.get('lady', 0),
            'portraitDistinctTitles': self.census_counts.get('portrait', 0),
            'landscapeDistinctTitles': self.census_counts.get('landscape', 0),
            'superiorDistinctTitles': self.census_counts.get('superior', 0),
            'lastOfEnglandIsFormula': 'last england' in self.formula_titles,
            'portraitOfALadyIsFormula': 'portrait lady' in self.formula_titles,
        }

    def is_generic_title(self, app):
        """A title is generic when it is a FORMULA: every content word
        is a class word (landscape, portrait, lady, figure…), or the
        exact title is borne by many different artists. A distinctive
        title built from common words ('The Last of England') is NOT
        generic — the census of its words does not make it one."""
        if not app['tokens']:
            return True
        if all(t in GENERIC_BASE or t in GENERIC_NOUNS
               for t in app['tokens']):
            return True
        return app['normTitle'] in self.formula_titles

    def distinctive(self, app, person_generic):
        return {t for t in app['tokens']
                if len(t) >= 4 and t not in GENERIC_BASE
                and t not in GENERIC_NOUNS
                and t not in self.generic_estate
                and t not in person_generic}

    def reject(self, reason, a, b, detail=''):
        r = self.audit['rejections'].setdefault(
            reason, {'count': 0, 'examples': []})
        r['count'] += 1
        if len(r['examples']) < 25:
            r['examples'].append({'a': a['ref'], 'b': b['ref'],
                                  'detail': detail})

    def score(self, a, b, person_generic):
        """-> (band, basis) or None. Rejections are audited."""
        audit = self.audit
        # documentary dis-proof: DIFFERENT Knoedler stock numbers are
        # the books' own statement that two passages are two pictures
        # (one number to one picture) — the pair is rejected outright,
        # however much else agrees. This is what keeps a dealer's
        # same-size, same-consignor series apart.
        if a['stockNo'] and b['stockNo'] and a['stockNo'] != b['stockNo']:
            self.reject('different Knoedler stock numbers', a, b,
                        f"{a['stockNo']} vs {b['stockNo']}")
            return None
        # documentary link: the same Knoedler stock number across two
        # passages is the dealer's own identifier for one physical
        # picture (verified in the Knoedler inventory) — Confirmed.
        if a['stockNo'] and b['stockNo'] and a['stockNo'] == b['stockNo']:
            note = ''
            if dims_conflict(a['dims'], b['dims']):
                note = ('; the dimensions as printed differ between the '
                        'passages, a transcription variance the shared '
                        'stock number outweighs')
                audit['stockNoDimsConflicts'] += 1
            return ('confirmed',
                    f"the same Knoedler stock number ({a['stockNo']}) in "
                    f"both passages of the stock books{note}")
        # --- gates (date logic and dimensions veto; never bonuses)
        if dims_conflict(a['dims'], b['dims']):
            self.reject('dimensions conflict', a, b,
                        f"{_fmt_dims(a['dims'])} vs {_fmt_dims(b['dims'])}")
            return None
        for x, y in ((a, b), (b, a)):
            if x.get('wdate') and y['year'] and y['year'] < x['wdate'] - 1:
                self.reject('date logic', a, b,
                            f"one appearance is dated {y['year']}, before "
                            f"the work's printed date {x['wdate']}")
                return None
        by = a['person'].by
        for x in (a, b):
            if by and x['year'] and x['year'] < by - 3:
                self.reject('anachronism', a, b,
                            f"appearance dated {x['year']}, before the "
                            f"artist's birth year {by}")
                return None
        # --- facts
        da = self.distinctive(a, person_generic)
        db = self.distinctive(b, person_generic)
        generic_pair = self.is_generic_title(a) and self.is_generic_title(b)
        title_identical = bool(a['normTitle']) and a['normTitle'] == b['normTitle']
        shared = da & db
        shared_rare = {t for t in shared if t in self.rare}
        containment = 0.0
        if da and db:
            containment = len(shared) / min(len(da), len(db))
        dims_ok = dims_agree(a['dims'], b['dims'])
        chain_hits = []
        if a['chainPrim'] and a['chainPrim'] == b['chainPrim']:
            chain_hits.append(('same', a['chainPrim']))
        if a['chainPrim'] and b['chainSec'] and a['chainPrim'] == b['chainSec']:
            chain_hits.append(('cross', a['chainPrim']))
        if b['chainPrim'] and a['chainSec'] and b['chainPrim'] == a['chainSec']:
            chain_hits.append(('cross', b['chainPrim']))
        chain_ok = bool(chain_hits)
        date_ok = bool(a.get('wdate') and b.get('wdate')
                       and a['wdate'] == b['wdate'])
        med_conflict = _medium_conflict(a, b)
        facts = []
        if dims_ok:
            facts.append(f"dimensions agree as printed "
                         f"({_fmt_dims(a['dims'])} / {_fmt_dims(b['dims'])})")
        for kind, key in chain_hits[:1]:
            raw = a['chainRaw'] if a['chainPrim'] == key else b['chainRaw']
            if kind == 'same':
                facts.append(f"the same lender/owner ({raw})")
            else:
                facts.append(f"the owner/buyer chain agrees ({raw})")
        if date_ok:
            facts.append(f"both records print the work's date ({a['wdate']})")
        # --- ladder
        band = None
        title_fact = None
        if generic_pair:
            if dims_ok and chain_ok:
                band = 'probable'
                facts.append('the title is a generic formula and counts '
                             'for nothing; the link rests on dimensions '
                             'and the lender/owner chain')
            else:
                self.reject('generic title, insufficient non-title evidence',
                            a, b, a['title'][:60])
                return None
        elif dims_ok and (title_identical or date_ok or (chain_ok and shared)):
            # dimensions + a chain need SOME title support: the same
            # owner dispersing a whole collection of same-size pictures
            # (a Fawkes sale) is not evidence two of them are one work
            band = 'probable'
            if title_identical:
                title_fact = 'the same title as printed'
        elif chain_ok and title_identical:
            band = 'probable'
            title_fact = 'the same title as printed'
        elif title_identical and (len(a['tokens']) >= 4 or shared_rare):
            band = 'probable'
            title_fact = ('a long, specific title repeated exactly as '
                          'printed — itself strong evidence')
        elif len(shared) >= 2 and containment >= 0.6 and shared_rare:
            band = 'probable'
            title_fact = ('the rare title words '
                          + ', '.join(sorted(shared_rare))
                          + ' appear in both titles')
        elif title_identical:
            band = 'possible'
            title_fact = 'the same distinctive title as printed'
        elif dims_ok and shared:
            band = 'possible'
            title_fact = 'a shared title word (“%s”)' % sorted(shared)[0]
        elif chain_ok and shared:
            band = 'possible'
            title_fact = 'a shared title word (“%s”)' % sorted(shared)[0]
        elif date_ok and shared:
            band = 'possible'
            title_fact = 'a shared title word (“%s”)' % sorted(shared)[0]
        else:
            return None
        if title_fact:
            facts.insert(0, title_fact)
        # a series or pendant pair (same artist, same sitting or
        # sketching campaign, titles differing in substance) is as
        # likely as one work reappearing: hold at Possible
        if band == 'probable' and not title_identical and containment < 0.6 \
                and (len(da) + len(db) - 2 * len(shared)) >= 3:
            band = 'possible'
            facts.append('the titles differ in substance — as likely a '
                         'series or pendant pair as one work; held at '
                         'the lower band')
            audit['seriesDemotions'] += 1
        if med_conflict:
            if band == 'probable':
                band = 'possible'
            facts.append('the mediums as printed differ ('
                         + med_conflict + ') — a known error mode; the '
                         'link is held at the lower band')
            audit['mediumDemotions'] += 1
        # honest absences
        if not a['dims'] and not b['dims']:
            facts.append('neither record prints dimensions')
        elif not a['dims'] or not b['dims']:
            facts.append('one record prints no dimensions')
        if not a['chain'] and not b['chain']:
            facts.append('no lender or owner is printed in either record')
        if date_ok:
            audit['dateAgreementPairs'] += 1
        return (band, '; '.join(facts))


_MEDIUM_KINDS = [
    ('oil', re.compile(r'\boil\b|huile', re.I)),
    ('watercolour', re.compile(r'water.?colou?r|aquarelle', re.I)),
    ('pastel', re.compile(r'\bpastel\b', re.I)),
    ('drawing', re.compile(r'\bdrawing\b|\bchalk\b|\bpencil\b|crayon', re.I)),
    ('sculpture', re.compile(r'\bmarble\b|\bbronze\b|\bsculpture\b|\bbust\b', re.I)),
    ('print', re.compile(r'\betching\b|\bengraving\b|\blithograph', re.I)),
]


def _medium_kind(m):
    if not m:
        return None
    for kind, rx in _MEDIUM_KINDS:
        if rx.search(m):
            return kind
    return None


def _medium_conflict(a, b):
    ka, kb = _medium_kind(a.get('medium')), _medium_kind(b.get('medium'))
    if ka and kb and ka != kb:
        return f'{a["medium"]} / {b["medium"]}'
    return None


def cluster_person(plist, scorer, review_rejects, review_links, audit):
    """Group one person's appearances. Returns a list of groups, each a
    list of local indices into plist; pair data is stashed on the apps
    as _pairs (local index pairs with band/basis)."""
    n = len(plist)
    if n < 2:
        return []
    # per-artist generic census (§3.2): a token heading >=5 distinct
    # titles by THIS artist carries no grouping weight for them
    per = defaultdict(set)
    for a in plist:
        for t in a['tokens']:
            if len(per[t]) <= GENERIC_PERSON_TITLES:
                per[t].add(a['normTitle'])
    person_generic = {t for t, s in per.items() if len(s) > GENERIC_PERSON_TITLES}
    for a in plist:
        a['_dist'] = scorer.distinctive(a, person_generic)
    # ---- candidates
    cand = set()

    def bucket(keyfn, cap=600):
        b = defaultdict(list)
        for i, a in enumerate(plist):
            for k in keyfn(a):
                b[k].append(i)
        for k, idxs in b.items():
            if len(idxs) > cap:
                audit['bucketsSkipped'] += 1
                continue
            for x in range(len(idxs)):
                for y in range(x + 1, len(idxs)):
                    cand.add((idxs[x], idxs[y]))

    bucket(lambda a: [('t', a['normTitle'])] if a['normTitle'] else [])
    bucket(lambda a: [('d', t) for t in a['_dist']])
    bucket(lambda a: [('s', a['stockNo'])] if a['stockNo'] else [])
    # generic-titled appearances pair only through chain + dimensions
    bucket(lambda a: [('g', a['chainPrim'],
                       round(a['dims'][0]), round(a['dims'][1]))
                      if a['chainPrim'] and a['dims'] else ()])
    ref2local = {a['ref']: i for i, a in enumerate(plist)}
    for ra, rb in review_links:
        if ra in ref2local and rb in ref2local:
            cand.add((ref2local[ra], ref2local[rb]))
    # ---- score
    dsu = DSU()
    edges = []   # (i, j, band, basis)
    for i, j in sorted(cand):
        a, b = plist[i], plist[j]
        key = frozenset((a['ref'], b['ref']))
        link = review_links.get(key)
        if key in review_rejects:
            scorer.reject('rejected on review', a, b,
                          review_rejects[key])
            continue
        if link:
            band, basis = link
            edges.append((i, j, band, basis))
            dsu.union(i, j)
            continue
        r = scorer.score(a, b, person_generic)
        if r:
            edges.append((i, j, r[0], r[1]))
            dsu.union(i, j)
    comps = defaultdict(list)
    for i in range(n):
        comps[dsu.find(i)].append(i)
    edge_by_comp = defaultdict(list)
    for e in edges:
        edge_by_comp[dsu.find(e[0])].append(e)
    groups = []
    for root, members in comps.items():
        if len(members) < 2:
            continue
        es = edge_by_comp[root]
        # group band = weakest edge of the maximum spanning tree
        d2 = DSU()
        weakest = None
        for i, j, band, basis in sorted(
                es, key=lambda e: -BAND_RANK[e[2]]):
            if d2.find(i) != d2.find(j):
                d2.union(i, j)
                weakest = band
        attach = {}
        for i, j, band, basis in es:
            for x, y in ((i, j), (j, i)):
                cur = attach.get(x)
                if cur is None or BAND_RANK[band] > BAND_RANK[cur[0]]:
                    attach[x] = (band, basis, y)
        groups.append({'members': members, 'edges': es,
                       'band': weakest or 'possible', 'attach': attach})
    return groups


def group_basis(plist, g):
    apps = [plist[i] for i in g['members']]
    n = len(apps)
    parts = []
    titles = {a['normTitle'] for a in apps}
    if len(titles) == 1 and apps[0]['normTitle']:
        parts.append(f"The same title in all {n} appearances")
    chain_pairs = []
    for i, j, band, basis in g['edges']:
        if 'lender/owner' in basis or 'owner/buyer chain' in basis:
            chain_pairs.append((plist[i], plist[j]))
    seen_chain = set()
    for x, y in chain_pairs:
        raw = x['chainRaw'] or y['chainRaw']
        if raw and raw not in seen_chain:
            seen_chain.add(raw)
            parts.append(f"the {x['year']} and {y['year']} appearances "
                         f"share the lender/owner ({raw})")
    with_dims = [a for a in apps if a['dims']]
    if len(with_dims) >= 2:
        parts.append('dimensions agree across the appearances that '
                     'print them')
    elif len(with_dims) == 1:
        a = with_dims[0]
        parts.append(f"dimensions printed only at the {a['year']} "
                     f"appearance ({a['dimsRaw'] or _fmt_dims(a['dims'])})")
    wdates = {a['wdate'] for a in apps if a.get('wdate')}
    if len(wdates) == 1 and sum(1 for a in apps if a.get('wdate')) >= 2:
        parts.append(f"the printed date {wdates.pop()} recurs")
    if any(e[2] == 'confirmed' for e in g['edges']):
        parts.insert(0, 'A documentary link joins these appearances')
    return '; '.join(parts) + ('.' if parts else '')


# ------------------------------------------------------------ outputs
def _dump(path, obj):
    with open(path, 'w', encoding='utf8') as fh:
        json.dump(obj, fh, ensure_ascii=False, separators=(',', ':'))
    return os.path.getsize(path)


def write_outputs(persons, apps, groups_by_person, merged, audit):
    os.makedirs(OUT, exist_ok=True)
    app_by_ref = {a['ref']: a for a in apps}
    # ---- groups
    group_objs = {}
    gid_of = {}
    seq = 0
    band_counts = defaultdict(int)
    for p in persons:
        for g in groups_by_person.get(p.key, []):
            # the id carries the group's file letter (the person's
            # surname initial) so the API resolves it directly
            gid = f"g{p.key.split(':')[1]}{seq}"
            seq += 1
            plist = p.apps
            mApps = [plist[i] for i in g['members']]
            for a in mApps:
                gid_of[a['ref']] = gid
            best = max(mApps, key=lambda a: (len(a['title']),
                                             -(a['year'] or 9999)))
            pairs = sorted(g['edges'], key=lambda e: -BAND_RANK[e[2]])[:60]
            group_objs[gid] = {
                'id': gid,
                'identity': {'person': p.key, 'displayName': p.display,
                             'headings': p.headings[:8]},
                'band': g['band'],
                'basis': group_basis(plist, g),
                'displayTitle': best['title'],
                'displayTitleFrom': best['ref'],
                'titleNorm': best['normTitle'],
                'appearances': [a['ref'] for a in mApps],
                'pairs': [{'a': g['members'].index(i),
                           'b': g['members'].index(j),
                           'band': band, 'basis': basis}
                          for i, j, band, basis in pairs],
                'attach': {str(g['members'].index(x)): {'band': band,
                                                        'basis': basis}
                           for x, (band, basis, _y) in g['attach'].items()},
            }
            band_counts[g['band']] += 1
    audit['groupsByBand'] = dict(band_counts)
    audit['groupedAppearances'] = len(gid_of)
    # ---- postings
    postings = defaultdict(list)
    for a in apps:
        ref = a['ref'] + (f"@{gid_of[a['ref']]}" if a['ref'] in gid_of else '')
        for t in a['tokens']:
            postings[t].append((a['year'] or 9999, a['person'].surname, ref))
        if a['year']:
            postings[str(a['year'])].append(
                (a['year'], a['person'].surname, ref))
    token_files = {}
    token_shards = {}
    by_letter = defaultdict(dict)
    for t, lst in postings.items():
        lst.sort()
        letter = t[0] if t[0].isalpha() else '0'
        by_letter[letter][t] = ' '.join(r for _y, _s, r in lst)
    for letter, mapping in by_letter.items():
        blob = json.dumps(mapping, ensure_ascii=False, separators=(',', ':'))
        if len(blob.encode('utf8')) > 19_000_000:
            token_shards[letter] = 2
            sub = defaultdict(dict)
            for t, v in mapping.items():
                sub[t[:2]][t] = v
            for two, m2 in sub.items():
                token_files[f'tokens-{two}.json'] = _dump(
                    os.path.join(OUT, f'tokens-{two}.json'), m2)
        else:
            token_files[f'tokens-{letter}.json'] = _dump(
                os.path.join(OUT, f'tokens-{letter}.json'), mapping)
    # ---- artists dictionary + idents
    artists = defaultdict(list)
    for p in persons:
        for t in p.tokens:
            artists[t].append(p.key)
    _dump(os.path.join(OUT, 'artists.json'), dict(artists))
    idents = defaultdict(dict)
    for p in persons:
        letter = p.key.split(':')[1]
        refs = ' '.join(a['ref'] + (f"@{gid_of[a['ref']]}"
                                    if a['ref'] in gid_of else '')
                        for a in p.apps)
        idents[letter][p.key] = {'name': p.display,
                                 'headings': p.headings[:8], 'refs': refs}
    ident_files = {f'idents-{l}.json': _dump(os.path.join(OUT, f'idents-{l}.json'), m)
                   for l, m in idents.items()}
    # ---- groups files, sharded by the person's surname letter
    groups_files_map = defaultdict(dict)
    for gid, g in group_objs.items():
        letter = g['identity']['person'].split(':')[1]
        groups_files_map[letter][gid] = g
    group_files = {f'groups-{l}.json': _dump(os.path.join(OUT, f'groups-{l}.json'), m)
                   for l, m in groups_files_map.items()}
    # ---- per-appearance meta (year, kind, dimensions) so the query
    # layer can filter and rank a work WITHOUT resolving its records
    # through the wire/sales stores — resolving bodies for thousands
    # of candidate works fans out into both stores' caches and bursts
    # the serving instance's memory. Bodies are resolved only for the
    # page of works actually returned.
    kind_code = {'exhibited': 0, 'sold': 1, 'stock': 2}
    appmeta = defaultdict(dict)
    for a in apps:
        letter = a['ref'].split(':')[1][0]
        appmeta[letter][a['ref']] = [
            a['year'], kind_code[a['kind']],
            _fmt_dims(a['dims']) if a['dims'] else None]
    app_files = {f'app-{l}.json': _dump(os.path.join(OUT, f'app-{l}.json'), m)
                 for l, m in appmeta.items()}
    _dump(os.path.join(OUT, 'merged.json'), merged)
    # ---- manifest
    per_source = defaultdict(int)
    for a in apps:
        per_source[a['src']] += 1
    high = {t: len(lst) for t, lst in postings.items() if len(lst) >= 10000}
    manifest = {
        'built': 'search-by-work phase 1',
        'totalAppearances': len(apps),
        'perSource': dict(per_source),
        'persons': len(persons),
        'groups': len(group_objs),
        'groupsByBand': dict(band_counts),
        'groupedAppearances': len(gid_of),
        'tokenFiles': token_files, 'tokenShards': token_shards,
        'groupFiles': group_files, 'identFiles': ident_files,
        'appFiles': app_files,
        'highFrequency': high,
        'thresholds': {'rareMaxTitles': RARE_MAX_TITLES,
                       'genericPersonTitles': GENERIC_PERSON_TITLES,
                       'genericEstateTitles': GENERIC_ESTATE_TITLES},
    }
    _dump(os.path.join(OUT, 'index.json'), manifest)
    return manifest, group_objs


def run_fixtures():
    fx = json.load(open(os.path.join(HERE, 'work-tokeniser-fixtures.json')))
    bad = 0
    for c in fx['cases']:
        toks = set(title_tokens(c['input']))
        for t in c['includes']:
            if t not in toks:
                print('FAIL include', c['input'], '->', t, 'not in', sorted(toks))
                bad += 1
        for t in c['excludes']:
            if t in toks:
                print('FAIL exclude', c['input'], '->', t, 'in', sorted(toks))
                bad += 1
    print('fixtures:', 'ALL PASS' if not bad else f'{bad} failures')
    return bad


def main():
    if '--fixtures' in sys.argv:
        sys.exit(1 if run_fixtures() else 0)
    audit = {'ambiguous_units': [], 'unassigned': 0, 'deduped': 0,
             'dimSlot18': defaultdict(int), 'dimParsed': defaultdict(int),
             'rejections': {}, 'bucketsSkipped': 0,
             'stockNoDimsConflicts': 0, 'mediumDemotions': 0,
             'seriesDemotions': 0,
             'dateAgreementPairs': 0}
    review = json.load(open(os.path.join(HERE, 'work-link-review.json')))
    review_links = {frozenset((l['a'], l['b'])):
                    (l.get('band', 'probable'), 'Linked on review: ' + l['reason'])
                    for l in review['links']}
    review_rejects = {frozenset((r['a'], r['b'])): r['reason']
                      for r in review['rejects']}
    print('persons…', flush=True)
    persons, unit_person, groups_meta, sales_sources = \
        build_persons(audit)
    print(f'  {len(persons)} persons', flush=True)
    print('appearances…', flush=True)
    apps, merged = collect_appearances(persons, unit_person,
                                       groups_meta, sales_sources, audit)
    print(f'  {len(apps)} appearances, {audit["deduped"]} deduped', flush=True)
    wcov = defaultdict(int)
    for a in apps:
        a['tokens'] = set(title_tokens(a['title']))
        a['normTitle'] = norm_title(a['title'])
        a['wdate'] = work_date(a['title'], a['year'])
        if a['wdate']:
            wcov[a['src']] += 1
        a['person'].apps.append(a)
    audit['printedWorkDates'] = dict(wcov)
    audit['printedWorkDatesTotal'] = sum(wcov.values())
    print('census + clustering…', flush=True)
    scorer = Scorer(apps, audit)
    groups_by_person = {}
    for p in persons:
        if len(p.apps) >= 2:
            groups_by_person[p.key] = cluster_person(
                p.apps, scorer, review_rejects, review_links, audit)
    ngroups = sum(len(v) for v in groups_by_person.values())
    print(f'  {ngroups} groups', flush=True)
    print('writing…', flush=True)
    manifest, group_objs = write_outputs(persons, apps, groups_by_person,
                                         merged, audit)
    # ---- 25-group hand-check sample (spec §7 step 2): the builder
    # emits it; the sign-off is recorded after a human reads the sample
    # against the source records.
    by_band = defaultdict(list)
    for gid, g in group_objs.items():
        by_band[g['band']].append(g)
    sample = []
    for band, cap in (('confirmed', 8), ('probable', 8), ('possible', 6)):
        for g in by_band[band][:cap]:
            sample.append(g)
    biggest = sorted(group_objs.values(),
                     key=lambda g: -len(g['appearances']))[:3]
    for g in biggest:
        if g not in sample:
            sample.append(g)
    app_by_ref = {a['ref']: a for a in apps}
    audit['sample25'] = [{
        'group': g['id'], 'band': g['band'], 'basis': g['basis'],
        'appearances': [{'ref': r, 'title': app_by_ref[r]['title'],
                         'year': app_by_ref[r]['year'],
                         'src': app_by_ref[r]['src']}
                        for r in g['appearances']],
    } for g in sample[:25]]
    audit['sampleCheck'] = None
    # the ambiguity log is evidence, but 200k entries make a 30 MB
    # audit file; the full count is kept and a 2,000-entry sample is
    # stored (the withholding rule itself is what matters, and it is
    # re-derivable from the build at any time)
    audit['ambiguousUnitsTotal'] = len(audit['ambiguous_units'])
    audit['ambiguous_units'] = audit['ambiguous_units'][:2000]
    audit['dimSlot18'] = dict(audit['dimSlot18'])
    audit['dimParsed'] = dict(audit['dimParsed'])
    audit['persons'] = len(persons)
    audit['appearances'] = len(apps)
    _dump(os.path.join(OUT, 'audit.json'), audit)
    print(json.dumps({k: manifest[k] for k in
                      ('totalAppearances', 'persons', 'groups',
                       'groupsByBand', 'groupedAppearances')}, indent=1))
    print('token files:', manifest['tokenFiles'])
    print('high-frequency tokens:', manifest['highFrequency'])


if __name__ == '__main__':
    main()
