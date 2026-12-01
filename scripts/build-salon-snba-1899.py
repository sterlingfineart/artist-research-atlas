#!/usr/bin/env python3
"""Build the Salon Time Machine year file for the SECOND 1899 exhibition:
the Société Nationale des Beaux-Arts (SNBA) Salon of 1899.

The main builder (build-salon-data.py) asserts one salon per year, so the
SNBA set was always persisted separately (salon-database persist_snba.py).
Since Nov 30, 2026 the Salon index supports keyed entries, so the SNBA
exhibition ships as its own year file:

  public/data/salon/1899-snba.json   {"year":1899, "salon":"Société
  Nationale des Beaux-Arts", "sections":[...], "works":[[...10 slots...]]}

Row format and ordering mirror build-salon-data.py exactly (compact_row;
rows sorted by section, then catalogue number, nulls last). Section order
is the livret's: PEINTURE, SCULPTURE, ARCHITECTURE, GRAVURE.

Source: ~/workspace/salon-database/incoming/salons-ii/out/1899-snba.json
(2,686 records, persisted by persist_snba.py from the parsed livret).

Run: python3 scripts/build-salon-snba-1899.py
"""
import json
import os

SRC = os.path.expanduser(
    '~/workspace/salon-database/incoming/salons-ii/out/1899-snba.json')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                   'public', 'data', 'salon', '1899-snba.json')
SECTION_ORDER = ['PEINTURE', 'SCULPTURE', 'ARCHITECTURE', 'GRAVURE']
FLAG_SUSPECT = 1
FLAG_INFERRED = 2


def compact_row(r, section_index):
    flags = 0
    if r.get('number_suspect'):
        flags |= FLAG_SUSPECT
    if r.get('number_inferred'):
        flags |= FLAG_INFERRED
    return [section_index, r.get('catalogue_no'), r.get('artist_surname'),
            r.get('artist_given'), r.get('birthplace'), r.get('teacher'),
            r.get('title'), r.get('medium'), r.get('note'), flags]


def main():
    with open(SRC, encoding='utf-8') as f:
        recs = json.load(f)
    assert all(r['year'] == 1899 for r in recs)
    assert all(r['salon'] == 'Société Nationale des Beaux-Arts' for r in recs)
    present = {r['section'] for r in recs}
    sections = [s for s in SECTION_ORDER if s in present]
    assert present == set(sections), f'unexpected sections: {present}'
    sidx = {s: i for i, s in enumerate(sections)}
    rows = [compact_row(r, sidx[r['section']]) for r in recs]
    rows.sort(key=lambda w: (w[0], w[1] is None,
                             w[1] if w[1] is not None else 0))
    out = {'year': 1899, 'salon': 'Société Nationale des Beaux-Arts',
           'sections': sections, 'works': rows}
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False)
    artists = len({(r.get('artist_surname') or '', r.get('artist_given') or '')
                   for r in recs})
    counts = {s: sum(1 for r in recs if r['section'] == s) for s in sections}
    print(f'wrote {OUT}: {len(rows)} works, {artists} artists, {counts}')


if __name__ == '__main__':
    main()
