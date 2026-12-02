#!/usr/bin/env python3
"""Build the Atlas site's Record of Exhibitions data files from the
parsed exhibition catalogues in ~/workspace/record-of-exhibitions/data/.

Outputs under public/data/exhibitions/:
  index.json          — array of exhibition summaries, in slate order
                        (grouped by series, chronological within each
                        series — see "Slate order" after the registry;
                        id, title, venue, dates, year, organiser, works
                        count, sections with counts, source note, and
                        the exhibition's honest "notes" text, which the
                        site shows in its About notice)
  <id>.json           — that exhibition's records, as parsed (for the
                        field-standard parses, whose sources are objects
                        {exhibition, records, apparatus}: an object
                        {records, apparatus}, the apparatus carried from
                        the source file; the site's loader accepts both
                        shapes)
  all-1.json,         — {"works": [...]}: every record across
  all-2.json            exhibitions, each tagged with its exhibition
                        id and short label (the cross-exhibition
                        search index), split in two halves because the
                        combined file outgrew GitHub's 25 MB web-upload
                        limit in Dec 2026; the site concatenates them
                        in order

Record fields (as parsed, printed forms kept): no, artist, title,
medium, size, lender, section, note.

Each exhibition in the registry below carries its own verify rules
(expected total, section counts, and whichever numbering/lender checks
apply to it). The build fails loudly rather than shipping numbers
that do not match them.
"""
import json, os
from collections import Counter

SRC_DIR = os.path.expanduser('~/workspace/record-of-exhibitions/data')
OUT = os.path.join(os.path.dirname(__file__), '..', 'public', 'data', 'exhibitions')

EXHIBITIONS = [
    # ——— National Academy of Design, 1826–1860 ———
    # From the published COMPILED record (printed for the New-York
    # Historical Society, 1943), not from original catalogues; each
    # entry's source and About notes say so plainly. The compiled
    # record's numbers are not a single complete sequence (gaps and
    # repetitions stand as printed), so these entries deliberately
    # carry no plain_range/lettered checks: totals, section and field
    # counts are the verification. Original-catalogue parses have
    # superseded the compiled entries for 1846 and 1859 (see those
    # entries below); 1858 stays on the compiled record — its only
    # scan is missing a gathering, and the library routes were left
    # unpursued by decision of 24 November 2026. Original-catalogue
    # entries continue the series past 1860 to 1923 (below).
    {
        'id': 'nad-1826',
        'file': 'nad-1826.json',
        'title': '1st Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1826',
        'year': 1826,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1826',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 1st annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 143 "
         "works here, 5 carry the owner's name as the book prints it, carried in these "
         'records as the lender, and 0 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 57 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 1 '
         'number on which the two readings disagree is marked uncertain in its record; '
         "and 19 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 143,
            'sections': {'Catalogue': 143},
            'no_lender': 138,
            'no_medium': 143,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1827',
        'file': 'nad-1827.json',
        'title': '2nd Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1827',
        'year': 1827,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1827',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 2nd annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 119 "
         "works here, 8 carry the owner's name as the book prints it, carried in these "
         'records as the lender, and 2 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 46 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 1 '
         'number on which the two readings disagree is marked uncertain in its record; '
         "and 5 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 119,
            'sections': {'Catalogue': 119},
            'no_lender': 111,
            'no_medium': 119,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1828',
        'file': 'nad-1828.json',
        'title': '3rd Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1828',
        'year': 1828,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1828',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 3rd annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 175 "
         "works here, 33 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 26 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 58 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 1 '
         'number on which the two readings disagree is marked uncertain in its record; '
         "and 3 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 175,
            'sections': {'Catalogue': 175},
            'no_lender': 142,
            'no_medium': 175,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1829',
        'file': 'nad-1829.json',
        'title': '4th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1829',
        'year': 1829,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1829',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 4th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 181 "
         "works here, 92 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 18 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 64 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 1 '
         'number on which the two readings disagree is marked uncertain in its record; '
         "and 5 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 181,
            'sections': {'Catalogue': 181},
            'no_lender': 89,
            'no_medium': 181,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1830',
        'file': 'nad-1830.json',
        'title': '5th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1830',
        'year': 1830,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1830',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 5th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 173 "
         "works here, 57 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 23 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 61 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; '
         "and 5 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 173,
            'sections': {'Catalogue': 173},
            'no_lender': 116,
            'no_medium': 173,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1831',
        'file': 'nad-1831.json',
        'title': '6th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1831',
        'year': 1831,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1831',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 6th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 199 "
         "works here, 71 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 16 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 49 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; '
         "and 172 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 199,
            'sections': {'Catalogue': 199},
            'no_lender': 128,
            'no_medium': 199,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1832',
        'file': 'nad-1832.json',
        'title': '7th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1832',
        'year': 1832,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1832',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 7th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 229 "
         "works here, 77 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 20 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 58 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; '
         "and 4 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 229,
            'sections': {'Catalogue': 229},
            'no_lender': 152,
            'no_medium': 229,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1833',
        'file': 'nad-1833.json',
        'title': '8th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1833',
        'year': 1833,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1833',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 8th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 216 "
         "works here, 56 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 26 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 71 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 1 '
         'number on which the two readings disagree is marked uncertain in its record; '
         "and 4 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 216,
            'sections': {'Catalogue': 216},
            'no_lender': 160,
            'no_medium': 216,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1834',
        'file': 'nad-1834.json',
        'title': '9th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1834',
        'year': 1834,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1834',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 9th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 177 "
         "works here, 40 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 16 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 59 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 2 '
         'numbers on which the two readings disagree are marked uncertain in their '
         "records; and 5 of this year's records carry a year that rests on the image "
         "reading and the sequence of the book's year blocks, the text layer losing "
         'the year line. Owner names are the least-verified field: the book prints '
         'them in italics after the title, the italics survive in neither OCR source, '
         'and they were separated from the titles typographically. No original '
         'catalogue for this year is in hand; if one is acquired, a parse from the '
         'catalogue itself will supersede this compiled-record entry.'),
        'expect': {
            'total': 177,
            'sections': {'Catalogue': 177},
            'no_lender': 137,
            'no_medium': 177,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1835',
        'file': 'nad-1835.json',
        'title': '10th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1835',
        'year': 1835,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1835',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 10th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 241 "
         "works here, 67 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 12 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 89 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; '
         "and 14 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 241,
            'sections': {'Catalogue': 241},
            'no_lender': 174,
            'no_medium': 241,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1836',
        'file': 'nad-1836.json',
        'title': '11th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1836',
        'year': 1836,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1836',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 11th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 237 "
         "works here, 73 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 28 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 77 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; '
         "and 13 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 237,
            'sections': {'Catalogue': 237},
            'no_lender': 164,
            'no_medium': 237,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1837',
        'file': 'nad-1837.json',
        'title': '12th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1837',
        'year': 1837,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1837',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 12th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 308 "
         "works here, 70 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 46 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 105 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 2 '
         'numbers on which the two readings disagree are marked uncertain in their '
         "records; and 26 of this year's records carry a year that rests on the image "
         "reading and the sequence of the book's year blocks, the text layer losing "
         'the year line. Owner names are the least-verified field: the book prints '
         'them in italics after the title, the italics survive in neither OCR source, '
         'and they were separated from the titles typographically. No original '
         'catalogue for this year is in hand; if one is acquired, a parse from the '
         'catalogue itself will supersede this compiled-record entry.'),
        'expect': {
            'total': 308,
            'sections': {'Catalogue': 308},
            'no_lender': 238,
            'no_medium': 308,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1838',
        'file': 'nad-1838.json',
        'title': '13th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1838',
        'year': 1838,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1838',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 13th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 341 "
         "works here, 99 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 38 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 114 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 3 '
         'numbers on which the two readings disagree are marked uncertain in their '
         "records; and 17 of this year's records carry a year that rests on the image "
         "reading and the sequence of the book's year blocks, the text layer losing "
         'the year line. Owner names are the least-verified field: the book prints '
         'them in italics after the title, the italics survive in neither OCR source, '
         'and they were separated from the titles typographically. No original '
         'catalogue for this year is in hand; if one is acquired, a parse from the '
         'catalogue itself will supersede this compiled-record entry.'),
        'expect': {
            'total': 341,
            'sections': {'Catalogue': 341},
            'no_lender': 242,
            'no_medium': 341,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1839',
        'file': 'nad-1839.json',
        'title': '14th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1839',
        'year': 1839,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1839',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 14th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 307 "
         "works here, 128 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 54 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 103 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 1 '
         'number on which the two readings disagree is marked uncertain in its record; '
         "and 10 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 307,
            'sections': {'Catalogue': 307},
            'no_lender': 179,
            'no_medium': 307,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1840',
        'file': 'nad-1840.json',
        'title': '15th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1840',
        'year': 1840,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1840',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 15th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 308 "
         "works here, 120 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 42 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 107 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 1 '
         'number on which the two readings disagree is marked uncertain in its record; '
         "and 11 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 308,
            'sections': {'Catalogue': 308},
            'no_lender': 188,
            'no_medium': 308,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1841',
        'file': 'nad-1841.json',
        'title': '16th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1841',
        'year': 1841,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1841',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 16th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 355 "
         "works here, 134 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 29 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 121 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 1 '
         'number on which the two readings disagree is marked uncertain in its record; '
         "and 225 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 355,
            'sections': {'Catalogue': 355},
            'no_lender': 221,
            'no_medium': 355,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1842',
        'file': 'nad-1842.json',
        'title': '17th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1842',
        'year': 1842,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1842',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 17th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 363 "
         "works here, 112 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 41 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 116 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 2 '
         'numbers on which the two readings disagree are marked uncertain in their '
         "records; and 3 of this year's records carry a year that rests on the image "
         "reading and the sequence of the book's year blocks, the text layer losing "
         'the year line. Owner names are the least-verified field: the book prints '
         'them in italics after the title, the italics survive in neither OCR source, '
         'and they were separated from the titles typographically. No original '
         'catalogue for this year is in hand; if one is acquired, a parse from the '
         'catalogue itself will supersede this compiled-record entry.'),
        'expect': {
            'total': 363,
            'sections': {'Catalogue': 363},
            'no_lender': 251,
            'no_medium': 363,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1843',
        'file': 'nad-1843.json',
        'title': '18th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1843',
        'year': 1843,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1843',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 18th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 404 "
         "works here, 142 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 48 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 136 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 1 '
         'number on which the two readings disagree is marked uncertain in its record; '
         "and 6 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 404,
            'sections': {'Catalogue': 404},
            'no_lender': 262,
            'no_medium': 404,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1844',
        'file': 'nad-1844.json',
        'title': '19th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1844',
        'year': 1844,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1844',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 19th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 401 "
         "works here, 151 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 97 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 130 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 2 '
         'numbers on which the two readings disagree are marked uncertain in their '
         "records; and 3 of this year's records carry a year that rests on the image "
         "reading and the sequence of the book's year blocks, the text layer losing "
         'the year line. Owner names are the least-verified field: the book prints '
         'them in italics after the title, the italics survive in neither OCR source, '
         'and they were separated from the titles typographically. No original '
         'catalogue for this year is in hand; if one is acquired, a parse from the '
         'catalogue itself will supersede this compiled-record entry.'),
        'expect': {
            'total': 401,
            'sections': {'Catalogue': 401},
            'no_lender': 250,
            'no_medium': 401,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1845',
        'file': 'nad-1845.json',
        'title': '20th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1845',
        'year': 1845,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1845',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 20th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 361 "
         "works here, 189 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 0 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 90 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 1 '
         'number on which the two readings disagree is marked uncertain in its record; '
         "and 6 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 361,
            'sections': {'Catalogue': 361},
            'no_lender': 172,
            'no_medium': 361,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1846',
        'file': 'nad-1846.json',
        'title': '21st Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1846)',
        'venue': 'National Academy of Design, New York',
        'dates': '1846',
        'year': 1846,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1846',
        'source': 'Original catalogue: Catalogue of the Twenty-First Annual Exhibition of the National Academy of Design (New-York: Israel Sackett, 1846); Internet Archive item catalogueofannua00nati_0 — parsed from the catalogue itself',
        'notes': ('The 21st annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Twenty-First Annual Exhibition (New-York: Israel Sackett, '
         '1846), read from the Internet Archive scan (item catalogueofannua00nati_0) '
         "— and they stand as the catalogue prints them, in the catalogue's own "
         'numbered order under its three saloon sections: Large Saloon (nos. 1–116), '
         'Smaller Saloon (nos. 117–236) and Drawing-Room (nos. 237–346). Of the 346 '
         "works here, 232 carry the possessor's name as the catalogue prints it, "
         'carried in these records as the lender. The catalogue prints no medium and '
         'no dimensions, and no per-entry for-sale marks — a sale list was held by '
         'the Curator, per the notice at the head of the catalogue. No. 129 prints '
         'no subject, and its record carries no title. The parse read the '
         "catalogue's pages by image OCR and cross-checked every catalogue number "
         "against the scan's text layer: the two readings of the number lists differ "
         'on 5 of the 16 catalogue pages; 10 records carry a flag in their note '
         'where the number rests on the image reading; and 7 numbers garbled in the '
         "OCR were restored from the sequence and the catalogue's own exhibitor "
         'index, both readings preserved — among them no. 327, which the page itself '
         'appears to print as 227. This entry supersedes the compiled-record entry '
         'for 1846 released on 24 November 2026, which was taken from the National '
         'Academy of Design Exhibition Record 1826–1860 (printed for the New-York '
         "Historical Society, 1943) and carried 344 records: the compiled record's "
         'numbering duplicates two numbers, omits others and adds a spurious no. '
         '354. Nothing was imported from the compiled record into this parse; where '
         'the two differ, the catalogue itself governs.'),
        'expect': {
            'total': 346,
            'sections': {'LARGE SALOON.': 116, 'SMALLER SALOON.': 120, 'DRAWING-ROOM': 110},
            'no_lender': 114,
            'no_medium': 346,
            'no_title': 1,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1847',
        'file': 'nad-1847.json',
        'title': '22nd Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1847',
        'year': 1847,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1847',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 22nd annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 398 "
         "works here, 234 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 4 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 99 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; '
         "and 2 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 398,
            'sections': {'Catalogue': 398},
            'no_lender': 164,
            'no_medium': 398,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1848',
        'file': 'nad-1848.json',
        'title': '23rd Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1848',
        'year': 1848,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1848',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 23rd annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 369 "
         "works here, 132 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 81 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 81 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 1 '
         'number on which the two readings disagree is marked uncertain in its record; '
         "and 4 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 369,
            'sections': {'Catalogue': 369},
            'no_lender': 237,
            'no_medium': 369,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1849',
        'file': 'nad-1849.json',
        'title': '24th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1849',
        'year': 1849,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1849',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 24th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 345 "
         "works here, 114 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 88 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 77 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 1 '
         'number on which the two readings disagree is marked uncertain in its record; '
         "and 3 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 345,
            'sections': {'Catalogue': 345},
            'no_lender': 231,
            'no_medium': 345,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1850',
        'file': 'nad-1850.json',
        'title': '25th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1850',
        'year': 1850,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1850',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 25th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 380 "
         "works here, 150 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 113 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 94 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them. '
         'Owner names are the least-verified field: the book prints them in italics '
         'after the title, the italics survive in neither OCR source, and they were '
         'separated from the titles typographically. No original catalogue for this '
         'year is in hand; if one is acquired, a parse from the catalogue itself will '
         'supersede this compiled-record entry.'),
        'expect': {
            'total': 380,
            'sections': {'Catalogue': 380},
            'no_lender': 230,
            'no_medium': 380,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1851',
        'file': 'nad-1851.json',
        'title': '26th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1851',
        'year': 1851,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1851',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 26th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 414 "
         "works here, 170 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 78 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 99 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 2 '
         'numbers on which the two readings disagree are marked uncertain in their '
         "records; and 317 of this year's records carry a year that rests on the image "
         "reading and the sequence of the book's year blocks, the text layer losing "
         'the year line. Owner names are the least-verified field: the book prints '
         'them in italics after the title, the italics survive in neither OCR source, '
         'and they were separated from the titles typographically. No original '
         'catalogue for this year is in hand; if one is acquired, a parse from the '
         'catalogue itself will supersede this compiled-record entry.'),
        'expect': {
            'total': 414,
            'sections': {'Catalogue': 414},
            'no_lender': 244,
            'no_medium': 414,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1852',
        'file': 'nad-1852.json',
        'title': '27th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1852',
        'year': 1852,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1852',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 27th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 473 "
         "works here, 167 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 120 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 121 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; '
         "and 7 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 473,
            'sections': {'Catalogue': 473},
            'no_lender': 306,
            'no_medium': 473,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1853',
        'file': 'nad-1853.json',
        'title': '28th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1853',
        'year': 1853,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1853',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 28th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 443 "
         "works here, 225 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 112 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 108 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 1 '
         'number on which the two readings disagree is marked uncertain in its record; '
         "and 2 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 443,
            'sections': {'Catalogue': 443},
            'no_lender': 218,
            'no_medium': 443,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1854',
        'file': 'nad-1854.json',
        'title': '29th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1854',
        'year': 1854,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1854',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 29th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 398 "
         "works here, 182 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 60 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 102 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 3 '
         'numbers on which the two readings disagree are marked uncertain in their '
         'records. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 398,
            'sections': {'Catalogue': 398},
            'no_lender': 216,
            'no_medium': 398,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1855',
        'file': 'nad-1855.json',
        'title': '30th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1855',
        'year': 1855,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1855',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 30th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 267 "
         "works here, 123 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 46 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 47 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 1 '
         'number on which the two readings disagree is marked uncertain in its record; '
         "and 2 of this year's records carry a year that rests on the image reading "
         "and the sequence of the book's year blocks, the text layer losing the year "
         'line. Owner names are the least-verified field: the book prints them in '
         'italics after the title, the italics survive in neither OCR source, and they '
         'were separated from the titles typographically. No original catalogue for '
         'this year is in hand; if one is acquired, a parse from the catalogue itself '
         'will supersede this compiled-record entry.'),
        'expect': {
            'total': 267,
            'sections': {'Catalogue': 267},
            'no_lender': 144,
            'no_medium': 267,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1856',
        'file': 'nad-1856.json',
        'title': '31st Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1856',
        'year': 1856,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1856',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 31st annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 284 "
         "works here, 146 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 36 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 45 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 1 '
         'number on which the two readings disagree is marked uncertain in its record. '
         'Owner names are the least-verified field: the book prints them in italics '
         'after the title, the italics survive in neither OCR source, and they were '
         'separated from the titles typographically. No original catalogue for this '
         'year is in hand; if one is acquired, a parse from the catalogue itself will '
         'supersede this compiled-record entry.'),
        'expect': {
            'total': 284,
            'sections': {'Catalogue': 284},
            'no_lender': 138,
            'no_medium': 284,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1857',
        'file': 'nad-1857.json',
        'title': '32nd Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1857',
        'year': 1857,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1857',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 32nd annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 566 "
         "works here, 243 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 73 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 24 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them. '
         'Owner names are the least-verified field: the book prints them in italics '
         'after the title, the italics survive in neither OCR source, and they were '
         'separated from the titles typographically. No original catalogue for this '
         'year is in hand; if one is acquired, a parse from the catalogue itself will '
         'supersede this compiled-record entry.'),
        'expect': {
            'total': 566,
            'sections': {'Catalogue': 566},
            'no_lender': 323,
            'no_medium': 566,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1858',
        'file': 'nad-1858.json',
        'title': '33rd Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1858',
        'year': 1858,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1858',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 33rd annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 620 "
         "works here, 269 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 126 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 45 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them. '
         'Owner names are the least-verified field: the book prints them in italics '
         'after the title, the italics survive in neither OCR source, and they were '
         'separated from the titles typographically. The original 1858 catalogue has '
         'since been acquired and is being parsed from the catalogue itself; that '
         'parse will supersede this compiled-record entry.'),
        'expect': {
            'total': 620,
            'sections': {'Catalogue': 620},
            'no_lender': 351,
            'no_medium': 620,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1859',
        'file': 'nad-1859.json',
        'title': '34th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1859)',
        'venue': 'National Academy of Design, New York',
        'dates': '1859',
        'year': 1859,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1859',
        'source': 'Original catalogue: Catalogue of the Thirty-Fourth Annual Exhibition of the National Academy of Design (New-York: Sackett & Cobb, 1859); Internet Archive item catalogueofannua00nati — parsed from the catalogue itself',
        'notes': ('The 34th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Thirty-Fourth Annual Exhibition (New-York: Sackett & '
         'Cobb, 1859), read from the Internet Archive scan (item '
         'catalogueofannua00nati) — and they stand as the catalogue prints them, in '
         "the catalogue's own numbered order under its gallery sections: First "
         'Gallery (nos. 1–243), Second Gallery (nos. 244–342), Third Gallery (nos. '
         '343–505), Fourth Gallery (nos. 506–614), Fifth Gallery (nos. 615–720), '
         'Sixth Gallery (nos. 721–807) and Corridor (nos. 808–815). Of the 815 works '
         "here, 359 carry the possessor's name as the catalogue prints it, carried "
         'in these records as the lender, and 229 are marked “For Sale,” in the '
         'catalogue. The catalogue prints no medium and no dimensions. No. 296 '
         'prints no subject — dots only — and its record carries no title. The parse '
         "read the catalogue's pages by image OCR and cross-checked every catalogue "
         "number against the scan's text layer: the two readings of the number lists "
         'differ on 23 of the 35 catalogue pages; 117 records carry a flag in their '
         'note where the two readings disagree, both readings preserved; and the '
         'catalogue itself misprints four numbers — the entries in sequence 80, 81 '
         'and 82 are printed 30, 31 and 32, and no. 777 is printed 477 — each '
         'flagged in its record. This entry supersedes the compiled-record entry for '
         '1859 released on 24 November 2026, which was taken from the National '
         'Academy of Design Exhibition Record 1826–1860 (printed for the New-York '
         'Historical Society, 1943) and carried 828 records over 803 distinct '
         'numbers: the compiled record duplicates 25 catalogue numbers and omits 12 '
         'that the catalogue prints. Nothing was imported from the compiled record '
         'into this parse; where the two differ, the catalogue itself governs.'),
        'expect': {
            'total': 815,
            'sections': {'FIRST GALLERY.': 243, 'SECOND GALLERY.': 99, 'THIRD GALLERY.': 163, 'FOURTH GALLERY.': 109, 'FIFTH GALLERY.': 106, 'SIXTH GALLERY.': 87, 'CORRIDOR.': 8},
            'no_lender': 456,
            'no_medium': 815,
            'no_title': 1,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1860',
        'file': 'nad-1860.json',
        'title': '35th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As recorded in the compiled National Academy of Design Exhibition Record 1826–1860 (1943)',
        'venue': 'National Academy of Design, New York',
        'dates': '1860',
        'year': 1860,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1860',
        'source': 'Compiled record: National Academy of Design Exhibition Record 1826–1860, printed for the New-York Historical Society, 1943 (Internet Archive items nationalacademyo741nati and nationalacademyo752nati) — not the original exhibition catalogue',
        'notes': ('The 35th annual exhibition of the National Academy of Design. These records '
         'are taken from the published compiled record — the National Academy of '
         'Design Exhibition Record 1826–1860, printed for the New-York Historical '
         'Society in 1943 — not from the original exhibition catalogue, and they stand '
         "as that book prints them, gathered under each artist's heading. Of the 654 "
         "works here, 268 carry the owner's name as the book prints it, carried in "
         'these records as the lender, and 185 are marked “For sale.” in the book. The '
         "artist's address, as the book prints it for the year, stands in each "
         "record's note, and every record's note closes with its page in the compiled "
         "record. The book's catalogue numbers are not a single complete sequence — "
         'they carry gaps and repetitions — and they stand exactly as printed. The '
         "parse read the book's pages by image OCR and cross-checked every catalogue "
         "number and year against the scan's text layer: 43 of this year's numbers "
         'rest on the image reading alone, the text layer dropping or garbling them; 1 '
         'number on which the two readings disagree is marked uncertain in its record. '
         'Owner names are the least-verified field: the book prints them in italics '
         'after the title, the italics survive in neither OCR source, and they were '
         'separated from the titles typographically. No original catalogue for this '
         'year is in hand; if one is acquired, a parse from the catalogue itself will '
         'supersede this compiled-record entry.'),
        'expect': {
            'total': 654,
            'sections': {'Catalogue': 654},
            'no_lender': 386,
            'no_medium': 654,
            'no_title': 1,
            'no_artist': 0,
        },
    },
    # ——— National Academy of Design, original annual
    # catalogues 1870–1923 ———
    # Parsed from the original annual catalogues themselves
    # (Internet Archive scans), on the same pattern as the
    # 1846 and 1859 entries above: the About text cites the
    # original catalogue as the source. Years whose scans are
    # defective (1877, 1897, 1898, 1905, 1915) and years with
    # no scan in hand (1871, 1878, 1891–1893, 1899, 1910–1911,
    # 1914, 1916–1919) have no entry. Audit trail:
    # ~/workspace/national-academy/RUN_LOG.md.
    {
        'id': 'nad-1870',
        'file': 'nad-1870.json',
        'title': '45th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1870)',
        'venue': 'National Academy of Design, New York',
        'dates': '1870',
        'year': 1870,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1870',
        'source': 'Original catalogue: Catalogue of the Forty-Fifth Annual Exhibition of the National Academy of Design (New-York: E. Wells Sackett, 1870); Internet Archive item annualexhibition45nati — parsed from the catalogue itself',
        'notes': (
         'The 45th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Forty-Fifth Annual Exhibition (New-York: E. Wells '
         'Sackett, 1870), read from the Internet Archive scan (item '
         'annualexhibition45nati) — and they stand as the catalogue prints them, '
         'in the catalogue’s own numbered order under its 6 sections: CORRIDOR. '
         '(nos. 1–162), NORTH ROOM. (nos. 163–221), EAST ROOM. (nos. 222–307), '
         'SOUTH ROOM. (nos. 308–379), WEST ROOM. (nos. 380–460), SCULPTURE ROOM. '
         '(nos. 461–477). Of the 477 works here, 276 carry the possessor’s name as '
         'the catalogue prints it, carried in these records as the lender, and 144 '
         'are marked “For Sale,” in the catalogue. The catalogue prints no medium '
         'and no dimensions. The catalogue prints no illustrations. Two entries '
         'the OCR missed (nos. 16 and 198) were restored from the page images, and '
         'no. 477 prints its number with an asterisk, its footnote — “Died April '
         '10th, 1870” — carried as its catalogue text. Printed misprints stand as '
         'printed. The parse read the catalogue’s pages by image OCR and '
         'cross-checked every catalogue number against the scan’s text layer; '
         'where the two readings disagree, the record is flagged and both readings '
         'are preserved in the parse’s audit file.'),
        'expect': {
            'total': 477,
            'sections': {'CORRIDOR.': 162, 'NORTH ROOM.': 59, 'EAST ROOM.': 86, 'SOUTH ROOM.': 72, 'WEST ROOM.': 81, 'SCULPTURE ROOM.': 17},
            'plain_range': (1, 477),
            'lettered': set(),
            'no_lender': 201,
            'no_medium': 477,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1872',
        'file': 'nad-1872.json',
        'title': '47th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1872)',
        'venue': 'National Academy of Design, New York',
        'dates': '1872',
        'year': 1872,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1872',
        'source': 'Original catalogue: Catalogue of the Forty-Seventh Annual Exhibition of the National Academy of Design (New-York: E. Wells Sackett & Bro., 1872); Internet Archive item annualexhibition47nati — parsed from the catalogue itself',
        'notes': (
         'The 47th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Forty-Seventh Annual Exhibition (New-York: E. Wells '
         'Sackett & Bro., 1872), read from the Internet Archive scan (item '
         'annualexhibition47nati) — and they stand as the catalogue prints them, '
         'in the catalogue’s own numbered order under its 6 sections: CORRIDOR. '
         '(nos. 1–107), NORTH ROOM. (nos. 108–190), EAST ROOM. (nos. 191–253), '
         'SOUTH ROOM. (nos. 254–316), WEST ROOM. (nos. 317–371), SCULPTURE ROOM. '
         '(nos. 372–385). Of the 385 works here, 192 carry the possessor’s name as '
         'the catalogue prints it, carried in these records as the lender, and 138 '
         'are marked “For Sale,” in the catalogue. The catalogue prints no medium '
         'and no dimensions. The catalogue prints no illustrations. Two entries '
         'the OCR missed (nos. 254 and 349) were restored from the page images. '
         'The parse read the catalogue’s pages by image OCR and cross-checked '
         'every catalogue number against the scan’s text layer; where the two '
         'readings disagree, the record is flagged and both readings are preserved '
         'in the parse’s audit file.'),
        'expect': {
            'total': 385,
            'sections': {'CORRIDOR.': 107, 'NORTH ROOM.': 83, 'EAST ROOM.': 63, 'SOUTH ROOM.': 63, 'WEST ROOM.': 55, 'SCULPTURE ROOM.': 14},
            'plain_range': (1, 385),
            'lettered': set(),
            'no_lender': 193,
            'no_medium': 385,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1873',
        'file': 'nad-1873.json',
        'title': '48th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1873)',
        'venue': 'National Academy of Design, New York',
        'dates': '1873',
        'year': 1873,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1873',
        'source': 'Original catalogue: Catalogue of the Forty-Eighth Annual Exhibition of the National Academy of Design (New-York: E. Wells Sackett & Bro., 1873); Internet Archive item annualexhibition4852nati (bound volume holding the 1873–1877 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 48th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Forty-Eighth Annual Exhibition (New-York: E. Wells '
         'Sackett & Bro., 1873), read from the Internet Archive scan (item '
         'annualexhibition4852nati) — and they stand as the catalogue prints them, '
         'in the catalogue’s own numbered order under its 6 sections: CORRIDOR. '
         '(nos. 1–95), NORTH ROOM. (nos. 96–139), EAST ROOM. (nos. 140–190), SOUTH '
         'ROOM. (nos. 191–269), WEST ROOM. (nos. 270–323), SCULPTURE ROOM. (nos. '
         '324–337). Of the 337 works here, 120 carry the possessor’s name as the '
         'catalogue prints it, carried in these records as the lender, and 137 are '
         'marked “For Sale,” in the catalogue. The catalogue prints no medium and '
         'no dimensions. The catalogue prints no illustrations. Entries the raw '
         'parse dropped were restored from the page images and are flagged in '
         'their records. The parse read the catalogue’s pages by image OCR and '
         'cross-checked every catalogue number against the scan’s text layer; '
         'where the two readings disagree, the record is flagged and both readings '
         'are preserved in the parse’s audit file.'),
        'expect': {
            'total': 337,
            'sections': {'CORRIDOR.': 95, 'NORTH ROOM.': 44, 'EAST ROOM.': 51, 'SOUTH ROOM.': 79, 'WEST ROOM.': 54, 'SCULPTURE ROOM.': 14},
            'plain_range': (1, 337),
            'lettered': set(),
            'no_lender': 217,
            'no_medium': 337,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1874',
        'file': 'nad-1874.json',
        'title': '49th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1874)',
        'venue': 'National Academy of Design, New York',
        'dates': '1874',
        'year': 1874,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1874',
        'source': 'Original catalogue: Catalogue of the Forty-Ninth Annual Exhibition of the National Academy of Design (New-York: E. Wells Sackett & Bro., 1874); Internet Archive item annualexhibition4852nati (bound volume holding the 1873–1877 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 49th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Forty-Ninth Annual Exhibition (New-York: E. Wells '
         'Sackett & Bro., 1874), read from the Internet Archive scan (item '
         'annualexhibition4852nati) — and they stand as the catalogue prints them, '
         'in the catalogue’s own numbered order under its 6 sections: CORRIDOR. '
         '(nos. 1–134), NORTH ROOM. (nos. 135–192), EAST ROOM. (nos. 193–254), '
         'SOUTH ROOM. (nos. 255–338), WEST ROOM. (nos. 339–393), SCULPTURE ROOM. '
         '(nos. 394–418). Of the 418 works here, 137 carry the possessor’s name as '
         'the catalogue prints it, carried in these records as the lender, and 213 '
         'are marked “For Sale,” in the catalogue. The catalogue prints no medium '
         'and no dimensions. The catalogue prints no illustrations. The catalogue '
         'itself misprints one number — the entry in sequence 88 is printed “38” — '
         'restored from the sequence and flagged in its record. The parse read the '
         'catalogue’s pages by image OCR and cross-checked every catalogue number '
         'against the scan’s text layer; where the two readings disagree, the '
         'record is flagged and both readings are preserved in the parse’s audit '
         'file.'),
        'expect': {
            'total': 418,
            'sections': {'CORRIDOR.': 134, 'NORTH ROOM.': 58, 'EAST ROOM.': 62, 'SOUTH ROOM.': 84, 'WEST ROOM.': 55, 'SCULPTURE ROOM.': 25},
            'plain_range': (1, 418),
            'lettered': set(),
            'no_lender': 281,
            'no_medium': 418,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1875',
        'file': 'nad-1875.json',
        'title': '50th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1875)',
        'venue': 'National Academy of Design, New York',
        'dates': '1875',
        'year': 1875,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1875',
        'source': 'Original catalogue: Catalogue of the Fiftieth Annual Exhibition of the National Academy of Design (New-York: E. Wells Sackett & Bro., 1875); Internet Archive item annualexhibition4852nati (bound volume holding the 1873–1877 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 50th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Fiftieth Annual Exhibition (New-York: E. Wells Sackett '
         '& Bro., 1875), read from the Internet Archive scan (item '
         'annualexhibition4852nati) — and they stand as the catalogue prints them, '
         'in the catalogue’s own numbered order under its 6 sections: CORRIDOR. '
         '(nos. 1–173), NORTH ROOM. (nos. 174–255), EAST ROOM. (nos. 256–318), '
         'SOUTH ROOM. (nos. 319–425), WEST ROOM. (nos. 426–491), NORTH-WEST ROOM. '
         '(nos. 492–533). Of the 533 works here, 111 carry the possessor’s name as '
         'the catalogue prints it, carried in these records as the lender, 346 are '
         'marked “For Sale,” in the catalogue, and the catalogue’s own printed '
         'Price List gives a price for 347 works, carried in those records’ notes. '
         'The catalogue prints no medium and no dimensions. The catalogue prints '
         'no illustrations. There is no Sculpture Room this year; the sculpture '
         'stands in the North-West Room. The parse read the catalogue’s pages by '
         'image OCR and cross-checked every catalogue number against the scan’s '
         'text layer; where the two readings disagree, the record is flagged and '
         'both readings are preserved in the parse’s audit file.'),
        'expect': {
            'total': 533,
            'sections': {'CORRIDOR.': 173, 'NORTH ROOM.': 82, 'EAST ROOM.': 63, 'SOUTH ROOM.': 107, 'WEST ROOM.': 66, 'NORTH-WEST ROOM.': 42},
            'plain_range': (1, 533),
            'lettered': set(),
            'no_lender': 422,
            'no_medium': 533,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1876',
        'file': 'nad-1876.json',
        'title': '51st Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1876)',
        'venue': 'National Academy of Design, New York',
        'dates': '1876',
        'year': 1876,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1876',
        'source': 'Original catalogue: Catalogue of the Fifty-First Annual Exhibition of the National Academy of Design (New-York: E. Wells Sackett & Bro., 1876); Internet Archive item annualexhibition4852nati (bound volume holding the 1873–1877 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 51st annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Fifty-First Annual Exhibition (New-York: E. Wells '
         'Sackett & Bro., 1876), read from the Internet Archive scan (item '
         'annualexhibition4852nati) — and they stand as the catalogue prints them, '
         'in the catalogue’s own numbered order under its 6 sections: CORRIDOR. '
         '(nos. 1–175), NORTH ROOM. (nos. 176–262), EAST ROOM. (nos. 263–347), '
         'SOUTH ROOM. (nos. 348–442), WEST ROOM. (nos. 443–513), SCULPTURE ROOM. '
         '(nos. 514–568). Of the 568 works here, 70 carry the owner’s name as the '
         'catalogue prints it, carried in these records as the lender, and 414 '
         'carry a price as printed in the catalogue’s OWNER OR PRICE column, '
         'carried in the record’s note. The catalogue prints no medium and no '
         'dimensions. The catalogue prints no illustrations. Two catalogue numbers '
         'are misprinted in the catalogue itself and stand flagged in their '
         'records. The parse read the catalogue’s pages by image OCR and '
         'cross-checked every catalogue number against the scan’s text layer; '
         'where the two readings disagree, the record is flagged and both readings '
         'are preserved in the parse’s audit file.'),
        'expect': {
            'total': 568,
            'sections': {'CORRIDOR.': 175, 'NORTH ROOM.': 87, 'EAST ROOM.': 85, 'SOUTH ROOM.': 95, 'WEST ROOM.': 71, 'SCULPTURE ROOM.': 55},
            'plain_range': (1, 568),
            'lettered': set(),
            'no_lender': 498,
            'no_medium': 568,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1879',
        'file': 'nad-1879.json',
        'title': '54th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1879)',
        'venue': 'National Academy of Design, New York',
        'dates': '1879',
        'year': 1879,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1879',
        'source': 'Original catalogue: Catalogue of the Fifty-Fourth Annual Exhibition of the National Academy of Design (New York: E. Wells Sackett & Bro., 1879); Internet Archive item annualexhibition54nati — parsed from the catalogue itself',
        'notes': (
         'The 54th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Fifty-Fourth Annual Exhibition (New York: E. Wells '
         'Sackett & Bro., 1879), read from the Internet Archive scan (item '
         'annualexhibition54nati) — and they stand as the catalogue prints them, '
         'in the catalogue’s own numbered order under its 7 sections: CENTRAL '
         'GALLERY. (nos. 1–128), NORTH ROOM. (nos. 129–220), EAST ROOM. (nos. '
         '221–308), SOUTH ROOM. (nos. 309–399), WEST ROOM. (nos. 400–479), '
         'NORTH-WEST ROOM. (nos. 480–534), SCULPTURE ROOM. (nos. 535–615). Of the '
         '610 works here, 91 carry the owner’s name as the catalogue prints it, '
         'carried in these records as the lender, 332 carry a price as printed in '
         'the catalogue’s OWNER OR PRICE column, carried in the record’s note, and '
         '2 are marked “For Sale,” there. The catalogue prints no medium and no '
         'dimensions. The catalogue prints no illustrations. Nos. 75–79 have no '
         'records of their own: entry no. 74 is the catalogue’s own range entry, '
         '“74 to 79”, covering six Grand Manan studies by J. G. Brown, and it '
         'stands as the single record no. 74. The parse read the catalogue’s pages '
         'by image OCR and cross-checked every catalogue number against the scan’s '
         'text layer; where the two readings disagree, the record is flagged and '
         'both readings are preserved in the parse’s audit file.'),
        'expect': {
            'total': 610,
            'sections': {'CENTRAL GALLERY.': 123, 'NORTH ROOM.': 92, 'EAST ROOM.': 88, 'SOUTH ROOM.': 91, 'WEST ROOM.': 80, 'NORTH-WEST ROOM.': 55, 'SCULPTURE ROOM.': 81},
            'plain_range': (1, 615),
            'absent_numbers': [75, 76, 77, 78, 79],
            'lettered': set(),
            'no_lender': 519,
            'no_medium': 610,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1880',
        'file': 'nad-1880.json',
        'title': '55th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1880)',
        'venue': 'National Academy of Design, New York',
        'dates': '1880',
        'year': 1880,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1880',
        'source': 'Original catalogue: Catalogue of the Fifty-Fifth Annual Exhibition of the National Academy of Design (New York, 1880); Internet Archive item annualexhibition5559nati (bound volume holding the 1880–1884 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 55th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Fifty-Fifth Annual Exhibition (New York, 1880), read '
         'from the Internet Archive scan (item annualexhibition5559nati) — and '
         'they stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 7 sections: CENTRAL GALLERY. (nos. 1–143), NORTH ROOM. '
         '(nos. 144–238), EAST ROOM. (nos. 239–334), SOUTH ROOM. (nos. 335–462), '
         'WEST ROOM. (nos. 463–553), NORTH-WEST ROOM. (nos. 554–625), DRAWING AND '
         'SCULPTURE ROOM. (nos. 626–740). Of the 740 works here, 82 carry the '
         'owner’s name as the catalogue prints it, carried in these records as the '
         'lender, 532 carry a price as printed in the catalogue’s OWNER OR PRICE '
         'column, carried in the record’s note, and 1 is marked “For Sale” there. '
         'The catalogue prints no medium and no dimensions. The catalogue prints '
         'no illustrations. Three entries the raw parse had absorbed into their '
         'neighbours (nos. 160, 638 and 669) were restored from the page images. '
         'The parse read the catalogue’s pages by image OCR and cross-checked '
         'every catalogue number against the scan’s text layer; where the two '
         'readings disagree, the record is flagged and both readings are preserved '
         'in the parse’s audit file.'),
        'expect': {
            'total': 740,
            'sections': {'CENTRAL GALLERY.': 143, 'NORTH ROOM.': 95, 'EAST ROOM.': 96, 'SOUTH ROOM.': 128, 'WEST ROOM.': 91, 'NORTH-WEST ROOM.': 72, 'DRAWING AND SCULPTURE ROOM.': 115},
            'plain_range': (1, 740),
            'lettered': set(),
            'no_lender': 658,
            'no_medium': 740,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1881',
        'file': 'nad-1881.json',
        'title': '56th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1881)',
        'venue': 'National Academy of Design, New York',
        'dates': '1881',
        'year': 1881,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1881',
        'source': 'Original catalogue: Catalogue of the Fifty-Sixth Annual Exhibition of the National Academy of Design (New York, 1881); Internet Archive item annualexhibition5559nati (bound volume holding the 1880–1884 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 56th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Fifty-Sixth Annual Exhibition (New York, 1881), read '
         'from the Internet Archive scan (item annualexhibition5559nati) — and '
         'they stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 7 sections: CORRIDOR. (nos. 1–125), NORTH GALLERY. (nos. '
         '126–271), EAST GALLERY. (nos. 272–381), SOUTH GALLERY. (nos. 382–499), '
         'WEST GALLERY. (nos. 500–610), NORTH-WEST GALLERY. (nos. 611–668), '
         'PARLORS. (nos. 669–752). Of the 752 works here, 72 carry the owner’s '
         'name as the catalogue prints it, carried in these records as the lender, '
         'and 601 carry a price as printed in the catalogue’s OWNER OR PRICE '
         'column, carried in the record’s note. The catalogue prints no medium and '
         'no dimensions. The catalogue prints no illustrations. Entries the raw '
         'parse had absorbed into their neighbours were restored from the page '
         'images and are flagged in their records. The parse read the catalogue’s '
         'pages by image OCR and cross-checked every catalogue number against the '
         'scan’s text layer; where the two readings disagree, the record is '
         'flagged and both readings are preserved in the parse’s audit file.'),
        'expect': {
            'total': 752,
            'sections': {'CORRIDOR.': 125, 'NORTH GALLERY.': 146, 'EAST GALLERY.': 110, 'SOUTH GALLERY.': 118, 'WEST GALLERY.': 111, 'NORTH-WEST GALLERY.': 58, 'PARLORS.': 84},
            'plain_range': (1, 752),
            'lettered': set(),
            'no_lender': 680,
            'no_medium': 752,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1882',
        'file': 'nad-1882.json',
        'title': '57th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1882)',
        'venue': 'National Academy of Design, New York',
        'dates': '1882',
        'year': 1882,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1882',
        'source': 'Original catalogue: Catalogue of the Fifty-Seventh Annual Exhibition of the National Academy of Design (New York, 1882); Internet Archive item annualexhibition5559nati (bound volume holding the 1880–1884 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 57th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Fifty-Seventh Annual Exhibition (New York, 1882), read '
         'from the Internet Archive scan (item annualexhibition5559nati) — and '
         'they stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 7 sections: NORTH GALLERY. (nos. 1–135), EAST GALLERY. '
         '(nos. 136–260), SOUTH GALLERY. (nos. 261–416), WEST GALLERY. (nos. '
         '417–499), NORTH-WEST GALLERY. (nos. 500–579), CORRIDOR. (nos. 580–705), '
         'LIBRARY. (nos. 706–839). Of the 839 works here, 62 carry the owner’s '
         'name as the catalogue prints it, carried in these records as the lender, '
         'and 690 carry a price as printed in the catalogue’s OWNER OR PRICE '
         'column, carried in the record’s note. The catalogue prints no medium and '
         'no dimensions. The catalogue prints no illustrations. The parse read the '
         'catalogue’s pages by image OCR and cross-checked every catalogue number '
         'against the scan’s text layer; where the two readings disagree, the '
         'record is flagged and both readings are preserved in the parse’s audit '
         'file.'),
        'expect': {
            'total': 839,
            'sections': {'NORTH GALLERY.': 135, 'EAST GALLERY.': 125, 'SOUTH GALLERY.': 156, 'WEST GALLERY.': 83, 'NORTH-WEST GALLERY.': 80, 'CORRIDOR.': 126, 'LIBRARY.': 134},
            'plain_range': (1, 839),
            'lettered': set(),
            'no_lender': 777,
            'no_medium': 839,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1883',
        'file': 'nad-1883.json',
        'title': '58th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1883)',
        'venue': 'National Academy of Design, New York',
        'dates': '1883',
        'year': 1883,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1883',
        'source': 'Original catalogue: Catalogue of the Fifty-Eighth Annual Exhibition of the National Academy of Design (New York, 1883); Internet Archive item annualexhibition5559nati (bound volume holding the 1880–1884 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 58th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Fifty-Eighth Annual Exhibition (New York, 1883), read '
         'from the Internet Archive scan (item annualexhibition5559nati) — and '
         'they stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 7 sections: NORTH GALLERY. (nos. 1–125), EAST GALLERY. '
         '(nos. 126–217), SOUTH GALLERY. (nos. 218–387), WEST GALLERY. (nos. '
         '388–446), NORTH-WEST GALLERY. (nos. 447–527), CORRIDOR. (nos. 528–634), '
         'LIBRARY. (nos. 635–746). Of the 746 works here, 40 carry the owner’s '
         'name as the catalogue prints it, carried in these records as the lender, '
         'and 646 carry a price as printed in the catalogue’s OWNER OR PRICE '
         'column, carried in the record’s note. The catalogue prints no medium and '
         'no dimensions. The catalogue prints no illustrations. The parse read the '
         'catalogue’s pages by image OCR and cross-checked every catalogue number '
         'against the scan’s text layer; where the two readings disagree, the '
         'record is flagged and both readings are preserved in the parse’s audit '
         'file.'),
        'expect': {
            'total': 746,
            'sections': {'NORTH GALLERY.': 125, 'EAST GALLERY.': 92, 'SOUTH GALLERY.': 170, 'WEST GALLERY.': 59, 'NORTH-WEST GALLERY.': 81, 'CORRIDOR.': 107, 'LIBRARY.': 112},
            'plain_range': (1, 746),
            'lettered': set(),
            'no_lender': 706,
            'no_medium': 746,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1884',
        'file': 'nad-1884.json',
        'title': '59th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1884)',
        'venue': 'National Academy of Design, New York',
        'dates': '1884',
        'year': 1884,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1884',
        'source': 'Original catalogue: Catalogue of the Fifty-Ninth Annual Exhibition of the National Academy of Design (New York, 1884); Internet Archive item annualexhibition5559nati (bound volume holding the 1880–1884 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 59th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Fifty-Ninth Annual Exhibition (New York, 1884), read '
         'from the Internet Archive scan (item annualexhibition5559nati) — and '
         'they stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 6 sections: NORTH GALLERY. (nos. 1–110), EAST GALLERY. '
         '(nos. 111–202), SOUTH GALLERY. (nos. 203–395), WEST GALLERY. (nos. '
         '396–470), NORTH-WEST GALLERY. (nos. 471–534), CORRIDOR. (nos. 535–709). '
         'Of the 709 works here, 65 carry the owner’s name as the catalogue prints '
         'it, carried in these records as the lender, and 583 carry a price as '
         'printed in the catalogue’s OWNER OR PRICE column, carried in the '
         'record’s note. The catalogue prints no medium and no dimensions. The '
         'catalogue prints no illustrations. The printed cover is this catalogue’s '
         'only title page; there is no separate letterpress title page. The parse '
         'read the catalogue’s pages by image OCR and cross-checked every '
         'catalogue number against the scan’s text layer; where the two readings '
         'disagree, the record is flagged and both readings are preserved in the '
         'parse’s audit file.'),
        'expect': {
            'total': 709,
            'sections': {'NORTH GALLERY.': 110, 'EAST GALLERY.': 92, 'SOUTH GALLERY.': 193, 'WEST GALLERY.': 75, 'NORTH-WEST GALLERY.': 64, 'CORRIDOR.': 175},
            'plain_range': (1, 709),
            'lettered': set(),
            'no_lender': 644,
            'no_medium': 709,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1885',
        'file': 'nad-1885.json',
        'title': '60th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1885)',
        'venue': 'National Academy of Design, New York',
        'dates': '1885',
        'year': 1885,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1885',
        'source': 'Original catalogue: Catalogue of the Sixtieth Annual Exhibition of the National Academy of Design (New York, 1885); Internet Archive item annualexhibition6061nati (bound volume holding the 1885 and 1886 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 60th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Sixtieth Annual Exhibition (New York, 1885), read from '
         'the Internet Archive scan (item annualexhibition6061nati) — and they '
         'stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 6 sections: CORRIDOR. (nos. 1–114), NORTH GALLERY. (nos. '
         '115–237), EAST GALLERY. (nos. 238–358), SOUTH GALLERY. (nos. 359–501), '
         'WEST GALLERY. (nos. 502–581), NORTH-WEST GALLERY. (nos. 582–665). Of the '
         '665 works here, 35 carry the owner’s name as the catalogue prints it, '
         'carried in these records as the lender, and 576 carry a price as printed '
         'in the catalogue’s OWNER OR PRICE column, carried in the record’s note. '
         'The catalogue prints no medium and no dimensions. The catalogue prints '
         'no illustrations. The parse read the catalogue’s pages by image OCR and '
         'cross-checked every catalogue number against the scan’s text layer; '
         'where the two readings disagree, the record is flagged and both readings '
         'are preserved in the parse’s audit file.'),
        'expect': {
            'total': 665,
            'sections': {'CORRIDOR.': 114, 'NORTH GALLERY.': 123, 'EAST GALLERY.': 121, 'SOUTH GALLERY.': 143, 'WEST GALLERY.': 80, 'NORTH-WEST GALLERY.': 84},
            'plain_range': (1, 665),
            'lettered': set(),
            'no_lender': 630,
            'no_medium': 665,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1886',
        'file': 'nad-1886.json',
        'title': '61st Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1886)',
        'venue': 'National Academy of Design, New York',
        'dates': '1886',
        'year': 1886,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1886',
        'source': 'Original catalogue: Catalogue of the Sixty-First Annual Exhibition of the National Academy of Design (New York: John C. Rankin, Jr., 1886); Internet Archive item annualexhibition6061nati (bound volume holding the 1885 and 1886 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 61st annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Sixty-First Annual Exhibition (New York: John C. '
         'Rankin, Jr., 1886), read from the Internet Archive scan (item '
         'annualexhibition6061nati) — and they stand as the catalogue prints them, '
         'in the catalogue’s own numbered order under its 6 sections: CORRIDOR. '
         '(nos. 1–165), NORTH GALLERY. (nos. 166–312), EAST GALLERY. (nos. '
         '313–467), SOUTH GALLERY. (nos. 468–615), WEST GALLERY. (nos. 616–735), '
         'NORTH-WEST GALLERY. (nos. 736–843). Of the 843 works here, 60 carry the '
         'owner’s name as the catalogue prints it, carried in these records as the '
         'lender, and 711 carry a price as printed in the catalogue’s OWNER OR '
         'PRICE column, carried in the record’s note. The catalogue prints no '
         'medium and no dimensions. The catalogue prints no illustrations. The '
         'cover prints the exhibition dates, April 5th to May 15th, 1886. The '
         'parse read the catalogue’s pages by image OCR and cross-checked every '
         'catalogue number against the scan’s text layer; where the two readings '
         'disagree, the record is flagged and both readings are preserved in the '
         'parse’s audit file.'),
        'expect': {
            'total': 843,
            'sections': {'CORRIDOR.': 165, 'NORTH GALLERY.': 147, 'EAST GALLERY.': 155, 'SOUTH GALLERY.': 148, 'WEST GALLERY.': 120, 'NORTH-WEST GALLERY.': 108},
            'plain_range': (1, 843),
            'lettered': set(),
            'no_lender': 783,
            'no_medium': 843,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1887',
        'file': 'nad-1887.json',
        'title': '62nd Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1887)',
        'venue': 'National Academy of Design, New York',
        'dates': '1887',
        'year': 1887,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1887',
        'source': 'Original catalogue: National Academy Notes and Complete Catalogue, Sixty-second Spring Exhibition of the National Academy of Design, edited by Charles M. Kurtz (New York: Cassell & Co., Limited, 1887); Internet Archive item annualexhibition62nati — parsed from the catalogue itself',
        'notes': (
         'The 62nd annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'National Academy Notes and Complete Catalogue (New York: Cassell & Co., '
         'Limited, 1887), read from the Internet Archive scan (item '
         'annualexhibition62nati) — and they stand as the catalogue prints them, '
         'in the catalogue’s own numbered order under its 5 sections: THE '
         'CORRIDOR. (nos. 1–132), THE NORTH GALLERY. (nos. 133–204), THE EAST '
         'GALLERY. (nos. 205–286), THE SOUTH GALLERY. (nos. 287–411), THE WEST '
         'GALLERY. (nos. 412–503). Of the 503 works here, 37 carry the owner’s '
         'name as the catalogue prints it, carried in these records as the lender, '
         'and 427 carry a price as printed in the entry itself, carried in the '
         'record’s note. The catalogue prints no medium and no dimensions, except '
         'that the dimensions printed in the catalogue’s illustration captions are '
         'carried into the size of 59 records. The catalogue is illustrated: 62 of '
         'its plates are reproduced here, each cropped from the catalogue’s own '
         'pages and attached to the record its caption names — the catalogue is '
         'the evidence, so no external identity matching is involved. This is not '
         'the Academy’s letterpress catalogue alone: it is Charles M. Kurtz’s '
         '“National Academy Notes and Complete Catalogue” (Cassell & Co.), which '
         'contains all the matter of the official catalogue with notes and '
         'illustrations added. The entries run as a list — title, then the price '
         'if for sale, then the artist — with no table and no owner-or-price '
         'column; 84 entries carry the prize star in the title as printed. The '
         'parse read the catalogue’s pages by image OCR and cross-checked every '
         'catalogue number against the scan’s text layer; where the two readings '
         'disagree, the record is flagged and both readings are preserved in the '
         'parse’s audit file.'),
        'expect': {
            'total': 503,
            'sections': {'THE CORRIDOR.': 132, 'THE NORTH GALLERY.': 72, 'THE EAST GALLERY.': 82, 'THE SOUTH GALLERY.': 125, 'THE WEST GALLERY.': 92},
            'plain_range': (1, 503),
            'lettered': set(),
            'no_lender': 466,
            'no_medium': 503,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1888',
        'file': 'nad-1888.json',
        'title': '63rd Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1888)',
        'venue': 'National Academy of Design, New York',
        'dates': '1888',
        'year': 1888,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1888',
        'source': 'Original catalogue: Catalogue of the Sixty-Third Annual Exhibition of the National Academy of Design (New York: John C. Rankin, Jr., 1888); Internet Archive item annualexhibition6364nati (bound volume holding the 1888 and 1889 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 63rd annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Sixty-Third Annual Exhibition (New York: John C. '
         'Rankin, Jr., 1888), read from the Internet Archive scan (item '
         'annualexhibition6364nati) — and they stand as the catalogue prints them, '
         'in the catalogue’s own numbered order under its 5 sections: CORRIDOR. '
         '(nos. 1–121), NORTH GALLERY. (nos. 122–234), EAST GALLERY. (nos. '
         '235–323), SOUTH GALLERY. (nos. 324–466), WEST GALLERY. (nos. 467–598). '
         'Of the 598 works here, 57 carry the owner’s name as the catalogue prints '
         'it, carried in these records as the lender, and 493 carry a price as '
         'printed in the catalogue’s OWNER OR PRICE column, carried in the '
         'record’s note. The catalogue prints no medium and no dimensions. The '
         'catalogue prints no illustrations. The prize device this year is a '
         'system of seven marks for the Clarke, Hallgarten and Dodge prizes, '
         'printed before the subject and explained in each marked record’s note; '
         '120 records carry one. No. 589’s number is misprinted “539” in the '
         'catalogue itself; the record stands in sequence, flagged. The parse read '
         'the catalogue’s pages by image OCR and cross-checked every catalogue '
         'number against the scan’s text layer; where the two readings disagree, '
         'the record is flagged and both readings are preserved in the parse’s '
         'audit file.'),
        'expect': {
            'total': 598,
            'sections': {'CORRIDOR.': 121, 'NORTH GALLERY.': 113, 'EAST GALLERY.': 89, 'SOUTH GALLERY.': 143, 'WEST GALLERY.': 132},
            'plain_range': (1, 598),
            'lettered': set(),
            'no_lender': 541,
            'no_medium': 598,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1889',
        'file': 'nad-1889.json',
        'title': '64th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1889)',
        'venue': 'National Academy of Design, New York',
        'dates': '1889',
        'year': 1889,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1889',
        'source': 'Original catalogue: Catalogue of the Sixty-Fourth Annual Exhibition of the National Academy of Design (New York: John C. Rankin, Jr., 1889); Internet Archive item annualexhibition6364nati (bound volume holding the 1888 and 1889 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 64th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Sixty-Fourth Annual Exhibition (New York: John C. '
         'Rankin, Jr., 1889), read from the Internet Archive scan (item '
         'annualexhibition6364nati) — and they stand as the catalogue prints them, '
         'in the catalogue’s own numbered order under its 5 sections: CORRIDOR. '
         '(nos. 1–135), NORTH GALLERY. (nos. 136–241), EAST GALLERY. (nos. '
         '242–307), SOUTH GALLERY. (nos. 308–436), WEST GALLERY. (nos. 437–547). '
         'Of the 547 works here, 49 carry the owner’s name as the catalogue prints '
         'it, carried in these records as the lender, and 432 carry a price as '
         'printed in the catalogue’s OWNER OR PRICE column, carried in the '
         'record’s note. The catalogue prints no medium and no dimensions. The '
         'catalogue prints no illustrations. The prize glyphs of 1888 give way to '
         'parenthesised prize letters — (C) Clarke, (H) Hallgarten, (D) Dodge — '
         'standing in the title as printed; 128 records carry one. The parse read '
         'the catalogue’s pages by image OCR and cross-checked every catalogue '
         'number against the scan’s text layer; where the two readings disagree, '
         'the record is flagged and both readings are preserved in the parse’s '
         'audit file.'),
        'expect': {
            'total': 547,
            'sections': {'CORRIDOR.': 135, 'NORTH GALLERY.': 106, 'EAST GALLERY.': 66, 'SOUTH GALLERY.': 129, 'WEST GALLERY.': 111},
            'plain_range': (1, 547),
            'lettered': set(),
            'no_lender': 498,
            'no_medium': 547,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1890',
        'file': 'nad-1890.json',
        'title': '65th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1890)',
        'venue': 'National Academy of Design, New York',
        'dates': '1890',
        'year': 1890,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1890',
        'source': 'Original catalogue: Catalogue of the Sixty-Fifth Annual Exhibition of the National Academy of Design (New York: John C. Rankin, Jr., 1890); Internet Archive item annualexhibition65nati — parsed from the catalogue itself',
        'notes': (
         'The 65th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Sixty-Fifth Annual Exhibition (New York: John C. '
         'Rankin, Jr., 1890), read from the Internet Archive scan (item '
         'annualexhibition65nati) — and they stand as the catalogue prints them, '
         'in the catalogue’s own numbered order under its 5 sections: CORRIDOR. '
         '(nos. 1–165), NORTH GALLERY. (nos. 166–277), EAST GALLERY. (nos. '
         '278–389), SOUTH GALLERY. (nos. 390–537), WEST GALLERY. (nos. 538–671). '
         'Of the 671 works here, 38 carry the owner’s name as the catalogue prints '
         'it, carried in these records as the lender, and 556 carry a price as '
         'printed in the catalogue’s OWNER OR PRICE column, carried in the '
         'record’s note. The catalogue prints no medium and no dimensions. The '
         'catalogue prints no illustrations. The parenthesised prize letters of '
         '1889 continue; 102 records carry one. The parse read the catalogue’s '
         'pages by image OCR and cross-checked every catalogue number against the '
         'scan’s text layer; where the two readings disagree, the record is '
         'flagged and both readings are preserved in the parse’s audit file.'),
        'expect': {
            'total': 671,
            'sections': {'CORRIDOR.': 165, 'NORTH GALLERY.': 112, 'EAST GALLERY.': 112, 'SOUTH GALLERY.': 148, 'WEST GALLERY.': 134},
            'plain_range': (1, 671),
            'lettered': set(),
            'no_lender': 633,
            'no_medium': 671,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1894',
        'file': 'nad-1894.json',
        'title': '69th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1894)',
        'venue': 'National Academy of Design, New York',
        'dates': '1894',
        'year': 1894,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1894',
        'source': 'Original catalogue: Catalogue of the Sixty-Ninth Annual Exhibition of the National Academy of Design (New York, 1894); Internet Archive item annualexhibition69nati — parsed from the catalogue itself',
        'notes': (
         'The 69th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Sixty-Ninth Annual Exhibition (New York, 1894), read '
         'from the Internet Archive scan (item annualexhibition69nati) — and they '
         'stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 5 sections: Corridor. (nos. 1–69), North Gallery. (nos. '
         '70–143), East Gallery. (nos. 144–197), South Gallery. (nos. 198–337), '
         'West Gallery. (nos. 338–413). Of the 413 works here, 23 carry the '
         'owner’s name as the catalogue prints it, carried in these records as the '
         'lender, and 356 carry a price as printed in the catalogue entry, carried '
         'in the record’s note. The catalogue prints no medium and no dimensions, '
         'except that the dimensions printed in the catalogue’s illustration '
         'captions are carried into the size of 64 records. The catalogue is '
         'illustrated: 64 of its plates are reproduced here, each cropped from the '
         'catalogue’s own pages and attached to the record its caption names — the '
         'catalogue is the evidence, so no external identity matching is involved. '
         'Prize marks stand before the subject as printed and are explained in the '
         'records’ notes. The parse read the catalogue’s pages by image OCR and '
         'cross-checked every catalogue number against the scan’s text layer; '
         'where the two readings disagree, the record is flagged and both readings '
         'are preserved in the parse’s audit file.'),
        'expect': {
            'total': 413,
            'sections': {'Corridor.': 69, 'North Gallery.': 74, 'East Gallery.': 54, 'South Gallery.': 140, 'West Gallery.': 76},
            'plain_range': (1, 413),
            'lettered': set(),
            'no_lender': 390,
            'no_medium': 413,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1895',
        'file': 'nad-1895.json',
        'title': '70th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1895)',
        'venue': 'National Academy of Design, New York',
        'dates': '1895',
        'year': 1895,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1895',
        'source': 'Original catalogue: Catalogue of the Seventieth Annual Exhibition of the National Academy of Design (New York: The Knickerbocker Press, 1895); Internet Archive item annualexhibition70nati — parsed from the catalogue itself',
        'notes': (
         'The 70th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Seventieth Annual Exhibition (New York: The '
         'Knickerbocker Press, 1895), read from the Internet Archive scan (item '
         'annualexhibition70nati) — and they stand as the catalogue prints them, '
         'in the catalogue’s own numbered order under its 5 sections: Corridor. '
         '(nos. 1–90), North Gallery. (nos. 91–169), East Gallery. (nos. 170–270), '
         'South Gallery. (nos. 271–377), West Gallery. (nos. 378–473). Of the 473 '
         'works here, 35 carry the owner’s name as the catalogue prints it, '
         'carried in these records as the lender, and 387 carry a price as printed '
         'in the catalogue entry, carried in the record’s note. The catalogue '
         'prints no medium and no dimensions, except that the dimensions printed '
         'in the catalogue’s illustration captions are carried into the size of 64 '
         'records. The catalogue is illustrated: 64 of its plates are reproduced '
         'here, each cropped from the catalogue’s own pages and attached to the '
         'record its caption names — the catalogue is the evidence, so no external '
         'identity matching is involved. 98 records carry a prize mark, standing '
         'before the subject as printed. The parse read the catalogue’s pages by '
         'image OCR and cross-checked every catalogue number against the scan’s '
         'text layer; where the two readings disagree, the record is flagged and '
         'both readings are preserved in the parse’s audit file.'),
        'expect': {
            'total': 473,
            'sections': {'Corridor.': 90, 'North Gallery.': 79, 'East Gallery.': 101, 'South Gallery.': 107, 'West Gallery.': 96},
            'plain_range': (1, 473),
            'lettered': set(),
            'no_lender': 438,
            'no_medium': 473,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1896',
        'file': 'nad-1896.json',
        'title': '71st Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1896)',
        'venue': 'National Academy of Design, New York',
        'dates': '1896',
        'year': 1896,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1896',
        'source': 'Original catalogue: Catalogue of the Seventy-First Annual Exhibition of the National Academy of Design (New York, 1896); Internet Archive item annualexhibition8182nati — parsed from the catalogue itself',
        'notes': (
         'The 71st annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Seventy-First Annual Exhibition (New York, 1896), read '
         'from the Internet Archive scan (item annualexhibition8182nati) — and '
         'they stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 6 sections: Along the Staircase. (nos. 1–6), Corridor. '
         '(nos. 7–79), North Gallery. (nos. 80–150), East Gallery. (nos. 151–226), '
         'South Gallery. (nos. 227–334), West Gallery. (nos. 335–408). Of the 409 '
         'works here, 23 carry the owner’s name as the catalogue prints it, '
         'carried in these records as the lender, and 339 carry a price as printed '
         'in the catalogue entry, carried in the record’s note. The catalogue '
         'prints no medium and no dimensions, except that the dimensions printed '
         'in the catalogue’s illustration captions are carried into the size of 60 '
         'records. The catalogue is illustrated: 62 of its plates are reproduced '
         'here, each cropped from the catalogue’s own pages and attached to the '
         'record its caption names — the catalogue is the evidence, so no external '
         'identity matching is involved. 72 records carry a prize mark. No. 259 '
         'does not exist: the printed catalogue itself skips it (258 is followed '
         'by 260, verified on the page image), and no record has been fabricated '
         'for it. The lettered sub-numbers 32a and 36a stand as printed. The '
         'Internet Archive item is named for the 81st–82nd exhibitions, but the '
         'file holds the 71st (1896) catalogue only; the catalogue’s own title '
         'page governs. The parse read the catalogue’s pages by image OCR and '
         'cross-checked every catalogue number against the scan’s text layer; '
         'where the two readings disagree, the record is flagged and both readings '
         'are preserved in the parse’s audit file.'),
        'expect': {
            'total': 409,
            'sections': {'Along the Staircase.': 6, 'Corridor.': 75, 'North Gallery.': 71, 'East Gallery.': 76, 'South Gallery.': 107, 'West Gallery.': 74},
            'plain_range': (1, 408),
            'absent_numbers': [259],
            'lettered': {'32a', '36a'},
            'no_lender': 386,
            'no_medium': 409,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1900',
        'file': 'nad-1900.json',
        'title': '75th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1900)',
        'venue': 'National Academy of Design, New York',
        'dates': '1900',
        'year': 1900,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1900',
        'source': 'Original catalogue: Catalogue of the Seventy-Fifth Annual Exhibition of the National Academy of Design (New York, 1900); Internet Archive item annualexhibition7576nati (bound volume holding the 1900 and 1901 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 75th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Seventy-Fifth Annual Exhibition (New York, 1900), read '
         'from the Internet Archive scan (item annualexhibition7576nati) — and '
         'they stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 5 sections: Vanderbilt Gallery. (nos. 1–120), South '
         'Gallery. (nos. 121–235), Middle Gallery. (nos. 236–273), East Gallery. '
         '(nos. 274–298), Statuary and Miniatures. (nos. 299–314). Of the 315 '
         'works here, 22 carry the owner’s name as the catalogue prints it, '
         'carried in these records as the lender. The catalogue prints no prices. '
         'The catalogue prints no medium and no dimensions. The catalogue is '
         'illustrated: 46 of its plates are reproduced here, each cropped from the '
         'catalogue’s own pages and attached to the record its caption names — the '
         'catalogue is the evidence, so no external identity matching is involved. '
         'The lettered sub-number 60a stands as printed. The catalogue’s printed '
         'Index to Illustrations lists 46 works, and exactly 46 plates are '
         'printed. The parse read the catalogue’s pages by image OCR and '
         'cross-checked every catalogue number against the scan’s text layer; '
         'where the two readings disagree, the record is flagged and both readings '
         'are preserved in the parse’s audit file.'),
        'expect': {
            'total': 315,
            'sections': {'Vanderbilt Gallery.': 121, 'South Gallery.': 115, 'Middle Gallery.': 38, 'East Gallery.': 25, 'Statuary and Miniatures.': 16},
            'plain_range': (1, 314),
            'lettered': {'60a'},
            'no_lender': 293,
            'no_medium': 315,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1901',
        'file': 'nad-1901.json',
        'title': '76th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1901)',
        'venue': 'National Academy of Design, New York',
        'dates': '1901',
        'year': 1901,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1901',
        'source': 'Original catalogue: Catalogue of the Seventy-Sixth Annual Exhibition of the National Academy of Design (New York, 1901); Internet Archive item annualexhibition7576nati (bound volume holding the 1900 and 1901 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 76th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Seventy-Sixth Annual Exhibition (New York, 1901), read '
         'from the Internet Archive scan (item annualexhibition7576nati) — and '
         'they stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 6 sections: South Gallery. (nos. 1–82), Middle Gallery. '
         '(nos. 83–101), East Gallery. (nos. 102–140), West Gallery. (nos. '
         '141–184), Vanderbilt Gallery. (nos. 185–272), Sculpture. (nos. 273–285). '
         'Of the 286 works here, 23 carry the owner’s name as the catalogue prints '
         'it, carried in these records as the lender. The catalogue prints no '
         'prices. The catalogue prints no medium and no dimensions. The catalogue '
         'is illustrated: 45 of its plates are reproduced here, each cropped from '
         'the catalogue’s own pages and attached to the record its caption names — '
         'the catalogue is the evidence, so no external identity matching is '
         'involved. The lettered sub-number 55A stands as printed. The printed '
         'Index to Illustrations lists 45 works, and exactly 45 plates are '
         'printed. The parse read the catalogue’s pages by image OCR and '
         'cross-checked every catalogue number against the scan’s text layer; '
         'where the two readings disagree, the record is flagged and both readings '
         'are preserved in the parse’s audit file.'),
        'expect': {
            'total': 286,
            'sections': {'South Gallery.': 83, 'Middle Gallery.': 19, 'East Gallery.': 39, 'West Gallery.': 44, 'Vanderbilt Gallery.': 88, 'Sculpture.': 13},
            'plain_range': (1, 285),
            'lettered': {'55A'},
            'no_lender': 263,
            'no_medium': 286,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1902',
        'file': 'nad-1902.json',
        'title': '77th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1902)',
        'venue': 'National Academy of Design, New York',
        'dates': '1902',
        'year': 1902,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1902',
        'source': 'Original catalogue: Catalogue of the Seventy-Seventh Annual Exhibition of the National Academy of Design (New York, 1902); Internet Archive item annualexhibition7778nati (bound volume holding the 1902 and 1903 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 77th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Seventy-Seventh Annual Exhibition (New York, 1902), '
         'read from the Internet Archive scan (item annualexhibition7778nati) — '
         'and they stand as the catalogue prints them, in the catalogue’s own '
         'numbered order under its 6 sections: South Gallery. (nos. 1–104), Middle '
         'Gallery. (nos. 105–156), East Gallery. (nos. 157–207), West Gallery. '
         '(nos. 208–260), Vanderbilt Gallery. (nos. 261–389), Sculpture. (nos. '
         '390–405). Of the 405 works here, 26 carry the owner’s name as the '
         'catalogue prints it, carried in these records as the lender. The '
         'catalogue prints no prices. The catalogue prints no medium and no '
         'dimensions. The catalogue is illustrated: 30 of its plates are '
         'reproduced here, each cropped from the catalogue’s own pages and '
         'attached to the record its caption names — the catalogue is the '
         'evidence, so no external identity matching is involved. The parse read '
         'the catalogue’s pages by image OCR and cross-checked every catalogue '
         'number against the scan’s text layer; where the two readings disagree, '
         'the record is flagged and both readings are preserved in the parse’s '
         'audit file.'),
        'expect': {
            'total': 405,
            'sections': {'South Gallery.': 104, 'Middle Gallery.': 52, 'East Gallery.': 51, 'West Gallery.': 53, 'Vanderbilt Gallery.': 129, 'Sculpture.': 16},
            'plain_range': (1, 405),
            'lettered': set(),
            'no_lender': 379,
            'no_medium': 405,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1903',
        'file': 'nad-1903.json',
        'title': '78th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1903)',
        'venue': 'National Academy of Design, New York',
        'dates': '1903',
        'year': 1903,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1903',
        'source': 'Original catalogue: Catalogue of the Seventy-Eighth Annual Exhibition of the National Academy of Design (New York, 1903); Internet Archive item annualexhibition7778nati (bound volume holding the 1902 and 1903 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 78th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Seventy-Eighth Annual Exhibition (New York, 1903), read '
         'from the Internet Archive scan (item annualexhibition7778nati) — and '
         'they stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 6 sections: South Gallery. (nos. 1–113), Middle Gallery. '
         '(nos. 114–170), East Gallery. (nos. 171–217), West Gallery. (nos. '
         '218–264), Vanderbilt Gallery. (nos. 265–393), Sculpture. (nos. 394–398). '
         'Of the 398 works here, 29 carry the owner’s name as the catalogue prints '
         'it, carried in these records as the lender. The catalogue prints no '
         'prices. The catalogue prints no medium and no dimensions. The catalogue '
         'is illustrated: 28 of its plates are reproduced here, each cropped from '
         'the catalogue’s own pages and attached to the record its caption names — '
         'the catalogue is the evidence, so no external identity matching is '
         'involved. Nos. 169 and 276 are printed with no title at all; their '
         'records carry none. The parse read the catalogue’s pages by image OCR '
         'and cross-checked every catalogue number against the scan’s text layer; '
         'where the two readings disagree, the record is flagged and both readings '
         'are preserved in the parse’s audit file.'),
        'expect': {
            'total': 398,
            'sections': {'South Gallery.': 113, 'Middle Gallery.': 57, 'East Gallery.': 47, 'West Gallery.': 47, 'Vanderbilt Gallery.': 129, 'Sculpture.': 5},
            'plain_range': (1, 398),
            'lettered': set(),
            'no_lender': 369,
            'no_medium': 398,
            'no_title': 2,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1904',
        'file': 'nad-1904.json',
        'title': '79th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1904)',
        'venue': 'National Academy of Design, New York',
        'dates': '1904',
        'year': 1904,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1904',
        'source': 'Original catalogue: Catalogue of the Seventy-Ninth Annual Exhibition of the National Academy of Design (New York: The Knickerbocker Press, 1904); Internet Archive item annualexhibition7980nati (bound volume also holding the 1905 catalogue) — parsed from the catalogue itself',
        'notes': (
         'The 79th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Seventy-Ninth Annual Exhibition (New York: The '
         'Knickerbocker Press, 1904), read from the Internet Archive scan (item '
         'annualexhibition7980nati) — and they stand as the catalogue prints them, '
         'in the catalogue’s own numbered order under its 6 sections: South '
         'Gallery. (nos. 1–101), Middle Gallery. (nos. 102–141), East Gallery. '
         '(nos. 142–187), West Gallery. (nos. 188–244), Vanderbilt Gallery. (nos. '
         '245–348), Sculpture. (nos. 349–351). Of the 354 works here, 32 carry the '
         'owner’s name as the catalogue prints it, carried in these records as the '
         'lender. The catalogue prints no prices. The catalogue prints no medium '
         'and no dimensions. The catalogue is illustrated: 23 of its plates are '
         'reproduced here, each cropped from the catalogue’s own pages and '
         'attached to the record its caption names — the catalogue is the '
         'evidence, so no external identity matching is involved. Nos. 224, 265 '
         'and 293 are printed with no title at all; their records carry none. The '
         'lettered sub-numbers 263a, 263b and 263c stand as printed. One plate — '
         'captioned “NO. 2. THE LETTER. BY ARTHUR M. HAZARD.” — matches neither '
         'no. 2 nor Hazard’s only other entry, and is archived unattached rather '
         'than forced onto a record; six works the printed Index to Illustrations '
         'lists (nos. 31, 51, 75, 85, 89 and 183) have no plate printed anywhere '
         'in the catalogue, and their records carry no image. The parse read the '
         'catalogue’s pages by image OCR and cross-checked every catalogue number '
         'against the scan’s text layer; where the two readings disagree, the '
         'record is flagged and both readings are preserved in the parse’s audit '
         'file.'),
        'expect': {
            'total': 354,
            'sections': {'South Gallery.': 101, 'Middle Gallery.': 40, 'East Gallery.': 46, 'West Gallery.': 57, 'Vanderbilt Gallery.': 107, 'Sculpture.': 3},
            'plain_range': (1, 351),
            'lettered': {'263c', '263b', '263a'},
            'no_lender': 322,
            'no_medium': 354,
            'no_title': 3,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1906',
        'file': 'nad-1906.json',
        'title': '81st Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1906)',
        'venue': 'National Academy of Design, New York',
        'dates': '1906',
        'year': 1906,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1906',
        'source': 'Original catalogue: Catalogue of the Eighty-First Annual Exhibition of the National Academy of Design (New York, 1906); Internet Archive item annualexhibition71nati (bound volume holding the 1906 and 1907 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 81st annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Eighty-First Annual Exhibition (New York, 1906), read '
         'from the Internet Archive scan (item annualexhibition71nati) — and they '
         'stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 6 sections: South Gallery. (nos. 1–108), Centre Gallery. '
         '(nos. 109–137), East Gallery. (nos. 138–171), West Gallery. (nos. '
         '172–224), Vanderbilt Gallery. (nos. 225–340), Sculpture. (nos. 341–350). '
         'Of the 350 works here, 29 carry the owner’s name as the catalogue prints '
         'it, carried in these records as the lender. The catalogue prints no '
         'prices. The catalogue prints no medium and no dimensions. The catalogue '
         'is illustrated: 17 of its plates are reproduced here, each cropped from '
         'the catalogue’s own pages and attached to the record its caption names — '
         'the catalogue is the evidence, so no external identity matching is '
         'involved. The Internet Archive item is named for the 71st exhibition, '
         'but the volume holds the 81st (1906) and 82nd (1907) catalogues; only '
         'the 1906 catalogue is parsed here. The parse read the catalogue’s pages '
         'by image OCR and cross-checked every catalogue number against the scan’s '
         'text layer; where the two readings disagree, the record is flagged and '
         'both readings are preserved in the parse’s audit file.'),
        'expect': {
            'total': 350,
            'sections': {'South Gallery.': 108, 'Centre Gallery.': 29, 'East Gallery.': 34, 'West Gallery.': 53, 'Vanderbilt Gallery.': 116, 'Sculpture.': 10},
            'plain_range': (1, 350),
            'lettered': set(),
            'no_lender': 321,
            'no_medium': 350,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1907',
        'file': 'nad-1907.json',
        'title': '82nd Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1907)',
        'venue': 'National Academy of Design, New York',
        'dates': '1907',
        'year': 1907,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1907',
        'source': 'Original catalogue: Catalogue of the Eighty-Second Annual Exhibition of the National Academy of Design (New York, 1907); Internet Archive item annualexhibition71nati (bound volume holding the 1906 and 1907 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 82nd annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Eighty-Second Annual Exhibition (New York, 1907), read '
         'from the Internet Archive scan (item annualexhibition71nati) — and they '
         'stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 7 sections: South Gallery. (nos. 1–94), Centre Gallery. '
         '(nos. 95–116), East Gallery. (nos. 117–164), West Gallery. (nos. '
         '165–213), Vanderbilt Gallery. (nos. 214–345), Academy Room. (nos. '
         '346–378), Sculpture (nos. 379–429). Of the 429 works here, 39 carry the '
         'owner’s name as the catalogue prints it, carried in these records as the '
         'lender. The catalogue prints no prices. The catalogue prints no medium '
         'and no dimensions. The catalogue is illustrated: 16 of its plates are '
         'reproduced here, each cropped from the catalogue’s own pages and '
         'attached to the record its caption names — the catalogue is the '
         'evidence, so no external identity matching is involved. This scan has no '
         'title page — the front-matter foliation is unbroken, so the catalogue '
         'proper is complete and nothing is missing from it. The Internet Archive '
         'item is named for the 71st exhibition, but the volume holds the 81st '
         '(1906) and 82nd (1907) catalogues; only the 1907 catalogue is parsed '
         'here. The parse read the catalogue’s pages by image OCR and '
         'cross-checked every catalogue number against the scan’s text layer; '
         'where the two readings disagree, the record is flagged and both readings '
         'are preserved in the parse’s audit file.'),
        'expect': {
            'total': 429,
            'sections': {'South Gallery.': 94, 'Centre Gallery.': 22, 'East Gallery.': 48, 'West Gallery.': 49, 'Vanderbilt Gallery.': 132, 'Academy Room.': 33, 'Sculpture': 51},
            'plain_range': (1, 429),
            'lettered': set(),
            'no_lender': 390,
            'no_medium': 429,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1908',
        'file': 'nad-1908.json',
        'title': '83rd Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1908)',
        'venue': 'National Academy of Design, New York',
        'dates': '1908',
        'year': 1908,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1908',
        'source': 'Original catalogue: Catalogue of the Eighty-Third Annual Exhibition of the National Academy of Design (New York, 1908); Internet Archive item annualexhibition8384nati (bound volume holding the 1908 and 1909 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 83rd annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Eighty-Third Annual Exhibition (New York, 1908), read '
         'from the Internet Archive scan (item annualexhibition8384nati) — and '
         'they stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 4 sections: South Gallery. (nos. 1–109), Centre Gallery. '
         '(nos. 110–208), Vanderbilt Gallery. (nos. 209–345), Sculpture (nos. '
         '346–389). Of the 389 works here, 42 carry the owner’s name as the '
         'catalogue prints it, carried in these records as the lender. The '
         'catalogue prints no prices. The catalogue prints no medium and no '
         'dimensions. The catalogue is illustrated: 17 of its plates are '
         'reproduced here, each cropped from the catalogue’s own pages and '
         'attached to the record its caption names — the catalogue is the '
         'evidence, so no external identity matching is involved. Nos. 371 and 376 '
         'print no artist, and their records carry none. The parse read the '
         'catalogue’s pages by image OCR and cross-checked every catalogue number '
         'against the scan’s text layer; where the two readings disagree, the '
         'record is flagged and both readings are preserved in the parse’s audit '
         'file.'),
        'expect': {
            'total': 389,
            'sections': {'South Gallery.': 109, 'Centre Gallery.': 99, 'Vanderbilt Gallery.': 137, 'Sculpture': 44},
            'plain_range': (1, 389),
            'lettered': set(),
            'no_lender': 347,
            'no_medium': 389,
            'no_title': 0,
            'no_artist': 2,
        },
    },
    {
        'id': 'nad-1909',
        'file': 'nad-1909.json',
        'title': '84th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1909)',
        'venue': 'National Academy of Design, New York',
        'dates': '1909',
        'year': 1909,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1909',
        'source': 'Original catalogue: Catalogue of the Eighty-Fourth Annual Exhibition of the National Academy of Design (New York, 1909); Internet Archive item annualexhibition8384nati (bound volume holding the 1908 and 1909 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 84th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Eighty-Fourth Annual Exhibition (New York, 1909), read '
         'from the Internet Archive scan (item annualexhibition8384nati) — and '
         'they stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 4 sections: South Gallery. (nos. 1–94), Centre Gallery. '
         '(nos. 95–179), Vanderbilt Gallery. (nos. 180–275), Sculpture (nos. '
         '276–306). Of the 306 works here, 34 carry the owner’s name as the '
         'catalogue prints it, carried in these records as the lender. The '
         'catalogue prints no prices. The catalogue prints no medium and no '
         'dimensions. The catalogue is illustrated: 16 of its plates are '
         'reproduced here, each cropped from the catalogue’s own pages and '
         'attached to the record its caption names — the catalogue is the '
         'evidence, so no external identity matching is involved. The parse read '
         'the catalogue’s pages by image OCR and cross-checked every catalogue '
         'number against the scan’s text layer; where the two readings disagree, '
         'the record is flagged and both readings are preserved in the parse’s '
         'audit file.'),
        'expect': {
            'total': 306,
            'sections': {'South Gallery.': 94, 'Centre Gallery.': 85, 'Vanderbilt Gallery.': 96, 'Sculpture': 31},
            'plain_range': (1, 306),
            'lettered': set(),
            'no_lender': 272,
            'no_medium': 306,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1912',
        'file': 'nad-1912.json',
        'title': '87th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1912)',
        'venue': 'National Academy of Design, New York',
        'dates': '1912',
        'year': 1912,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1912',
        'source': 'Original catalogue: Catalogue of the Eighty-Seventh Annual Exhibition of the National Academy of Design (New York, 1912); Internet Archive item annualexhibition8788nati (bound volume holding the 1912 and 1913 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 87th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Eighty-Seventh Annual Exhibition (New York, 1912), read '
         'from the Internet Archive scan (item annualexhibition8788nati) — and '
         'they stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 5 sections: South Gallery. (nos. 1–85), Centre Gallery. '
         '(nos. 86–163), Vanderbilt Gallery. (nos. 164–260), Academy Room. (nos. '
         '261–296), Sculpture. (nos. 297–322). Of the 322 works here, 22 carry the '
         'owner’s name as the catalogue prints it, carried in these records as the '
         'lender. The catalogue prints no prices. The catalogue prints no medium '
         'and no dimensions. The catalogue is illustrated: 18 of its plates are '
         'reproduced here, each cropped from the catalogue’s own pages and '
         'attached to the record its caption names — the catalogue is the '
         'evidence, so no external identity matching is involved. The parse read '
         'the catalogue’s pages by image OCR and cross-checked every catalogue '
         'number against the scan’s text layer; where the two readings disagree, '
         'the record is flagged and both readings are preserved in the parse’s '
         'audit file.'),
        'expect': {
            'total': 322,
            'sections': {'South Gallery.': 85, 'Centre Gallery.': 78, 'Vanderbilt Gallery.': 97, 'Academy Room.': 36, 'Sculpture.': 26},
            'plain_range': (1, 322),
            'lettered': set(),
            'no_lender': 300,
            'no_medium': 322,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1913',
        'file': 'nad-1913.json',
        'title': '88th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1913)',
        'venue': 'National Academy of Design, New York',
        'dates': '1913',
        'year': 1913,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1913',
        'source': 'Original catalogue: Catalogue of the Eighty-Eighth Annual Exhibition of the National Academy of Design (New York, 1913); Internet Archive item annualexhibition8788nati (bound volume holding the 1912 and 1913 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 88th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Eighty-Eighth Annual Exhibition (New York, 1913), read '
         'from the Internet Archive scan (item annualexhibition8788nati) — and '
         'they stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 5 sections: South Gallery. (nos. 1–88), Center Gallery. '
         '(nos. 89–179), Vanderbilt Gallery. (nos. 180–246), Academy Room. (nos. '
         '247–300), Sculpture. (nos. 301–315). Of the 315 works here, 22 carry the '
         'owner’s name as the catalogue prints it, carried in these records as the '
         'lender. The catalogue prints no prices. The catalogue prints no medium '
         'and no dimensions. The catalogue is illustrated: 16 of its plates are '
         'reproduced here, each cropped from the catalogue’s own pages and '
         'attached to the record its caption names — the catalogue is the '
         'evidence, so no external identity matching is involved. The parse read '
         'the catalogue’s pages by image OCR and cross-checked every catalogue '
         'number against the scan’s text layer; where the two readings disagree, '
         'the record is flagged and both readings are preserved in the parse’s '
         'audit file.'),
        'expect': {
            'total': 315,
            'sections': {'South Gallery.': 88, 'Center Gallery.': 91, 'Vanderbilt Gallery.': 67, 'Academy Room.': 54, 'Sculpture.': 15},
            'plain_range': (1, 315),
            'lettered': set(),
            'no_lender': 293,
            'no_medium': 315,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1920',
        'file': 'nad-1920.json',
        'title': '95th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1920)',
        'venue': 'National Academy of Design, New York',
        'dates': '1920',
        'year': 1920,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1920',
        'source': 'Original catalogue: Catalogue of the Ninety-Fifth Annual Exhibition of the National Academy of Design (New York, 1920); Internet Archive items annualexhibition00nati (bound volume holding the 1920 and 1921 catalogues; the parse scan) and annualexhibition95nati (cross-check) — parsed from the catalogue itself',
        'notes': (
         'The 95th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Ninety-Fifth Annual Exhibition (New York, 1920), read '
         'from the Internet Archive scan (item annualexhibition00nati) — and they '
         'stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 3 sections: Paintings (nos. 1–654), Drawings, '
         'Engravings, Etchings and Prints (nos. 655–858), Sculpture (nos. '
         '859–936). No work here carries an owner’s name — the catalogue prints '
         'none. The catalogue prints no prices. The catalogue prints no medium and '
         'no dimensions. The catalogue is illustrated: 14 of its plates are '
         'reproduced here, each cropped from the catalogue’s own pages and '
         'attached to the record its caption names — the catalogue is the '
         'evidence, so no external identity matching is involved. Two scans of '
         'this edition were audited; the parse is made from the higher-resolution '
         'scan in the BYU bound volume, which holds all 14 plates, with the '
         'standalone scan (item annualexhibition95nati) as cross-check. No. 330 '
         'does not exist in print — 329 is followed by 331 — and 23 lettered '
         'sub-numbers stand as printed. Four of the 14 plates attach on their '
         'captions’ artist and title against a conflicting printed caption number, '
         'flagged in their records. The parse read the catalogue’s pages by image '
         'OCR and cross-checked every catalogue number against the scan’s text '
         'layer; where the two readings disagree, the record is flagged and both '
         'readings are preserved in the parse’s audit file.'),
        'expect': {
            'total': 958,
            'sections': {'Paintings': 655, 'Drawings, Engravings, Etchings and Prints': 208, 'Sculpture': 95},
            'plain_range': (1, 936),
            'absent_numbers': [330],
            'lettered': {'868a', '887a', '928a', '924a', '889a', '910a', '911a', '865a', '883b', '883a', '884c', '121a', '747d', '94a', '890a', '747b', '897a', '897b', '891a', '747a', '747c', '863a', '863b'},
            'no_lender': 958,
            'no_medium': 958,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1921',
        'file': 'nad-1921.json',
        'title': '96th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1921)',
        'venue': 'National Academy of Design, New York',
        'dates': '1921',
        'year': 1921,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1921',
        'source': 'Original catalogue: Catalogue of the Ninety-Sixth Annual Exhibition of the National Academy of Design (New York, 1921); Internet Archive item annualexhibition00nati (bound volume holding the 1920 and 1921 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 96th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Ninety-Sixth Annual Exhibition (New York, 1921), read '
         'from the Internet Archive scan (item annualexhibition00nati) — and they '
         'stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 5 sections: Paintings (nos. 1–84), Center Gallery (nos. '
         '85–166), Vanderbilt Gallery (nos. 167–254), Academy Room (nos. 255–412), '
         'Sculpture (nos. 413–475). Of the 475 works here, 4 carry the owner’s '
         'name as the catalogue prints it, carried in these records as the lender. '
         'The catalogue prints no medium and no dimensions. The catalogue is '
         'illustrated: 16 of its plates are reproduced here, each cropped from the '
         'catalogue’s own pages and attached to the record its caption names — the '
         'catalogue is the evidence, so no external identity matching is involved. '
         'No Index to Illustrations and no illustration marks are printed; the '
         'plates attach on their captions alone, checked both ways. The parse read '
         'the catalogue’s pages by image OCR and cross-checked every catalogue '
         'number against the scan’s text layer; where the two readings disagree, '
         'the record is flagged and both readings are preserved in the parse’s '
         'audit file.'),
        'expect': {
            'total': 475,
            'sections': {'Paintings': 84, 'Center Gallery': 82, 'Vanderbilt Gallery': 88, 'Academy Room': 158, 'Sculpture': 63},
            'plain_range': (1, 475),
            'lettered': set(),
            'no_lender': 471,
            'no_medium': 475,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1922',
        'file': 'nad-1922.json',
        'title': '97th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1922)',
        'venue': 'National Academy of Design, New York',
        'dates': '1922',
        'year': 1922,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1922',
        'source': 'Original catalogue: Catalogue of the Ninety-Seventh Annual Exhibition of the National Academy of Design (New York, 1922); Internet Archive item annualexhibition9798nati (bound volume holding the 1922 and 1923 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 97th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Ninety-Seventh Annual Exhibition (New York, 1922), read '
         'from the Internet Archive scan (item annualexhibition9798nati) — and '
         'they stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 5 sections: Paintings (88 works), Sculpture (65 works), '
         'Center Gallery (75 works), Vanderbilt Gallery (64 works), Academy Room '
         '(130 works). Of the 422 works here, 1 carry the owner’s name as the '
         'catalogue prints it, carried in these records as the lender. The '
         'catalogue prints no medium and no dimensions. The catalogue is '
         'illustrated: 16 of its plates are reproduced here, each cropped from the '
         'catalogue’s own pages and attached to the record its caption names — the '
         'catalogue is the evidence, so no external identity matching is involved. '
         'No Index to Illustrations and no illustration marks are printed; the '
         'plates attach on their captions alone, checked both ways. The parse read '
         'the catalogue’s pages by image OCR and cross-checked every catalogue '
         'number against the scan’s text layer; where the two readings disagree, '
         'the record is flagged and both readings are preserved in the parse’s '
         'audit file.'),
        'expect': {
            'total': 422,
            'sections': {'Paintings': 88, 'Sculpture': 65, 'Center Gallery': 75, 'Vanderbilt Gallery': 64, 'Academy Room': 130},
            'plain_range': (1, 422),
            'lettered': set(),
            'no_lender': 421,
            'no_medium': 422,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'nad-1923',
        'file': 'nad-1923.json',
        'title': '98th Annual Exhibition of the National Academy of Design',
        'subtitle': 'As printed in the original exhibition catalogue (1923)',
        'venue': 'National Academy of Design, New York',
        'dates': '1923',
        'year': 1923,
        'organiser': 'National Academy of Design',
        'label': 'National Academy of Design 1923',
        'source': 'Original catalogue: Catalogue of the Ninety-Eighth Annual Exhibition of the National Academy of Design (New York, 1923); Internet Archive item annualexhibition9798nati (bound volume holding the 1922 and 1923 catalogues) — parsed from the catalogue itself',
        'notes': (
         'The 98th annual exhibition of the National Academy of Design. These '
         'records are taken from the original exhibition catalogue itself — the '
         'Catalogue of the Ninety-Eighth Annual Exhibition (New York, 1923), read '
         'from the Internet Archive scan (item annualexhibition9798nati) — and '
         'they stand as the catalogue prints them, in the catalogue’s own numbered '
         'order under its 5 sections: Paintings (106 works), Sculpture (29 works), '
         'Center Gallery (77 works), Vanderbilt Gallery (95 works), Academy Room '
         '(146 works). No work here carries an owner’s name — the catalogue prints '
         'none. The catalogue prints no medium and no dimensions. The catalogue is '
         'illustrated: 18 of its plates are reproduced here, each cropped from the '
         'catalogue’s own pages and attached to the record its caption names — the '
         'catalogue is the evidence, so no external identity matching is involved. '
         'No Index to Illustrations and no illustration marks are printed; the '
         'plates attach on their captions alone, checked both ways. The parse read '
         'the catalogue’s pages by image OCR and cross-checked every catalogue '
         'number against the scan’s text layer; where the two readings disagree, '
         'the record is flagged and both readings are preserved in the parse’s '
         'audit file.'),
        'expect': {
            'total': 453,
            'sections': {'Paintings': 106, 'Sculpture': 29, 'Center Gallery': 77, 'Vanderbilt Gallery': 95, 'Academy Room': 146},
            'plain_range': (1, 453),
            'lettered': set(),
            'no_lender': 453,
            'no_medium': 453,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1891',
        'file': 'aws-1891.json',
        'title': 'Illustrated Catalogue of the Twenty-Fourth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the National Academy of Design, New York',
        'venue': 'National Academy of Design, New York',
        'dates': '2 – 28 February 1891',
        'year': 1891,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1891',
        'source': 'Printed catalogue (New York, 1891); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The twenty-fourth annual exhibition of the American Water Color Society. '
                  'The catalogue’s “Owner or Price” column is carried into these records: '
                  '617 works are priced for sale in the catalogue — the prices include '
                  'frames — and the price stands in each record’s note; 20 works name an '
                  'owner, who is recorded as the lender; three are marked “For sale” with '
                  'neither price nor owner given; and 21 leave the column blank. Fifty '
                  'works are illustrated in the catalogue, each flagged in its record’s '
                  'note. The scan’s text layer displaces the price and artist columns, so '
                  'every one of the catalogue’s 29 pages was read against the page images '
                  'during the parse. A handful of artist names stand exactly as the scan '
                  'reads them — the garbles are the scan’s, not the catalogue’s — and have '
                  'not been corrected. The Society offered the Wm. T. Evans Prize of $300 '
                  'for the most meritorious picture in the exhibition.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 661,
            'sections': {'North Gallery': 155, 'East Gallery': 137,
                         'South Gallery': 181, 'West Gallery': 188},
            # Plain catalogue numbers run 1–661 complete, in four
            # contiguous gallery blocks (North 1–155, East 156–292,
            # South 293–473, West 474–661), with no gaps, no lettered
            # inserts and none restored. Only 20 records name a
            # lender (the catalogue's owners); no record prints a
            # medium or a size; every record has an artist and a title.
            'plain_range': (1, 661),
            'lettered': set(),
            'no_lender': 641,
            'no_medium': 661,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1892',
        'file': 'aws-1892.json',
        'title': 'Illustrated Catalogue of the Twenty-Fifth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the National Academy of Design, New York',
        'venue': 'National Academy of Design, New York',
        'dates': '1 – 27 February 1892',
        'year': 1892,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1892',
        'source': 'Printed catalogue (New York, 1892); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The twenty-fifth annual exhibition of the American Water Color Society. '
                  'The catalogue’s “Owner or Price” column is carried into these records: '
                  '647 works are priced for sale in the catalogue — the prices include '
                  'frames — and the price stands in each record’s note; 10 works name an '
                  'owner, who is recorded as the lender; and 19 leave the column blank. '
                  'Twenty-seven works are illustrated in the catalogue, each flagged in '
                  'its record’s note — in this catalogue an asterisk marks illustrations '
                  'from the artists’ own drawings. The dearest work in the catalogue is '
                  'John La Farge’s “The Peak of Maona Roa Morea, Society Islands” '
                  '(no. 178), priced at $4,200. One entry — no. 232, by Louis C. '
                  'Tiffany — is printed with no title at all, and its record says so. '
                  'Two catalogue numbers (378 and 672) were lost or garbled in the scan '
                  'and have been restored from their sequence position, each flagged in '
                  'its record’s note. The scan’s text layer displaces the price and '
                  'artist columns, so every catalogue page was read against the page '
                  'images during the parse, as with the 1891 catalogue. A handful of '
                  'artist names stand exactly as the scan reads them — the garbles are '
                  'the scan’s, not the catalogue’s — and have not been corrected.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 676,
            'sections': {'North Gallery': 175, 'East Gallery': 147,
                         'South Gallery': 203, 'West Gallery': 151},
            # Plain catalogue numbers run 1–676 complete, in four
            # contiguous gallery blocks (North 1–175, East 176–322,
            # South 323–525, West 526–676), with no gaps and no
            # lettered inserts; two numbers (378 and 672) were
            # restored from their sequence position and are flagged
            # in their records' notes. Only 10 records name a
            # lender (the catalogue's owners); no record prints a
            # medium; every record has an artist; exactly one
            # record has no title (no. 232, Louis C. Tiffany — the
            # catalogue prints none).
            'plain_range': (1, 676),
            'lettered': set(),
            'no_lender': 666,
            'no_medium': 676,
            'no_title': 1,
            'no_artist': 0,
        },
    },
    {
        'id': 'rose-croix-1892',
        'file': 'rose-croix-1892.json',
        'title': 'Premier Salon de la Rose+Croix (Ier Geste esthétique)',
        'printed_title': 'Catalogue du Salon de la Rose+Croix : Geste esthétique',
        'subtitle': 'By Joséphin Péladan, for the Ordre de la Rose-Croix Catholique du Temple et du Graal',
        'venue': 'Galeries Durand-Ruel, Paris',
        'dates': '10 March – 10 April 1892',
        'year': 1892,
        'organiser': 'Joséphin Péladan',
        'label': 'Rose+Croix 1892',
        'source': ('Printed catalogue (Paris: Librairie Nilsson, 1892), digitised by the '
                   'Bibliothèque nationale de France — Gallica, ark:/12148/bpt6k5470406r; '
                   'parsed from Gallica’s OCR text (no page images), recovered via the '
                   'user’s browser because Gallica blocks direct access.'),
        'notes': ('The first Salon de la Rose+Croix — Péladan’s first Geste esthétique. '
                  'These records come from the illustrated catalogue’s works list, which '
                  'is headed “Dessins” and prints no catalogue numbers, so no number is '
                  'recorded for any work here; the book’s own note at the head of the list '
                  'says that many drawings sent in late could not be included. Two entries '
                  'print no title, and none has been supplied. The parse '
                  'rests on Gallica’s OCR text of the Bibliothèque nationale de France '
                  'digitisation, not on page images, so names and titles carry that text’s '
                  'noise, and readings that had to be interpreted are flagged in the '
                  'individual records. The Règle printed in the book says the salon closed '
                  'on 9 April, though the Bibliothèque nationale de France dates the run '
                  'to 10 April. John Finnegan’s compilation of these salons held only two '
                  'Aman-Jean stub rows for 1892, with no works; the catalogue’s works list '
                  'contains no Aman-Jean entry.'),
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 53,
            'sections': {'Dessins': 53},
            # The illustrated catalogue prints no catalogue numbers
            # at all: every record's number stands empty, and the
            # build must fail if any record carries one. No record
            # has a lender or a medium, and every record has an
            # artist; exactly two records have no title (De
            # Egusquiza's entry, for which the catalogue gives none,
            # and Sonnier's, whose name heads a page of verse) —
            # each flagged in its record's note.
            'no_numbers': True,
            'lettered': set(),
            'no_lender': 53,
            'no_medium': 53,
            'no_title': 2,
            'no_artist': 0,
        },
    },
    {
        'id': 'guildhall-1892',
        'file': 'guildhall-1892.json',
        'title': 'Descriptive Catalogue of the Loan Collection of Pictures',
        'subtitle': 'Prepared by the authority of the Library Committee of the Corporation of the City of London',
        'venue': 'Art Gallery of the Corporation of London (Guildhall Art Gallery)',
        'dates': '28 March – 30 June 1892',
        'year': 1892,
        'organiser': 'Library Committee of the Corporation of London; catalogued by A. G. Temple',
        'label': 'Guildhall 1892',
        'source': 'Internet Archive item descriptivecatal00artg_0 (Getty scan)',
        'notes': ('The scan of this catalogue is rough, and its ‘Lent by’ lines are the worst-read part of it: '
                  '167 of the 180 lenders have been supplied from the catalogue’s own Index of Contributors, '
                  'each flagged in its record’s note; two lenders could not be recovered at all. '
                  'Ten catalogue numbers were illegible and restored from their sequence position, each flagged; '
                  'one title (no. 171) is lost from the scan. Graves’s Century of Loan Exhibitions digests this '
                  'exhibition but covers only 154 of its 180 works — the printed catalogue is the authority here. '
                  'Names and titles are as printed and carry the scan’s OCR noise. No images in this first version.'),
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 180,
            'sections': {'Room I': 37, 'Room II': 86, 'Room III': 57},
            # Plain catalogue numbers run 1–178 with no gaps; the only
            # lettered inserts are 122A and 132A; exactly two records
            # have no lender (nos. 83 and 104 — neither the scan nor
            # the catalogue's Index of Contributors yielded one).
            'plain_range': (1, 178),
            'lettered': {'122A', '132A'},
            'no_lender': 2,
        },
    },
    {
        'id': 'aws-1893',
        'file': 'aws-1893.json',
        'title': 'Illustrated Catalogue of the Twenty-Sixth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the National Academy of Design, New York',
        'venue': 'National Academy of Design, New York',
        'dates': '30 January – 25 February 1893',
        'year': 1893,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1893',
        'source': 'Printed catalogue (New York, 1893); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The twenty-sixth annual exhibition of the American Water Color Society. '
                  'The catalogue’s “Owner or Price” column is carried into these records: '
                  '608 works are priced for sale in the catalogue — the prices include '
                  'frames — and the price stands in each record’s note; 8 works name an '
                  'owner, who is recorded as the lender — among them Charles L. Freer, '
                  'at no. 64; and 30 leave the column blank. Twenty-one works are '
                  'illustrated in the catalogue, each flagged in its record’s note — '
                  'this catalogue prints no illustration marks in the body, so the '
                  'illustrated works are identified from the captions of the plates '
                  'themselves. The dearest works in the catalogue are five pictures '
                  'priced at $1,000 each, among them H. F. Farney’s “A Mountain '
                  'Trail—Crow Indians” (no. 256) and John La Farge’s portrait of Faase '
                  'of Samoa (no. 309). Two catalogue numbers (110 and 111) were lost or '
                  'garbled in the scan and have been restored from their sequence '
                  'position, each flagged in its record’s note. The scan’s text layer '
                  'displaces the price and artist columns, so every catalogue page was '
                  'read against the page images during the parse, as with the 1891 and '
                  '1892 catalogues. A handful of artist names stand exactly as the scan '
                  'reads them — the garbles are the scan’s, not the catalogue’s — and '
                  'have not been corrected. The Wm. T. Evans Prize rose to $500 this '
                  'year.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 646,
            'sections': {'North Gallery': 163, 'East Gallery': 108,
                         'South Gallery': 209, 'West Gallery': 166},
            # Plain catalogue numbers run 1–646 complete, in four
            # contiguous gallery blocks (North 1–163, East 164–271,
            # South 272–480, West 481–646), with no gaps and no
            # lettered inserts; two numbers (110 and 111) were
            # restored from their sequence position and are flagged
            # in their records' notes. Only 8 records name a lender
            # (the catalogue's owners); no record prints a medium;
            # every record has an artist and a title.
            'plain_range': (1, 646),
            'lettered': set(),
            'no_lender': 638,
            'no_medium': 646,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'rose-croix-1893',
        'file': 'rose-croix-1893.json',
        'title': 'Deuxième Salon de la Rose+Croix (IIe Geste esthétique)',
        'printed_title': 'Catalogue officiel illustré du second Salon de la Rose+Croix (IIe Geste esthétique)',
        'subtitle': 'By Joséphin Péladan, for the Ordre de la Rose-Croix Catholique du Temple et du Graal',
        'venue': 'Palais du Champ-de-Mars, Paris',
        'dates': '28 March – 30 April 1893',
        'year': 1893,
        'organiser': 'Joséphin Péladan',
        'label': 'Rose+Croix 1893',
        'source': 'Printed catalogue, in a compilation by John Finnegan (supplied November 2026)',
        'notes': ('The second Salon de la Rose+Croix — Péladan’s second Geste esthétique. '
                  'These records come from John Finnegan’s compilation of the printed catalogue '
                  'and stand as compiled: nothing has been corrected or completed. Titles are '
                  'as catalogued, with the medium often given in parentheses within the title; '
                  'these salons print no sizes and no lenders. Each artist’s address, as the '
                  'catalogue prints it, is carried in the record’s note. The numbers run to '
                  '275, but nos. 249–253 do not appear in the compilation; they are left '
                  'absent, not filled.'),
        # Expected values from the converted compilation — the build
        # fails loudly rather than shipping numbers that do not
        # match them.
        'expect': {
            'total': 270,
            'sections': {'Catalogue': 270},
            # Plain catalogue numbers run 1–275, but nos. 249–253 do
            # not appear in the compilation; there are no lettered
            # inserts; no record has a lender or a medium (both stand
            # empty throughout — the medium is in the title), and
            # every record has a title and an artist.
            'plain_range': (1, 275),
            'absent_numbers': [249, 250, 251, 252, 253],
            'lettered': set(),
            'no_lender': 270,
            'no_medium': 270,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1894',
        'file': 'aws-1894.json',
        'title': 'Illustrated Catalogue of the Twenty-Seventh Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the National Academy of Design, New York',
        'venue': 'National Academy of Design, New York',
        'dates': '5 February – 3 March 1894',
        'year': 1894,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1894',
        'source': 'Printed catalogue (New York, 1894); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The twenty-seventh annual exhibition of the American Water Color Society. '
                  'The catalogue’s “Owner or Price” column is carried into these records: '
                  '577 works are priced for sale in the catalogue — the prices include '
                  'frames — and the price stands in each record’s note; 5 works name an '
                  'owner, who is recorded as the lender; and 25 leave the column blank. '
                  'One work — no. 47, James D. Smillie’s “Well, Capuchin Monastery, '
                  'Italy” — is marked “Not for sale”, the catalogue’s only sale mark. '
                  'Twenty-one works are illustrated in the catalogue, each flagged in '
                  'its record’s note — nineteen are marked “(Illustration.)” in the '
                  'body, and two more (no. 60, Willard L. Metcalf’s “Beatrix”, and '
                  'no. 458, Harry Fenn’s “Street Venders in Cairo”) are identified from '
                  'the captions of the plates themselves; the plate of no. 347, Horatio '
                  'Walker’s “Morning”, is the catalogue’s frontispiece. The dearest '
                  'work in the catalogue is Wm. Magrath’s “Trafalgar Square, London” '
                  '(no. 160), priced at $1,500. Three catalogue numbers (110, 111 and '
                  '295) were lost or garbled in the scan and have been restored from '
                  'their sequence position, each flagged in its record’s note — '
                  'no. 295’s number was glued to its title in the scan; the printed '
                  'title is “Ænid”. The scan’s text layer displaces the price and '
                  'artist columns, so every catalogue page was read against the page '
                  'images during the parse, as with the earlier catalogues. A handful '
                  'of artist names stand exactly as the scan reads them — the garbles '
                  'are the scan’s, not the catalogue’s — and have not been corrected. '
                  'The Wm. T. Evans Prize was $500 this year.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 607,
            'sections': {'North Gallery': 127, 'East Gallery': 141,
                         'South Gallery': 190, 'West Gallery': 149},
            # Plain catalogue numbers run 1–607 complete, in four
            # contiguous gallery blocks (North 1–127, East 128–268,
            # South 269–458, West 459–607), with no gaps and no
            # lettered inserts; three numbers (110, 111 and 295) were
            # restored from their sequence position and are flagged
            # in their records' notes. Only 5 records name a lender
            # (the catalogue's owners); no record prints a medium;
            # every record has an artist and a title.
            'plain_range': (1, 607),
            'lettered': set(),
            'no_lender': 602,
            'no_medium': 607,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'guildhall-1894',
        'file': 'guildhall-1894.json',
        'title': 'Descriptive Catalogue of the Loan Collection of Pictures',
        'subtitle': 'Prepared by A. G. Temple, F.S.A., Director of the Art Gallery of the Corporation of London',
        'venue': 'Art Gallery of the Corporation of London (Guildhall Art Gallery)',
        'dates': '2 April – 30 June 1894',
        'year': 1894,
        'organiser': 'A. G. Temple',
        'label': 'Guildhall 1894',
        'source': 'Internet Archive item descriptivecatal00temp (Getty scan)',
        'notes': ('Thirty-nine catalogue numbers were illegible or garbled in the scan and have been restored '
                  'from their sequence position, each flagged in its record’s note; two lenders were supplied '
                  'from the catalogue’s own Index of Contributors, each flagged, and two could not be recovered '
                  'at all. Three sizes are lost from damaged scan lines and one title (no. 125) is absent from '
                  'the scan. Names and titles keep the scan’s reading, garbles included. Graves’s Century of '
                  'Loan Exhibitions digests this exhibition but covers only 143 of its 154 works — the printed '
                  'catalogue is the authority here.'),
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 154,
            'sections': {'Gallery I': 41, 'Gallery II': 60, 'Gallery III': 53},
            # Plain catalogue numbers run 1–152 with no gaps; the only
            # lettered inserts are 43A and 108A; exactly two records
            # have no lender (nos. 99 and 116 — neither the scan nor
            # the catalogue's Index of Contributors yielded one); and
            # exactly one record has no title (no. 125, absent from
            # the scan).
            'plain_range': (1, 152),
            'lettered': {'43A', '108A'},
            'no_lender': 2,
            'no_title': 1,
        },
    },
    {
        'id': 'rose-croix-1894',
        'file': 'rose-croix-1894.json',
        'title': 'Troisième Salon de la Rose+Croix (IIIe Geste esthétique)',
        'printed_title': 'Catalogue du Salon de la Rose+Croix (IIIe Geste esthétique)',
        'subtitle': 'By Joséphin Péladan, for the Ordre de la Rose-Croix Catholique du Temple et du Graal',
        'venue': 'Galerie des Artistes Contemporains, rue de la Paix, Paris',
        'dates': 'May 1894',
        'year': 1894,
        'organiser': 'Joséphin Péladan',
        'label': 'Rose+Croix 1894',
        'source': 'Printed catalogue, in a compilation by John Finnegan (supplied November 2026)',
        'notes': ('The third Salon de la Rose+Croix — Péladan’s third Geste esthétique. '
                  'The small room at the Galerie des Artistes Contemporains, rue de la Paix, '
                  'limited the hang to 83 works; the 84 records here are those 83 plus the '
                  'inserted no. 73A. These records come from John Finnegan’s compilation of '
                  'the printed catalogue and stand as compiled: nothing has been corrected '
                  'or completed. Titles are as catalogued, with the medium often given in '
                  'parentheses within the title; these salons print no sizes and no lenders. '
                  'Each artist’s address, as the catalogue prints it, is carried in the '
                  'record’s note.'),
        'expect': {
            'total': 84,
            'sections': {'Catalogue': 84},
            # Plain catalogue numbers run 1–83 with no gaps; the only
            # lettered insert is 73A; no record has a lender or a
            # medium, and every record has a title and an artist.
            'plain_range': (1, 83),
            'lettered': {'73A'},
            'no_lender': 84,
            'no_medium': 84,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1895',
        'file': 'aws-1895.json',
        'title': 'Illustrated Catalogue of the Twenty-Eighth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the National Academy of Design, New York',
        'venue': 'National Academy of Design, New York',
        'dates': '4 February – 2 March 1895',
        'year': 1895,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1895',
        'source': 'Printed catalogue (New York, 1895); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The twenty-eighth annual exhibition of the American Water Color Society. '
                  'The catalogue’s “Owner or Price” column is carried into these records: '
                  '475 works are priced for sale in the catalogue — the prices include '
                  'frames — and the price stands in each record’s note; 5 works name an '
                  'owner, who is recorded as the lender — at no. 288 the book prints the '
                  'word “Artist” itself in the owner column; and 29 leave the column '
                  'blank. One work — no. 347, Beatrice C. Wilcox’s “Roses” — is marked '
                  '“Not for sale”, the catalogue’s only sale mark. Nineteen works are '
                  'illustrated in the catalogue, each flagged in its record’s note — '
                  'sixteen are marked “(Illustration.)” in the body, and three more '
                  '(no. 14, L. E. Van Gorder’s “Old Fishing Town”, no. 264, Jules '
                  'Guerin’s “A Fagot Gatherer of Holland”, and no. 308, Carleton '
                  'Wiggins’s “A Holstein Cow”) are identified from the captions of '
                  'the plates themselves; the plate of no. 302, J. G. Brown’s “Echoes '
                  'from Town”, is the catalogue’s frontispiece. The dearest works in '
                  'the catalogue are two pictures priced at $1,000 each: Henry '
                  'Farrer’s “When leaves are brown, and the year is old” (no. 312) '
                  'and Frank Russell Green’s “A Pastoral” (no. 324). No. 446 stands '
                  'in the book as a bare printed number, with no artist, title or '
                  'price against it — presumably a work withdrawn after the '
                  'numbering was set — and its record stands empty, with a note '
                  'saying so. One catalogue number (111) was garbled in the scan and '
                  'has been restored from its sequence position, flagged in its '
                  'record’s note. Forty-seven prices are read through the scan’s '
                  'letter-for-figure garble and are flagged in their notes with the '
                  'form read; five more (nos. 332, 360, 412, 473 and 476) were '
                  'settled from the printed page where the garble could not be '
                  'resolved, no. 89’s price is lost to the scan entirely and read '
                  'from the printed page, and the prices of nos. 447–450 were '
                  'settled from the printed page as a block, their notes stating the '
                  'prices plainly. The scan’s text layer displaces the price and '
                  'artist columns, so every catalogue page was read against the '
                  'page images during the parse, as with the earlier catalogues. A '
                  'handful of artist names stand exactly as the scan reads them — '
                  'the garbles are the scan’s, not the catalogue’s — and have not '
                  'been corrected. The Wm. T. Evans Prize fell to $300 this year, '
                  'from $500 in 1893 and 1894.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 510,
            'sections': {'North Gallery': 106, 'East Gallery': 92,
                         'South Gallery': 160, 'West Gallery': 152},
            # Plain catalogue numbers run 1–510 complete, in four
            # contiguous gallery blocks (North 1–106, East 107–198,
            # South 199–358, West 359–510), with no gaps and no
            # lettered inserts; one number (111) was restored from
            # its sequence position and is flagged in its record's
            # note. Only 5 records name a lender (the catalogue's
            # owners); no record prints a medium; exactly one record
            # has no title and no artist (no. 446, which the book
            # itself prints as a bare number).
            'plain_range': (1, 510),
            'lettered': set(),
            'no_lender': 505,
            'no_medium': 510,
            'no_title': 1,
            'no_artist': 1,
        },
    },
    {
        'id': 'rose-croix-1895',
        'file': 'rose-croix-1895.json',
        'title': 'Quatrième Salon de la Rose+Croix (IVe Geste esthétique)',
        'printed_title': 'Catalogue du Salon de la Rose+Croix (IVe Geste esthétique)',
        'subtitle': 'By Joséphin Péladan, for the Ordre de la Rose-Croix Catholique du Temple et du Graal',
        'venue': 'Galerie des Artistes Contemporains, rue de la Paix, Paris',
        'dates': '20 March – 20 April 1895',
        'year': 1895,
        'organiser': 'Joséphin Péladan',
        'label': 'Rose+Croix 1895',
        'source': 'Printed catalogue, in a compilation by John Finnegan (supplied November 2026)',
        'notes': ('The fourth Salon de la Rose+Croix — Péladan’s fourth Geste esthétique. '
                  'These records come from John Finnegan’s compilation of the printed catalogue '
                  'and stand as compiled: nothing has been corrected or completed. Titles are '
                  'as catalogued, with the medium often given in parentheses within the title; '
                  'these salons print no sizes and no lenders. Each artist’s address, as the '
                  'catalogue prints it, is carried in the record’s note. The numbering is the '
                  'catalogue’s own tangle, kept as compiled: two notices for Louis Hawkins '
                  'state in terms that the catalogue gives neither number nor title for his '
                  'entry, three entries stand under no. 48 — the third of them, Léon '
                  'Jacques’s, with no title at all — and no. 99 is shared by two works.'),
        'expect': {
            'total': 109,
            'sections': {'Catalogue': 109},
            # Plain catalogue numbers cover 1–106 (the set check is
            # on distinct numbers: no. 48 stands three times and
            # no. 99 twice, as compiled); there are no lettered
            # inserts; no record has a lender or a medium; exactly
            # one record has no title (Léon Jacques, no. 48).
            'plain_range': (1, 106),
            'lettered': set(),
            'no_lender': 109,
            'no_medium': 109,
            'no_title': 1,
            'no_artist': 0,
        },
    },
    {
        'id': 'guildhall-1895',
        'file': 'guildhall-1895.json',
        'title': 'Catalogue of the Loan Collection of Pictures',
        'subtitle': 'Prepared by A. G. Temple, F.S.A., Director of the Art Gallery of the Corporation of London',
        'venue': 'Art Gallery of the Corporation of London (Guildhall Art Gallery)',
        'dates': '23 April – 21 July 1895',
        'year': 1895,
        'organiser': 'A. G. Temple',
        'label': 'Guildhall 1895',
        'source': 'Internet Archive item catalogueofloanc00guil (Getty scan)',
        'notes': ('This scan’s OCR drops most of the printed catalogue numbers: 71 have been restored '
                  'from their sequence position, each flagged in its record’s note and corroborated by '
                  'the catalogue’s Index of Artists. Three entries (nos. 71, 101, 133) have lost their '
                  'headings in the scan — their artist and lender come from the catalogue’s own indexes '
                  'and their titles are left empty; no. 116 prints no artist at all. Three sizes are '
                  'illegible. Graves’s Century of Loan Exhibitions digests this exhibition and omits no '
                  'work outright, but keys only 127 of its 138 numbers correctly, merging or misnumbering '
                  'the rest — the printed catalogue is the authority here.'),
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 138,
            'sections': {'Gallery I': 40, 'Gallery II': 53, 'Gallery III': 45},
            # Plain catalogue numbers run 1–138 with no gaps and no
            # lettered inserts; every record has a lender; exactly
            # three records have no title (nos. 71, 101 and 133, whose
            # headings are lost from the scan); and exactly one record
            # has no artist (no. 116, which prints none).
            'plain_range': (1, 138),
            'lettered': set(),
            'no_lender': 0,
            'no_title': 3,
            'no_artist': 1,
        },
    },
    {
        'id': 'aws-1896',
        'file': 'aws-1896.json',
        'title': 'Illustrated Catalogue of the Twenty-Ninth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the National Academy of Design, New York',
        'venue': 'National Academy of Design, New York',
        'dates': '3 – 29 February 1896',
        'year': 1896,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1896',
        'source': 'Printed catalogue (New York, 1896); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The twenty-ninth annual exhibition of the American Water Color Society. '
                  'The catalogue’s “Owner or Price” column is carried into these records: '
                  '588 works are priced for sale in the catalogue — the prices include '
                  'frames — and the price stands in each record’s note; 9 works name an '
                  'owner, who is recorded as the lender; and 9 leave the column blank. '
                  'Two works — nos. 115 and 170 — are marked “Not for sale”, the '
                  'catalogue’s only sale marks, and no price in the book reaches $1,000. '
                  'This year the hang gains a fifth section, the Corridor, beyond the '
                  'four galleries of the earlier volumes, and one sub-numbered entry — '
                  'no. 530a, Ethelyn Knowles Fenner’s “Water Lilies”, priced at $30.00 — '
                  'stands between nos. 530 and 531, cited in the book’s own index as '
                  '“530 a”. Nineteen works are illustrated in the catalogue, each '
                  'flagged in its record’s note — all nineteen on the evidence of the '
                  'body’s own “(Illustration),” mark, which this year prints a comma '
                  'where the 1894 and 1895 catalogues print a full stop; eighteen '
                  'captioned plates are bound in, every one naming a body-marked work, '
                  'and no. 231 carries the mark but no plate of it is bound in this '
                  'copy. The dearest work in the catalogue is W. Louis Sonntag, Jr.’s '
                  '“Coup de Grace” (no. 462) — the book prints no accent — priced at '
                  '$750.00. Two entries — nos. 535 and 590, both by Miss Holgate, at '
                  '$45.00 each — are printed with no title at all, and their records say '
                  'so. Four catalogue numbers (105, 110, 113 and 115) were lost or '
                  'garbled in the scan and have been restored from their sequence '
                  'position, each flagged in its record’s note — no. 105’s number was '
                  'lost to the scan altogether. Forty-one prices are read through the '
                  'scan’s letter-for-figure garble and are flagged in their notes with '
                  'the form read; four of them were settled from the printed page where '
                  'the garble could not be resolved, and one more — no. 200’s $75.00 — '
                  'is lost to the scan’s text layer entirely and read from the printed '
                  'page, its note stating the price plainly. The scan’s text layer '
                  'displaces the price and artist columns, so every catalogue page was '
                  'read against the page images during the parse, as with the earlier '
                  'catalogues. A handful of artist names stand exactly as the scan '
                  'reads them — the garbles are the scan’s, not the catalogue’s — and '
                  'have not been corrected; the book’s own spelling variants between '
                  'its body and its index likewise stand as printed in each place. The '
                  'Wm. T. Evans Prize was $300 this year, as in 1895.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 608,
            'sections': {'North Gallery': 116, 'East Gallery': 93,
                         'South Gallery': 174, 'West Gallery': 125,
                         'Corridor': 100},
            # Plain catalogue numbers run 1–607 complete, in five
            # contiguous blocks (North 1–116, East 117–209, South
            # 210–383, West 384–508, Corridor 509–607), with no gaps;
            # the only lettered insert is 530a; four numbers (105,
            # 110, 113 and 115) were restored from their sequence
            # position and are flagged in their records' notes. Only
            # 9 records name a lender (the catalogue's owners); no
            # record prints a medium; exactly two records have no
            # title (nos. 535 and 590, which the book itself prints
            # with no subject); every record has an artist.
            'plain_range': (1, 607),
            'lettered': {'530a'},
            'no_lender': 599,
            'no_medium': 608,
            'no_title': 2,
            'no_artist': 0,
        },
    },
    {
        'id': 'rose-croix-1896',
        'file': 'rose-croix-1896.json',
        'title': 'Cinquième Salon de la Rose+Croix (Ve Geste esthétique)',
        'printed_title': 'Salon de la Rose+Croix (Ve Geste esthétique)',
        'subtitle': 'By Joséphin Péladan, for the Ordre de la Rose-Croix Catholique du Temple et du Graal',
        'venue': 'Galerie des Arts Réunis, avenue de l’Opéra, Paris',
        'dates': '20 March – 20 April 1896',
        'year': 1896,
        'organiser': 'Joséphin Péladan',
        'label': 'Rose+Croix 1896',
        'source': 'Printed catalogue, in a compilation by John Finnegan (supplied November 2026)',
        'notes': ('The fifth Salon de la Rose+Croix — Péladan’s fifth Geste esthétique. '
                  'These records come from John Finnegan’s compilation of the printed catalogue '
                  'and stand as compiled: nothing has been corrected or completed. Titles are '
                  'as catalogued, with the medium often given in parentheses within the title; '
                  'these salons print no sizes and no lenders. Each artist’s address, as the '
                  'catalogue prints it, is carried in the record’s note. The numbering is '
                  'complete, 1–110.'),
        'expect': {
            'total': 110,
            'sections': {'Catalogue': 110},
            # Plain catalogue numbers run 1–110 with no gaps and no
            # duplicates; there are no lettered inserts; no record
            # has a lender or a medium, and every record has a title
            # and an artist.
            'plain_range': (1, 110),
            'lettered': set(),
            'no_lender': 110,
            'no_medium': 110,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1897',
        'file': 'aws-1897.json',
        'title': 'Illustrated Catalogue of the Thirtieth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the National Academy of Design, New York',
        'venue': 'National Academy of Design, New York',
        'dates': '1 – 27 February 1897',
        'year': 1897,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1897',
        'source': 'Printed catalogue (New York, 1897); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The thirtieth annual exhibition of the American Water Color Society. '
                  'This catalogue departs from every earlier volume in the run: its '
                  'body has no “Owner or Price” column at all — number, subject and '
                  'artist only — so no price and no owner is printed for any work, '
                  'and no record here carries a price note or a lender; the book’s '
                  'notices still say that prices include frames, and prices were '
                  'evidently to be had at the desk in the gallery. The hang keeps '
                  'the five sections of 1896 — the four galleries and the Corridor. '
                  'Twenty works are illustrated in the catalogue, each flagged in '
                  'its record’s note on the evidence of the body’s own '
                  '“(Illustration).” mark — with the full stop again, where 1896 '
                  'prints a comma — and twenty captioned plates are bound in, every '
                  'one naming a body-marked work; one plate, of no. 322, L. C. '
                  'Earle’s “The Pensioner”, is captioned “22.” in the book’s own '
                  'error. Four catalogue numbers (7, 111, 317 and 371) were lost or '
                  'garbled in the scan and have been restored from their sequence '
                  'position, each flagged in its record’s note — no. 317 is printed '
                  '“417” in the book itself, a misprint the sequence and the book’s '
                  'own index both correct. Every catalogue page was read against '
                  'the page images during the parse, as with the earlier '
                  'catalogues. A handful of artist names and titles stand exactly '
                  'as the scan reads them — the garbles are the scan’s, not the '
                  'catalogue’s — and have not been corrected; the book’s own '
                  'spellings likewise stand as printed. The Wm. T. Evans Prize was '
                  '$300 this year, as in 1895 and 1896.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 509,
            'sections': {'North Gallery': 97, 'East Gallery': 81,
                         'South Gallery': 152, 'West Gallery': 97,
                         'Corridor': 82},
            # Plain catalogue numbers run 1–509 complete, in five
            # contiguous blocks (North 1–97, East 98–178, South
            # 179–330, West 331–427, Corridor 428–509), with no gaps
            # and no lettered inserts; four numbers (7, 111, 317 and
            # 371) were restored from their sequence position and are
            # flagged in their records' notes. The catalogue prints
            # no prices and no owners at all this year, so no record
            # names a lender; no record prints a medium; every record
            # has an artist and a title.
            'plain_range': (1, 509),
            'lettered': set(),
            'no_lender': 509,
            'no_medium': 509,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'rose-croix-1897',
        'file': 'rose-croix-1897.json',
        'title': 'Sixième Salon de la Rose+Croix (VIe Geste esthétique)',
        'printed_title': 'VIe Geste esthétique — Sixième Salon de la Rose+Croix',
        'subtitle': 'By Joséphin Péladan, for the Ordre de la Rose-Croix Catholique du Temple et du Graal',
        'venue': 'Galerie Georges Petit, Paris',
        'dates': '5 – 31 March 1897',
        'year': 1897,
        'organiser': 'Joséphin Péladan',
        'label': 'Rose+Croix 1897',
        'source': 'Printed catalogue, in a compilation by John Finnegan (supplied November 2026)',
        'notes': ('The sixth and last Salon de la Rose+Croix — Péladan’s sixth Geste '
                  'esthétique. These records come from John Finnegan’s compilation of the '
                  'printed catalogue and stand as compiled: nothing has been corrected or '
                  'completed. Titles are as catalogued, with the medium often given in '
                  'parentheses within the title; these salons print no sizes and no lenders. '
                  'Each artist’s address, as the catalogue prints it, is carried in the '
                  'record’s note. The numbering is complete, 1–217.'),
        'expect': {
            'total': 217,
            'sections': {'Catalogue': 217},
            # Plain catalogue numbers run 1–217 with no gaps and no
            # duplicates; there are no lettered inserts; no record
            # has a lender or a medium, and every record has a title
            # and an artist.
            'plain_range': (1, 217),
            'lettered': set(),
            'no_lender': 217,
            'no_medium': 217,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'guildhall-1897',
        'file': 'guildhall-1897.json',
        'title': 'Catalogue of the Loan Collection of Pictures',
        'subtitle': 'By Painters of the British School who have flourished during Her Majesty’s Reign',
        'venue': 'Art Gallery of the Corporation of London (Guildhall Art Gallery)',
        'dates': '7 April – 14 July 1897',
        'year': 1897,
        'organiser': 'A. G. Temple',
        'label': 'Guildhall 1897',
        'source': 'Internet Archive item catalogueofloanc00temp (Getty scan)',
        'notes': ('This scan drops the printed margin numbers wholesale: 73 have been restored from '
                  'their sequence position, each flagged in its record’s note and corroborated by the '
                  'catalogue’s Index of Artists. Two sizes are illegible in the scan. Two unnumbered '
                  'Jubilee exhibits shown with the exhibition — a marble bust and a miniature of Queen '
                  'Victoria — stand outside the catalogue’s numbering and are not recorded here. '
                  'Graves’s Century of Loan Exhibitions digests this exhibition but keys only 139 of '
                  'its 167 works, folding several pictures into merged records and missing the lettered '
                  'inserts — the printed catalogue is the authority here.'),
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 167,
            'sections': {'Gallery I': 58, 'Gallery II': 50, 'Gallery III': 59},
            # Plain catalogue numbers run 1–161 with no gaps; the
            # lettered inserts are 36A, 45A, 54A, 54B, 89A and 120A;
            # every record has a lender, a title and an artist.
            'plain_range': (1, 161),
            'lettered': {'36A', '45A', '54A', '54B', '89A', '120A'},
            'no_lender': 0,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1898',
        'file': 'aws-1898.json',
        'title': 'Illustrated Catalogue of the Thirty-First Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the National Academy of Design, New York',
        'venue': 'National Academy of Design, New York',
        'dates': '31 January – 26 February 1898',
        'year': 1898,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1898',
        'source': 'Printed catalogue (New York, 1898); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The thirty-first annual exhibition of the American Water Color Society. '
                  'This catalogue keeps the form of 1897: its body has no “Owner or '
                  'Price” column at all — number, subject and artist only — so no '
                  'price and no owner is printed for any work, and no record here '
                  'carries a price note or a lender; the book’s notices still say '
                  'that prices include frames, and prices were evidently to be had '
                  'at the desk in the gallery. The hang keeps the five sections of '
                  '1896 and 1897 — the four galleries and the Corridor. Sixteen '
                  'works are illustrated in the catalogue, each flagged in its '
                  'record’s note — fourteen on the evidence of the body’s own '
                  '“(Illustration).” mark, with the full stop as in 1897, and two '
                  'more (no. 143, James Symington’s “Hypatia”, and no. 163, George '
                  'Wharton Edwards’s “Breakfast at the Blue Grape”) on the captions '
                  'of their plates alone, the body printing no mark against them; '
                  'eight captioned plates are bound in. One catalogue number (12) '
                  'was lost in the scan — an ink blot in this copy obscures its '
                  'printed figures — and has been restored from its sequence '
                  'position, flagged in its record’s note and corroborated by the '
                  'book’s own index. This copy is a former owner’s annotated copy: '
                  'pencil ticks, strokes and notes stand throughout it, and they '
                  'corrupt the text layer of the book’s index, though no body '
                  'reading. Every catalogue page was read against the page images '
                  'during the parse, as with the earlier catalogues. A handful of '
                  'artist names and titles stand exactly as the scan reads them — '
                  'the garbles are the scan’s, not the catalogue’s — and have not '
                  'been corrected; the book’s own spellings likewise stand as '
                  'printed — it prints both “F. K. M. Rehm” and “F. K. M. Rehn”, '
                  'and both “E. J. Hoklag” and “E. J. Holgate”. The Wm. T. Evans '
                  'Prize was $300 this year, as in 1895, 1896 and 1897.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 517,
            'sections': {'North Gallery': 98, 'East Gallery': 81,
                         'South Gallery': 140, 'West Gallery': 109,
                         'Corridor': 89},
            # Plain catalogue numbers run 1–517 complete, in five
            # contiguous blocks (North 1–98, East 99–179, South
            # 180–319, West 320–428, Corridor 429–517), with no gaps
            # and no lettered inserts; one number (12) was restored
            # from its sequence position and is flagged in its
            # record's note. The catalogue prints no prices and no
            # owners at all this year, so no record names a lender;
            # no record prints a medium; every record has an artist
            # and a title.
            'plain_range': (1, 517),
            'lettered': set(),
            'no_lender': 517,
            'no_medium': 517,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'guildhall-1898',
        'file': 'guildhall-1898.json',
        'title': 'Catalogue of the Loan Collection of Pictures by Painters of the French School',
        'subtitle': 'With Descriptive and Biographical Notes',
        'venue': 'Art Gallery of the Corporation of London (Guildhall Art Gallery)',
        'dates': '6 June – 31 August 1898',
        'year': 1898,
        'organiser': 'A. G. Temple',
        'label': 'Guildhall 1898',
        'source': 'Internet Archive item catalogueofloanc00guil_0 (Getty scan)',
        'notes': ('This copy of the catalogue is the pre-opening issue, marked “UNDER REVISION” on its '
                  'cover; the records are taken from that text. 46 catalogue numbers have been restored '
                  'from their sequence position, each flagged in its record’s note. Four sizes are '
                  'incomplete in the scan. A separately numbered section of medals and objects of art '
                  '(nos. 155–162) is not pictures and is not recorded here. Graves’s Century of Loan '
                  'Exhibitions covers 143 of these 156 works in substance — the printed catalogue is '
                  'the authority here.'),
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 156,
            'sections': {'Gallery I': 49, 'Gallery II': 73, 'Gallery III': 34},
            # Plain catalogue numbers run 1–154 with no gaps; the
            # lettered inserts are 43A and 45A; every record has a
            # lender, a title and an artist.
            'plain_range': (1, 154),
            'lettered': {'43A', '45A'},
            'no_lender': 0,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1899',
        'file': 'aws-1899.json',
        'title': 'Illustrated Catalogue of the Thirty-Second Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the National Academy of Design, New York',
        'venue': 'National Academy of Design, New York',
        'dates': '13 February – 11 March 1899',
        'year': 1899,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1899',
        'source': 'Printed catalogue (New York, 1899); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The thirty-second annual exhibition of the American Water Color Society. '
                  'This catalogue keeps the form of 1897 and 1898: its body has no '
                  '“Owner or Price” column at all — number, subject and artist only '
                  '— so no price and no owner is printed for any work, and no record '
                  'here carries a price note or a lender; the book’s notices still '
                  'say that prices include frames, and prices were evidently to be '
                  'had at the desk in the gallery. The hang keeps the five sections '
                  'of 1896–1898 — the four galleries and the Corridor — but the '
                  'Corridor shrinks to nineteen works this year. Twenty-one works '
                  'are illustrated in the catalogue, each flagged in its record’s '
                  'note — twenty on the evidence of the body’s own '
                  '“(Illustration).” mark, with the full stop as in 1897 and 1898, '
                  'and one more (no. 340, L. C. Earle’s “Nimrod and his '
                  'Granddaughter”) on the caption of its plate alone, the body '
                  'printing no mark against it; twenty captioned plates are bound '
                  'in, the plate of no. 84 serving as the frontispiece, and no. 341 '
                  'carries the mark but no plate of it is bound in this copy. Ten '
                  'of the plates are landscape plates whose captions stand '
                  'vertically along the plate’s edge and appear nowhere in the '
                  'scan’s text layer. Twenty-two catalogue numbers were lost or '
                  'garbled in the scan and have been restored from their sequence '
                  'position, each flagged in its record’s note — eighteen whose '
                  'printed figures the scan loses or garbles beyond reading, and '
                  'four seated where the scan reads a different figure (no. 119 '
                  'read as 11, no. 143 as 43, no. 153 as 1, no. 482 as 0); the '
                  'book’s own index corroborates the restored numbers, among them '
                  'nos. 316 and 482, though the index carries faults of its own — '
                  'from no. 471 to no. 490 it cites every number one lower than '
                  'the body, leaving no. 491 cited by nobody, and it cites Sydney '
                  'K. Hartman at an impossible “572”. Every catalogue page was '
                  'read against the page images during the parse, as with the '
                  'earlier catalogues. A handful of artist names and titles stand '
                  'exactly as the scan reads them — the garbles are the scan’s, '
                  'not the catalogue’s — and have not been corrected; the book’s '
                  'own spellings likewise stand as printed — it prints “A '
                  'Venician” (no. 144), and no. 84’s title, “Memories of the Red '
                  'Ear”, stands in both the body and its plate caption, though '
                  'the picture shows a man husking corn. The Wm. T. Evans Prize '
                  'was $300 this year, as in 1895, 1896, 1897 and 1898.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 491,
            'sections': {'North Gallery': 118, 'East Gallery': 99,
                         'South Gallery': 143, 'West Gallery': 112,
                         'Corridor': 19},
            # Plain catalogue numbers run 1–491 complete, in five
            # contiguous blocks (North 1–118, East 119–217, South
            # 218–360, West 361–472, Corridor 473–491), with no gaps
            # and no lettered inserts; twenty-two numbers were
            # restored from their sequence position and are flagged
            # in their records' notes. The catalogue prints no
            # prices and no owners at all this year, so no record
            # names a lender; no record prints a medium; every
            # record has an artist and a title.
            'plain_range': (1, 491),
            'lettered': set(),
            'no_lender': 491,
            'no_medium': 491,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'guildhall-1899',
        'file': 'guildhall-1899.json',
        'title': 'Catalogue of the Loan Collection of Pictures and Drawings by J. M. W. Turner, R.A.',
        'subtitle': 'And of a Selection of Pictures by some of his Contemporaries. With Descriptive and Biographical Notes',
        'venue': 'Art Gallery of the Corporation of London (Guildhall Art Gallery)',
        'dates': '11 April – 11 July 1899',
        'year': 1899,
        'organiser': 'A. G. Temple',
        'label': 'Guildhall 1899',
        'source': 'Internet Archive item catalogueloanco00gallgoog (Harvard scan)',
        'notes': ('Turner entries in Galleries I and II print no by-line; the artist is supplied from '
                  'the catalogue’s title and flagged in each record. Gallery II prints no medium word '
                  '— the works are the water colour drawings of its heading. Nos. 66–69 do not exist '
                  'in the printed catalogue — the Liber Studiorum list passes from 65 to 70. '
                  '26 numbers have been restored from their sequence position, each flagged, and '
                  'seven sizes are illegible in the scan. Graves’s Century of Loan Exhibitions keys '
                  'only 119 of these 195 works, omitting the Liber Studiorum impressions and folding '
                  'whole runs into unnumbered digests — the printed catalogue is the authority here.'),
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 195,
            'sections': {'Gallery I': 81, 'Gallery II': 79, 'Gallery III': 35},
            # Plain catalogue numbers run 1–196, but nos. 66–69 do not
            # exist in the printed catalogue (the Liber Studiorum list
            # passes from 65 to 70); the lettered inserts are 82A, 82B
            # and 82C; every record has a lender, a title and an artist.
            'plain_range': (1, 196),
            'absent_numbers': [66, 67, 68, 69],
            'lettered': {'82A', '82B', '82C'},
            'no_lender': 0,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1900',
        'file': 'aws-1900.json',
        'title': 'Illustrated Catalogue of the Thirty-Third Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the Waldorf-Astoria, New York',
        'venue': 'Waldorf-Astoria, New York',
        'dates': '5 – 17 February 1900',
        'year': 1900,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1900',
        'source': 'Printed catalogue (New York, 1900); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The thirty-third annual exhibition of the American Water Color Society. '
                  'This year the exhibition leaves the National Academy of Design, its '
                  'home throughout the earlier volumes in this run, for the Galleries '
                  'of the Waldorf-Astoria, New York, entered from Main 33rd Street. '
                  'This catalogue keeps the form of 1897, 1898 and 1899 for a fourth '
                  'year: its body has no “Owner or Price” column at all — number, '
                  'subject and artist only — so no price and no owner is printed for '
                  'any work, and no record here carries a price note or a lender; the '
                  'book’s notices still say that prices include frames, and prices '
                  'were evidently to be had at the desk in the gallery. The hang is '
                  'arranged not by gallery but by room, in one continuous numbering: '
                  'the Large Room holds nos. 1–169, with four lettered inserts — '
                  '143a and 143b after no. 143, 169a and 169b after no. 169 — and the '
                  'Small Room nos. 170–256. Nineteen works are illustrated in the '
                  'catalogue, each flagged in its record’s note on the evidence of '
                  'the captions of the plates alone — a change from 1897–1899, for '
                  'this book prints no “(Illustration).” mark against any entry in '
                  'its body at all; nineteen captioned plates are bound in, the '
                  'plate of no. 16, J. G. Brown’s “Dreamers”, serving as the '
                  'frontispiece. Twelve catalogue numbers were lost or garbled in '
                  'the scan and have been restored from their sequence position, '
                  'each flagged in its record’s note — nos. 11–21, whose tens figures '
                  'the scan drops wholesale on the first catalogue page, and '
                  'no. 111; the book’s own index corroborates the restored numbers '
                  'and is the cleanest index of the ten volumes, agreeing with the '
                  'body on every point the scan lets it be read, and citing all four '
                  'lettered inserts. Every catalogue page was read against the page '
                  'images during the parse, as with the earlier catalogues. A handful '
                  'of artist names and titles stand exactly as the scan reads them — '
                  'the garbles are the scan’s, not the catalogue’s — and have not '
                  'been corrected; the book’s own spellings likewise stand as '
                  'printed — it prints “Venice, from the San Giorgia” (no. 14), '
                  '“Puetra del Patro Machuca, Alhambra” (no. 149) and “Campodoglio, '
                  'from Roman Forum” (no. 148), and McCord’s name in full, “George '
                  'H. McCord”, at nos. 172 and 181, “Geo. H. McCord” elsewhere. The '
                  'Wm. T. Evans Prize was $300 this year, as in 1895–1899.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 260,
            'sections': {'Large Room': 173, 'Small Room': 87},
            # Plain catalogue numbers run 1–256 complete, in two
            # contiguous room blocks (Large Room 1–169 with its four
            # lettered inserts, Small Room 170–256), with no gaps;
            # the lettered inserts are 143a, 143b, 169a and 169b;
            # twelve numbers (11–21 and 111) were restored from
            # their sequence position and are flagged in their
            # records' notes. The catalogue prints no prices and no
            # owners at all this year, so no record names a lender;
            # no record prints a medium; every record has an artist
            # and a title.
            'plain_range': (1, 256),
            'lettered': {'143a', '143b', '169a', '169b'},
            'no_lender': 260,
            'no_medium': 260,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1901',
        'file': 'aws-1901.json',
        'title': 'Illustrated Catalogue of the Thirty-Fourth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the Building, formerly National Academy of Design, New York',
        'venue': 'National Academy of Design, New York',
        'dates': '11 February – 28 March 1901',
        'year': 1901,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1901',
        'source': 'Printed catalogue (New York, 1901); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The thirty-fourth annual exhibition of the American Water Color Society. '
                  'This year the exhibition returns to its old home — the galleries '
                  'of the building formerly the National Academy of Design, at '
                  'Twenty-Third Street and Fourth Avenue — after 1900’s single '
                  'year at the Waldorf-Astoria. This catalogue keeps the form of '
                  '1897, 1898, 1899 and 1900 for a fifth year: its body has no '
                  '“Owner or Price” column at all — number, subject and artist '
                  'only — so no price and no owner is printed for any work, and '
                  'no record here carries a price note or a lender; the book’s '
                  'notices still say that prices include frames, and inquiries in '
                  'regard to works for sale were to be made at the desk in the '
                  'gallery. The hang is arranged by gallery again — 1900’s two '
                  'rooms are gone — in one continuous numbering with no lettered '
                  'inserts: the North Gallery holds nos. 1–96, the East Gallery '
                  'nos. 97–172, the South Gallery nos. 173–321, the West Gallery '
                  'nos. 322–427 and the Corridor nos. 428–500. Twenty-two works '
                  'are illustrated in the catalogue, each flagged in its record’s '
                  'note on the evidence of the captions of the plates alone — as '
                  'in 1900, this book prints no “(Illustration).” mark against '
                  'any entry in its body at all; twenty-two captioned plates are '
                  'bound in, the plate of no. 131 serving as the frontispiece, '
                  'and sixteen of them are landscape plates whose captions stand '
                  'vertically along the plate’s edge and appear nowhere in the '
                  'scan’s text layer. Six catalogue numbers were lost or garbled '
                  'in the scan and have been restored from their sequence '
                  'position, each flagged in its record’s note — nos. 111 and '
                  '390, whose printed figures the scan loses outright, and nos. '
                  '113, 115 and 313, of which it reads only the last figure; '
                  'no. 141’s record carries a second note besides: the East '
                  'Gallery leaf is bound into this scan twice, in two different '
                  'print states — the copy parsed here omits no. 141 in print, '
                  'while the second copy prints it but omits nos. 142–144 — and '
                  'no. 141’s artist and title are read from the second copy’s '
                  'printed page, the book’s own index citing all four numbers. '
                  'No. 105’s number was reunited with its displaced printed '
                  'figures and carries no flag. The scan’s last leaf is a '
                  'frontispiece from another year’s catalogue — “35. '
                  'Puppies.—J. G. Brown” — and is given no record here; no. 35 '
                  'in this catalogue is Charles Warren Eaton’s “Evening in '
                  'Holland”. Every catalogue page was read against the page '
                  'images during the parse, as with the earlier catalogues, and '
                  'the book’s own index of artists was parsed as a cross-check; '
                  'the index carries faults of its own — it prints “Walter, '
                  'Horatio” for Walker at nos. 227 and 242, cites Otto Stark’s '
                  'no. 369 as “309” and Clark G. Voorhees’s no. 58 as “68”, and '
                  'files no. 342 under Moser where the body prints Moses — and '
                  'the body governs throughout. A handful of artist names and '
                  'titles stand exactly as the scan reads them — the garbles '
                  'are the scan’s, not the catalogue’s — and have not been '
                  'corrected: Léon Moran stands as “L£on Moran” at nos. 202, '
                  '391 and 396, as “L6on Moran” at no. 208 and unaccented at '
                  'no. 165. The book’s own spellings likewise stand as printed '
                  '— it prints “Rio St. Fraraco, Venice” (no. 212), “Canonicut” '
                  '(no. 294), “SS. Giovanni Paolo” (no. 425) and “Cadennabbia” '
                  '(no. 439), and the artist of nos. 133 and 272 under both '
                  '“Ohlefeld” and “Ihlefeld”. The Wm. T. Evans Prize was $300 '
                  'this year, as in 1895–1900.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 500,
            'sections': {'North Gallery': 96, 'East Gallery': 76,
                         'South Gallery': 149, 'West Gallery': 106,
                         'Corridor': 73},
            # Plain catalogue numbers run 1–500 complete, in five
            # contiguous blocks (North 1–96, East 97–172, South
            # 173–321, West 322–427, Corridor 428–500), with no gaps
            # and no lettered inserts; six numbers (111, 113, 115,
            # 141, 313 and 390) were restored from their sequence
            # position and are flagged in their records' notes. The
            # catalogue prints no prices and no owners at all this
            # year, so no record names a lender; no record prints a
            # medium; every record has an artist and a title.
            'plain_range': (1, 500),
            'lettered': set(),
            'no_lender': 500,
            'no_medium': 500,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'guildhall-1901',
        'file': 'guildhall-1901.json',
        'title': 'Descriptive and Biographical Catalogue of the Exhibition of the Works of Spanish Painters',
        'subtitle': 'By A. G. Temple, F.S.A., Director of the Art Gallery',
        'venue': 'Art Gallery of the Corporation of London (Guildhall Art Gallery)',
        'dates': '30 April – 31 July 1901',
        'year': 1901,
        'organiser': 'A. G. Temple',
        'label': 'Guildhall 1901',
        'source': 'Internet Archive item descriptivebiogr00guil_0 (Getty scan)',
        'notes': ('Gallery III is given over to Velasquez, with a life of the painter; Gallery IV '
                  'opens with a life of Fortuny. This copy is the pre-opening issue, marked '
                  '“Under revision” on its cover; the records stand as that text prints them. '
                  'Three numbers have been restored from their sequence position, each flagged; '
                  'no. 91 is entered under “Painter unknown”, as printed; seven entries at the end '
                  'are etchings and lithographs entered by heading only, with no medium or size '
                  'printed. Graves’s Century of Loan Exhibitions mixes this exhibition with another '
                  'Guildhall show of 1901; he keys 197 of these 209 numbers and covers 200 in '
                  'substance — the printed catalogue is the authority here.'),
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 209,
            'sections': {'Gallery I': 48, 'Gallery II': 50, 'Gallery III': 39, 'Gallery IV': 72},
            # Plain catalogue numbers run 1–208 with no gaps; the only
            # lettered insert is 73A; every record has a lender and a
            # title; exactly one record has no artist (no. 91, entered
            # under "Painter unknown").
            'plain_range': (1, 208),
            'lettered': {'73A'},
            'no_lender': 0,
            'no_title': 0,
            'no_artist': 1,
        },
    },
    {
        'id': 'aws-1902',
        'file': 'aws-1902.json',
        'title': 'Illustrated Catalogue of the Thirty-Fifth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the American Art Galleries, Madison Square South, New York',
        'venue': 'American Art Galleries, Madison Square South, New York',
        'dates': '21 April – 4 May 1902',
        'year': 1902,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1902',
        'source': 'Printed catalogue (New York, 1902); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The thirty-fifth annual exhibition of the American Water Color Society. '
                  'This year the exhibition is held at the American Art Galleries, '
                  'Madison Square South, New York, under the management of the '
                  'American Art Association. This catalogue changes the form of '
                  'the earlier volumes entirely: the galleries of 1891–1901 are '
                  'gone, and the body is arranged alphabetically by artist — each '
                  'artist’s heading, surname first, with the artist’s address '
                  'printed beneath it (the addresses are not carried into these '
                  'records), followed by that artist’s works, the works numbered '
                  'continuously 1–479 down the alphabet, all standing in the '
                  'single section the book itself heads “CATALOGUE”; the 479 '
                  'works stand under 222 artists’ headings as printed. The book '
                  'keeps the price-less form of 1897–1901 for a sixth year: there '
                  'is no “Owner or Price” column at all, so no price and no owner '
                  'is printed for any work, and no record here carries a price '
                  'note or a lender; the book’s notices still say that prices '
                  'include frames, and inquiries in regard to works for sale were '
                  'to be made at the desk in the gallery. Twenty-one works are '
                  'illustrated in the catalogue, each flagged in its record’s '
                  'note — the illustration evidence returns to the body this '
                  'year, each illustrated work carrying a bracketed '
                  '“[Illustration]” mark after its title — and the twenty-one '
                  'agree exactly with the book’s own List of Illustrations; '
                  'twenty plate leaves are bound in, but the plate for no. 35, '
                  'J. G. Brown’s “Puppies”, named in the List and marked in the '
                  'body, is not bound in this copy. Three catalogue numbers were '
                  'lost or garbled in the scan and have been restored from their '
                  'sequence position, each flagged in its record’s note — no. 1, '
                  'and nos. 110 and 111, whose printed lines the scan fuses into '
                  'two lines of interleaved type, so that neither title can be '
                  'read from the scan in its own order; those two titles are read '
                  'from the printed page — no. 110 is “Woodside, Maine” and '
                  'no. 111 “The Old Road”, the reverse of the order in which the '
                  'scan’s fragments stand — and each of those two records '
                  'carries a second note recording the fusion. The book prints '
                  'no artist index this year, so no index cross-check was '
                  'possible; its member lists were used only to corroborate name '
                  'forms. Every catalogue page was read against the page images '
                  'during the parse, as with the earlier catalogues. One heading '
                  'stands truncated in the book itself — “Of, George F., Jr.” '
                  '(nos. 298–299), the surname cut off in print, with no letters '
                  'before the “OF” — and one heading prints “Deceased” in place '
                  'of the artist’s address: C. Harry Eaton (nos. 107–109), whose '
                  'three records carry a note. A handful of artist names and '
                  'titles stand exactly as the scan reads them — the garbles are '
                  'the scan’s, not the catalogue’s — and have not been '
                  'corrected: the scan drops the printed accent in “Gruyere” '
                  '(no. 73), in Léon Moran’s name (nos. 246–252) and in '
                  '“Sandor, Mathias” (no. 375). The book’s own spellings '
                  'likewise stand as printed — it prints “Guidecca Canal, '
                  'Venice” (no. 415), “Guenn” (no. 314), “Lowery Day, Grand '
                  'Manan” (no. 25), “The Mosque of Tezzir Pasha Akka” (no. 132) '
                  'and “Caskel, Glen Columbkille” (no. 44). The Wm. T. Evans '
                  'Prize was $300 this year, as in 1895–1901; the book’s list '
                  'of past winners ends with the 1901 winner, Edward H. '
                  'Potthast’s “A Reverie”.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 479,
            'sections': {'Catalogue': 479},
            # Plain catalogue numbers run 1–479 complete down the
            # alphabet, in the single section "Catalogue", with no
            # gaps and no lettered inserts; three numbers (1, 110
            # and 111) were restored from their sequence position
            # and are flagged in their records' notes. The catalogue
            # prints no prices and no owners at all this year, so no
            # record names a lender; no record prints a medium;
            # every record has an artist and a title.
            'plain_range': (1, 479),
            'lettered': set(),
            'no_lender': 479,
            'no_medium': 479,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'guildhall-1902',
        'file': 'guildhall-1902.json',
        'title': 'Catalogue of the Exhibition of a Selection of Works by French and English Painters of the Eighteenth Century',
        'subtitle': 'With Descriptive and Biographical Notes',
        'venue': 'Art Gallery of the Corporation of London (Guildhall Art Gallery)',
        'dates': '22 April – 26 July 1902',
        'year': 1902,
        'organiser': 'A. G. Temple',
        'label': 'Guildhall 1902',
        'source': 'Internet Archive item catalogueofexhib00guil (Getty scan)',
        'notes': ('One number has been restored from its sequence position, flagged in its record; '
                  'five sizes are not printed or are illegible in the scan, and six more are read '
                  'with Graves’s corroboration, each flagged. Two entries are headed “French School” '
                  'in place of a by-line, as printed. Graves’s Century of Loan Exhibitions keys 124 '
                  'of these 153 numbers and covers 136 in substance, folding eleven Gainsboroughs '
                  'into one digest record and missing all seven Lancrets — the printed catalogue is '
                  'the authority here.'),
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 153,
            'sections': {'Gallery I': 52, 'Gallery II': 37, 'Gallery III': 14, 'Gallery IV': 50},
            # Plain catalogue numbers run 1–151 with no gaps; the
            # lettered inserts are 13A and 126A; every record has a
            # lender, a title, an artist and a medium.
            'plain_range': (1, 151),
            'lettered': {'13A', '126A'},
            'no_lender': 0,
            'no_title': 0,
            'no_artist': 0,
            'no_medium': 0,
        },
    },
    {
        'id': 'aws-1903',
        'file': 'aws-1903.json',
        'title': 'Illustrated Catalogue of the Thirty-Sixth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the American Art Galleries, Madison Square South, New York',
        'venue': 'American Art Galleries, Madison Square South, New York',
        'dates': '20 – 30 April 1903',
        'year': 1903,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1903',
        'source': 'Internet Archive item 1903AWS (Philadelphia Museum of Art copy)',
        'notes': ('The thirty-sixth annual exhibition of the American Water Color Society. '
                  'This year the exhibition is held at the American Art Galleries, '
                  'Madison Square South, New York, under the management of the '
                  'American Art Association, as in 1902; the copy recorded here is '
                  'the Internet Archive’s digitisation of the Philadelphia Museum '
                  'of Art’s copy (item 1903AWS), not one of the Frick Library scans '
                  'the rest of the run comes from. The catalogue keeps the form of '
                  '1902 entire: the galleries are gone, and the body is arranged '
                  'alphabetically by artist — each artist’s heading, surname '
                  'first, with the artist’s address printed beneath it (the '
                  'addresses are not carried into these records), followed by that '
                  'artist’s works, the works numbered continuously 1–299 down the '
                  'alphabet, all standing in the single section the book itself '
                  'heads “CATALOGUE”; the 299 works stand under 158 artists’ '
                  'headings as printed. The book keeps the price-less form of '
                  '1897–1902 for a seventh year: there is no “Owner or Price” '
                  'column at all, so no price and no owner is printed for any '
                  'work, and no record here carries a price note or a lender; the '
                  'book’s notices still direct buyers to the desk, payments to the '
                  'order of the American Art Association, and state that prices '
                  'include frames. Sixteen works are illustrated in the '
                  'catalogue, each flagged in its record’s note — each illustrated '
                  'work carrying a bracketed “[Illustration]” mark after its '
                  'title — and the sixteen agree exactly with the book’s own List '
                  'of Illustrations; all sixteen plates are bound in, no. 26 '
                  'serving as the frontispiece, and seven of the plate captions '
                  'print vertically at the leaf’s right side and never reach the '
                  'scan’s text layer, so every caption was read from its rendered '
                  'leaf. Two catalogue numbers were lost or garbled in the scan '
                  'and have been restored from their sequence position, each '
                  'flagged in its record’s note — no. 118, whose figure the scan '
                  'reads “lIS.”, the same garble it makes of no. 115’s figure, and '
                  'no. 206, read “zoo.”, the same garble as no. 200’s; both stand '
                  'correctly in print. The book prints no artist index this year, '
                  'so no index cross-check was possible; its member lists were '
                  'cross-checked against the headings’ marks instead — every '
                  'artist whose heading carries the Society’s mark stands in the '
                  'member lists, and three members’ headings print no mark at '
                  'all, the book’s own inconsistencies, the records standing as '
                  'printed: Geo. H. Smillie (nos. 257–261), F. Hopkinson Smith '
                  '(nos. 262–264) and Wm. J. Whittemore (no. 288). One heading '
                  'prints “Deceased” in place of the artist’s address: Henry '
                  'Farrer (nos. 75–91), whose seventeen records carry a note. '
                  'Every catalogue page was read against the page images during '
                  'the parse, as with the earlier catalogues. A handful of titles '
                  'stand exactly as the scan reads them — the garbles are the '
                  'scan’s, not the catalogue’s — and have not been corrected: '
                  '“The Wauderer” (no. 15), “Sheep on the Dnnes” (no. 48), '
                  '“Suuset Glow” (no. 97) and “The Damascns Blade” (no. 239) '
                  'among them. The book’s own spellings likewise stand as '
                  'printed — it prints “Over High Haith” (no. 56), “Innsbrook” '
                  '(no. 259), “Girl in Kimona” (no. 298) and “Fujiyama on a '
                  'Winters Eve” (no. 299); and one heading, “Hilderbrandt, Howard '
                  'L.”, is print-accurate with the R and stands uncorrected. The '
                  'Wm. T. Evans Prize was $300 this year, as in 1895–1902; the '
                  'book’s list of past winners ends with the 1902 winner, Arthur '
                  'I. Keller’s “The Finishing Touches”, and the 1903 award is not '
                  'recorded in this book.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 299,
            'sections': {'Catalogue': 299},
            # Plain catalogue numbers run 1–299 complete down the
            # alphabet, in the single section "Catalogue", with no
            # gaps and no lettered inserts; two numbers (118 and
            # 206) were restored from their sequence position and
            # are flagged in their records' notes. The catalogue
            # prints no prices and no owners at all this year, so
            # no record names a lender; no record prints a medium;
            # every record has an artist and a title.
            'plain_range': (1, 299),
            'lettered': set(),
            'no_lender': 299,
            'no_medium': 299,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'guildhall-1903',
        'file': 'guildhall-1903.json',
        'title': 'Catalogue of the Exhibition of a Selection of Works by Early and Modern Painters of the Dutch School. With Descriptive and Biographical Notes',
        'subtitle': 'By A. G. Temple, F.S.A., Director of the Art Gallery',
        'venue': 'Art Gallery of the Corporation of London (Guildhall Art Gallery)',
        'dates': '28 April – 25 July 1903',
        'year': 1903,
        'organiser': 'A. G. Temple',
        'label': 'Guildhall 1903',
        'source': 'Internet Archive item catalogueofexhib00guil_5 (Getty scan)',
        'notes': ('The Twelfth Exhibition of the Guildhall series. Gallery I held the Gassiot '
                  'bequest as part of the exhibition, but the catalogue prints no list of it, so '
                  'those works are not recorded here. Eight catalogue numbers have been restored '
                  'from their sequence position, each flagged in its record’s note. No. 100’s '
                  'heading is lost in the scan — its artist and lender come from the catalogue’s '
                  'own indexes, and its title, medium and size are not recorded. A printed notice '
                  'in the catalogue records that nos. 137, 162 and 187 were returned to their '
                  'owners in early June. Graves’s Century of Loan Exhibitions keys 144 of these '
                  '196 numbers and covers 158 in substance, lacking 38 outright — the printed '
                  'catalogue is the authority here.'),
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 196,
            'sections': {'Galleries II and III': 133, 'Gallery IV': 63},
            # Plain catalogue numbers run 1–195 with no gaps and no
            # absent numbers; the only lettered insert is 187A; every
            # record has an artist and a lender; exactly one record
            # has no title (no. 100, whose heading is lost in the
            # scan); 33 records print no medium.
            'plain_range': (1, 195),
            'lettered': {'187A'},
            'no_lender': 0,
            'no_title': 1,
            'no_artist': 0,
            'no_medium': 33,
        },
    },
    {
        'id': 'aws-1904',
        'file': 'aws-1904.json',
        'title': 'Illustrated Catalogue of the Thirty-Seventh Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the American Art Galleries, Madison Square South, New York',
        'venue': 'American Art Galleries, Madison Square South, New York',
        'dates': '29 April – 13 May 1904',
        'year': 1904,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1904',
        'source': 'Internet Archive item 1904AWS (Philadelphia Museum of Art copy)',
        'notes': ('The thirty-seventh annual exhibition of the American Water Color Society. '
                  'This year the exhibition is held at the American Art Galleries, '
                  'Madison Square South, New York, under the management of the '
                  'American Art Association, as in 1902 and 1903; the copy '
                  'recorded here is the Internet Archive’s digitisation of the '
                  'Philadelphia Museum of Art’s copy (item 1904AWS), not one of '
                  'the Frick Library scans the rest of the run comes from — this '
                  'copy carries the owner’s stamp of the exhibiting artist '
                  'J. C. Nicoll and a pencilled “May 1911”. The catalogue keeps '
                  'the form of 1902 and 1903 entire: the body is arranged '
                  'alphabetically by artist — each artist’s heading, surname '
                  'first, with the artist’s address printed beneath it (the '
                  'addresses are not carried into these records), followed by '
                  'that artist’s works, the works numbered 1–345 down the '
                  'alphabet with four lettered inserts the book prints with a '
                  'capital letter after the figure — no. 167A, Percival '
                  'De Luce’s “Solid Comfort”; nos. 270A and 270B, Alexander '
                  'Schilling’s “Spring” and “Hay Stacks”; and no. 321A, Horatio '
                  'Walker’s “Shepherdess and Sheep” — 349 works in all, standing '
                  'in the single section the book itself heads “CATALOGUE”, '
                  'under 184 artists’ headings as printed. The book keeps the '
                  'price-less form of 1897–1903 for an eighth year: there is no '
                  '“Owner or Price” column at all, so no price and no owner is '
                  'printed for any work, and no record here carries a price '
                  'note or a lender; no size or medium is printed for any entry '
                  'either — the absence was verified directly, a sweep of the '
                  'catalogue body’s text finding no “$”, “price”, “loaned”, '
                  '“owner” or “for sale” token anywhere in it. The book’s '
                  'notices still direct buyers to the desk, payments “to the '
                  'order of the American Art Association, Managers”, and state '
                  'that prices include frames. Sixteen works are illustrated '
                  'in the catalogue, each flagged in its record’s note — each '
                  'illustrated work carrying a bracketed “[Illustration]” mark '
                  'after its title — and the sixteen agree exactly with the '
                  'book’s own List of Illustrations; all sixteen plates are '
                  'bound in, no. 16, J. G. Brown’s “Making a Soaker”, serving '
                  'as the frontispiece, and five of the plate captions print '
                  'vertically at the leaf’s right side and never reach the '
                  'scan’s text layer, so every caption was read from its '
                  'rendered leaf. Two entries stand transposed in print: Harry '
                  'Fenn’s no. 91, “Mill Street, Warwick”, is printed above his '
                  'no. 90, “A Surrey Garden” — the records stand in the printed '
                  'order, each under its printed number, each carrying a note. '
                  'Three catalogue numbers were lost or garbled in the scan '
                  'and have been restored from their sequence position, each '
                  'flagged in its record’s note — no. 8, whose printed figure '
                  'the scan reads as the letter “K”, and nos. 98 and 180, whose '
                  'figures it reads “gS.” and “ISo.”, the 5/8 confusion of 1903 '
                  'in both; all three stand correctly in print. One entry '
                  'carries a printed designation after its title: no. 318, '
                  'T. De Thulstrup’s “Three Generals”, whose bracketed '
                  '“[A Sketch]” stands in the record’s note, not its title. '
                  'The book prints no artist index this year, so no index '
                  'cross-check was possible; its member lists were '
                  'cross-checked against the headings’ marks instead — every '
                  'artist whose heading carries the Society’s mark stands in '
                  'the member lists (52 distinct marked artists, 150 records '
                  'under marked headings), and no heading prints “Deceased” in '
                  'place of an address this year. Every catalogue page was '
                  'read against the page images during the parse, as with the '
                  'earlier catalogues. The book’s own spellings stand as '
                  'printed — it prints “Dusk of River Launs” (no. 214), '
                  '“Cyklamen” (no. 254) and “Mohigan Bluffs” (no. 259), not '
                  'Mohegan; the body prints no. 222’s title with a comma, '
                  '“Night, before Rain”, where the List of Illustrations and '
                  'the plate caption print it without, and the record follows '
                  'the body; and the List prints “Chicadees” for no. 13 where '
                  'the body and the record print “Chickadees”. The Wm. T. '
                  'Evans Prize was $300 this year, as in 1895–1903; the book’s '
                  'list of past winners runs 1888–1903 and ends with the 1903 '
                  'winner, Colin Campbell Cooper’s “Sky Scrapers, Broad St., '
                  'New York” — so the 1903 award, unrecorded in the 1903 book, '
                  'is recorded here; the 1904 award is not recorded in this '
                  'book.'),
        # The parse stores the plain catalogue numbers as integers
        # and the lettered inserts as strings; the built file
        # carries them all as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 349,
            'sections': {'Catalogue': 349},
            # Plain catalogue numbers run 1–345 complete down the
            # alphabet, in the single section "Catalogue"; the
            # lettered inserts are 167A, 270A, 270B and 321A; three
            # numbers (8, 98 and 180) were restored from their
            # sequence position and are flagged in their records'
            # notes. The catalogue prints no prices and no owners
            # at all this year, so no record names a lender; no
            # record prints a medium; every record has an artist
            # and a title.
            'plain_range': (1, 345),
            'lettered': {'167A', '270A', '270B', '321A'},
            'no_lender': 349,
            'no_medium': 349,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'guildhall-1904',
        'file': 'guildhall-1904.json',
        'title': 'Catalogue of The Exhibition of Works by Irish Painters',
        'subtitle': 'With Descriptive and Biographical Notes',
        'venue': 'Art Gallery of the Corporation of London (Guildhall Art Gallery)',
        'dates': '31 May – 23 July 1904',
        'year': 1904,
        'organiser': 'Hugh P. Lane',
        'label': 'Guildhall 1904',
        'source': 'Internet Archive item catalogueofexhib00guil_7 (Getty scan)',
        'notes': ('Catalogue no. 258 does not exist in the printed catalogue — a gap in the original numbering, '
                  'not a lost record. 27 catalogue numbers were illegible in the scan and have been restored from '
                  'their sequence position; each is flagged in its record’s note, shown under the title. '
                  'Some entries print no size, medium or lender, and none has been inferred. '
                  'The catalogue’s text carries ordinary OCR noise, so the odd title or name is garbled. '
                  'The catalogue illustrates 47 of the works on unnumbered plate leaves; each plate is '
                  'shown beside its record, cropped from the catalogue’s own pages — the caption printed '
                  'with the plate is the evidence for the match. One further plate (a portrait captioned '
                  '“John Lavery, No. 170”) is not shown: the catalogue’s own entry no. 170 is Norman '
                  'Garstin’s “Moulin de la Ville”, so the plate cannot be assigned without guessing.'),
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 466,
            'sections': {'Gallery I': 72, 'Gallery II': 58,
                         'Gallery III': 64, 'Gallery IV (Water Colours)': 272},
            'absent_numbers': [258],
        },
    },
    {
        'id': 'aws-1905',
        'file': 'aws-1905.json',
        'title': 'Catalogue of the Thirty-Eighth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the National Arts Club, New York',
        'venue': 'National Arts Club, New York',
        'dates': '10 – 27 March 1905',
        'year': 1905,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1905',
        'source': 'Internet Archive item 1905AWS (Metropolitan Museum Library copy)',
        'notes': ('The thirty-eighth annual exhibition of the American Water Color Society — '
                  'a much smaller show than the years around it, held at the National '
                  'Arts Club, 37–39 West Thirty-Fourth Street, New York, by courtesy '
                  'of the National Arts Club; the copy recorded here is the Internet '
                  'Archive’s digitisation of the Metropolitan Museum Library’s copy '
                  '(item 1905AWS), not one of the Frick Library scans the rest of the '
                  'run comes from. The catalogue keeps the alphabetical arrangement '
                  'of 1902–1904 for a last year: the body is arranged alphabetically '
                  'by artist — each artist’s heading, surname first, with the '
                  'artist’s address printed beneath it (the addresses are not '
                  'carried into these records), followed by that artist’s works, '
                  'the works numbered 1–69 down the alphabet with four lettered '
                  'inserts the book prints — no. 5A, J. G. Brown’s “Puzzling It '
                  'Out”; no. 26A, Winslow Homer’s “Pulling in the Anchor”, which '
                  'stands at the foot of its page and was missed by the search '
                  'that first located this book, which reported 72 entries; and '
                  'nos. 66A and 66B, Ross Turner’s “Summer” and “The Ship of '
                  'Parsus” — 73 works in all, standing in the single section the '
                  'book itself heads “Catalogue”, under 47 artists’ headings as '
                  'printed. The book keeps the price-less form of the years since '
                  '1897 for a ninth year: no price is printed against any entry '
                  'and no owner or lender is named for any entry, so no record '
                  'here carries a price note or a lender; no size or medium is '
                  'printed for any entry either. The book’s notices still direct '
                  'buyers to inquire at the desk, payments to be made before the '
                  'close of the exhibition “to the order of James Symington, '
                  'Treasurer”, under the standing line “PRICES INCLUDE FRAMES”. '
                  'Unlike 1902–1904, no heading carries the Society’s “A.W.C.S.” '
                  'mark this year, and the notices do not explain one: no artist '
                  'string carries it. The book is not styled “Illustrated”, '
                  'prints no List of Illustrations and carries no illustration '
                  'mark against any entry, and there are no plates: no work is '
                  'illustrated in the catalogue. One catalogue number was lost '
                  'or garbled in the scan and has been restored from its '
                  'sequence position, flagged in its record’s note — no. 33, '
                  'Léon Moran’s “ Day Dreams ”, whose printed figure the scan '
                  'garbles beyond reading; the figure stands correctly in '
                  'print. The book prints no artist index, so the member rolls '
                  'were cross-checked against the body instead: all 47 body '
                  'surnames stand in the rolls. Every catalogue page was read '
                  'against the page images during the parse, as with the '
                  'earlier catalogues. Three titles stand exactly as the scan '
                  'reads them, their punctuation the scan’s, not the '
                  'catalogue’s — “The Norman Staircase. Canterburv” (no. 13), '
                  '“The Silversmith’s Bazaar. Damascus” (no. 21) and “Along the '
                  'Canal, Muiden. Holland” (no. 23) — and have not been '
                  'corrected; no. 5’s “A Bit ot Beach” is the book’s own '
                  'misprint, print and scan agreeing, and “The Ship of Parsus” '
                  '(no. 66B) stands as printed. The Wm. T. Evans Prize was $300 '
                  'this year, as in 1895–1904; the book’s list of winners runs '
                  '1888–1905 complete, and its latest line is this year’s award '
                  'itself: 1905, W. Granville Smith, “The Bay” — which hangs in '
                  'this body as no. 63; the same list’s 1904 line names Charles '
                  'Menté’s “The Old Mill Dam in Winter”.'),
        # The parse stores the plain catalogue numbers as integers
        # and the lettered inserts as strings; the built file
        # carries them all as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 73,
            'sections': {'Catalogue': 73},
            # Plain catalogue numbers run 1–69 complete down the
            # alphabet, in the single section "Catalogue"; the
            # lettered inserts are 5A, 26A, 66A and 66B; one number
            # (33) was restored from its sequence position and is
            # flagged in its record's note. The catalogue prints no
            # prices and no owners at all this year, so no record
            # names a lender; no record prints a medium; every
            # record has an artist and a title.
            'plain_range': (1, 69),
            'lettered': {'5A', '26A', '66A', '66B'},
            'no_lender': 73,
            'no_medium': 73,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1906',
        'file': 'aws-1906.json',
        'title': 'Illustrated Catalogue of the Thirty-Ninth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the American Fine Arts Galleries, 215 West 57th Street, New York',
        'venue': 'American Fine Arts Galleries, 215 West 57th Street, New York',
        'dates': '3 – 26 May 1906',
        'year': 1906,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1906',
        'source': 'Printed catalogue (New York, 1906); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The thirty-ninth annual exhibition of the American Water Color Society, '
                  'held at the American Fine Arts Galleries, 215 West 57th Street, '
                  'New York. After the alphabetical catalogues of 1902–1905 the book '
                  'returns to the hanging order of 1891–1901: the works are numbered '
                  'continuously 1–593 through five galleries — the South Gallery '
                  '(nos. 1–128), the Central Gallery (nos. 129–242, sub-headed '
                  '“ETCHINGS”), the East Gallery (nos. 243–328) and the West Gallery '
                  '(nos. 329–416), both sub-headed “DRAWINGS FOR ILLUSTRATION IN '
                  'BLACK AND WHITE, AND COLOR”, and the Vanderbilt Gallery '
                  '(nos. 417–593), the largest of the five — 594 records in all, '
                  'standing under 227 artists’ headings, 208 of the records carrying '
                  'the Society’s “A.W.C.S.” mark. The price element returns with the '
                  'galleries, after the nine price-less years 1897–1905: under each '
                  'title stands a price, or a lender line (“Loaned by …”, three of '
                  'them in the form “Owner,”), or nothing — 427 works are priced '
                  'for sale in the catalogue, the price standing in each record’s '
                  'note and the prices including frames, 75 name a lender and 92 '
                  'have neither; the dearest work is Horatio Walker’s “The First '
                  'Snow” (no. 437), priced at $1,200. One number is printed twice: '
                  'no. 368, Arthur I. Keller’s “Illustration, Bret Harte’s ‘Her '
                  'Letter’”, stands twice in succession in the West Gallery, the '
                  'same number, title and price repeated — a duplication in the '
                  'book, not in the scan — and both printings are recorded, each '
                  'flagged in its note, so the West Gallery’s 88 numbers carry 89 '
                  'records. Eighteen works are illustrated in the catalogue, each '
                  'flagged in its record’s note; the body prints no illustration '
                  'marks, so the illustrated works are named by the book’s List of '
                  'Illustrations, and all eighteen plates are bound in this copy. '
                  'Three catalogue numbers were lost or garbled in the scan and '
                  'have been restored from their sequence position, each flagged '
                  'in its record’s note: nos. 110 and 111, whose number lines reach '
                  'the scan only as debris, and no. 584 — the book’s own misprint, '
                  'which prints “548.” for F. Luis Mora’s “The Keeper of the Bulls” '
                  'where the sequence and the book’s own index prove 584. The '
                  'artists’ addresses, which stood under the headings in 1891–1902, '
                  'stand only in the book’s artist index this year and are not '
                  'carried into these records; the index was cross-checked against '
                  'the body during the parse and the body governs every '
                  'disagreement between them. No medium and no size are printed '
                  'for any entry. A handful of names and titles stand exactly as '
                  'the scan reads them — “Hardenberqh” and “The Cenitury Company” '
                  'among them — and have not been corrected. The Wm. T. Evans Prize '
                  'was $300 this year, as in 1895–1902; the book’s list of past '
                  'winners runs 1888–1905, its latest line the 1905 award, '
                  'W. Granville Smith’s “The Bay”.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 594,
            'sections': {'South Gallery': 128, 'Central Gallery': 114,
                         'East Gallery': 86, 'West Gallery': 89,
                         'Vanderbilt Gallery': 177},
            # Plain catalogue numbers run 1–593 complete through the
            # five galleries in the order hung (South 1–128, Central
            # 129–242, East 243–328, West 329–416, Vanderbilt
            # 417–593), with no gaps and no lettered inserts; ONE
            # number is printed twice in the book — no. 368 (Arthur
            # I. Keller, West Gallery), the same entry typeset twice
            # in succession — and both printings are recorded, so
            # 593 numbers carry 594 records. Three numbers (110, 111
            # and 584) were restored from their sequence position and
            # are flagged in their records' notes. 427 records carry
            # a price in the note, 75 name a lender and 92 have
            # neither; no record prints a medium or a size; every
            # record has an artist and a title.
            'plain_range': (1, 593),
            'lettered': set(),
            'duplicated': {'368': 2},
            'no_lender': 519,
            'no_medium': 594,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'guildhall-1906',
        'file': 'guildhall-1906.json',
        'title': 'Catalogue of the Exhibition of Works by Flemish and Modern Belgian Painters',
        'subtitle': 'By A. G. Temple, F.S.A., Director of the Art Gallery of the Corporation of London',
        'venue': 'Art Gallery of the Corporation of London (Guildhall Art Gallery)',
        'dates': '3 May – 28 July 1906',
        'year': 1906,
        'organiser': 'A. G. Temple',
        'label': 'Guildhall 1906',
        'source': 'Internet Archive item catalogueofexhib00temp_1 (Getty scan)',
        'notes': ('The Fourteenth Exhibition of the Guildhall series. This copy of the catalogue '
                  'is the pre-opening issue, marked “UNDER REVISION” on its cover; the records '
                  'stand as that text prints them. Twenty-seven catalogue numbers have been '
                  'restored from their sequence position, each flagged in its record’s note. '
                  'No lender has been taken from the book’s indexes. Graves’s Century of Loan '
                  'Exhibitions keys 191 of these 221 numbers and, counting his unnumbered '
                  'records, covers 194 of the 221 works, lacking 27 outright — the printed '
                  'catalogue is the authority here.'),
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 221,
            'sections': {'Gallery I': 81, 'Gallery II': 42, 'Gallery III': 47, 'Gallery IV': 51},
            # Plain catalogue numbers run 1–218 with no gaps and no
            # absent numbers; the lettered inserts are 59A, 140A and
            # 143A; exactly five records have no lender, one has no
            # title, two have no artist, and four print no medium.
            'plain_range': (1, 218),
            'lettered': {'59A', '140A', '143A'},
            'no_lender': 5,
            'no_title': 1,
            'no_artist': 2,
            'no_medium': 4,
        },
    },
    {
        'id': 'aws-1907',
        'file': 'aws-1907.json',
        'title': 'Illustrated Catalogue of the Fortieth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the American Fine Arts Galleries, 215 West 57th Street, New York',
        'venue': 'American Fine Arts Galleries, 215 West 57th Street, New York',
        'dates': '2 – 26 May 1907',
        'year': 1907,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1907',
        'source': 'Printed catalogue (New York, 1907); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The fortieth annual exhibition of the American Water Color Society, '
                  'held at the American Fine Arts Galleries, 215 West 57th Street, '
                  'New York. The form of 1906 continues unchanged: the works are '
                  'numbered continuously 1–561 through five galleries — the South '
                  'Gallery (nos. 1–143), the Central Gallery (nos. 144–238, '
                  'sub-headed “ETCHINGS”), the East Gallery (nos. 239–302) and the '
                  'West Gallery (nos. 303–383), both sub-headed “DRAWINGS FOR '
                  'ILLUSTRATION IN BLACK AND WHITE, AND COLOR”, and the Vanderbilt '
                  'Gallery (nos. 384–561), the largest of the five — 561 records in '
                  'all, standing under 250 artists’ headings, 153 of the records '
                  'carrying the Society’s “A.W.C.S.” mark, one heading carrying it '
                  'qualified, “A.W.C.S. (Elect)”. Under each title stands a price, '
                  'or a lender line (“Loaned by …”, one of them in the form '
                  '“Owner,”), or nothing — 451 works are priced for sale in the '
                  'catalogue, the price standing in each record’s note and the '
                  'prices including frames, 44 name a lender and 66 have neither; '
                  'the dearest work is Alphonse Mucha’s “Beatitudes” (no. 339), '
                  'priced at $5,000.00 — the highest price in any of the Society’s '
                  'catalogues parsed so far — followed by Childe Hassam’s '
                  '“Aphrodite” (no. 467) at $1,500. One entry stands under two '
                  'numbers in a single printed line: “295. 296. Two Decorations”, '
                  'by Will H. Bradley, loaned by Collier’s Weekly — both numbers '
                  'are recorded, each carrying the entry with a reciprocal note; '
                  'no. 296 is no placeholder and is not flagged restored, and the '
                  'book’s own index cites Bradley at both numbers. One catalogue '
                  'number was lost in the scan and has been restored from its '
                  'sequence position, flagged in its record’s note: no. 110, '
                  'Aloysius O’Kelly’s “A Canal Driver and Donkey Boy, Cairo”. '
                  'Nine works are illustrated in the catalogue, each flagged in '
                  'its record’s note; the body prints no illustration marks, so '
                  'the illustrated works are named by the book’s List of '
                  'Illustrations — no. 512, Arthur I. Keller’s “The Golden '
                  'Wedding”, is the frontispiece, and the plate of no. 111, '
                  'Charles P. Gruppé’s “November Evening”, is not bound in this '
                  'copy, that record resting on the List’s authority alone. '
                  'Medium words printed over whole blocks stand in the records’ '
                  'notes — Rufus Sheldon’s seven monotypes (nos. 305–311) and '
                  'George Senseney’s etchings in color among them — the Medium '
                  'field standing empty, as everywhere in this book; no medium '
                  'and no size are printed for any entry. The artists’ addresses '
                  'stand only in the book’s artist index and are not carried into '
                  'these records; the index was cross-checked against the body '
                  'during the parse and the body governs every disagreement '
                  'between them — the index’s own errors include sweeping Ernest '
                  'D. Ross’s five etchings (nos. 153–157) into its Roth entry and '
                  'Addison T. Millar’s six works (nos. 225–230) into Charles '
                  'Henry White’s. The book’s own errors stand as printed: the '
                  'heading “AETON, CHARLES WARREN” for Eaton at no. 393, a full '
                  'stop for the comma in “EATON. CHARLES WARREN” at no. 394 and '
                  'in “NICOLL. J. C.” at no. 550, the doubled comma in '
                  '“LABOURER,, J. E.” at no. 302, “The Yungfrau” twice over, the '
                  'comma-less heading “BALLIN HUGO”, and the etcher filed both '
                  'as “OLSON-NORDFELDT, BROR J.” and as “NORDFELDT, B. J. '
                  'OLSSON”. A handful of names and titles stand exactly as the '
                  'scan reads them — “Brigher, A. T.” for Bricher at no. 416 and '
                  'the lender “The Cehtury Company” at no. 315 among them — and '
                  'the scan’s dropping of the book’s accents stands throughout '
                  '(“Gruppe” for Gruppé, “Moran, Leon” for Léon Moran). The Wm. '
                  'T. Evans Prize was $300 this year, as in 1895–1906; the '
                  'book’s list of past winners runs 1888–1906, its latest line '
                  'the 1906 award, H. L. Hildebrandt’s “Sally”.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 561,
            'sections': {'South Gallery': 143, 'Central Gallery': 95,
                         'East Gallery': 64, 'West Gallery': 81,
                         'Vanderbilt Gallery': 178},
            # Plain catalogue numbers run 1–561 complete through the
            # five galleries in the order hung (South 1–143, Central
            # 144–238, East 239–302, West 303–383, Vanderbilt
            # 384–561), with no gaps and no lettered inserts; no
            # number is printed twice — but one entry, Will H.
            # Bradley's "Two Decorations", is printed under two
            # numbers in a single line, "295. 296.", and both numbers
            # carry the entry, each with a reciprocal note. One
            # number (110) was restored from its sequence position
            # and is flagged in its record's note. 451 records carry
            # a price in the note, 44 name a lender and 66 have
            # neither; no record prints a medium or a size; every
            # record has an artist and a title.
            'plain_range': (1, 561),
            'lettered': set(),
            'no_lender': 517,
            'no_medium': 561,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1908',
        'file': 'aws-1908.json',
        'title': 'Illustrated Catalogue of the Forty-first Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the American Fine Arts Galleries, 215 West 57th Street, New York',
        'venue': 'American Fine Arts Galleries, 215 West 57th Street, New York',
        'dates': '30 April – 24 May 1908',
        'year': 1908,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1908',
        'source': 'Printed catalogue (New York, 1908); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The forty-first annual exhibition of the American Water Color Society, '
                  'held at the American Fine Arts Galleries, 215 West 57th Street, '
                  'New York. The format changes again: the five galleries of 1906–1907 '
                  'shrink to three, and the printed sub-headings disappear altogether — '
                  'the works are numbered continuously 1–610 through the South Gallery '
                  '(nos. 1–181), the Central Gallery (nos. 182–437) and the Vanderbilt '
                  'Gallery (nos. 438–610) — 610 records in all, standing under 291 '
                  'artists’ headings, 180 of the records carrying the Society’s '
                  '“A.W.C.S.” mark. Under each title stands a price, or a lender line '
                  '(“Loaned by …”), or nothing — 507 works are priced for sale in the '
                  'catalogue, the price standing in each record’s note and the prices '
                  'including frames, 52 name a lender and 47 have neither — and four '
                  'entries carry a fourth form in the element’s place, “Made for the '
                  'Century Magazine.” (Jules Guerin’s nos. 376, 378, 381 and 413), '
                  'carried in the records’ notes with the lender standing empty. No '
                  'price in the book reaches $1,000 — after 1907’s $5,000 Mucha, the '
                  'ceiling falls back below four figures: the dearest work is Childe '
                  'Hassam’s “The Green Jade Gown” (no. 508), priced at $850.00, '
                  'followed by three works at $750.00 — Wm. H. Lippincott’s '
                  '“Helena—Pastel” (no. 9), Hugo Ballin’s “The Wood Nymph” (no. 549) '
                  'and C. Y. Turner’s “Heirlooms” (no. 568). Two lender lines are '
                  'printed in block form beneath a heading, over entries that carry no '
                  'individual element line — “Numbers 272 to 283 loaned by the Century '
                  'Company” under Timothy Cole and “423-426 loaned by Charles '
                  'Scribner’s Sons” under Edward Penfield — the lender applied to '
                  'every record of each block, each record’s note quoting the block '
                  'line; and one lender, at no. 422, is genuinely just “Mr. W.” in '
                  'print, and stands as printed. The numbering runs 1–610 complete, '
                  'with no gaps, no lettered inserts, no joint entries and no number '
                  'printed twice; three numbers were restored, each settled from the '
                  'printed page: no. 11, F. K. M. Rehn’s “The Moonlit Sea—Pastel”, '
                  'stands in the book without a printed number at all, between nos. 10 '
                  'and 12, its number restored from the sequence and flagged in its '
                  'record’s note; no. 111’s figures reach the scan only as letter '
                  'debris; and no. 246’s number is glued to its title by a dash, the '
                  'book’s own. Nine works are illustrated in the catalogue, each '
                  'flagged in its record’s note; the body prints no illustration '
                  'marks, so the illustrated works are named by the book’s List of '
                  'Illustrations, and all nine plates are bound in this copy — '
                  'no. 600, Colin Campbell Cooper’s “Grande Place, Antwerp”, is the '
                  'frontispiece. Medium words stand inside the titles as printed '
                  '(“The Hemlock Woods—Pastel”, “Charleston—Dry point”); no medium is '
                  'printed as a field and no size is printed for any entry, so Medium '
                  'and Size stand empty throughout. The artists’ addresses stand only '
                  'in the book’s artist index and are not carried into these records; '
                  'the index is incomplete in this copy — two of its leaves, carrying '
                  'the surnames Nicholls to Smith, are wanting — and was cross-checked '
                  'against the body on its surviving leaves during the parse, the body '
                  'governing every disagreement; its conflicts with the body are all '
                  'classified in the parse log, among them the index’s own spellings '
                  '“Chamberlin” for Chamberlain (no. 172) and “Andresen” for Andersen '
                  '(no. 450). The book’s own errors stand as printed: the doubled '
                  'comma in “CRAWFORD,, EARL STETSON” at no. 377, the word “Brush” '
                  'printed twice across a line break in no. 545’s title (“A Summer '
                  'Shower in the Sage Brush Brush Country”), “Nicholas Biddle, Esd.” '
                  'for Esq. in no. 32’s lender, the spellings “Poinsetta” (no. 95), '
                  '“Juffrow Knitting” (no. 603), “Mt. Magunticook” (no. 465), '
                  '“Caudebec” (no. 164) and “The Jinneeyeh” (no. 410), and Arthur '
                  'Keller filed as “Arthur L.” at no. 338 and as “Arthur I.” at '
                  'no. 346 — the book prints both, and both stand. Entries the book '
                  'itself prints twice under two numbers stand twice — Ruth Sypherd '
                  'Clements’s “Enfant au Luxembourg” at nos. 368 and 391 among them — '
                  'each printing with its own element line. A handful of names and '
                  'titles stand exactly as the scan reads them — “E.oth, Ernest D.” '
                  'for Roth at nos. 296–300, “Squbre, Maud Hunt” for Squire at '
                  'no. 243, “Watehing Leopards” (no. 439) and “Sfunset in the Alps” '
                  '(no. 605) among them — and the scan’s dropping of the book’s '
                  'accents stands throughout (“Vigee” for Vigée, “Cafe” for Café). '
                  'The Wm. T. Evans Prize was $300 this year, as in 1895–1907; the '
                  'book’s list of past winners runs 1888–1907, its latest line the '
                  '1907 award, W. H. Drake’s “The Lion’s Lair”.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 610,
            'sections': {'South Gallery': 181, 'Central Gallery': 256,
                         'Vanderbilt Gallery': 173},
            # Plain catalogue numbers run 1–610 complete through the
            # three galleries in the order hung (South 1–181, Central
            # 182–437, Vanderbilt 438–610), with no gaps, no lettered
            # inserts, no joint entries and no number printed twice.
            # Three numbers were restored from the printed page:
            # no. 11, which the book prints without a number at all
            # (flagged in its record's note), no. 111 (its figures
            # reach the scan only as debris) and no. 246 (its number
            # glued to its title). 507 records carry a price in the
            # note, 52 name a lender, 47 have neither and four carry
            # "Made for the Century Magazine" in the element's place;
            # no record prints a medium or a size; every record has
            # an artist and a title.
            'plain_range': (1, 610),
            'lettered': set(),
            'no_lender': 558,
            'no_medium': 610,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1909',
        'file': 'aws-1909.json',
        'title': 'Illustrated Catalogue of the Forty-second Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the American Fine Arts Galleries, 215 West 57th Street, New York',
        'venue': 'American Fine Arts Galleries, 215 West 57th Street, New York',
        'dates': '29 April – 23 May 1909',
        'year': 1909,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1909',
        'source': 'Printed catalogue (New York, 1909); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The forty-second annual exhibition of the American Water Color Society, '
                  'held at the American Fine Arts Galleries, 215 West 57th Street, '
                  'New York. The three galleries of 1908 stand again — the South '
                  'Gallery (nos. 1–178), the Central Gallery (nos. 179–430) and the '
                  'Vanderbilt Gallery (nos. 431–598), the works numbered '
                  'continuously 1–598 — but the entry form changes entirely: the '
                  'galleries are headed in roman capitals (1908’s blackletter is '
                  'gone), there are no printed sub-headings anywhere, and each '
                  'entry stands on one line, its element on the same line as its '
                  'number and title — a price in whole dollars, or “Owned by …”, '
                  'or “Courtesy of …”, or nothing: 598 records in all, standing '
                  'under 248 artists’ headings, 216 of the records carrying the '
                  'Society’s “A.W.C.S.” mark; 466 works are priced for sale in the '
                  'catalogue, the price standing in each record’s note and the '
                  'prices including frames, 54 name a lender (36 “Owned by”, 17 '
                  '“Courtesy of”, and one permission credit) and 78 have neither. '
                  'The dearest work in the book is Clara T. MacChesney’s “Still '
                  'Life” (no. 57), priced at $1,000.00 — the only four-figure '
                  'price in the book — followed by Ernest Albert’s “Moonrise” '
                  '(no. 475) at $800.00, Albert Sterner’s “The Visitor” (no. 112) '
                  'at $750.00 and three works at $600.00 (nos. 492, 500 and 559); '
                  'the cheapest are two works by Frank Melville at $5.00 (nos. 204 '
                  'and 266). One permission credit stands in the element’s place: '
                  'no. 308, William Levy’s “Dr. William B. Guthrie”, “By permission '
                  'of Dr. Guthrie.” — the lender standing as “Dr. Guthrie.” with '
                  'the credit quoted in the record’s note, the book’s only '
                  'instance. The numbering runs 1–598 complete, with no gaps, no '
                  'lettered inserts, no joint entries and no number printed '
                  'twice; three numbers were restored from the sequence, each '
                  'flagged in its record’s note: no. 110, whose printed figures '
                  'the scan’s text layer reads as the word “no.”; no. 111, whose '
                  'figures reach the layer as the debris “HI.”; and no. 519, '
                  'whose figures are fused to its title as “5i9i”, read on the '
                  'printed page. Twenty-three works are illustrated in the '
                  'catalogue, each flagged in its record’s note; the body prints '
                  'no illustration marks, so the illustrated works are named by '
                  'the book’s List of Illustrations, and all 23 plates are bound '
                  'in this copy, one or two to a leaf — no. 578 is the '
                  'frontispiece; the caption to no. 553 misprints its artist as '
                  '“HARRY PENN” (the plate is signed Fenn; the body and the List '
                  'read Fenn, the List spelling him “Hary Fenn”), and the plates '
                  'of nos. 543 and 559 carry copyright lines beneath their '
                  'captions. One medium line stands beneath a title — “Original '
                  'Engraving.” under no. 288, carried in the record’s note — and '
                  'no dimensions are printed for any entry, so Medium and Size '
                  'stand empty throughout, medium words standing inside very many '
                  'titles as printed. The artists’ addresses stand only in the '
                  'book’s artist index and are not carried into these records; '
                  'the index is complete in this copy (Abbatt to Zogbaum — a '
                  'contrast with the 1908 copy’s two wanting leaves) and was '
                  'cross-checked against the body during the parse, the body '
                  'governing every disagreement; its 14 conflicts with the body '
                  'are all classified in the parse log, among them the printed '
                  'index’s own errors — it cites no. 48 under Chatterton (the '
                  'body’s 46; 48 is Grant Gordon’s) and no. 594 under Needham '
                  '(the body’s 591) — and its outright omissions of nos. 577 '
                  '(Hirst) and 579 (Bicknell). The book’s own errors stand as '
                  'printed: “Deirlbiss, Ida E.” at no. 47 (the book’s own '
                  'misprint; the index prints Devilbiss), “Moonlinght” in '
                  'no. 167’s title, “Gallilee” in no. 449’s, “ALPHONE” for '
                  'Alphonse in Mucha’s heading at no. 430, the comma-less '
                  'headings “TURNER ROSS” (no. 547; no. 131 carries the comma) '
                  'and “GRANT GORDON” (nos. 48 and 446), and the stray printed '
                  'closing quote in no. 353’s lender (“Scribner’s '
                  'Magazine.””). A handful of names stand exactly as the scan '
                  'reads them — “Kobbfi” for Kobbé (no. 133), “Wialter” for '
                  'Walter (Palmer, no. 163), “Ruzigka” for Ruzicka (no. 283; '
                  'the heading at no. 288 is clean), “Charjles” for Charles '
                  '(Mielatz), “Emjma” for Emma (Maass, no. 454), “Carllton” for '
                  'Carlton (Chapman) and “Wihittemore” for Whittemore (no. 130) '
                  'among them — and the scan’s dropping of the book’s accents '
                  'stands throughout (“Lave” for Lavé, no. 191; “Cafe” for '
                  'Café, no. 337). The Wm. T. Evans Prize was $300 this year, as '
                  'in 1895–1908; the book’s list of past winners runs 1888–1908, '
                  'its latest line the 1908 award, Ross Turner’s “The Dawn”.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 598,
            'sections': {'South Gallery': 178, 'Central Gallery': 252,
                         'Vanderbilt Gallery': 168},
            # Plain catalogue numbers run 1–598 complete through the
            # three galleries in the order hung (South 1–178, Central
            # 179–430, Vanderbilt 431–598), with no gaps, no lettered
            # inserts, no joint entries and no number printed twice.
            # Three numbers were restored from the sequence and are
            # flagged in their records' notes: no. 110 (its printed
            # figures read by the scan's text layer as the word
            # "no."), no. 111 (its figures reach the layer as the
            # debris "HI.") and no. 519 (its figures fused to its
            # title as "5i9i"). 466 records carry a price in the
            # note, 54 name a lender (36 "Owned by", 17 "Courtesy
            # of", and one permission credit, no. 308) and 78 have
            # neither; no record prints a medium or a size; every
            # record has an artist and a title.
            'plain_range': (1, 598),
            'lettered': set(),
            'no_lender': 544,
            'no_medium': 598,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1910',
        'file': 'aws-1910.json',
        'title': 'Illustrated Catalogue of the Forty-third Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the American Fine Arts Galleries, 215 West 57th Street, New York',
        'venue': 'American Fine Arts Galleries, 215 West 57th Street, New York',
        'dates': '28 April – 22 May 1910',
        'year': 1910,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1910',
        'source': 'Printed catalogue (New York, 1910); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The forty-third annual exhibition of the American Water Color Society, '
                  'held at the American Fine Arts Galleries, 215 West 57th Street, '
                  'New York. The three galleries of 1908–1909 stand again — the South '
                  'Gallery (nos. 1–171), the Central Gallery (nos. 172–416) and the '
                  'Vanderbilt Gallery (nos. 417–556), the works numbered '
                  'continuously 1–556 — and 1909’s one-line entry form stands with '
                  'them: the galleries are headed in display capitals, there are no '
                  'printed sub-headings anywhere, and each entry stands on one line, '
                  'its element on the same line as its number and title — a price in '
                  'whole dollars, or “Owned by …”, or “Courtesy of …”, or nothing: '
                  '556 records in all, standing under 231 artists’ headings, 230 of '
                  'the records carrying the Society’s “A.W.C.S.” mark; 455 works are '
                  'priced for sale in the catalogue, the price standing in each '
                  'record’s note and the prices including frames, 26 name a lender '
                  '(20 “Owned by” and 6 “Courtesy of” — Collier’s Weekly at nos. 349, '
                  '379, 407 and 411, and the New York Herald at nos. 415 and 416) '
                  'and 75 have neither. The dearest work in the book is E. Irving '
                  'Couse’s “The Magic Flute” (no. 526), priced at $1,000.00 — the '
                  'only four-figure price in the book — followed by two works at '
                  '$800.00 (no. 47, Charles Austin Needham’s “The Golden Hour”, and '
                  'no. 554, Charles P. Gruppe’s “Banks of the Genesee”), no. 456 at '
                  '$700.00 and no. 29 at $600.00; the cheapest is J. Andre Smith’s '
                  '“Doorway, Frauenkirche” (no. 262) at $6.00, then four works at '
                  '$8.00 (nos. 174, 205, 211 and 265). The numbering runs 1–556 '
                  'complete — no gaps, no lettered inserts, no joint entries, no '
                  'number printed twice and no number needing restoration, the '
                  'cleanest numbering of the run so far; many numbers are printed '
                  'without their stop (nos. 19, 36, 42 and 81 among them), the '
                  'figures themselves reaching the record in every case. The '
                  'artists’ headings are printed in both orders — surname-first '
                  '(“ABBATT, EDITH”) and natural order (“EUGENE HIGGINS”, “J. F. '
                  'BURNS”) — each standing as printed; and three headings carry a '
                  'parenthetical “(Deceased)” — J. Wells Champney (no. 28), James '
                  'D. Smillie and Frederick Remington — the mark carried into the '
                  'artist string in the usual form and recorded in the notes of 44 '
                  'records in all. Twenty-three works are illustrated in the '
                  'catalogue, each flagged in its record’s note; the body prints '
                  'no illustration marks, so the illustrated works are named by '
                  'the book’s List of Illustrations — whose own heading the book '
                  'misprints “List ot Illustrations” — and all 23 plates are bound '
                  'in this copy, one or two to a leaf, no. 159 standing before the '
                  'title page; two captions differ from their body entries: '
                  'no. 438’s caption reads “MOONLIGHT ON THE FRENCH RIVIERA” where '
                  'the body reads “Moonlight on the Riviera” (the List agrees with '
                  'the caption), and no. 520’s caption hyphenates “OLD-FASHIONED '
                  'ROSES” where the body prints “Old Fashioned Roses”. No medium '
                  'line stands beneath any entry’s title — a contrast with 1909’s '
                  'single “Original Engraving.” — and no dimensions are printed '
                  'for any entry, so Medium and Size stand empty throughout, '
                  'medium words standing inside very many titles as printed. The '
                  'artists’ addresses stand only in the book’s artist index and '
                  'are not carried into these records; the index is complete in '
                  'this copy (Abbatt to Zeigler) and was cross-checked against '
                  'the body during the parse, the body governing every '
                  'disagreement; the only body number the index does not cite is '
                  'the illustrated no. 466, Mente’s “Stray Sheep”, and its own '
                  'spellings stand against the body’s page forms at a handful of '
                  'points, all classified in the parse log. The book’s own name '
                  'forms vary from page to page and every form stands — “PERCIVAL '
                  'DE DUCE” against “PERCIVAL De LUCE”, “CHARLES F. W. MIELANTZ” '
                  'against MIELATZ, “CLARA T. Mac CHESNEY” spaced against '
                  '“MacCHESNEY” closed, “ANNA MERRIMAN PECK” against “ANNE '
                  'MERRIMAN PECK”, “W. MERRITT T. POST” with its extra initial — '
                  'and its own title spellings stand: “In Brittainy” (no. 54), '
                  '“Jerzual” (nos. 72, 250 and 535), “Mahonay” (no. 288), '
                  '“Morroco” (no. 453), “Katwyjk” (no. 448), “Hereditary '
                  'Assasins” (no. 370), “Edinburg” (no. 499), “Navaho Shepherd” '
                  '(no. 532) and “Cuernavacca” throughout. A handful of readings '
                  'were settled on the printed page where the scan’s text layer '
                  'garbles them — fifteen headings, five prices and seventeen '
                  'titles among them, each recorded with its evidence in the '
                  'parse log; one price is settled by its figures’ only sensible '
                  'form and is flagged in its record’s note: no. 52 at $50.00, '
                  'the layer reading “$5C”, the printed glyph itself C-shaped in '
                  'the scan. The Wm. T. Evans Prize was $300 this year, as in '
                  '1895–1909; the book’s list of past winners runs 1888–1909, '
                  'its latest line the 1909 award, Edward Dufner’s “Reflections”.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 556,
            'sections': {'South Gallery': 171, 'Central Gallery': 245,
                         'Vanderbilt Gallery': 140},
            # Plain catalogue numbers run 1–556 complete through the
            # three galleries in the order hung (South 1–171, Central
            # 172–416, Vanderbilt 417–556), with no gaps, no lettered
            # inserts, no joint entries, no number printed twice and
            # no number needing restoration — the cleanest numbering
            # of the run so far. 455 records carry a price in the
            # note, 26 name a lender (20 "Owned by", 6 "Courtesy
            # of") and 75 have neither; no record prints a medium or
            # a size; every record has an artist and a title.
            'plain_range': (1, 556),
            'lettered': set(),
            'no_lender': 530,
            'no_medium': 556,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1911',
        'file': 'aws-1911.json',
        'title': 'Illustrated Catalogue of the Forty-fourth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the American Fine Arts Galleries, 215 West 57th Street, New York',
        'venue': 'American Fine Arts Galleries, 215 West 57th Street, New York',
        'dates': '27 April – 21 May 1911',
        'year': 1911,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1911',
        'source': 'Printed catalogue (New York, 1911); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The forty-fourth annual exhibition of the American Water Color Society, '
                  'held at the American Fine Arts Galleries, 215 West 57th Street, '
                  'New York. The book shrinks back to two galleries only — the South '
                  'Gallery (nos. 1–109) and the Second Gallery (nos. 110–192), '
                  '1910’s Central and Vanderbilt Galleries gone — the works numbered '
                  'continuously 1–192 across the two, the galleries headed in display '
                  'capitals with no sub-headings; the Second Gallery’s heading carries '
                  'one line of gallery furniture, “Fountain Figure by Eli Harvey.”, '
                  'which is no part of the catalogue and stands in no record. The '
                  'one-line entry form of 1909–1910 stands: each entry on one line, '
                  'its element a price in whole dollars, or “Lent by …” standing on '
                  'its own line beneath the title, or nothing: 191 records in all, '
                  'standing under 118 artists’ headings; 169 works are priced for '
                  'sale in the catalogue, the price standing in each record’s note '
                  'and the prices including frames, 9 name a lender — “Lent by” is '
                  'this book’s only lender form, there being no “Owned by”, '
                  '“Courtesy of” or permission lines anywhere in the body — and 13 '
                  'have neither. The dearest work in the book is Mary Cassatt’s '
                  '“A Cup of Tea—Pastel” (no. 102), priced at $1,600.00 — the prices '
                  'print without a thousands comma (“$1600”), the records’ notes '
                  'supplying it, as throughout the run — followed by Winslow Homer’s '
                  '“Negro on Boat, Nassau” (no. 170) at $1,000.00 and Childe Hassam’s '
                  '“The Thunderstorm” (no. 142) at $850.00; five works stand at '
                  '$750.00, all of them Homer’s (nos. 164, 167, 168, 172 and 175); '
                  'the cheapest is Jerome Myers’s “Rivington Street Gossip” (no. 22) '
                  'at $40.00, then three works at $50.00 (nos. 11, 21 and 34); the '
                  'priced works total $37,525. The numbering runs 1–192 with no '
                  'no. 14: on the printed page the sequence passes directly from '
                  'no. 13 (I. A. Josephi’s “The Pasture”) to no. 15 (Everett Shinn’s '
                  '“Ballet Girl”) — the book prints no entry 14, and no placeholder '
                  'stands in these records; the book’s own artist index cites '
                  'Arthur B. Davies at “14, 37, 39, 41”, the 14 being the index’s '
                  'own error. There are no lettered inserts, no number printed '
                  'twice, no joint entries and no unnumbered entries. One number '
                  'is restored from the sequence: no. 172 (Winslow Homer’s “Channel '
                  'Bass, Florida”, $750.00), whose figures the scan’s text layer '
                  'reduces to debris — a crop of the printed page shows “172.” — '
                  'and the record’s note carries the standard restoration flag; it '
                  'is the book’s only restored number. The artists’ headings are '
                  'printed in both orders — surname-first and natural order '
                  '(“Everett Shinn”, “Katharine N. Rhoades”) — each standing as '
                  'printed; one heading carries a parenthetical “(Deceased)”: '
                  'Winslow Homer, whose twelve works (nos. 164–175) run under the '
                  'one heading, the mark recorded in each of the twelve records’ '
                  'notes. Sixteen works are illustrated in the catalogue, each '
                  'flagged in its record’s note; the body prints no illustration '
                  'marks, so the illustrated works are named by the book’s List of '
                  'Illustrations (nos. 16, 25, 40, 42, 45, 49, 57, 66, 101, 102, '
                  '108, 116, 119, 149, 150 and 190), and all sixteen plates are '
                  'bound in this copy, no. 25 (Gifford Beal’s “The Freight Yards”) '
                  'standing as frontispiece before the title page; three captions '
                  'diverge from their body entries, the body governing in each '
                  'case: no. 45’s caption reads “WEDNESDAY’S MARKET” against the '
                  'body’s “Wednesday Market, Bruges”, no. 119’s “BETSEY” against '
                  '“Betsy”, and no. 149’s caption and the List both read “THE '
                  'CALICO MART” against the body’s “Calico Market”. No medium line '
                  'stands beneath any entry’s title and no dimensions are printed '
                  'for any entry, so Medium and Size stand empty throughout, '
                  'medium words standing inside very many titles as printed. The '
                  'artists’ addresses stand only in the book’s artist index and '
                  'are not carried into these records; the index is complete in '
                  'this copy (Abbatt to Young) and was cross-checked against the '
                  'body during the parse, the body governing every disagreement; '
                  'its only other apparent conflict is the scan’s garble at no. 137, '
                  'the print reading “Platt, Alethea Hill”. The book’s own name '
                  'forms stand: the headings’ “Macrae” against the index’s '
                  '“MacRae”, the particle forms “Alexander T. van Laer” and '
                  '“E. van R. M. Heard” against the index’s capitalised “Van”, '
                  '“HAROLD CAMP” at no. 121 against “HAROLD M. CAMP” at no. 97 '
                  '(the index files both under the one entry), the mixed-case '
                  '“Percival DeLuce” the book itself prints, and “Edward McDowell” '
                  'with its lowercase c; and one price stands exactly as the book '
                  'prints it — no. 68’s “A Palace—175”, its price printed without '
                  'the dollar sign, flagged in the record’s note. A handful of '
                  'readings were settled on the printed page where the scan’s text '
                  'layer garbles them — nine headings and three prices among them, '
                  'and the titles’ printed accents restored (“Street Café, '
                  'Algeria” at no. 30, “The Cañon Road” at no. 117) — each recorded '
                  'with its evidence in the parse log. The Wm. T. Evans Prize was '
                  '$300 this year, on the standing terms; the book’s list of past '
                  'winners ends with the 1910 award, R. M. Shurtleff’s “June” — '
                  'the 1911 award is not recorded in this book.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 191,
            'sections': {'South Gallery': 108, 'Second Gallery': 83},
            # Plain catalogue numbers run 1–192 through the two
            # galleries in the order hung (South 1–109, Second
            # 110–192), the book itself printing no no. 14 — the
            # sequence passes from 13 to 15 on the page — with no
            # lettered inserts, no joint entries, no number printed
            # twice and one number restored (172). 169 records carry
            # a price in the note, 9 name a lender (all "Lent by")
            # and 13 have neither; no record prints a medium or a
            # size; every record has an artist and a title.
            'plain_range': (1, 192),
            'absent_numbers': [14],
            'lettered': set(),
            'no_lender': 182,
            'no_medium': 191,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1912',
        'file': 'aws-1912.json',
        'title': 'Illustrated Catalogue of the Forty-fifth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the American Fine Arts Galleries, 215 West 57th Street, New York',
        'venue': 'American Fine Arts Galleries, 215 West 57th Street, New York',
        'dates': '25 April – 12 May 1912',
        'year': 1912,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1912',
        'source': 'Printed catalogue (New York, 1912); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The forty-fifth annual exhibition of the American Water Color Society, '
                  'held at the American Fine Arts Galleries, 215 West 57th Street, '
                  'New York. The exhibition grows again after 1911’s small hang: two '
                  'galleries — the First Gallery (nos. 1–130) and the Second Gallery '
                  '(nos. 131–272) — the works numbered continuously 1–272 across the '
                  'two, the galleries headed in display capitals with no sub-headings '
                  'and no gallery-furniture line under either heading (contrast '
                  '1911’s “Fountain Figure”). The one-line entry form of 1909–1911 '
                  'stands: each entry on one line, its element a price in whole '
                  'dollars, or “Owned by …” standing on its own line beneath the '
                  'title, or nothing: 272 records in all, standing under 163 '
                  'artists’ headings; 244 works are priced for sale in the '
                  'catalogue, the price standing in each record’s note and the '
                  'prices including frames, 9 name a lender — “Owned by” is this '
                  'book’s only lender form, there being no “Lent by”, “Courtesy of” '
                  'or permission lines anywhere in the body — and 19 have neither. '
                  'The dearest works are two at $1,000.00: F. Hopkinson Smith’s “The '
                  'Rug Market” (no. 59) and Leonard Ochtman’s “The Brook in the '
                  'Winter” (no. 166) — this book prints the thousands comma '
                  '(“$1,000”), where 1911’s did not — followed by Bernard Johannes '
                  'Blommers’s “November at Scheveningen” (no. 7) at $800.00 and '
                  'William J. Whittemore’s “Bacchante” (no. 47) at $750.00; the '
                  'cheapest price is $50.00, carried by 46 records, nothing in the '
                  'book priced below it; the priced works total $37,890. The '
                  'numbering runs 1–272 complete — the cleanest of the 1906–1912 '
                  'volumes: no number is restored, none is printed twice, there are '
                  'no lettered inserts, no joint entries and no absent numbers; '
                  'two numbers carry the book’s own trailing punctuation — no. 141 '
                  'prints “141,” and no. 147 “147:” — read as their numbers without '
                  'remark. The artists’ headings are printed in natural order '
                  'throughout, members carrying the printed suffix “A.W.C.S.” '
                  'where it stands; two headings on one page carry a parenthetical '
                  '“(DECEASED)” in capitals: Howard Pyle, whose two works (nos. 203 '
                  'and 204) are both lent by Mrs. Pyle, the mark recorded in each '
                  'record’s note. Eight works are illustrated in the catalogue, '
                  'each flagged in its record’s note; the body prints no '
                  'illustration marks, so the illustrated works are named by the '
                  'book’s List of Illustrations (nos. 3, 7, 11, 65, 77, 100, 142 '
                  'and 196), and all eight plates are bound in this copy, no. 100 '
                  'standing as frontispiece; no caption differs from its body '
                  'entry. No medium line stands beneath any entry’s title and no '
                  'dimensions are printed for any entry, so Medium and Size stand '
                  'empty throughout, medium words standing inside very many titles '
                  'as printed. The artists’ addresses stand only in the book’s '
                  'artist index and are not carried into these records; the index '
                  'is complete in this copy (Abbatt to Wigand) and was '
                  'cross-checked against the body during the parse, the body '
                  'governing every disagreement — the index cites Forsyth at '
                  '“151, 249”, its 249 being its own figure error (the body’s '
                  'no. 249 is Beauley’s, and no. 240, W. Forsyth’s “A Winter '
                  'Brook”, goes uncited), and it prints Howard Pyle’s two numbers '
                  'under the entry for “Pyle, Mrs. Howard”, the lender. The '
                  'book’s own name forms stand: the secretary’s name printed '
                  '“MERRITT” at no. 23’s heading and “MERRIT” at no. 39’s; Robert '
                  'David Gauley’s surname “GAULEY” at no. 165 and “GAULY” at nos. '
                  '208 and 216; Clara T. MacChesney’s surname spaced, “MAC '
                  'CHESNEY”, at no. 176 and closed, “MacCHESNEY”, at no. 250; '
                  'Norwood Mac Gilvary’s surname spaced at no. 105; no. 150’s '
                  'heading carrying a compositor’s stray stop, “FIDELIA. '
                  'BRIDGES”; no. 199’s title standing as printed, “The Cleremont”, '
                  'no. 262’s as “Behind the Grootakirk”, and no. 188’s title '
                  'ending “XIII.,” as printed. A handful of readings were settled '
                  'on the printed page where the scan’s text layer garbles them — '
                  'no. 189’s price, $150.00, the page’s folio clustering into the '
                  'price segment in the layer; no. 41’s title, “Breezy Morning, '
                  'Paris”, a reader’s ink stroke over “Paris” reducing the word '
                  'to debris in the layer; and eight headings among them, '
                  'including the Glintenkamp heading at no. 97, garbled entire '
                  'behind an ink rule struck through it in this copy — each '
                  'recorded with its evidence in the parse log. The Wm. T. Evans '
                  'Prize was $300 this year, on the standing terms; the book’s '
                  'list of past winners ends with the 1911 award, Charles H. '
                  'Woodbury’s “Evening” — the 1912 award is not recorded in this '
                  'book.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 272,
            'sections': {'First Gallery': 130, 'Second Gallery': 142},
            # Plain catalogue numbers run 1–272 complete through the
            # two galleries in the order hung (First 1–130, Second
            # 131–272) — the cleanest of the 1906–1912 volumes: no
            # number restored, none printed twice, no lettered
            # inserts, no joint entries and no absent numbers. 244
            # records carry a price in the note, 9 name a lender (all
            # "Owned by") and 19 have neither; no record prints a
            # medium or a size; every record has an artist and a
            # title.
            'plain_range': (1, 272),
            'lettered': set(),
            'no_lender': 263,
            'no_medium': 272,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1913',
        'file': 'aws-1913.json',
        'title': 'Catalogue of the Forty-sixth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of M. Knoedler & Co., 556 and 558 Fifth Avenue, New York',
        'venue': 'Galleries of M. Knoedler & Co., 556 and 558 Fifth Avenue, New York',
        'dates': '3 – 15 March 1913',
        'year': 1913,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1913',
        'source': 'Printed catalogue (New York, 1913); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The forty-sixth annual exhibition of the American Water Color Society, '
                  'held at the Galleries of M. Knoedler & Co., Five Fifty-six and '
                  'Five Fifty-eight Fifth Avenue, New York — the exhibition leaves '
                  'the American Fine Arts Galleries, where it had hung since 1906, '
                  'for Knoedler’s, and shrinks sharply: 143 catalogue numbers in a '
                  'single alphabetical run by artist, as in 1902 and unlike every '
                  'volume since, against 272 in two galleries in 1912. The works '
                  'stand under 108 artists’ headings, printed surname-first '
                  'throughout, members carrying the suffix “A.W.C.S.” where it '
                  'stands — 56 of the 108 headings carry the mark; beneath each '
                  'heading stands the artist’s address in small type, which is '
                  'not carried into these records, and the book prints no artist '
                  'index, the addresses standing in the body instead. There is '
                  'no price, lender or any other element in this book: no price '
                  'column, no “Owned by”, “Lent by” or “Courtesy of” lines and '
                  'no sale marks — all 143 records stand with neither price nor '
                  'lender, and there is no notices page, there being no prices '
                  'to notice. No dimensions and no medium lines are printed for '
                  'any entry, so Medium and Size stand empty throughout. The '
                  'book is not styled “Illustrated”: it prints no plates and no '
                  'List of Illustrations, and no work is illustrated. The '
                  'numbering runs 1–143 complete — no number is printed twice '
                  'for two works, there are no lettered inserts, no joint '
                  'entries, no unnumbered entries and no absent numbers — but '
                  'five numbers are restored from the sequence, each flagged in '
                  'its record’s note: three the scan’s text layer garbles while '
                  'the printed page is legible (nos. 11, 110 and 111), and two '
                  'the book itself misprints, the compositor dropping a figure '
                  '— no. 87 (Perrie, “An Old Vessel”) printed “7.” and no. 137 '
                  '(Ward, “Horses Ploughing”) printed “17.”, each verified on '
                  'the printed page (the 1906 treatment of no. 584, printed '
                  '“548”). One listing-order curiosity stands: the entries run '
                  'alphabetically by artist, but Post (no. 93) is listed before '
                  'Potthast (nos. 91, 92) — “Post” precedes “Potthast” in the '
                  'alphabet; the numbers simply follow the hang, and the '
                  'records are keyed and ordered by number as usual. A handful '
                  'of title readings were settled on the printed page where '
                  'the scan’s text layer garbles them — no. 66’s “The Sketch '
                  'Book”, no. 74’s “1860” (the title is the printed year), no. '
                  '119’s “Cloudy Sky” and no. 124’s “Dolomites, Cortina” — and '
                  'the book’s own misspellings stand as printed: no. 120’s '
                  '“Glouscester Harbor”, no. 129’s “Edinboro” and no. 133’s '
                  '“Assuan”. The book’s spaced surname forms stand as printed: '
                  '“Mac Chesney, Clara T.” (as in 1910 and 1912) and “Mc '
                  'Cormick, Katherine H.” Every catalogue page was read '
                  'against the page images during the parse. The Wm. T. Evans '
                  'Prize was $300 this year, on the standing terms; the '
                  'book’s printed list of past winners (1888–1912) ends with '
                  'the 1912 award, Childe Hassam’s “The Minuet” — the 1913 '
                  'award is not recorded in this book. This is the prize’s '
                  'last year: the Evans Prize was discontinued after 1913.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 143,
            'sections': {'Catalogue': 143},
            # Plain catalogue numbers run 1–143 complete in the single
            # alphabetical sequence: no number printed twice, no
            # lettered inserts, no joint entries, no unnumbered entries
            # and no absent numbers (five numbers are restored from the
            # sequence — nos. 11, 110 and 111 garbled in the scan's text
            # layer, nos. 87 and 137 misprinted by the book itself —
            # and stand in the records under their restored numbers).
            # The book prints no price, lender or any other element:
            # all 143 records stand with no lender and no medium; every
            # record has an artist and a title.
            'plain_range': (1, 143),
            'lettered': set(),
            'no_lender': 143,
            'no_medium': 143,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1914',
        'file': 'aws-1914.json',
        'title': 'Catalogue of the Forty-seventh Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of M. Knoedler & Co., 556 and 558 Fifth Avenue, New York',
        'venue': 'Galleries of M. Knoedler & Co., 556 and 558 Fifth Avenue, New York',
        'dates': '16 – 28 February 1914',
        'year': 1914,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1914',
        'source': 'Printed catalogue (New York, 1914); Frick Library scan supplied by John Finnegan (Google Drive)',
        'notes': ('The forty-seventh annual exhibition of the American Water Color Society, '
                  'held at the Galleries of M. Knoedler & Co., Five Fifty-six and '
                  'Five Fifty-eight Fifth Avenue, New York, where the exhibition '
                  'had moved in 1913: 113 catalogue numbers in a single '
                  'alphabetical run by artist, as in 1902 and 1913, the works '
                  'standing under 89 artists’ headings, printed surname-first '
                  'throughout, members carrying the suffix “A.W.C.S.” where it '
                  'stands — 39 of the 89 headings carry the mark; beneath each '
                  'heading stands the artist’s address in small type, which is '
                  'not carried into these records, and the book prints no artist '
                  'index, the addresses standing in the body instead. There are '
                  'no prices in this book: no price column, no price lines and '
                  'no sale marks, and there is no notices page — but the element '
                  'stands in exactly one form, an “Owned by …” line beneath the '
                  'title, on seven records: no. 35, whose owner is printed in '
                  'quotation marks — Owned by “The Delineator.”, the lender '
                  'field carrying the name and the record’s note quoting the '
                  'printed form — no. 62 (Mrs. Charles H. Parker), no. 63 (Mrs. '
                  'Herbert Scoville), no. 68 (Mrs. William R. Mercer), no. 93 '
                  '(Mrs. J. D. Heard) and nos. 110 and 111 (Mrs. W. M. Ivins, '
                  'Jr.); there are no “Lent by”, “Courtesy of” or permission '
                  'lines, and the remaining 106 records stand with neither price '
                  'nor lender. No dimensions and no medium lines are printed '
                  'for any entry, so Medium and Size stand empty throughout. '
                  'The book IS illustrated (contrast 1913): its List of '
                  'Illustrations names eight works by catalogue number — nos. '
                  '4, 20, 21, 65, 71, 88, 91 and 94 — and all eight plates are '
                  'bound in, one to a leaf, every List entry agreeing with its '
                  'plate caption and with the body entry of that number; the '
                  'eight carry the note “Illustrated in the catalogue.”, the '
                  'body itself printing no illustration marks. The numbering '
                  'runs 1–112 with one lettered insert standing in the book as '
                  'printed: G. Glenn Newell’s “A Bleak Day in the Pasture” is '
                  'numbered “55A.” between Needham’s 55 and Hugh Newell’s 56, '
                  'and its record’s number stands as the string “55A”. One '
                  'number is restored from the sequence and flagged in its '
                  'record’s note: no. 111 (Wyman, “The Market Place”), whose '
                  'printed figures the scan’s text layer reads as the debris '
                  '“HI” — the print reads “111.” cleanly, the same debris form '
                  'as 1913’s no. 111. No number is printed twice for two '
                  'works, there are no joint entries, no unnumbered entries '
                  'and no absent numbers; exactly one title wraps to a second '
                  'line (no. 74, “The Sea from the Shore, Magnolia, Mass.”). '
                  'The book’s spaced surname forms stand as printed: “Mac '
                  'Chesney, Clara T.”, “Mac Gilvary, Norwood”, “Mc Comas, '
                  'Francis” and “Mc Millan, Mary Lane”; “Menzler (Peyton), '
                  'Bertha S.” keeps the book’s parenthetical form, and “De '
                  'Thulstrup, T.” follows the 1902 precedent. Every catalogue '
                  'page was read against the page images during the parse. '
                  'This is the hinge year for the Society’s prizes. The prize '
                  'page announces the new Hudnut Prize: the Society is '
                  'indebted to Mr. Alexander M. Hudnut for a prize of $200, to '
                  'be awarded for the most meritorious water colour in the '
                  'exhibition, painted in this country by an American artist, '
                  'without limit as to age, the recipient to be thereafter '
                  'ineligible — no winner is named in this book (the 1915 '
                  'catalogue records the 1914 award: Edward H. Potthast’s “A '
                  'Holiday”, no. 71 here, and illustrated). Below the '
                  'announcement the book prints the list of recipients of the '
                  'Wm. T. Evans Prize, 1888–1913, ending with the 1913 award, '
                  'Arthur Schneider’s “A Morning Walk”, and then states: '
                  '“This Prize has been discontinued.” The Evans Prize of '
                  '$300 thus ends with this book, and no Evans amount is '
                  'offered for this exhibition.'),
        # The parse stores the plain catalogue numbers as integers
        # (the lettered insert as a string); the built file carries
        # them all as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 113,
            'sections': {'Catalogue': 113},
            # Plain catalogue numbers run 1–112 complete in the single
            # alphabetical sequence, with one lettered insert standing
            # as printed (55A, between 55 and 56): no number printed
            # twice, no joint entries, no unnumbered entries and no
            # absent numbers (one number is restored from the sequence
            # — no. 111, read as debris in the scan's text layer — and
            # stands in the records under its restored number). The
            # book prints no prices at all; the element stands only as
            # "Owned by" on 7 records, so 106 records have no lender;
            # no record prints a medium; every record has an artist
            # and a title.
            'plain_range': (1, 112),
            'lettered': {'55A'},
            'no_lender': 106,
            'no_medium': 113,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1915',
        'file': 'aws-1915.json',
        'title': 'Catalogue of the Forty-eighth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the National Arts Club, 119 East 19th Street, New York',
        'venue': 'Galleries of the National Arts Club, 119 East 19th Street, New York',
        'dates': '4 – 25 February 1915',
        'year': 1915,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1915',
        'source': 'Printed catalogue (New York, 1915); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The forty-eighth annual exhibition of the American Water Color Society, '
                  'held at the Galleries of the National Arts Club, One Nineteen '
                  'East Nineteenth Street, New York — the exhibition leaves '
                  'Knoedler’s after two years, and grows again: 267 catalogue '
                  'numbers in a single alphabetical run by artist, as in 1902, '
                  '1913 and 1914, the works standing under 150 artists’ '
                  'headings, printed surname-first throughout, members carrying '
                  'the suffix “A.W.C.S.” where it stands — 35 of the 150 '
                  'headings carry the mark; beneath each heading stands the '
                  'artist’s address in small type, which is not carried into '
                  'these records, and the book prints no artist index, the '
                  'addresses standing in the body instead. There are no prices '
                  'in this book: no price column, no price lines and no sale '
                  'marks, and there is no notices page — but the element stands '
                  'in exactly one form, an “Owned by …” line beneath the title, '
                  'on five records: no. 4 (Samuel T. Shaw, Esq.), nos. 84 and '
                  '89 (Mrs. W. F. Powers), no. 222 (W. D. Edwards, Esq.) and '
                  'no. 261 (Mrs. Pascal Moore); there are no “Lent by”, '
                  '“Courtesy of” or permission lines, and the remaining 262 '
                  'records stand with neither price nor lender. No dimensions '
                  'and no medium lines are printed for any entry, so Medium '
                  'and Size stand empty throughout. The book IS illustrated '
                  '(as in 1914, and contrast 1913): its List of Illustrations '
                  'names ten works by title and artist, without numbers — no. '
                  '13 (Belcher, “Winifred Hunt”), no. 67 (Couse, “A Papoose”), '
                  'no. 75 (Dufner, “Springtime, Taormina”), no. 160 (Nicholls, '
                  '“A Dancer”), no. 172 (Platt, “An Old Man’s Workshop”), no. '
                  '179 (Potthast, “An Impression”), no. 190 (Ritschel, '
                  '“Morning Breeze, California”), no. 192 (Robinson, “Rocky '
                  'Pasture”), no. 197 (Schilling, “Autumn Ploughing”) and no. '
                  '267 (Yates, “Landscape in Blue and Gold”) — and all ten '
                  'plates are bound in, one to a leaf, each matched to its '
                  'body entry on artist and title, every match unique in the '
                  'body; the ten carry the note “Illustrated in the '
                  'catalogue.” One caption defect stands: no. 267’s plate '
                  'caption prints “LANDSCAPE IN BLUE AND COLD” — the book’s '
                  'misprint; the body and the List both read “Gold”, and the '
                  'record stands under the body reading. The numbering runs '
                  '1–267 complete and clean — no number is printed twice for '
                  'two works, there are no lettered inserts, no joint '
                  'entries, no unnumbered entries, no absent numbers and no '
                  'numbers restored from the sequence: the cleanest numbering '
                  'since 1912. Two headings stand out of alphabetical order '
                  'in print, and stand as printed: Aylward (no. 4) follows '
                  'Arms (no. 3), and De Haas (no. 95) stands between Gruppe '
                  '(no. 94) and Hartman (no. 96). The book’s own '
                  'inconsistencies stand as printed: the body heading '
                  '“Nichols, Rhoda Holmes” (single L) against the List’s and '
                  'the plate caption’s “Nicholls”; the List’s “Alethea Hill '
                  'Platt” against the members list’s “Piatt”, the body '
                  'reading “Platt”; no. 25’s title “Magnali, Tuscany” (the '
                  'place is Magliano; the book prints Magnali); no. 206’s '
                  '“Poincettas”; no. 210’s “Church of The Vera Crux”; the '
                  'headings printed without their comma, “Penman Edith” and '
                  '“O’ Leary Angela”; and “Scott Mrs. E. M.” without a comma '
                  'after the surname. A handful of readings were settled on '
                  'the printed page where the scan’s text layer garbles '
                  'them — a perforated Frick stamp falls across two body '
                  'pages, garbling the Stoner and Straus headings, the Van '
                  'Laer heading and no. 231’s title “Nymph” among them. '
                  'Every catalogue page was read against the page images '
                  'during the parse. The prize page carries the Society’s '
                  'change of prizes. It prints the list of recipients of '
                  'the Wm. T. Evans Prize, 1888–1913, ending with the 1913 '
                  'award, Arthur Schneider’s “A Morning Walk”, and then '
                  'states: “This Prize has been discontinued.” In its place '
                  'the page announces the Hudnut Prize: “In 1914 Alexander '
                  'M. Hudnut gave to the American Water Color Society a '
                  'prize of $200, to be known as the Hudnut Prize, ‘for the '
                  'most meritorious Water Color in the exhibition and to be '
                  'free from any restriction whatever’”, and the page '
                  'records the prize’s first award — in 1914, to Edward H. '
                  'Potthast, for his picture entitled “A Holiday”. No Evans '
                  'Prize amount is offered for this exhibition.'),
        # The parse stores the catalogue numbers as integers; the
        # built file carries them as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 267,
            'sections': {'Catalogue': 267},
            # Plain catalogue numbers run 1–267 complete and clean in
            # the single alphabetical sequence: no number printed
            # twice, no lettered inserts, no joint entries, no
            # unnumbered entries, no absent numbers and no numbers
            # restored from the sequence. The book prints no prices at
            # all; the element stands only as "Owned by" on 5 records,
            # so 262 records have no lender; no record prints a
            # medium; every record has an artist and a title.
            'plain_range': (1, 267),
            'lettered': set(),
            'no_lender': 262,
            'no_medium': 267,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1916',
        'file': 'aws-1916.json',
        'title': 'Catalogue of the Forty-ninth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the National Arts Club, 119 East 19th Street, New York',
        'venue': 'Galleries of the National Arts Club, 119 East 19th Street, New York',
        'dates': '3 – 27 February 1916',
        'year': 1916,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1916',
        'source': 'Printed catalogue (New York, 1916); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The forty-ninth annual exhibition of the American Water Color Society, '
                  'held at the Galleries of the National Arts Club, One Nineteen '
                  'East Nineteenth Street, New York — the exhibition stays at '
                  'the National Arts Club, and grows again: 358 catalogue '
                  'numbers in a single alphabetical run by artist, as in 1902, '
                  '1913, 1914 and 1915, the works standing under 175 artists’ '
                  'headings. The headings change their order this year: they '
                  'are printed in natural order — given names first — in '
                  'capitals, with the membership suffix set in lowercase, '
                  '“A. w. c. s.,”, after the name, where it stands — 52 of the '
                  '175 headings carry the mark; at the right of each heading '
                  'line, or beneath it at the right when the heading fills '
                  'the line, stands the artist’s address, which is not '
                  'carried into these records, and the book prints no artist '
                  'index, the addresses standing in the body instead. Prices '
                  'are back (absent in 1913 and 1915): each entry is one line '
                  '— number, title, and the price in whole dollars at the end '
                  'of the line — and 328 works are priced for sale in the '
                  'catalogue, the price standing in each record’s note; the '
                  'lender element stands in exactly one form, an “Owned by '
                  '…” line beneath the title, on four records: no. 19 (James '
                  'Porter, Esq.), no. 70 (Miss Mary Shepard), no. 174 (Norman '
                  'Davis, Esq.) and no. 232 (Mrs. Harry Payne Whitney); there '
                  'are no “Lent by”, “Courtesy of” or permission lines, and '
                  'the remaining 26 records stand with neither price nor '
                  'lender. The dearest work is F. Hopkinson Smith’s “Rio '
                  'Fontega, Venice” (no. 297) at $1,000.00 — the book’s only '
                  'four-figure price, the book printing the thousands comma '
                  '(“$1,000”) — followed by Childe Hassam’s “The Poppies” '
                  '(no. 138) at $650.00 and seven works at $600.00; the '
                  'cheapest price is $20.00, carried by two records, both J. '
                  'H. Litchfield’s (nos. 185 and 187), and the prices run '
                  'from $20 to $1,000 with a median of $100. One price is '
                  'printed without its dollar sign — no. 131’s “Elefantasy. '
                  '150” — and carries the bare-price note, in the form used '
                  'for 1911; no. 22’s price follows a comma in its line, the '
                  'comma being the price’s separator and not part of the '
                  'title, and nos. 235 and 236 set the price after an '
                  'em-dash. No dimensions and no medium lines are printed '
                  'for any entry, so Medium and Size stand empty throughout. '
                  'The book IS illustrated (as in 1914 and 1915): its List '
                  'of Illustrations names eleven works by title and artist '
                  'only, without numbers — no. 38 (Browne, “Return from the '
                  'Weirs”), no. 73 (Crisp, “Along the River”), no. 76 '
                  '(Curran, “Elizabeth”), no. 86 (Dufner, “Evening in '
                  'June”), no. 88 (Eaton, “The Quai Verte, Bruges”), no. '
                  '249 (Peterson, “A Busy Street”), no. 257 (Potthast, “A '
                  'Day at the Seashore”), no. 269 (Robinson, “In the North '
                  'Woods”), no. 271 (Ryder, “Little White House in '
                  'Winter”), no. 326 (Volkert, “Summer Morning”) and no. '
                  '328 (Warner, “West Street, New York”) — ten plates are '
                  'bound in, one to a leaf, and the eleventh, no. 73, '
                  'stands on the catalogue’s own printed cover, which '
                  'survives inside this copy’s binding; each was matched to '
                  'its body entry on artist and title, every match unique '
                  'in the body, and the eleven carry the note “Illustrated '
                  'in the catalogue.” No. 88’s plate caption styles its '
                  'artist “C. Warren Eaton, A.W.C.S.” where the body '
                  'heading prints no suffix; the record follows the body '
                  'heading. The numbering runs 1–352 with six lettered '
                  'inserts standing as printed — 90a (Edwards, after '
                  'Eaton’s nos. 88–90), 116a (Granville-Smith), 178a (Lamb) '
                  'and 233a, 233b and 233c (Newell’s, after Nelson’s no. '
                  '233) — 358 records in all: no number is printed twice, '
                  'there are no joint entries, and no number in 1–352 is '
                  'absent. Six numbers are restored, each flagged in its '
                  'record’s note: four — nos. 86, 88, 89 and 98 — stand '
                  'plainly in the printed page but are dropped entire by '
                  'the scan’s text layer; no. 158 is read by the layer as '
                  '“15b”, its printed 8 imperfectly inked; and no. 177 is '
                  'printed without a number at all — the entry stands '
                  'numberless between nos. 176 and 178 — and is restored in '
                  'the form used for 1908’s unnumbered no. 11. One '
                  'collective heading stands in the body: the unnumbered, '
                  'indented line “Sketches at Panama-Pacific Exposition” '
                  'stands over Donna Schuster’s four sketches (nos. '
                  '282–285); it is not a record, and the four records carry '
                  'the group note. One heading carries a parenthetical '
                  '“(Deceased)”: F. Hopkinson Smith, whose five works (nos. '
                  '297–301) each record the mark in their note. The book’s '
                  'own spellings stand as printed: no. 210’s “The Poylar.”, '
                  'no. 274’s “Fountain, Bobuli Gardens, Florence.”, nos. '
                  '300 and 301’s “Dortrecht”, no. 121’s “A Street in Acama, '
                  'N. M.”, no. 131’s title “Elefantasy” — the print’s own '
                  'fanciful word — and no. 7’s “Campo Marguita, Venice”; '
                  'and the headings “Rokno Arai”, “Evelin Bodfish”, “C. F. '
                  'Solian Schmitt”, “Euphanie Mallison” and “Mary '
                  'Nicholena MacCord” stand exactly as the book prints '
                  'them, each checked on its page render. Nine heading '
                  'readings were settled on the printed page where the '
                  'scan’s text layer garbles them — among them Edwards’s '
                  '“WHARTON” (the layer inserts an “i”), Josephi’s first '
                  'initial “I.” (the layer reads “R.”) and Whittemore’s '
                  '“WILLIAM” (the layer reads “WILUAM”). Every body page '
                  'was verified entry by entry against its page image '
                  'during the parse. The prize page stands as in 1915. It '
                  'prints the list of recipients of the Wm. T. Evans Prize, '
                  '1888–1913, ending with the 1913 award, Arthur '
                  'Schneider’s “A Morning Walk”, and then states: “This '
                  'Prize has been discontinued.” The Hudnut Prize stands '
                  'at $200, the gift of Alexander M. Hudnut, “for the most '
                  'meritorious Water Color in the exhibition and to be free '
                  'from any restriction whatever”, and the page now '
                  'records two awards — in 1914, to Edward H. Potthast, for '
                  '“A Holiday”, and in 1915, to Hilda Belcher, for '
                  '“Winifred Hunt”. No Evans Prize amount is offered for '
                  'this exhibition, and the 1916 Hudnut award is not '
                  'recorded in this book.'),
        # The parse stores the plain catalogue numbers as integers
        # (the lettered inserts as strings); the built file carries
        # them all as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 358,
            'sections': {'Catalogue': 358},
            # Plain catalogue numbers run 1–352 complete in the single
            # alphabetical sequence, with six lettered inserts standing
            # as printed (90a, 116a, 178a, 233a, 233b, 233c): no number
            # printed twice, no joint entries and no number in 1–352
            # absent (six numbers are restored — nos. 86, 88, 89 and
            # 98 dropped entire by the scan's text layer, no. 158 read
            # as letter debris, and no. 177 printed without a number —
            # and stand in the records under their restored numbers).
            # Prices are back: 328 records carry a price in the note,
            # 4 name a lender (all "Owned by") and 26 have neither, so
            # 354 records have no lender; no record prints a medium;
            # every record has an artist and a title.
            'plain_range': (1, 352),
            'lettered': {'90a', '116a', '178a', '233a', '233b', '233c'},
            'no_lender': 354,
            'no_medium': 358,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1917',
        'file': 'aws-1917.json',
        'title': 'Catalogue of the Fiftieth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the National Arts Club, 119 East 19th Street, New York',
        'venue': 'Galleries of the National Arts Club, 119 East 19th Street, New York',
        'dates': '1 – 24 February 1917',
        'year': 1917,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1917',
        'source': 'Printed catalogue (New York, 1917); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The fiftieth annual exhibition of the American Water Color Society, '
                  'held at the Galleries of the National Arts Club, One Nineteen '
                  'East Nineteenth Street, New York — the exhibition stays at '
                  'the National Arts Club, and the Society reaches its fiftieth '
                  'annual: 330 records in a single alphabetical run by artist, '
                  'as in 1902, 1913, 1915 and 1916, the works standing under 189 '
                  'artists’ headings. The headings return to surname-first order '
                  'this year (contrast 1916’s natural order), in capitals, '
                  'members carrying the printed suffix “A. W. C. S.” set in '
                  'spaced capitals where it stands — 67 of the 189 headings '
                  'carry the mark; beneath each heading, or at its right, stands '
                  'the artist’s address, which is not carried into these '
                  'records, and the book prints no artist index, the addresses '
                  'standing in the body instead. Each entry stands on one line '
                  '— number, title and element together. Prices stand at the '
                  'end of the entry line in whole dollars, and 293 works are '
                  'priced for sale in the catalogue, the price standing in each '
                  'record’s note; the dearest work is Horatio Walker’s “Swine '
                  'and Swineherd” (no. 314) at $2,000.00 — three four-figure '
                  'prices in all: no. 314 at $2,000.00, no. 124 (Hassam, “Old '
                  'Fifth Avenue, 1898”) at $1,200.00 and no. 323 (Woodbury, '
                  '“Porpoises”) at $1,000.00; eleven records stand at $600.00 or '
                  'more, the cheapest price is $20.00, and the prices run from '
                  '$20 to $2,000 with a median of $125. The lender stands in two '
                  'forms: an “Owned by …” line beneath the title, on two '
                  'records (nos. 127 and 128), and a parenthetical “(owned by '
                  '…)” or “(Owned by …)” credit appended to the title line or '
                  'standing on its own line beneath it, on twelve records (nos. '
                  '14, 25, 100, 103, 167, 180, 190, 191, 230, 277, 292 and 295) '
                  '— the named party stands in the lender field and the printed '
                  'form is quoted in the record’s note; there are no “Lent by”, '
                  '“Courtesy of” or “Made for” lines and no sale marks, and 23 '
                  'records stand with no element at all. No dimensions are '
                  'printed for any entry, so Size stands empty throughout; a '
                  'medium line, “(Miniature.)”, is printed beneath the title on '
                  'two records (nos. 305 and 306) and stands in the note, '
                  '“(Miniature)” inside a title line standing in the title as '
                  'printed (nos. 21, 100, 167, 178 and 185), and the dimensions '
                  'stand in the titles of Ortlip’s three entries (nos. 215–217) '
                  'as printed, so Medium stands empty throughout. The book IS '
                  'illustrated (as in 1914, 1915 and 1916): its List of '
                  'Illustrations names nine works by title and artist only, '
                  'without numbers, and nine plates are bound in — no. 127 '
                  '(Henry, “Lord Howe’s Headquarters, Germantown, 1777”) as the '
                  'frontispiece, its caption printed vertically at the side of '
                  'the leaf, and eight interleaved, one to a leaf: no. 11 '
                  '(Aylward, “The Irish Emigrants”), no. 68 (Cooper, “Pan '
                  'Fountain—San Diego Exposition”), no. 90 (Dunsmore, “A '
                  'Perplexing Point”), no. 96 (Edwards, “Fair Amalfi”), no. 142 '
                  '(Howell, “The Public Library, Washington”), no. 260 '
                  '(Ritschel, “Waiting”) and no. 300 (Snell, “Twilight at '
                  'Newcastle”) — eight plates matched to body entries on artist '
                  'and title, every match unique in the body, and the eight '
                  'carry the note “Illustrated in the catalogue.” The ninth '
                  'plate has NO entry in the body: Albert Sterner’s “Nude in '
                  'Studio” stands in the List and among the plates, but the '
                  'body passes from Steele (no. 307) to Stoner (no. 308) with '
                  'the numbering unbroken, and Sterner stands only in the List '
                  'and in the members list. The List gives Aylward’s title in '
                  'the singular, “The Irish Emigrant”, where the body and the '
                  'caption read the plural; it spells Ritschel “Ritschell” '
                  'where the body heading and the caption read “Ritschel”; and '
                  'Henry’s caption gives his title in the fuller form “Lord '
                  'Howe’s Headquarters, Germantown, October 4, 1777” against '
                  'the body’s “…, 1777”. The numbering runs 1–327 with two '
                  'lettered inserts standing as printed — 24a (Beckwith, '
                  '“Movement for Decoration”, after Beal’s nos. 22–24) and 108a '
                  '(Gruppe, “It Sure is Jan.”, after Granville-Smith’s nos. '
                  '107–108) — and ONE ENTRY PRINTED WITHOUT A NUMBER: Grace H. '
                  'Fletcher’s “A Winter Morn in Venice”, between nos. 101 and '
                  '102, the sequence passing directly from 101 to 102 with no '
                  'number left for it; it is recorded with its number empty and '
                  'a note saying so, no number being supplied, because the book '
                  'leaves no number unused — to restore one would be to invent '
                  'a “101a” the book does not print. The book misprints one '
                  'number: Kleen’s “Tic-Tac” is numbered “150.” in print, '
                  'duplicating Klaw’s genuine no. 150; the record stands under '
                  '153, restored from the sequence and flagged in its note. '
                  'Three further numbers are restored from the sequence and '
                  'flagged — nos. 1, 15 and 47, whose printed figures stand '
                  'plainly in the printed page but are garbled in the scan’s '
                  'text layer (read “i”, “IS.” and “4/.”); no. 55 prints no '
                  'stop after its number; and no. 156’s price is settled at '
                  '$300.00 on the printed page, its dollar sign so faintly '
                  'inked that the layer reads “T300”. One record lacks a '
                  'title: no. 170 (Lever), for whose title the book prints a '
                  'rule; its price, $250.00, stands in the record. Peggy '
                  'Bacon’s nos. 12 and 13 both print “The Yellow Jacket” at '
                  '$50.00 — the book’s own duplication, recorded as printed. '
                  'Two readings stand as read: Loven’s no. 177 title “The '
                  'Hill’Top”, the apostrophe being the scan layer’s (the print '
                  'reads “The Hill Top.”), and Lever’s no. 172 “Five Master, '
                  'Gloucester.”, the “l” of Gloucester being a battered sort in '
                  'the print. Every catalogue page was read against the page '
                  'images during the parse. The prize page stands as in 1915 '
                  'and 1916. It prints the list of recipients of the Wm. T. '
                  'Evans Prize, 1888–1913, ending with the 1913 award, Arthur '
                  'Schneider’s “A Morning Walk”, and then states: “This Prize '
                  'has been discontinued.” The Hudnut Prize stands at $200, '
                  'the gift of Alexander M. Hudnut, “for the most meritorious '
                  'Water Color in the exhibition and to be free from any '
                  'restriction whatever”, and the page now records three awards '
                  '— in 1914, to Edward H. Potthast, for “A Holiday”; in 1915, '
                  'to Hilda Belcher, for “Winifred Hunt”; and in 1916, to W. '
                  'Granville-Smith, for “Old Philadelphia”. No Evans Prize '
                  'amount is offered for this exhibition, and the 1917 Hudnut '
                  'award is not recorded in this book.'),
        # The parse stores the plain catalogue numbers as integers,
        # the lettered inserts as strings and one entry's number as
        # the empty string, as printed; the built file carries them
        # all as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 330,
            'sections': {'Catalogue': 330},
            # Plain catalogue numbers run 1–327 complete in the single
            # alphabetical sequence, each exactly once, with two
            # lettered inserts standing as printed (24a, 108a) and one
            # entry printed without a number, its number standing
            # empty in the records (Fletcher's, between nos. 101 and
            # 102). The book's misprinted "150." for Kleen's "Tic-Tac"
            # stands in the records under its restored number, 153, so
            # no plain number is duplicated. Prices stand on 293
            # records and a lender is named on 14, so 316 records have
            # no lender; no record prints a medium; one record has no
            # title (no. 170, whose title is a printed rule) and every
            # record has an artist.
            'plain_range': (1, 327),
            'lettered': {'24a', '108a'},
            'no_lender': 316,
            'no_medium': 330,
            'no_title': 1,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1918',
        'file': 'aws-1918.json',
        'title': 'Catalogue of the Fifty-First Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the National Arts Club, 119 East 19th Street, New York',
        'venue': 'Galleries of the National Arts Club, 119 East 19th Street, New York',
        'dates': '7 February – 1 March 1918',
        'year': 1918,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1918',
        'source': 'Printed catalogue (New York, 1918); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The fifty-first annual exhibition of the American Water Color Society, '
                  'held at the Galleries of the National Arts Club, One Nineteen '
                  'East Nineteenth Street, New York — the exhibition stays at '
                  'the National Arts Club, as in 1915, 1916 and 1917: 309 '
                  'records in a single alphabetical run by artist, as in 1902, '
                  '1913, 1915, 1916 and 1917, the works standing under 171 '
                  'artists’ headings. The headings stand surname-first, as in '
                  '1917, in capitals, members carrying the printed suffix '
                  '“A.W.C.S.” set in lowercase type where it stands — 55 of '
                  'the 171 headings carry the mark; beneath each heading, or '
                  'at its right, stands the artist’s address, which is not '
                  'carried into these records, and the book prints no artist '
                  'index. Three headings print a full stop in place of the '
                  'comma after the surname — “HUMPHREY. STETSON,”, '
                  '“MENZLER-PEYTON. BERTHA S.,” and “OCHTMAN. MINA FONDA,” — '
                  'and stand in these records in the comma form; one heading '
                  'keeps a comma between its given names (“Couper, Richard, '
                  'H.”). Each entry stands on one line — number, title and '
                  'element together; no title wraps. Prices stand at the end '
                  'of the entry line in whole dollars, and 294 works are '
                  'priced for sale in the catalogue, the price standing in '
                  'each record’s note; the dearest work is Edward Dufner’s '
                  '“Summer Evening” (no. 71) at $800.00, itself one of the '
                  'eight illustrated works — followed by Herman T. '
                  'Schladermundt’s “Palazzo, Contarini” (no. 260) at $750.00, '
                  'with two records at $600.00 (nos. 5 and 6, A. E. '
                  'Albright’s “The Sister” and “The Dooryard”); four records '
                  'in all stand at $600.00 or more, the cheapest price is '
                  '$25.00 (no. 145, Stetson Humphrey’s “Early Winter”), and '
                  'the prices run from $25 to $800 with a median of $100. '
                  'The lender stands in one form only: a parenthetical '
                  '“(Owned by …)” credit appended to the title line, on four '
                  'records (nos. 9, 29, 272 and 300) — the named party '
                  'stands in the lender field and the printed form is quoted '
                  'in the record’s note; there are no own-line “Owned by” '
                  'credits, no “Lent by”, “Courtesy of” or “Made for” lines '
                  'and no sale marks, and 11 records stand with no element at '
                  'all (nos. 10, 11, 18, 66, 115, 117, 130, 147, 160, 170 '
                  'and 302), those 11 being exactly the records without a '
                  'note. No medium line is printed for any entry this year '
                  'and no dimensions are printed, so Medium and Size stand '
                  'empty throughout. The book IS illustrated: its List of '
                  'Illustrations names eight works by title and artist only, '
                  'without numbers, and eight plates are bound in, '
                  'interleaved one to a leaf — no. 31 (Belcher, “The '
                  'Bouncing Baby”), no. 50 (Chapman, “Westward Ho!”), no. 52 '
                  '(Clark, “Sunset on the Hudson”), no. 71 (Dufner, “Summer '
                  'Evening”), no. 98 (Griffin, “Old Roman Church—Boigneville”), '
                  'no. 151 (Keller, “The Two Helmets”), no. 228 (Peterson, '
                  '“Ballet Girls”) and no. 245 (Robinson, “Colored '
                  'Sails—Venice”) — all eight matched to body entries on '
                  'artist and title, every match unique, and the eight carry '
                  'the note “Illustrated in the catalogue.” There is no '
                  'frontispiece this year and no unmatched plate (contrast '
                  '1917’s Sterner). The List gives Griffin’s title in the '
                  'fuller form “Old Roman Church—Boigneville, France” against '
                  'the body’s shorter form, gives Griffin a dash in place of '
                  'the membership suffix, and names “Alexander Robinson” '
                  'where his plate caption styles him “ALEX ROBINSON”. The '
                  'numbering runs 1–310 with ONE ABSENCE: NO. 118 IS NOT '
                  'PRINTED — the sequence passes from Hartman’s no. 117 '
                  '(“Arctic Grip in Manhattan”) directly to Hasler’s no. 119 '
                  '(“The Landing Place”), with no entry, numbered or '
                  'unnumbered, between them; 118 is a gap in the book’s '
                  'numbering, not an entry without a number, and no record '
                  'is supplied for it. There are no lettered inserts, no '
                  'duplicated numbers, no misprinted figures, no joint '
                  'entries and no unnumbered entries, and nothing is '
                  'restored: every printed figure stands in the scan’s text '
                  'layer reading exactly the number the sequence assigns. '
                  'Two records lack a title: nos. 82 (Edwards) and 84 '
                  '(Emerson), for whose titles the book prints a rule; their '
                  'prices, $125.00 and $50.00, stand in the records. The '
                  'book’s own misprints stand as printed: no. 302’s title '
                  '“Stll Life”, its “i” never printed; no. 18’s “Market '
                  'Day—Lower Pyranees”; no. 113’s “Mayaquez”; no. 49’s “The '
                  'Mangio Tower—Sienna”; no. 309’s “A Bowl of Zenias”; no. '
                  '154’s “Tuluca”; no. 146’s “A Fancy Danse”; and the heading '
                  '“Qackenbush, Ethel H.”, printed without the U. No. 125’s '
                  'title stands as printed, “L’Imitation de Jesus '
                  'Christ—1670.” — the capital I of “L’Imitation” is plain '
                  'on the page, though the scan’s text layer reads it as a '
                  'lowercase l. Every catalogue page was read against the '
                  'page images during the parse. The prize page stands as in '
                  '1915, 1916 and 1917. It prints the list of recipients of '
                  'the Wm. T. Evans Prize, 1888–1913, ending with the 1913 '
                  'award, Arthur Schneider’s “A Morning Walk”, and then '
                  'states: “This Prize has been discontinued.” The Hudnut '
                  'Prize stands at $200, the gift of Alexander M. Hudnut, '
                  '“for the most meritorious Water Color in the exhibition '
                  'and to be free from any restriction whatever”, and the '
                  'page now records four awards — in 1914, to Edward H. '
                  'Potthast, for “A Holiday”; in 1915, to Hilda Belcher, for '
                  '“Winifred Hunt”; in 1916, to W. Granville-Smith, for “Old '
                  'Philadelphia”; and in 1917, to Sidney Dale Shaw, for '
                  '“Snowy Roofs”. No Evans Prize amount is offered for this '
                  'exhibition, and the 1918 Hudnut award is not recorded in '
                  'this book.'),
        # The parse stores the plain catalogue numbers as integers;
        # the built file carries them all as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 309,
            'sections': {'Catalogue': 309},
            # Plain catalogue numbers run 1–310 in the single
            # alphabetical sequence, the book itself printing no
            # no. 118 — the sequence passes from 117 to 119 on the
            # page — with no lettered inserts, no duplicated
            # numbers, no unnumbered entries and nothing restored.
            # Prices stand on 294 records and a lender is named on
            # 4 (all parenthetical "(Owned by …)" credits), so 305
            # records have no lender; no record prints a medium;
            # two records have no title (nos. 82 and 84, whose
            # titles are printed rules) and every record has an
            # artist.
            'plain_range': (1, 310),
            'absent_numbers': [118],
            'lettered': set(),
            'no_lender': 305,
            'no_medium': 309,
            'no_title': 2,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1919',
        'file': 'aws-1919.json',
        'title': 'Catalogue of the Fifty-Second Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the National Arts Club, 119 East 19th Street, New York',
        'venue': 'Galleries of the National Arts Club, 119 East 19th Street, New York',
        'dates': '6 – 28 February 1919',
        'year': 1919,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1919',
        'source': 'Printed catalogue (New York, 1919); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The fifty-second annual exhibition of the American Water Color Society, '
                  'held at the Galleries of the National Arts Club, One Nineteen '
                  'East Nineteenth Street, New York — the exhibition stays at '
                  'the National Arts Club, as in 1915, 1916, 1917 and 1918: 360 '
                  'records in a single alphabetical run by artist, as in 1902, '
                  '1913, 1915, 1916, 1917 and 1918, the works standing under 184 '
                  'artists’ headings. The headings stand surname-first, as in '
                  '1917 and 1918, in letter-spaced capitals, members carrying '
                  'the printed suffix “A.W.C.S.” set in lowercase type where it '
                  'stands; beneath each heading, or at its right, stands the '
                  'artist’s address, which is not carried into these records, '
                  'and the book prints no artist index. Two headings print no '
                  'comma after the surname — “KLAW ALONZO,” and “STARR SIDNEY,” '
                  '— and stand surname-first in these records; one heading '
                  'gives the surname only — “GRAHAM,” — his four entries '
                  'standing under it; and the book prints two Albert headings, '
                  '“ALBERT, ERNEST, A.W.C.S.,” (nos. 4–5) and “ALBERT, ERNEST, '
                  'Jr.,” (no. 6), father and son, recorded as the two distinct '
                  'artist strings the book prints. Three headings (Drake, '
                  'Dufner and Leigh) print the membership suffix on a line of '
                  'its own between the heading and the first entry, and it '
                  'stands reattached in these records; the book prints both '
                  'Nelson forms — “NELSON, W. H. de B.,” at no. 256’s heading '
                  'and “NELSON, W. H. deB.,” at no. 257’s — the stop of the '
                  'second standing restored. The scan’s text layer twice '
                  'garbles the membership suffix — “A.WX.S.-” for Beal Reynolds '
                  'and “A.W.C|S.,” for Peterson — and reads Kobbé’s heading as '
                  '“KOBB6”; each stands in these records as the printed page '
                  'shows it. Each entry stands on one line — number, title and '
                  'element together; no title wraps. Prices stand at the end '
                  'of the entry line in whole dollars, and 326 works are '
                  'priced for sale in the catalogue, the price standing in '
                  'each record’s note; the dearest works are Childe Hassam’s '
                  'six pictures, nos. 146–151, at $1,500.00 each — followed by '
                  'two records at $1,000.00 (no. 161, Pearl L. Hill’s “Portrait '
                  'of a Chinese Lady”, and no. 261, G. Glenn Newell’s “Adventure '
                  'Afoot”, itself one of the eight illustrated works), with the '
                  'lettered insert no. 111a next at $800.00; eight records in '
                  'all stand at $1,000.00 or more, the cheapest price is '
                  '$50.00, and the prices run from $50 to $1,500 with a median '
                  'of $80. The lender stands in one form only: a “, owner …” '
                  'credit appended to the title line, on two records (no. 301, '
                  '“Mist and Smoke”, owner Mrs. A. D. Wolf; and no. 312, '
                  '“Summer”, owner R. S. Codman, Boston) — the named party '
                  'stands in the lender field and the printed form is quoted '
                  'in the record’s note; there are no own-line “Owned by” '
                  'credits, no parenthetical credits, no “Lent by”, “Courtesy '
                  'of” or “Made for” lines and no sale marks, and 32 records '
                  'stand with no element at all. One designation stands after '
                  'a title on the entry line: “A Poster.” on F. Luis Mora’s two '
                  'war posters (nos. 240 and 241), carried in those records’ '
                  'notes; no other medium is printed for any entry this year '
                  'and no dimensions are printed, so Medium and Size stand '
                  'empty throughout. The book IS illustrated: eight plates are '
                  'bound in, each captioned at the foot of its leaf, and all '
                  'eight match body entries on artist and title, every match '
                  'unique — no. 5 (Albert, “December”), no. 15 (Basing, “The '
                  'Old Billop House”), no. 126 (Giles, “Maine Shore”), no. 149 '
                  '(Hassam, “Mount Beacon—From Broadway, Newburgh”), no. 206 '
                  '(Leigh, “Resting”), no. 232 (Menzler-Peyton, “Butterflies”), '
                  'no. 261 (Newell, “Adventure Afoot”) and no. 280 (Robinson, '
                  '“Coast of Holland”) — and the eight carry the note '
                  '“Illustrated in the catalogue.” The book prints NO List of '
                  'Illustrations this year (contrast 1918), so the plate '
                  'captions are its only illustration evidence; there is no '
                  'frontispiece and no unmatched plate, and no printed cover '
                  'is preserved in this copy. The numbering runs 1–359 with '
                  'ONE LETTERED INSERT: no. 111a (Edwards, “Sunshine and '
                  'Mist”, $800.00), standing between nos. 111 and 112. No '
                  'number is absent, none is printed twice, none is '
                  'misprinted, there are no joint entries and no unnumbered '
                  'entries, and nothing is restored: every printed figure '
                  'stands in the scan’s text layer reading exactly the number '
                  'the sequence assigns. Some numbers print with a comma after '
                  'them (229, 306, 308–312) — punctuation, not carried into '
                  'these records. One record lacks a title: no. 310 (Sonn), '
                  'for whose title the book prints a rule; its price, $100.00, '
                  'stands in the record. The book’s own spellings stand as '
                  'printed: the headings “LITSHFIELD, J. HOMER,” (printed '
                  'without the C), “CRISE, STEWART S.,”, “BERMATH, SANDER,”, '
                  '“GUISHAIN, J. M.,” and “IMLOCH, W. B.,”; and the titles “The '
                  'Thangerts of Youth” (no. 219), “Street in Emness” (no. 14), '
                  '“Exprestation” (no. 303), “St. Gean du Doigt” (no. 308), '
                  '“Chasyord” (no. 309), “The Skinerdas” (no. 255), “Mt. '
                  'Chocoaua” (no. 339), “The Glacin Cave” (no. 294), “An Old '
                  'South Act” (no. 83), “An Old Poys Kuni” (no. 117), '
                  '“-Challenge”, with its leading dash (no. 350), and “Trad '
                  'Street, Charleston” (no. 333, for Tradd Street). No. 211’s '
                  'title stands as “Ducks” — the book prints “Ducks, $55.”, the '
                  'comma being its price separator. Every catalogue page was '
                  'read against the page images during the parse. The prize '
                  'page stands as in 1915, 1916, 1917 and 1918. It prints the '
                  'list of recipients of the Wm. T. Evans Prize, 1888–1913, '
                  'ending with the 1913 award, Arthur Schneider’s “A Morning '
                  'Walk”, and then states: “This Prize has been discontinued.” '
                  'The Hudnut Prize stands at $200, the gift of Alexander M. '
                  'Hudnut, “awarded for the most meritorious Water Color in the '
                  'exhibition and to be free from any restrictions, whatever”, '
                  'and the page now records five awards — in 1914, to Edward H. '
                  'Potthast, for “A Holiday”; in 1915, to Hilda Belcher, for '
                  '“Winifred Hunt”; in 1916, to W. Granville-Smith, for “Old '
                  'Philadelphia”; in 1917, to Sidney Dale Shaw, for “Snowy '
                  'Roofs”; and in 1918, to Hilda Belcher, for “The Bouncing '
                  'Baby”. No Evans Prize amount is offered for this exhibition, '
                  'and the 1919 Hudnut award is not recorded in this book.'),
        # The parse stores the plain catalogue numbers as integers;
        # the built file carries them all as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 360,
            'sections': {'Catalogue': 360},
            # Plain catalogue numbers run 1–359 in the single
            # alphabetical sequence, with one lettered insert (111a),
            # no absent numbers, no duplicated numbers, no unnumbered
            # entries and nothing restored. Prices stand on 326
            # records and a lender is named on 2 (both in the
            # ", owner …" form), so 358 records have no lender; no
            # record prints a medium; one record has no title
            # (no. 310, whose title is a printed rule) and every
            # record has an artist.
            'plain_range': (1, 359),
            'lettered': {'111a'},
            'no_lender': 358,
            'no_medium': 360,
            'no_title': 1,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1920',
        'file': 'aws-1920.json',
        'title': 'Catalogue of the Fifty-Third Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the National Arts Club, 119 East 19th Street, New York',
        'venue': 'Galleries of the National Arts Club, 119 East 19th Street, New York',
        'dates': '5 – 27 February 1920',
        'year': 1920,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1920',
        'source': 'Printed catalogue (New York, 1920); Internet Archive scan (Philadelphia Museum of Art collection)',
        'notes': ('The fifty-third annual exhibition of the American Water Color Society, '
                  'held at the Galleries of the National Arts Club, One Nineteen '
                  'East Nineteenth Street, New York — the exhibition stays at '
                  'the National Arts Club, as in 1915, 1916, 1917, 1918 and '
                  '1919: 326 records in a single alphabetical run by artist, as '
                  'in 1902, 1913, 1915, 1916, 1917, 1918 and 1919, the works '
                  'standing under 165 artists’ headings. The headings stand '
                  'surname-first, as in 1917, 1918 and 1919, in letter-spaced '
                  'capitals, members carrying the printed suffix “A.W.C.S.” '
                  'set in lowercase type where it stands; beneath each '
                  'heading, or at its right, stands the artist’s address, '
                  'which is not carried into these records. The book prints '
                  'NO artist index — its back matter is the lists of members '
                  'only, and they carry no catalogue numbers — so no index '
                  'cross-check is possible. One heading line is a '
                  'cross-reference only: “DE HAAS, ALICT TUCKER PREBLE,” — '
                  'the book misprints the given name, ALICE read as ALICT — '
                  'followed by “(See Nos. 109-110.)”; it creates no records, '
                  'and her entries stand under her own correctly spelled '
                  'heading (nos. 109 and 110). Each entry stands on one line '
                  '— number, title and element together. Prices stand at the '
                  'end of the entry line in whole dollars, and 294 works are '
                  'priced for sale in the catalogue, the price standing in '
                  'each record’s note; the dearest work is John S. Eland’s '
                  '“Hail! Mary” (no. 87) at $3,500.00 — followed by Horatio '
                  'Walker’s “A Pastoral—Sow and Pigs” (no. 287) at $3,000.00; '
                  'fifteen records in all stand at $1,000.00 or more, the '
                  'cheapest price is $50.00, and the prices run from $50 to '
                  '$3,500 with a median of $100. One price is printed WITHOUT '
                  'its dollar sign: no. 78c (Dougherty, “Mullion Cove”), '
                  'tabled at 250 — the omission is the book’s, and the bare '
                  'form is quoted in the record’s note. One price is '
                  'misprinted by the book itself: no. 291 prints “$2.000.”, a '
                  'full stop standing for the thousands comma (no. 290 '
                  'directly above prints “$2,500.”); the price stands at '
                  '$2,000.00 and the printed form is quoted in the record’s '
                  'note. The lender stands in one form only: a “, owner …” '
                  'credit appended to the title line itself, on ONE record '
                  '(no. 272, Tiffany, “Village of Field, B. C”, owner Mrs. '
                  'Robert De Forest) — the named party stands in the lender '
                  'field and the printed form is quoted in the record’s note; '
                  'there are no “Owned by” lines, no parenthetical credits, '
                  'no “Lent by”, “Courtesy of” or “Made for” lines and no '
                  'sale marks. No designation is printed after any title, no '
                  'medium is printed for any entry and no dimensions are '
                  'printed, so Medium and Size stand empty throughout. The '
                  'book IS illustrated: its List of Illustrations names eight '
                  'works, and eight plates are bound in, each captioned at '
                  'the foot of its leaf. SEVEN plates match body entries — '
                  'no. 22 (Beal, “Path of Gold”), no. 40 (Berneker, '
                  '“Summer”), no. 50 (Browne, “Street to the Market—Le '
                  'Puy”), no. 97 (Fisher, “The Canton Tea Jar”), no. 136 '
                  '(Howell, “St. Thomas Church”), no. 243 (Ryder, “The Old '
                  'Saw Mill”) and no. 275 (Volkert, “The Quiet Hour”) — and '
                  'carry the note “Illustrated in the catalogue.”; the '
                  'eighth — Charles W. Hawthorne’s “Interior”, standing in '
                  'frontispiece position — matches NO body entry '
                  '(Hawthorne’s body entries are nos. 123–127). Three '
                  'captions differ from their body titles: no. 50’s reads '
                  '“Street to the Market, Le Puy, France” against the body’s '
                  '“Street to the Market—Le Puy”; no. 97’s reads “The Canton '
                  'Crackled Tea Jar” against the body’s “The Canton Tea '
                  'Jar”; and no. 136’s reads “Saint Thomas’ Church, New '
                  'York” against the body’s “St. Thomas Church”. The '
                  'Berneker plate leaf is cropped at its foot in this scan — '
                  'only the word “SUMMER” of its caption survives — and the '
                  'attribution to no. 40 rests on the List of Illustrations '
                  'and on Berneker’s signature within the image. The '
                  'numbering runs 1–315 with ELEVEN LETTERED INSERTS the book '
                  'prints: 78a–78f (Dougherty), 188a–188d (McComas) and 274a '
                  '(Tuttle) — 326 records in all. No number is absent, none '
                  'is printed twice, none is misprinted as another number, '
                  'there are no joint entries and no unnumbered entries, and '
                  'NOTHING is restored: every printed figure stands in the '
                  'scan’s text layer reading exactly the number the sequence '
                  'assigns (contrast 1917 and 1919). A few numbers print '
                  'with a comma after them instead of a stop — punctuation '
                  'only, not carried into these records. The book’s own '
                  'spellings stand as printed, among them the heading '
                  '“HOWELL, FELECIE WALDO” (so also in the List of '
                  'Illustrations) and the titles “Old Mission Near Tuckson” '
                  '(no. 228), “Gate at Endosearch” (no. 284), “Ponciana '
                  'Trees—Honolulu” (no. 189), “Misty Afternoon, Point Lobon” '
                  '(no. 78e) and “Chicken Vender” (no. 117). Every catalogue '
                  'page was read against the page images during the parse. '
                  'The prize page stands as in 1915, 1916, 1917, 1918 and '
                  '1919. It prints the list of recipients of the Wm. T. Evans '
                  'Prize, 1888–1913, ending with the 1913 award, Arthur '
                  'Schneider’s “A Morning Walk”, and then states: “This Prize '
                  'has been discontinued.” The Hudnut Prize stands at $200, '
                  'the gift of Alexander M. Hudnut, “awarded for the most '
                  'meritorious Water Color in the exhibition and to be free '
                  'from any restrictions whatever”, and the page now records '
                  'six awards — in 1914, to Edward H. Potthast, for “A '
                  'Holiday”; in 1915, to Hilda Belcher, for “Winifred Hunt”; '
                  'in 1916, to W. Granville-Smith, for “Old Philadelphia”; in '
                  '1917, to Sidney Dale Shaw, for “Snowy Roofs”; in 1918, to '
                  'Hilda Belcher, for “The Bouncing Baby”; and in 1919, to '
                  'Childe Hassam, for “Mount Beacon—From Broadway, '
                  'Newburgh”. No Evans Prize amount is offered for this '
                  'exhibition, and this book names NO winner for the 1920 '
                  'exhibition itself: Horatio Walker’s Hudnut award belongs '
                  'to this exhibition — his “A Pastoral—Sow and Pigs” stands '
                  'at no. 287 in these records — but it is first printed in '
                  'the 1921 volume’s list.'),
        # The parse stores the plain catalogue numbers as integers;
        # the built file carries them all as strings.
        'no_as_string': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 326,
            'sections': {'Catalogue': 326},
            # Plain catalogue numbers run 1–315 in the single
            # alphabetical sequence, with eleven lettered inserts
            # (78a–78f, 188a–188d and 274a), no absent numbers, no
            # duplicated numbers, no unnumbered entries and nothing
            # restored. Prices stand on 294 records and a lender is
            # named on 1 (no. 272, in the ", owner …" form), so 325
            # records have no lender; no record prints a medium or a
            # title-less entry exists; every record has an artist.
            'plain_range': (1, 315),
            'lettered': {'78a', '78b', '78c', '78d', '78e', '78f',
                         '188a', '188b', '188c', '188d', '274a'},
            'no_lender': 325,
            'no_medium': 326,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-1921',
        'file': 'aws-1921.json',
        'title': 'Catalogue of the Fifty-Fourth Annual Exhibition of the American Water Color Society',
        'subtitle': 'Held at the Galleries of the National Arts Club, 119 East 19th Street, New York',
        'venue': 'Galleries of the National Arts Club, 119 East 19th Street, New York',
        'dates': '3 – 24 February 1921',
        'year': 1921,
        'organiser': 'American Water Color Society',
        'label': 'American Water Color Society 1921',
        'source': 'Printed catalogue (New York, 1921); Internet Archive scan (Philadelphia Museum of Art collection)',
        'notes': ('The fifty-fourth annual exhibition of the American Water Color Society, '
                  'held at the Galleries of the National Arts Club, One Nineteen '
                  'East Nineteenth Street, New York — the exhibition stays at '
                  'the National Arts Club, as in 1915, 1916, 1917, 1918, 1919 '
                  'and 1920: 257 records in a single section, “Catalogue”. The '
                  'book CHANGES ITS FORMAT this year, a change from 1920 and '
                  'from every earlier volume in this run: the entries are no '
                  'longer grouped under artists’ headings in an alphabetical '
                  'run, but stand in HANGING ORDER — each entry a title line, '
                  'the number token “N.” at its left margin and the price, '
                  'when any, at the right end of the same line, followed by '
                  'the artist’s name on the line beneath, indented and '
                  'given-name-first. The artist strings stand given-name-first '
                  'exactly as printed — the convention the 1922 dataset '
                  'already follows — and the 257 records stand under 160 '
                  'artists’ names as printed. UNLIKE the 1920 book, this book '
                  'HAS an index — “Names and Addresses of Exhibitors”, citing '
                  'catalogue numbers — so a full index cross-check was '
                  'possible and was done: 252 of the 257 numbers are cited '
                  'under the right artist. THE INDEX CONFLICTS WITH THE BODY '
                  'in six places, and the body governs in every case: no. 168 '
                  'stands under “John F. Lane” in the body, though the index '
                  'cites the number under Carlson, John F.; the Eaton entry’s '
                  'citation of 152 is an index error (no. 152 is George Elmer '
                  'Browne’s, and the index’s own Browne entry cites it too); '
                  'the Kaelin entry cites 405, 406, 407 and 409 — numbers '
                  'beyond the catalogue’s range — while Kaelin’s body entries, '
                  '30, 31, 34 and 35, are nowhere cited; a Lamb, F. M. entry '
                  'cites 235, though there is no Lamb in the body and no. 235 '
                  'is Sophie M. Brannan’s; the Leeper entry cites 90, which is '
                  'Arthur I. Kellar’s, while Vera Leeper’s body entry, no. 70, '
                  'is nowhere cited; and the Spiers entry cites 241, 245 and '
                  '249, of which only 241 is his. A dozen INDEX NAME FORMS '
                  'differ from the body’s — Bernath for the body’s Bernaph, '
                  'Custis, Eleanor Parks for the body’s Eleanor Parke Curtis, '
                  'Hutchins for Hutchens, McGillivray for MacGilvary, Penman '
                  'for Pennan, Stroud for Sproud among them — and every record '
                  'stands as the body prints it; the body itself prints '
                  '“Matilda Browne” at no. 22 and “Mathilda Browne” at nos. 52 '
                  'and 53, and the records keep both. Prices stand at the end '
                  'of the title line, printed WITH CENTS, and 236 works are '
                  'priced for sale in the catalogue, the price standing in '
                  'each record’s note; the dearest works are Francis '
                  'McComas’s “Storm Clouds” (no. 79) and “Arizona Cliffs” '
                  '(no. 81) at $2,000.00 each — followed by Childe Hassam’s '
                  'three pictures (nos. 147, 149 and 150) at $1,500.00 each '
                  'and two works at $1,200.00, Edward Penfield’s “The Temple '
                  'of Truth” (no. 24) and McComas’s “The Painted Desert” (no. '
                  '83); seven records in all stand at $1,000.00 or more, the '
                  'cheapest price is $50.00, and the prices run from $50 to '
                  '$2,000 with a median of $125. TWO PRICES ARE PRINTED '
                  'WITHOUT THEIR DOLLAR SIGNS — no. 76 (Groll, “A Coming '
                  'Storm”), tabled at 275.00, and no. 123 (Baxter, “Street '
                  'Corner, Grammercy Park”), tabled at 100.00 — printer’s '
                  'slips; the records carry the standard price note. There are '
                  'no lenders in any form — no “Owned by” lines, no '
                  'parenthetical credits, no “, owner …” credits — no medium '
                  'is printed for any entry and no dimensions are printed, so '
                  'Lender, Medium and Size stand empty throughout. The book '
                  'IS illustrated: its List of Illustrations names seven '
                  'works, and seven plates are bound in. SIX plates match '
                  'body entries — no. 72 (Anna Fisher, “Chinese Rose-hips”), '
                  'no. 94 (Harry L. Hoffman, “Song of the Reef”), no. 100 '
                  '(Norwood MacGilvary, “Autumnal”), no. 167 (Edward H. '
                  'Potthast, “Study of a Head”), no. 176 (Roy Brown, “Wet Day, '
                  'New York”) and no. 221 (George Laurence Nelson, “Lady with '
                  'a Rose Tam”) — and carry the note “Illustrated in the '
                  'catalogue.”; three captions differ from their body titles '
                  '— no. 72’s reads “Chinese Rose-Hips”, no. 176’s “A Wet '
                  'Day—New York” and no. 221’s “Lady in a Rose Tam” — and the '
                  'differences stand in the records’ notes. THE SEVENTH PLATE '
                  'MATCHES NO BODY ENTRY: “Hopi Adobes”, by Francis McComas, '
                  'its caption standing vertically on its leaf; McComas’s '
                  'three body entries are “Storm Clouds” (no. 79), “Arizona '
                  'Cliffs” (no. 81) and “The Painted Desert” (no. 83), the '
                  'book gives no way to assign the plate, and no McComas '
                  'record carries an illustrated note. The numbering runs '
                  'plain 1–256, COMPLETE, with ONE LETTERED INSERT the book '
                  'prints: 120A — Evelyn Cohen’s second “A Swiss Interior”, '
                  'between 120 and 121 (the index cites her “115, 120 A”) — '
                  '257 records in all. No number is absent, none is printed '
                  'twice and there are no joint entries; “(Deceased)” prints '
                  'after the artist’s name on the artist line at nos. 14 (W. '
                  'H. deB. Nelson) and 36 (A. T. van Laer), and stands in '
                  'those records’ notes — the index also marks Nelson '
                  '“Deceased” at no. 121, where the body prints nothing, and '
                  'the record follows the body. THE SCAN’S TEXT LAYER IS MUCH '
                  'POORER THAN 1920’S: whole lines drop out (no. 26’s title '
                  'line, no. 79’s title line, the artist lines of nos. 146 '
                  'and 222), number tokens drop or garble (“§6.” for 36, '
                  '“Kid.” for 100), and price tokens drop, split and garble; '
                  'in this typeface the hundreds digits 3 and 5 are '
                  'confusable in BOTH directions — the layer reads several '
                  'printed $350.00 prices as “$550.00”, while no. 72’s '
                  'printed $550.00 is genuine. Every price, and every '
                  'doubtful artist or title reading, was therefore settled on '
                  'the printed page during the parse — a full '
                  'record-by-record visual pass over all fifteen body pages, '
                  'with closer crops of the readings most at risk — and the '
                  'settlements stand in the records. The prize page stands '
                  'as in 1915, 1916, 1917, 1918, 1919 and 1920. It prints the '
                  'list of recipients of the Wm. T. Evans Prize, 1888–1913, '
                  'ending with the 1913 award, Arthur Schneider’s “A Morning '
                  'Walk”, and then states: “This Prize has been '
                  'discontinued.” The Hudnut Prize stands at $200, the gift '
                  'of Alexander M. Hudnut, “awarded for the most meritorious '
                  'Water Color in the exhibition and to be free from any '
                  'restrictions whatever”, and the page now records SEVEN '
                  'awards — in 1914, to Edward H. Potthast, for “A Holiday”; '
                  'in 1915, to Hilda Belcher, for “Winifred Hunt”; in 1916, to '
                  'W. Granville-Smith, for “Old Philadelphia”; in 1917, to '
                  'Sidney Dale Shaw, for “Snowy Roofs”; in 1918, to Hilda '
                  'Belcher, for “The Bouncing Baby”; in 1919, to Childe '
                  'Hassam, for “Mount Beacon—From Broadway, Newburgh”; and in '
                  '1920, to Horatio Walker, for “Pastoral—Sow and Pigs”. '
                  'Walker’s 1920 award — for the picture that stands at no. '
                  '287 in the 1920 records — is FIRST PRINTED IN THIS BOOK: '
                  'the 1920 volume named no winner for its own exhibition. No '
                  'Evans Prize amount is offered for this exhibition, and '
                  'this book names NO winner for the 1921 exhibition itself: '
                  'Francis McComas’s 1921 award, for “The Storm Cloud”, is '
                  'first printed in the 1922 volume (his body entry no. 79 in '
                  'this book is “Storm Clouds”, priced $2,000.00).'),
        # The parse stores the plain catalogue numbers as strings
        # already; the built file carries them all as strings.
        'no_as_string': True,
        # The 1921 parse stores each record's note under 'notes' and
        # carries working 'price' and 'page' fields; the build loop
        # normalises its records to the standard eight fields.
        'notes_plural': True,
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 257,
            'sections': {'Catalogue': 257},
            # Plain catalogue numbers run 1–256 complete in the single
            # section, with one lettered insert (120A), no absent
            # numbers, no duplicated numbers and no unnumbered entries.
            # Prices stand on 236 records; no record names a lender or
            # prints a medium; every record has an artist and a title.
            'plain_range': (1, 256),
            'lettered': {'120A'},
            'no_lender': 257,
            'no_medium': 257,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'aws-nywcc-1922',
        'file': 'aws-1922.json',
        'title': 'Combined Annual Exhibition of the American Water Color Society and the New York Water Color Club, 1922',
        'subtitle': 'Held at the American Fine Arts Building, 215 West Fifty-Seventh Street, New York',
        'venue': 'American Fine Arts Building, 215 West Fifty-Seventh Street, New York',
        'dates': '22 December 1922 – 9 January 1923',
        'year': 1922,
        'organiser': 'American Water Color Society and New York Water Color Club',
        'label': 'American Water Color Society & New York Water Color Club 1922',
        'source': 'Printed catalogue (New York, 1922); Frick Library scan supplied by John Finnegan (Internet Archive digitisation)',
        'notes': ('The combined annual exhibition of the American Water '
                  'Color Society and the New York Water Color Club, held at '
                  'the American Fine Arts Building, 215 West Fifty-Seventh '
                  'Street, New York — the two societies exhibiting together: '
                  '609 records in FOUR sections under one continuous '
                  'numbering — the South Gallery (nos. 1–167), the Centre '
                  'Gallery (nos. 168–372), the Vanderbilt Gallery (nos. '
                  '373–565) and Sculpture (nos. 566–609). The book’s title '
                  'page prints “COMBINED ANNUAL EXHIBITION / AMERICAN WATER '
                  'COLOR SOCIETY / AND / NEW YORK WATER COLOR CLUB” and NO '
                  'ordinal and NO annual number for either society; the '
                  'foreword (signed “HANNAH PIMERTON”) calls the previous '
                  'year’s show the “First Combined Exhibition”, so this is '
                  'the SECOND combined exhibition by inference — the book '
                  'itself numbers nothing. The show stands in this Record '
                  'as ONE exhibition, not one record per society. The '
                  'arrangement breaks with the alphabetical order of '
                  '1913–1919 and with the hanging order of 1921: the works '
                  'are hung and listed BY GALLERY. The body opens under the '
                  'head “Catalogue / Water Colors and Pastels” and the line '
                  '“Information Regarding Prices of Work for Sale May Be '
                  'Obtained at the Desk.”; the Sculpture section stands '
                  'under its own head and the notice that, “by invitation '
                  'of the Exhibition Committee, the National Sculpture '
                  'Society has selected the following works”, with its own '
                  'desk line for pictures and bronzes. The entry form is '
                  'uniform: the number at the left margin; the TITLE in '
                  'letter-spaced small capitals (normalised to title case '
                  'in these records, by the standing convention of the '
                  'gallery volumes); a dotted leader; the artist in '
                  'NATURAL ORDER, title case — there are no artist '
                  'headings, no addresses and no membership suffixes '
                  'anywhere in the body; and at the right the price in '
                  'whole dollars (the “$” sign stands on a page’s first '
                  'price as a column convention) or a printed DASH where '
                  'no price stands. Prices stand at the right of the entry '
                  'line, and 550 works are priced for sale in the '
                  'catalogue, the price standing in each record’s note; '
                  'the printed dash stands on 56 records, and three '
                  'Sculpture entries (nos. 586, 588 and 589) print “On '
                  'application” in place of a price. The dearest work in '
                  'the book is Max. Wieczorek’s “Ruth St. Denis” (no. 420, '
                  'Vanderbilt Gallery) at $3,500.00; next stand $1,500.00 '
                  '(no. 583, Emil Fuchs, “Forbes Robertson”, Sculpture) '
                  'and $1,000.00 (no. 524, Wm. T. L. Armstrong, “The '
                  'Birthday Bouquet”); the dearest work in the South '
                  'Gallery stands at $600.00 (no. 10, Mary Russell Ferrell '
                  'Colton, “Out on the Reservation”) and in the Centre '
                  'Gallery at $500.00 (no. 226, Alphaeus P. Cole, “Lady in '
                  'Green”). NO lender is named for any entry, and no '
                  'medium or size is printed for any entry, so Lender, '
                  'Medium and Size stand empty throughout. The book IS '
                  'illustrated: fifteen plates stand on twelve leaves. '
                  'There is NO List of Illustrations, and the plates are '
                  'identified from their leaf captions — title and artist '
                  'in capitals at the leaf’s foot, no catalogue number — '
                  'matched to the body on artist and title. FOURTEEN match '
                  'a body entry (nos. 2, 32, 37, 40, 50, 66, 96, 221, 381, '
                  '404, 439, 478, 538 and 548) and are flagged on their '
                  'records; six captions differ from their body titles, '
                  'and the difference is quoted in the record’s note — no. '
                  '2’s reads “San Juan Road” (the body “San Jaun Road”), '
                  'no. 32’s “Girl in a Boat” (the body “Girl in Boat”), '
                  'no. 66’s “The Yoke” (the body “The Yorke”), no. 439’s '
                  '“Payne Bingham” (the body “Portrait of Payne Bingham”), '
                  'no. 478’s “Winters End” (the body “Winter’s End”) and '
                  'no. 538’s “A Foggy Day, East Gloucester” (the body '
                  '“Foggy Morning, East Gloucester,”). The FRONTISPIECE is '
                  'captioned with the artist’s name only — “HILDA BELCHER '
                  '/ ENGRAVED BY H. C. MERRILL” — and Belcher has five '
                  'entries in the body (nos. 444, 445, 447, 448 and 449), '
                  'three of them portraits of children by title, so the '
                  'plate cannot be tied to one entry and NO record is '
                  'flagged for it. The numbering is continuous, 1–609, '
                  'across all four sections: no lettered inserts, no '
                  'duplicated numbers, no unnumbered entries and no '
                  'absent numbers. ONE number is the BOOK’s own misprint: '
                  'the entry between 279 and 281 (Egbert Cadmus, “Jagged '
                  'Rocks, Maine”) is printed “200” — a number the book '
                  'also prints correctly at no. 200; the record stands at '
                  '280, restored from the sequence and flagged in its '
                  'note, and the book’s own index cites Cadmus at 277, '
                  '278, 280 and 281, corroborating the restoration. Three '
                  'further numbers are lost to the scan’s TEXT LAYER only '
                  '— they ARE printed in the book: no. 599’s number token, '
                  'and nos. 608–609 entire, are supplied from the page '
                  'render in sequence position, and no. 607 anchors on '
                  'its garbled number sort “an1”, with its title supplied. '
                  'One entry is printed with NO title at all: no. 511 '
                  'stands as number, dotted leader, artist (Joseph '
                  'Rayner) and a dash, and nothing else; the record keeps '
                  'an empty title and a note saying so, and the index '
                  'lists Rayner at 511, agreeing. This book HAS an Index '
                  'of Contributors, WITH catalogue numbers, cross-checked '
                  'entry by entry against the body: it contains NO entry '
                  'for any artist of the Sculpture section — the National '
                  'Sculpture Society exhibitors are not indexed at all — '
                  'and is otherwise in substantial agreement with the '
                  'body. The disagreements are the BOOK’s, and the body '
                  'stands in every case: the index cites Chapman at 437, '
                  '438 for the body’s 537, 538; Dunbar at 536 for 556; W. '
                  'C. L. White at 560 for 550; Patterson at 239 for 238; '
                  'Victor Julius at 185 for 186 (185 is Heuston’s, and is '
                  'also cited under Heuston); Lenski at 355 for 353; and '
                  'the Willson entry is printed TWICE — “Willson, James '
                  'Mallery … 196, 331” and again “Willson, James Mallery … '
                  '322” — the body’s 331 being Jane Mallery Willson’s, who '
                  'has no index entry. The index’s own spelling variants '
                  'against the body (Allen for Allan, Hazell throughout, '
                  'Ochtonan for Ochtman, Wurtz for Wurts among them) stand '
                  'logged, not followed. The BOOK’s own spellings stand as '
                  'printed: no. 2 “San Jaun Road”; no. 25 “Lief Neandross” '
                  '(the members list has LEIF); no. 66 “The Yorke”; no. '
                  '114 “Calendulum”; no. 116 “Eliza D. Gardnier”; no. 218 '
                  '“Lake Taho”; no. 322 “James Mallesy Willson” against '
                  'no. 331 “Jane Mallery Willson”; no. 327 “Frank Hazel” '
                  '(one l) against “Frank Hazell” at 323, 330, 332; no. '
                  '341 “Chas. H. Caseau”; no. 343 “Hydrangias”; no. 392 '
                  '“W. Emerton Heitland”; no. 393 “Catherine Wharton '
                  'Moris” against no. 140 “Catharine Wharton Morris”; the '
                  'surname printed “Kat” (nos. 395, 397, 400 — the index '
                  'agrees); no. 431 “Kate Man Franklin” (the index gives '
                  '“Kate Mann”); no. 435 “Tropic Tapistry” and “Nelly '
                  'Littlehale Murphy” against no. 208 “Nelly Littledale '
                  'Murphy”; no. 477 “Grand Casca Pedia”; no. 538 “Foggy '
                  'Morning, East Gloucester,” with its printed trailing '
                  'comma; no. 573 “Abastina St. L. Eberle”; no. 574 '
                  '“Tergament”; no. 576 “(Insence Burner)”; and the same '
                  'artist spelled differently at different entries '
                  'throughout (Josef/Joseph Lenhard, Hoftrup/Hofstrup, '
                  'S./J. Olaf Olson, Katharine/Katherine Breen, Carle/Carl '
                  'Michel Boog) — each record carries its own entry’s '
                  'printed form. The scan’s text layer is an OCR layer '
                  'whose lines split each printed line into sub-rows by '
                  'type size, and its headline defects were each settled '
                  'from the page renders: on one body page the layer drops '
                  'the ENTIRE price column — the printed prices of nos. '
                  '215–265 are image-only, and all 51 elements were read '
                  'from the 300-dpi page render, read twice; on another it '
                  'drops the artist’s name on 27 entries, all supplied '
                  'from the render; on the Sculpture page it line-merges '
                  'entries 568/569 and 580/581 and seats no. 600’s price '
                  'token in no. 598’s band (no. 598’s printed price is '
                  '$700, no. 600’s is $60). A reader’s pencil stands in '
                  'this copy — a pencilled “$350” against entries at the '
                  'head of one body page, check marks in two margins — '
                  'none of it is print, and none of it is carried. Every '
                  'body page was verified RECORD BY RECORD against its '
                  'render before the parse was signed off — number, '
                  'artist, title and price element — and the parser’s '
                  'per-page token checks (multiset) agree exactly on all '
                  'thirteen body pages. Both societies’ prize pages are '
                  'printed, and NEITHER names a winner for this '
                  'exhibition. The AWS page prints the Hudnut Prize at '
                  '$200, its awards now running through 1921 — in 1919, to '
                  'Childe Hassam, for “Mount Beacon”; in 1920, to Horatio '
                  'Walker, for “Pastoral—Sow and Pigs”; and in 1921, to '
                  'Francis McComas, for “The Storm Cloud”, McComas’s award '
                  'being FIRST PRINTED IN THIS BOOK — and the William T. '
                  'Evans Prize recipients, 1889–1913, followed by “This '
                  'prize has been discontinued.” The NYWCC page prints two '
                  'prizes of the Club’s own: the Beal Prize, $200, '
                  '“instituted in 1904 by William R. Beal”, its printed '
                  'list of awards running 1904–1911 only; and the Club’s '
                  'Hudnut Prize, $100, first awarded 1916, its printed '
                  'list running 1916 (George Luks), 1917 (Hilda Belcher), '
                  '1918 (Colin Campbell Cooper) and 1919 (Edward C. '
                  'Volkert).'),
        # The parse stores the catalogue numbers as strings already;
        # the built file carries them all as strings.
        'no_as_string': True,
        # The parse dataset is named aws-1922.json, but the built
        # file (which the site fetches by exhibition id) is named
        # for the joint exhibition's registry id.
        'out_file': 'aws-nywcc-1922.json',
        # Expected values from the verified parse — the build fails
        # loudly rather than shipping numbers that do not match them.
        'expect': {
            'total': 609,
            'sections': {'South Gallery': 167, 'Centre Gallery': 205,
                         'Vanderbilt Gallery': 193, 'Sculpture': 44},
            # Plain catalogue numbers run 1–609 complete across the
            # four contiguous gallery blocks (South 1–167, Centre
            # 168–372, Vanderbilt 373–565, Sculpture 566–609), with no
            # gaps, no lettered inserts, no duplicated numbers and no
            # unnumbered entries. Prices stand on 550 records; no
            # record names a lender or prints a medium; one record
            # (no. 511) prints no title.
            'plain_range': (1, 609),
            'lettered': set(),
            'no_lender': 609,
            'no_medium': 609,
            'no_title': 1,
            'no_artist': 0,
        },
    },
    # ——— Detroit Institute of Arts, 1942–1945 ———
    # The first parses under the unified field standard
    # (FIELD-STANDARD.md, confirmed 25 November 2026): the source
    # files are objects {exhibition, records, apparatus}, not bare
    # record lists. The build takes the records, applies the display
    # adaptation in adapt_object_records (lettered suffixes fold into
    # the catalogue number; the printed lines with no column of their
    # own are appended to the record's note), and carries the
    # apparatus block into the built file beside the records — the
    # site does not yet render the apparatus, but it is not dropped.
    {
        'id': 'detroit-1942',
        'file': 'detroit-1942.json',
        'title': 'Annual Exhibition for Michigan Artists',
        'subtitle': 'As printed in the original exhibition catalogue (1942)',
        'venue': 'Detroit Institute of Arts, Detroit',
        'dates': '17 November – 14 December 1942',
        'year': 1942,
        'organiser': 'Detroit Institute of Arts',
        'label': 'Detroit Institute of Arts 1942',
        'source': 'Original catalogue: Annual Exhibition for Michigan Artists (Detroit Institute of Arts, 1942); HathiTrust item mdp.39015091048705 (University of Michigan copy) — parsed from the catalogue itself',
        'notes': ('The annual juried exhibition for Michigan artists at the Detroit '
         'Institute of Arts — begun in 1910, held under the joint auspices of the '
         'Institute and the Scarab Club until 1928, and judged thereafter by an '
         'out-of-town jury. These records are taken from the original exhibition '
         'catalogue itself (printed pp. 1–16) and stand as the catalogue prints '
         'them: 231 works in the catalogue’s own numbered order — Pictures '
         '(nos. 1–206) and Sculpture (nos. 207–231). The catalogue prints no '
         'medium, dimensions or lender for any work (the works were for sale at '
         'studio prices, enquired of at the desk), and none has been inferred. '
         'Sixteen prizes were awarded; the prize each work won stands in its '
         'record and is shown in its note, as are the asterisked entries the '
         'catalogue marks as not in competition. The foreword counts 143 '
         'painters; the catalogue’s own headings number 142 — the discrepancy '
         'stands as printed. The catalogue’s apparatus — the jury of award, the '
         'prize table, the list of awards and the Founders Society purchase-'
         'prize roll 1926–1942 (which names no winner for 1934) — is carried '
         'in the built file’s apparatus block; the page does not yet display it.'),
        'object_file': True,
        'expect': {
            'total': 231,
            'sections': {'Pictures': 206, 'Sculpture': 25},
            'plain_range': (1, 231),
            'no_lender': 231,
            'no_medium': 231,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'detroit-1944-early-dutch',
        'file': 'detroit-1944-early-dutch.json',
        'title': 'Loan Exhibition of Early Dutch Paintings 1460–1540',
        'subtitle': 'The Twenty-Fifth Loan Exhibition · As printed in the original exhibition catalogue (1944)',
        'venue': 'Detroit Institute of Arts, Detroit',
        'dates': 'February 1944',
        'year': 1944,
        'organiser': 'Detroit Institute of Arts',
        'label': 'Detroit Institute of Arts 1944',
        'source': 'Original catalogue: Loan Exhibition of Early Dutch Paintings 1460–1540 (Detroit Institute of Arts, 1944), catalogue by W. R. Valentiner; HathiTrust item mdp.39015091048713 (University of Michigan copy) — parsed from the catalogue itself',
        'notes': ('The Institute’s Twenty-Fifth Loan Exhibition, a scholarly loan '
         'exhibition of early Dutch paintings catalogued by the Institute’s '
         'director, W. R. Valentiner. These records are taken from the original '
         'catalogue itself and stand as it prints them: 27 works under its six '
         'school sections (Haarlem, Amsterdam, Leiden, Delft, ’s-Hertogenbosch, '
         'Utrecht), each entry carrying its lender and, where the catalogue '
         'prints them, its COLLECTIONS provenance, EXHIBITED history and '
         'DESCRIBED bibliography — those lines stand in each record and are '
         'shown in its note. Sixteen lenders are named, New York dealers among '
         'them. The catalogue prints no prices and names no buyers — it is a '
         'loan exhibition — and the records’ price and buyer fields stand '
         'empty, as printed. Twelve works are illustrated on the catalogue’s '
         'plate leaves; each plate is shown beside its record, cropped from '
         'the catalogue’s own pages. This copy has no closing checklist; the '
         'numbered run was reconciled against the catalogue body itself. The '
         'catalogue’s introduction, lenders list and artist essays are carried '
         'in the built file’s apparatus block; the page does not yet display it.'),
        'object_file': True,
        # February 1944 precedes the December 1944 loan exhibition
        # below; both carry year 1944, so the slate tiebreak is stated.
        'slate_sort': 'detroit-1944-a',
        'expect': {
            'total': 27,
            'sections': {'School of Haarlem': 6, 'School of Amsterdam': 4,
                         'School of Leiden': 5, 'School of Delft': 1,
                         'School of Hertogenbosch': 2, 'School of Utrecht': 9},
            'plain_range': (1, 27),
            'no_lender': 0,
            'no_medium': 0,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    {
        'id': 'detroit-1944-45-romantic',
        'file': 'detroit-1944-45-romantic.json',
        'title': 'The World of the Romantic Artist — A Survey of American Culture from 1800 to 1875',
        'subtitle': 'The Twenty-Sixth Loan Exhibition · As printed in the original exhibition catalogue (1944–45)',
        'venue': 'Detroit Institute of Arts, Detroit',
        'dates': '28 December 1944 – 28 January 1945',
        'year': 1944,
        'organiser': 'Detroit Institute of Arts',
        'label': 'Detroit Institute of Arts 1944–45',
        'source': 'Original catalogue: The World of the Romantic Artist — A Survey of American Culture from 1800 to 1875 (Detroit Institute of Arts, 1944), catalogue by E. P. Richardson; HathiTrust item mdp.39015091048754 (University of Michigan copy) — parsed from the catalogue itself',
        'notes': ('The Institute’s Twenty-Sixth Loan Exhibition, a survey of American '
         'culture from 1800 to 1875 through its painting, catalogued by '
         'E. P. Richardson. These records are taken from the original catalogue '
         'itself and stand as it prints them: 99 works — nos. 1–97 with the '
         'catalogue’s two lettered insertions, 13a and 44a — under its fifteen '
         'parts, from National Leaders to the Exotic Landscape. The catalogue '
         'prints no dimensions and no medium for any work, and none has been '
         'inferred; each work’s printed date, where the catalogue gives one, '
         'stands in its record and is shown in its note. Thirty-nine lenders '
         'are named, American museums and private collectors among them; two '
         'works (nos. 84 and 94) are anonymous loans. Twenty-eight works are '
         'illustrated in the text, each captioned with its number, title and '
         'artist; each illustration is shown beside its record, cropped from '
         'the catalogue’s own pages. The catalogue’s closing index of artists '
         'assigns no. 19 to William Page, where the body gives it to Stanley — '
         'the error stands as printed, and the index is carried whole in the '
         'built file’s apparatus block; the page does not yet display it.'),
        'object_file': True,
        'slate_sort': 'detroit-1944-b',
        'expect': {
            'total': 99,
            'sections': {'The People — I. National Leaders': 4,
                         'The People — II. Elegance and Romantic Beauty': 4,
                         'The People — III. Talent': 6,
                         'The People — IV. Character': 5,
                         'National Life': 8,
                         'Poetic Revery, Fantasy, The Idyll': 6,
                         'Religion': 4,
                         'Animals and Birds': 3,
                         'Still Life': 2,
                         'Landscape — I. The Wilderness Continent': 7,
                         'Landscape — II. The Seas and Ships': 2,
                         'Landscape — III. The Cities of America': 4,
                         'Landscape — IV. The Pastoral or Inhabited Landscape': 7,
                         'Landscape — V. The Exotic Landscape': 14,
                         'Life, Manners, The Variety of the Human Scene, The Humors and Flavors of Life': 23},
            'plain_range': (1, 97),
            'lettered': {'13a', '44a'},
            'no_lender': 0,
            'no_medium': 99,
            'no_title': 0,
            'no_artist': 0,
        },
    },
    # ——— Belgian block and Salons II folder exhibitions, 1848–1914 ———
    # Added Dec 1, 2026 (release authorised by John the same day).
    # The verify rules for these entries carry totals, section
    # counts and field counts computed from the verified parses;
    # plain-range checks are deliberately omitted where a
    # catalogue’s numbering restarts by section, runs per artist,
    # or stands in ranges and bis numbers — the same reason the
    # compiled NAD entries carry none. Each entry states its own
    # ‘series’ heading (the slate sort groups on it).
    {'id': 'brussels-1848', 'file': 'brussels-1848.json', 'title': 'Exposition nationale des beaux-arts, 1848', 'subtitle': 'As printed in the original exhibition catalogue (1848)', 'venue': 'Bruxelles', 'dates': '15 August – 2 October 1848', 'year': 1848, 'organiser': 'Commission organisatrice', 'label': 'Brussels Exposition nationale 1848', 'series': 'Expositions générales et Salons triennaux · Bruxelles', 'source': "Printed catalogue (explication), parsed from the catalogue itself: 'EXPOSITION NATIONALE DES BEAUX-ARTS. — EXPLICATION DES OUVRAGES DE PEINTURE, SCULPTURE, GRAVURE, DESSIN ET LITHOGRAPHIE, EXPOSÉS AU SALON DE 1848. BRUXELLES, J.-B.-J. DE MORTIER, IMPRIMEUR, 34, rue Léopold, faubourg de Namur. 1848.' Internet Archive scan, identifier expositionnation00expo (120 leaves; printed pp. 9–120 plus wrappers and blanks). Copy: leaf 1 is the printed wrapper (title only, with a library label '7b / 87-B / 10380'); leaf 2 bears only 'Déposé conformément à la loi.';", 'notes': 'The first of the Brussels national salons recorded here. These records are taken from the original catalogue — the “Explication des ouvrages de peinture, sculpture, gravure, dessin et lithographie exposés au Salon de 1848” — and stand as it prints them: a single alphabetical sequence of 1,186 numbered entries across all media, with a Supplément (nos. 1134–1186) and three unnumbered works printed after no. 1133, among them two large canvases by Antoine Wiertz that were shown at his own studio, the catalogue says, being too large for the museum rooms. The catalogue prints no dimensions and no prices, and those fields stand empty, as printed; 62 records carry an owner’s or commission line. Works grouped in one frame or portfolio are split into sub-item records under their parent number. The catalogue’s introduction, règlement and jury lists are carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1209, 'sections': {'': 1153, 'Supplément': 56}, 'no_lender': 1147, 'no_medium': 1035, 'no_title': 0, 'no_artist': 0}},
    {'id': 'brussels-1851', 'file': 'brussels-1851.json', 'title': 'Exposition générale des beaux-arts, 1851', 'printed_title': 'Exposition générale des beaux-arts, 1851 — Catalogue explicatif (quatrième édition)', 'subtitle': 'Fourth edition of the catalogue · As printed in the original exhibition catalogue (1851)', 'venue': 'Bruxelles', 'dates': '15 August – 31 October 1851', 'year': 1851, 'organiser': 'Commission organisatrice', 'label': 'Brussels Exposition générale 1851', 'series': 'Expositions générales et Salons triennaux · Bruxelles', 'source': 'Exposition générale des beaux-arts. 1851. Catalogue explicatif. Quatrième édition. Bruxelles, Imprimerie de G. Stapleaux, rue de la Montagne, 51, 1851. Google Books scan (id _F1NLKS2fvIC) of the Hendrik Conscience Heritage Library copy; 148 leaves. A third-edition variant exists at HathiTrust and is a different edition — not used. Copy defects: leaves 12 and 19 are blank in the book; leaf 148 is the library pastedown label of the holding copy.', 'notes': 'The 1851 Exposition générale des beaux-arts in Brussels. These records are taken from the original catalogue explicatif — this copy the fourth edition, printed by G. Stapleaux — and stand as it prints them: one alphabetical sequence of 1,481 numbered entries across all media, closing with a Supplément (nos. 1476–1481). Four numbers the printer skipped (113, 114, 413 and 813) do not exist in the book and none has been invented; three numbers are repeated with “bis”. The catalogue prints no dimensions and no prices; 92 records carry an owner’s line as printed. Works grouped in one frame, portfolio or brace are split into sub-item records under their parent number. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1581, 'sections': {'': 1575, 'Supplément': 6}, 'no_lender': 1489, 'no_medium': 1342, 'no_title': 2, 'no_artist': 0}},
    {'id': 'brussels-1854', 'file': 'brussels-1854.json', 'title': 'Exposition générale des beaux-arts, 1854', 'subtitle': 'As printed in the original exhibition catalogue (1854)', 'venue': 'Bruxelles', 'dates': '1 August – 30 September 1854', 'year': 1854, 'organiser': 'Commission organisatrice', 'label': 'Brussels Exposition générale 1854', 'series': 'Expositions générales et Salons triennaux · Bruxelles', 'source': 'Exposition générale des beaux-arts 1854. Catalogue explicatif. Prix: 1 franc. Bruxelles, Imprimerie de G. Stapleaux, rue de Schaerbeek, 12. 1854. Google Books scan (id GtNIHdyQmRUC) of the copy of the Stadsbibliotheek Antwerpen (Hendrik Conscience Heritage Library). The scanned volume binds THREE catalogues of the series together — 1854, 1857 and 1860; only the 1854 catalogue (title leaf 9; catalogue proper leaves 29–137; Nomenclature leaves 141–171) is parsed here.', 'notes': 'The 1854 Exposition générale des beaux-arts in Brussels. These records are taken from the original catalogue explicatif and stand as it prints them: one alphabetical sequence of 1,108 numbered entries, with two “bis” numbers (386 bis and 449 bis). The letter the catalogue prints after each entry, giving the salle (A–Q) in which the work hung, is carried in each record’s note, and the book’s own room-by-room Nomenclature was used as an independent cross-check of the parse. The catalogue prints no dimensions and no prices; 64 records carry an ownership or commission line. This copy’s scanned volume binds the 1854, 1857 and 1860 catalogues of the series together; only the 1854 catalogue is recorded here. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1191, 'sections': {'': 1191}, 'no_lender': 1127, 'no_medium': 1011, 'no_title': 0, 'no_artist': 0}},
    {'id': 'brussels-1857', 'file': 'brussels-1857.json', 'title': 'Exposition générale des beaux-arts, 1857', 'subtitle': 'As printed in the original exhibition catalogue (1857)', 'venue': 'Bruxelles', 'dates': '1 September – 1 November 1857', 'year': 1857, 'organiser': 'Commission organisatrice', 'label': 'Brussels Exposition générale 1857', 'series': 'Expositions générales et Salons triennaux · Bruxelles', 'source': "Printed catalogue explicatif, parsed from the catalogue itself: 'EXPOSITION GÉNÉRALE DES BEAUX-ARTS 1857. CATALOGUE EXPLICATIF. Prix: 1 Franc. BRUXELLES, IMPRIMERIE DE CHARLES LELONG, Rue Royale, 138. 1857.' Google Books scan (id 0dQ9AAAAcAAJ) of the Ghent University copy (library stamp 'Bibliothèque de l'Université de Gand' on the title page; barcode sticker on the front endpaper; manuscript shelfmarks on the flyleaf).", 'notes': 'The 1857 Exposition générale des beaux-arts in Brussels. These records are taken from the original catalogue explicatif (Charles Lelong, 1857; the Ghent University copy) and stand as it prints them: a printed sequence of 1–1286 with three “bis” numbers — 1,289 numbered entries in all — the last 26 forming the Supplément, plus 82 sub-item records for the itemised contents of frames and medal groups. Ten headings in the main sequence are cross-references only (“Voir le supplément”) and own no records there; their works appear in the Supplément. The catalogue prints no dimensions and no prices; 89 records carry an ownership line as printed. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1371, 'sections': {'': 1345, 'Supplément': 26}, 'no_lender': 1282, 'no_medium': 1142, 'no_title': 0, 'no_artist': 0}},
    {'id': 'brussels-1860', 'file': 'brussels-1860.json', 'title': 'Exposition générale des beaux-arts, 1860', 'subtitle': 'As printed in the original exhibition catalogue (1860)', 'venue': 'Palais de la rue Ducale, Bruxelles', 'dates': '15 August – 15 October 1860', 'year': 1860, 'organiser': 'Commission organisatrice', 'label': 'Brussels Exposition générale 1860', 'series': 'Expositions générales et Salons triennaux · Bruxelles', 'source': 'Exposition générale des beaux-arts 1860. Catalogue explicatif. Prix: 1 franc. Bruxelles, Imprimerie de Charles Lelong, rue Royale, 138. 1860. Google Books scan (id GtNIHdyQmRUC) of the copy of the Stadsbibliotheek Antwerpen (Hendrik Conscience Heritage Library). The scanned volume binds THREE catalogues of the series together — 1854, 1857 and 1860; only the 1860 catalogue (half-title leaf 321; title leaf 323; front matter leaves 325–337; catalogue proper leaves 339–458, printed pp. 19–138; Monuments publics appendix leaves 459–464, printed pp. 139–144) is parsed here.', 'notes': 'The 1860 Exposition générale des beaux-arts in Brussels, held at the Palais de la rue Ducale. These records are taken from the original catalogue explicatif and stand as it prints them: one alphabetical sequence of 1,114 numbered entries, followed by the Monuments publics appendix. This catalogue survived to us bound inside the same library volume as the 1854 and 1857 catalogues of the series — it was long recorded as unavailable in any open digital form, and was recovered from that volume. The catalogue prints no dimensions and no prices; 101 records carry an ownership or commission line. Works itemised within a frame are split into sub-item records under their parent number. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1236, 'sections': {'': 1198, 'Monuments publics': 38}, 'no_lender': 1135, 'no_medium': 995, 'no_title': 0, 'no_artist': 0}},
    {'id': 'brussels-1863', 'file': 'brussels-1863.json', 'title': 'Exposition générale des beaux-arts, 1863', 'subtitle': 'As printed in the original exhibition catalogue (1863)', 'venue': 'Bruxelles', 'dates': '1 August – 30 September 1863', 'year': 1863, 'organiser': 'Commission organisatrice', 'label': 'Brussels Exposition générale 1863', 'series': 'Expositions générales et Salons triennaux · Bruxelles', 'source': "Printed catalogue explicatif, parsed from the catalogue itself: 'EXPOSITION GÉNÉRALE DES BEAUX-ARTS 1863. CATALOGUE EXPLICATIF. PRIX : 1 FRANC. BRUXELLES, IMPRIMERIE DE CHARLES LELONG, rue du Commerce, 25. 1863.' Internet Archive scan, identifier expositiongn1863expo (156 leaves; printed pp. 1–152 plus wrappers). Copy: leaves 2, 6, 8, 20 and 155 blank; leaf 156 is the back wrapper, bearing a printer's ornament only; the volume contains no plates and no advertisements.", 'notes': 'The 1863 Exposition générale des beaux-arts in Brussels, opened by royal decree of Léopold I. These records are taken from the original catalogue explicatif and stand as it prints them: a single alphabetical sequence of 1,281 printed numbers across all media — five numbers the printer skipped (62, 296, 496, 571, 776) do not exist in the book, and two “bis” numbers are added — with 50 sub-item records for itemised frames and the 55 records of the Monuments publics appendix. The catalogue nowhere names the exhibition’s rooms (“au local de l’Exposition”), so no venue is asserted beyond Brussels itself. It prints no dimensions and no prices — prices, its règlement says, were communicated by the Secrétariat — and 76 records carry an ownership line. The catalogue’s decree, commission and règlement are carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1383, 'sections': {'': 1319, 'Supplément': 9, 'Monuments publics': 55}, 'no_lender': 1307, 'no_medium': 1093, 'no_title': 0, 'no_artist': 2}},
    {'id': 'brussels-1872', 'file': 'brussels-1872.json', 'title': 'Exposition générale des beaux-arts, 1872', 'printed_title': 'Exposition générale des beaux-arts 1872 — Catalogue explicatif', 'subtitle': 'As printed in the original exhibition catalogue (1872)', 'venue': 'Bruxelles', 'dates': '15 August – 15 October 1872', 'year': 1872, 'organiser': 'Commission organisatrice', 'label': 'Brussels Exposition générale 1872', 'series': 'Expositions générales et Salons triennaux · Bruxelles', 'source': "Title page (leaf 5, image-verified): 'EXPOSITION GÉNÉRALE DES BEAUX-ARTS 1872. CATALOGUE EXPLICATIF. PRIX: 50 CENTIMES. BRUXELLES, IMPRIMERIE DE ADOLPHE MERTENS, RUE DE L'ESCALIER, 22. 1872.' Internet Archive: expositiongenera1872expo (Getty scan), 160 leaves. Copy defects: leaves 2, 6, 23, 26, 157, 158, 160 blank; leaf 64 top faint/mis-inked with right edge cropped.", 'notes': 'The 1872 Exposition générale des beaux-arts in Brussels. These records are taken from the original catalogue explicatif and stand as it prints them: one continuous numbering, 1–1277, across its four sections — Peinture; Dessins, aquarelles, pastels, miniatures, émaux, verrières, gravures, lithographies, etc.; Sculptures, médailles et camées; Architecture — followed by the unnumbered Monuments publics appendix, whose records carry no catalogue number, as printed. No. 18 is absent from the book itself, and one “bis” number (1007 bis) is printed. The room-and-panel codes the catalogue prints after its paintings are carried in each record’s note. It prints no prices; 67 records carry an ownership line. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1376, 'sections': {'Peinture': 904, 'Dessins, aquarelles, pastels, miniatures, émaux, verrières, gravures, lithographies, etc.': 200, 'Sculptures, médailles et camées': 187, 'Architecture': 16, 'Monuments publics': 69}, 'no_lender': 1309, 'no_medium': 1117, 'no_title': 3, 'no_artist': 0}},
    {'id': 'brussels-1875', 'file': 'brussels-1875.json', 'title': 'Exposition générale des beaux-arts, 1875', 'subtitle': 'As printed in the original exhibition catalogue (1875)', 'venue': 'Bruxelles', 'dates': '15 August – 15 October 1875', 'year': 1875, 'organiser': 'Commission organisatrice', 'label': 'Brussels Exposition générale 1875', 'series': 'Expositions générales et Salons triennaux · Bruxelles', 'source': 'Catalogue explicatif, Bruxelles, Imprimerie Adolphe Mertens, 22, rue de l’Escalier, 1875 (title page: “EXPOSITION GÉNÉRALE DES BEAUX-ARTS 1875. CATALOGUE EXPLICATIF. PRIX: 50 CENTIMES.”). Internet Archive identifier expositiongenera1875expo (Getty scan), 236 leaves. Copy defect: printed pages 125–128 (catalogue nos. 997–1038) are missing from this scan.', 'notes': 'The 1875 Exposition générale des beaux-arts in Brussels, the largest of the Brussels salons recorded here. These records are taken from the original catalogue explicatif and stand as it prints them: a single continuous sequence, nos. 1–1850, across its four sections, followed by the unnumbered Monuments publics appendix. One defect stands in the only digitised copy: a missing gathering (printed pp. 125–128) takes nos. 997–1038 — 42 Peinture entries — out of the scan, and no second digitised witness of this catalogue is known; those numbers are absent here, as they are from the copy. No. 1843 is printed “1343” in the book and stands as printed, flagged. The catalogue prints no prices; 68 records carry an ownership line. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1958, 'sections': {'Peinture': 1347, 'Dessins, aquarelles, pastels, miniatures, émaux, verrières, gravures, lithographies, etc.': 267, 'Sculptures, médailles, etc.': 216, 'Architecture': 27, 'Monuments publics': 101}, 'no_lender': 1890, 'no_medium': 1631, 'no_title': 2, 'no_artist': 0}},
    {'id': 'brussels-1881', 'file': 'brussels-1881.json', 'title': 'Exposition générale des beaux-arts, 1881', 'printed_title': 'Exposition générale des beaux-arts 1881 — Catalogue explicatif', 'subtitle': 'As printed in the original exhibition catalogue (1881)', 'venue': 'Palais des Beaux-Arts, Bruxelles', 'dates': '14 August – 16 October 1881', 'year': 1881, 'organiser': 'Commission organisatrice', 'label': 'Brussels Exposition générale 1881', 'series': 'Expositions générales et Salons triennaux · Bruxelles', 'source': "Title page (leaf 5, image-verified): 'EXPOSITION GÉNÉRALE DES BEAUX-ARTS 1881. CATALOGUE EXPLICATIF. PRIX : 50 CENTIMES. BRUXELLES, IMPRIMERIE AD. MERTENS, RUE D'OR, 12. 1881.' A second, foxed impression of the title page stands at leaf 1; half-title at leaf 3; 'Déposé conformément à la loi' at leaf 4. Internet Archive: expositiongn1881expo (Getty copy; Getty Center Library barcode 3 3125 00058 8737 at leaf 181), 182 leaves. Copy defects: leaves 2, 6, 22, 26 blank; leaf 27 is the blank verso of the fold-out plan (leaf 28); leaves 176, 178–180, 182 blank endpapers.", 'notes': 'The 1881 Exposition générale des beaux-arts in Brussels, held at the Palais des Beaux-Arts. These records are taken from the original catalogue explicatif and stand as it prints them: one continuous numbering, 1–1328, across its four sections, with four “bis” and “ter” entries printed in sequence, followed by the unnumbered Monuments publics appendix, whose records carry no catalogue number, as printed. The room-and-panel codes the catalogue prints after its paintings are carried in each record’s note. It prints no prices; 54 records carry an ownership line. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1389, 'sections': {'Peinture': 903, 'Dessins, aquarelles, faïences, gravures et lithographies': 269, 'Sculptures, médailles, etc.': 142, 'Architecture': 41, 'Monuments publics': 34}, 'no_lender': 1335, 'no_medium': 1058, 'no_title': 0, 'no_artist': 0}},
    {'id': 'brussels-1887', 'file': 'brussels-1887.json', 'title': 'Exposition générale des beaux-arts, 1887', 'printed_title': 'Exposition générale des beaux-arts, Bruxelles, 1887 — catalogue explicatif', 'subtitle': 'As printed in the original exhibition catalogue (1887)', 'venue': 'Bruxelles', 'dates': '1 September – 1 November 1887', 'year': 1887, 'organiser': 'Commission organisatrice', 'label': 'Brussels Exposition générale 1887', 'series': 'Expositions générales et Salons triennaux · Bruxelles', 'source': "Title page (leaf 7, verified from the page image): « Exposition Générale des Beaux-Arts 1887. Catalogue explicatif. Prix : 50 centimes. Bruxelles, Imprimerie et Lithographie Ad. Mertens, 12 rue d'Or, 12. 1887. » Printer's line at the end of the volume (leaf 124): « Imprimerie Ad. Mertens, rue d'Or, 12, Bruxelles. » Internet Archive scan, identifier expositiongn1887expo; PDF of 130 leaves from the 2026-11-29 'Salons New 11-29' intake (belgian-expositions). Copy defects: none affecting the text — no leaves missing; leaves 2, 4, 22, 26, 112, 122, 127–129 blank;", 'notes': 'The 1887 Exposition générale des beaux-arts in Brussels. These records are taken from the original catalogue explicatif and stand as it prints them: one continuous numbering, 1–725, across its four sections, followed by the unnumbered Monuments publics appendix. Five numbers (357, 708, 709, 710, 713) never occur in the book and none has been invented; one “bis” number (333 bis) is printed, and no. 659 was corrected in press over 599. The room codes the catalogue prints after each work are carried in each record’s note. It prints no dimensions and no prices; 24 records carry an ownership line. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 779, 'sections': {'Peinture': 484, 'Dessins, aquarelles, pastels, fusains, gravures, lithographies, faïences, etc.': 129, 'Sculpture': 120, 'Architecture': 8, 'Monuments publics': 38}, 'no_lender': 755, 'no_medium': 553, 'no_title': 0, 'no_artist': 0}},
    {'id': 'brussels-1893', 'file': 'brussels-1893.json', 'title': 'Exposition générale des beaux-arts, 1893', 'printed_title': 'Exposition générale des beaux-arts. Catalogue explicatif', 'subtitle': 'Bilingual edition (French and Flemish) · As printed in the original exhibition catalogue (1893)', 'venue': 'Bruxelles', 'dates': '16 September – 31 October 1893', 'year': 1893, 'organiser': 'Commission organisatrice', 'label': 'Brussels Exposition générale 1893', 'series': 'Expositions générales et Salons triennaux · Bruxelles', 'source': 'Catalogue explicatif of the Exposition générale des beaux-arts, Brussels, 1893. Bilingual (French/Flemish) edition published by E. Lyon-Claesen, Bruxelles. Copy digitised by the Internet Archive (identifier: expositiongn1893expo), 198 leaves. Title page (leaf 11) verified against the page image: « Exposition Générale des Beaux-Arts — Catalogue — Prix : 50 centimes — 1893 — Algemeene Tentoonstelling van Schoone Kunsten — Catalogus — Prijs : 50 centiemen — E. Lyon-Claesen, Éditeur, Bruxelles. » Front cover: « Bruxelles / Salon / Brussel — 1893 — E. Lyon-Claesen Bruxelles.', 'notes': 'The 1893 Exposition générale des beaux-arts in Brussels — the triennial salon of that year. These records are taken from the original catalogue explicatif and stand as it prints them: one continuous sequence, nos. 1–1267, across five sections, the last the Monuments publics appendix of works placed in public monuments since the Salon of 1890. The catalogue is bilingual, French in the left column and Flemish in the right; only the French text is recorded here. Nos. 30 and 31 do not exist in print, and two numbers are misprinted in the book itself — the entry in sequence position 1086 is printed “1886”, and that in position 1135 is printed “1035” — and stand as printed, flagged. It prints no prices; 12 records carry an ownership line. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1282, 'sections': {'Peinture': 775, 'Dessins, etc.': 296, 'Sculpture': 157, 'Architecture': 20, 'Monuments publics': 34}, 'no_lender': 1270, 'no_medium': 1111, 'no_title': 0, 'no_artist': 0}},
    {'id': 'brussels-1900', 'file': 'brussels-1900.json', 'title': 'Exposition triennale des beaux-arts, 1900', 'subtitle': 'As printed in the original exhibition catalogue (1900)', 'venue': 'Hall du Cinquantenaire, Bruxelles', 'dates': '15 September – 2 November 1900', 'year': 1900, 'organiser': 'Commission organisatrice', 'label': 'Brussels Exposition triennale 1900', 'series': 'Expositions générales et Salons triennaux · Bruxelles', 'source': "Printed catalogue, parsed from the catalogue itself: 'EXPOSITION TRIENNALE DES BEAUX-ARTS — 1900 — Catalogue — PRIX: 50 CENTIMES — BRUXELLES, IMPRIMERIE Ve MONNOM, 32 rue de l'Industrie, 32 — 1900.' Cover: 'Exposition Triennale des Beaux-Arts / Catalogue / 3e édition / Bruxelles 1900' (this copy is the third edition). Internet Archive scan, identifier expositiongn1900expo (122 leaves; printed pp. 1–116 plus the plan of the exhibition). Copy: leaf 6 bears a 'THE GETTY CENTER' stamp and is otherwise blank; leaves 2, 4, 16, 18, 110, 114, 116, 119 and 121 are blank;", 'notes': 'The Brussels salon of 1900 — the book itself is the Exposition Triennale des Beaux-Arts, not an “Exposition générale” as the file that reached us was named, and it is catalogued here under its printed title. These records are taken from the original catalogue (this copy the third edition) and stand as it prints them: a single numbered sequence, alphabetical by artist within each section — Peinture, Dessin et Gravure, Sculpture, Architecture — followed by the Monuments publics appendix. Four numbers (96, 427, 756, 757) are skipped in print and have no entry; “bis” numbers are frequent. Under its règlement, artists could sell through the Commission directrice and prices were communicated by the Secrétariat, so no prices are printed; 21 records carry an ownership line. The catalogue’s règlement and lists are carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1033, 'sections': {'Peinture': 747, 'Dessin et Gravure': 98, 'Sculpture': 159, 'Architecture': 15, 'Tapisseries': 1, 'Appendice — Monuments publics': 13}, 'no_lender': 1012, 'no_medium': 803, 'no_title': 0, 'no_artist': 1}},
    {'id': 'brussels-1903', 'file': 'brussels-1903.json', 'title': 'Salon triennal des beaux-arts, 1903', 'subtitle': 'As printed in the original exhibition catalogue (1903)', 'venue': 'Hall du Cinquantenaire, Bruxelles', 'dates': '5 September – 2 November 1903', 'year': 1903, 'organiser': 'Commission organisatrice', 'label': 'Brussels Salon triennal 1903', 'series': 'Expositions générales et Salons triennaux · Bruxelles', 'source': "Printed catalogue, parsed from the catalogue itself: 'SALON TRIENNAL DES BEAUX-ARTS — BRUXELLES — 1903 — CATALOGUE — PRIX : UN FRANC — BRUXELLES, Imprimerie Fred. Tilbury, rue d'Edimbourg, 16 — 1903.' Cover: 'Salon Triennal des Beaux-Arts / Catalogue / Bruxelles / 3e édition' (this copy is the third edition). Internet Archive scan, identifier expositiongn1903expo (262 leaves). NOTE: the file as received was named 'Exposition générale des beaux-arts';", 'notes': 'The Salon Triennal des Beaux-Arts of 1903 in Brussels — the book itself carries that title (the file that reached us was named for the Exposition générale), and it is catalogued here as printed. These records are taken from the original catalogue (this copy the third edition) and stand as it prints them: one numbered sequence, alphabetical by artist within each of its sections — Peinture, Miniature, Dessin et gravure, Sculpture, Gravure en médailles, Architecture, Art appliqué — followed by the unnumbered Appendice. The figure printed at the right of each title is the room number and is carried in each record’s note. The catalogue is bilingual, French and Flemish; the French text is recorded. It prints no dimensions and no prices; 26 records carry an ownership line. The catalogue is illustrated: 37 of its plates are reproduced here, each cropped from the catalogue’s own pages and shown beside its record. The catalogue’s jury lists and règlement are carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1818, 'sections': {'Peinture': 1165, 'Miniature': 11, 'Dessin, Gravure, Eaux-forte, etc.': 118, 'Sculpture': 222, 'Gravure en médailles': 12, 'Architecture': 68, 'Art appliqué': 204, 'Appendice — Peinture murale': 10, 'Appendice — Monuments publics': 8}, 'no_lender': 1792, 'no_medium': 1335, 'no_title': 0, 'no_artist': 0}},
    {'id': 'brussels-1907', 'file': 'brussels-1907.json', 'title': 'Exposition générale des beaux-arts, 1907', 'subtitle': 'As printed in the original exhibition catalogue (1907)', 'venue': 'Hall du Cinquantenaire (aile gauche), Bruxelles', 'dates': '28 August – 10 November 1907', 'year': 1907, 'organiser': 'Commission organisatrice', 'label': 'Brussels Exposition générale 1907', 'series': 'Expositions générales et Salons triennaux · Bruxelles', 'source': "Printed catalogue, parsed from the catalogue itself: title page (leaf 3) 'EXPOSITION GÉNÉRALE DES BEAUX-ARTS □□□ BRUXELLES 1907 / CATALOGUE'; verso (leaf 4): 'DES PRESSES DE A. LESIGNE A BRUXELLES'. Internet Archive scan, identifier expositiongn1907expo (194 leaves). The filename as received matches the printed identity — unlike the 1900 volume, this book is the Exposition Générale, not a Triennale, and no filename discrepancy arises. Copy notes: the title page bears a handwritten librarian's note '+ various plat.'; Art décoratif nos.", 'notes': 'The 1907 Exposition générale des beaux-arts in Brussels — genuinely the Exposition Générale, where its 1900 and 1903 neighbours are Triennales. These records are taken from the original catalogue and stand as it prints them: one numbered sequence across its sections — Peinture, Aquarelle et Pastel, Blanc et Noir, Sculpture, Architecture, Art décoratif. It prints no prices; 50 records carry an ownership line. The catalogue is illustrated: 59 of its plates are reproduced here, each cropped from the catalogue’s own pages and shown beside its record. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1405, 'sections': {'Peinture': 564, 'Aquarelle et Pastel': 158, 'Blanc et Noir': 185, 'Sculpture': 179, 'Architecture': 53, 'Art décoratif': 266}, 'no_lender': 1355, 'no_medium': 1002, 'no_title': 0, 'no_artist': 0}},
    {'id': 'brussels-1914', 'file': 'brussels-1914.json', 'title': 'Exposition générale des beaux-arts (Salon triennal), 1914', 'subtitle': 'As printed in the original exhibition catalogue (1914)', 'venue': 'Palais du Cinquantenaire (aile sud), Bruxelles', 'dates': '9 May – 2 November 1914', 'year': 1914, 'organiser': 'Le Gouvernement, avec le concours de la Société Royale des Beaux-Arts', 'label': 'Brussels Salon triennal 1914', 'series': 'Expositions générales et Salons triennaux · Bruxelles', 'source': "Printed catalogue, parsed from the catalogue itself: 'EXPOSITION GÉNÉRALE DES BEAUX-ARTS (SALON TRIENNAL — BRUXELLES 1914) ORGANISÉE PAR LE GOUVERNEMENT AVEC LE CONCOURS DE LA SOCIÉTÉ ROYALE DES BEAUX-ARTS'. Cover: 'SALON TRIENNAL / 1914 / BRUXELLES'. Printer (last printed leaf): 'BRUXELLES, L'IMPRIMERIE (Anc. Établ. Ve Monnom), Société anonyme, 32, Rue de l'Industrie, 32, 1914.' Internet Archive scan, identifier expositiongen1914expo (174 leaves). Copy: leaf 6 bears a Getty stamp and is otherwise blank; leaves 2, 4, 8, 16, 18, 80, 88 and 140 are blank;", 'notes': 'The Brussels Salon Triennal of 1914, held under the Exposition Générale title and organised, its title page says, by the Government with the concours of the Société Royale des Beaux-Arts — the last of the Brussels salons before the war. These records are taken from the original catalogue and stand as it prints them: one numbered sequence across its sections — Peinture; Miniature, Émail, Enluminure; Gravure et Dessin; Sculpture; Gravure en médailles; Architecture. It prints no prices; 7 records carry an ownership line. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1358, 'sections': {'Peinture': 589, 'Miniature, Émail, Enluminure': 30, 'Gravure et Dessin': 297, 'Sculpture': 255, 'Gravure en médailles': 66, 'Architecture': 121}, 'no_lender': 1351, 'no_medium': 1164, 'no_title': 0, 'no_artist': 0}},
    {'id': 'antwerp-1861', 'file': 'antwerp-1861.json', 'title': 'Exposition nationale. Catalogue des ouvrages de peinture, sculpture, architecture, gravure et dessin, exécutés par des artistes vivants, et exposés au Salon d’Anvers', 'subtitle': 'As printed in the original exhibition catalogue (1861)', 'venue': 'Anvers', 'dates': '4 août – 30 septembre 1861', 'year': 1861, 'organiser': 'Société Royale pour l’Encouragement des Beaux-Arts, Anvers', 'label': 'Antwerp Salon 1861', 'series': 'Salon d’Anvers · Antwerp', 'source': "Title page (leaf 5): « EXPOSITION NATIONALE. CATALOGUE des ouvrages de Peinture, Sculpture, Architecture, Gravure et Dessin, EXÉCUTÉS PAR DES ARTISTES VIVANTS, ET EXPOSÉS AU SALON D'ANVERS, ouvert par la SOCIÉTÉ ROYALE POUR L'ENCOURAGEMENT DES BEAUX-ARTS, le 4 Août 1861. PRIX 1 FR. au profit des Beaux-Arts. ANVERS, IMPRIMERIE DE J. P. VAN DIEREN ET COMP. » Scan: Internet Archive identifier expositionnation1861soci, 196 leaves. Copy defects: the fold-out Plan des Salons (leaf 190) is cropped at its right edge in the scan; leaf 2 (inside front wrapper) is pink-toned;", 'notes': 'The Antwerp Salon of 1861, the Exposition nationale opened by the Société Royale pour l’Encouragement des Beaux-Arts. These records are taken from the original catalogue and stand as it prints them: a single continuous sequence, 1–1331 — the concours entries first (nos. 1–25, anonymous, identified by their devise or marque, which is why those records name no artist), then the main alphabetical sequence, a Supplément, and the unnumbered Monuments publics appendix. The catalogue prints no dimensions and no prices — “les amateurs peuvent s’informer au bureau du prix des objets exposés” — and its own footnote states that all works are oil paintings unless the contrary is expressed, which is why the medium field is so often empty. 30 records carry an ownership line. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1368, 'sections': {"Projets du Concours d'Architecture classique ; marqués de la lettre A": 7, "Projets du Concours d'Architecture gothique ; marqués de la lettre B": 4, 'Projets du Concours de Décoration architecturale ; marqués de la lettre C': 4, 'Projet des deux Concours de Sculpture — Sujet du 1er Concours ; pièces marquées de la lettre D': 5, 'Projet des deux Concours de Sculpture — Sujet du 2e Concours ; pièces marquées de la lettre E': 5, '': 1329, 'Supplément': 11, 'Monuments publics': 3}, 'no_lender': 1338, 'no_medium': 1264, 'no_title': 0, 'no_artist': 27}},
    {'id': 'antwerp-1879', 'file': 'antwerp-1879.json', 'title': 'Exposition nationale. Catalogue des ouvrages de peinture, sculpture, architecture, gravure et dessin, exécutés par des artistes vivants et exposés au Salon d’Anvers', 'subtitle': 'As printed in the original exhibition catalogue (1879)', 'venue': 'Anvers', 'dates': '10 août – 5 octobre 1879', 'year': 1879, 'organiser': 'Société Royale pour l’Encouragement des Beaux-Arts, Anvers', 'label': 'Antwerp Salon 1879', 'series': 'Salon d’Anvers · Antwerp', 'source': "Title page (leaf 7): « EXPOSITION NATIONALE. CATALOGUE des OUVRAGES DE PEINTURE, SCULPTURE, ARCHITECTURE, GRAVURE ET DESSIN, EXÉCUTÉS PAR DES ARTISTES VIVANTS ET EXPOSÉS AU SALON D'ANVERS, OUVERT PAR LA Société Royale pour l'Encouragement des Beaux-Arts, LE 10 AOUT 1879. Prix: 1 FR. AU PROFIT DES BEAUX-ARTS. ANVERS, Typographie J.-E. BUSCHMANN, Rempart de la Porte du Rhin. » Scan: Internet Archive identifier expositionnation1879soci, 164 leaves. Copy: printed wrapper (leaf 1) « Salon d'Anvers 1879 » with the Society's arms; leaf 8 carries only a modern library stamp;", 'notes': 'The Antwerp Salon of 1879, the Exposition nationale opened by the Société Royale pour l’Encouragement des Beaux-Arts. These records are taken from the original catalogue and stand as it prints them: one continuous numeration, 1–1274 — the concours entries first (nos. 1–22, anonymous, identified by devise or marque, which is why those records name no artist), then the main alphabetical sequence, and the unnumbered appendix of works executed in public monuments. An Errata leaf adds no. 341bis and reassigns nos. 872–873 from Gérard Portielje to J. Portielje père; the body records stand as printed, with the reassignments recorded in their notes. The catalogue prints no dimensions and no prices, and its footnote states that all works are oil paintings unless the contrary is expressed. 29 records carry an ownership line. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1317, 'sections': {'Concours de Sculpture': 6, "Concours d'Architecture classique": 15, "Concours d'Architecture ogivale": 1, '': 1284, 'Errata': 1, 'Travaux exécutés dans des monuments publics': 10}, 'no_lender': 1288, 'no_medium': 1170, 'no_title': 0, 'no_artist': 22}},
    {'id': 'brussels-1880-historique', 'file': 'brussels-1880-historique.json', 'title': 'Exposition historique de l’art belge 1830–1880', 'subtitle': 'As printed in the original exhibition catalogue (1880)', 'venue': 'Galeries modernes du Musée royal de peinture et de sculpture, Bruxelles', 'dates': '1 August – 31 October 1880', 'year': 1880, 'organiser': 'Exposition historique de l’art belge, Bruxelles', 'label': 'Brussels Exposition historique 1880', 'series': 'Exposition historique de l’art belge · Bruxelles', 'source': "Title page (leaves 1 and 5 — two impressions of the same title page, leaf 1 the worn copy with a pencilled '1880' at the top; image-verified): 'EXPOSITION HISTORIQUE DE L'ART BELGE 1830-1880 — CATALOGUE — PRIX : 50 CENTIMES — BRUXELLES — IMPRIMERIE FÉLIX CALLEWAERT PÈRE — RUE DE L'INDUSTRIE, 26 — 1880.' Half-title at leaf 3; 'Déposé conformément à la loi.' at leaf 4. Internet Archive: expositionhistor00unse ('Digitized by the Internet Archive', 2016), 204 leaves. Printed pagination: printed page = leaf − 2. Copy defects: leaves 2, 6, 22, 203 blank; leaf 204 a blank worn back cover;", 'notes': 'The Exposition Historique de l’Art Belge 1830–1880, the great retrospective of fifty years of Belgian art mounted in Brussels for the Cinquantenaire of Belgian independence. These records are taken from the original catalogue and stand as it prints them: one continuous numbering, 1–1602, across its five sections, followed by the unnumbered Monuments publics appendix of works fixed in public buildings that could not be exhibited. Works belonging to the Musées royaux are entered under the printed siglum “M. R.” in place of a number — 157 records, unnumbered by design. Being a retrospective of loans, the catalogue names the owner of most works: 963 records carry a lender. Two numbers are misprinted in the book (16 is printed as a second “6”) and stand as printed, flagged. The catalogue’s règlement and lists are carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 2175, 'sections': {'Peinture': 1117, 'Aquarelles': 172, 'Dessins, cartons, gravures, lithographies, peintures sur faïence, etc.': 282, 'Sculptures, médailles, etc.': 227, 'Architecture': 79, 'Monuments publics': 298}, 'no_lender': 1212, 'no_medium': 1888, 'no_title': 2, 'no_artist': 0}},
    {'id': 'brussels-les-xx-1888', 'file': 'brussels-les-xx-1888.json', 'title': 'Catalogue de la Ve Exposition des XX, Bruxelles, 1888', 'printed_title': 'Catalogue de la Ve Exposition des XX', 'subtitle': 'With a Préambule by Octave Maus · As printed in the original exhibition catalogue (1888)', 'venue': 'Bruxelles', 'dates': '1888', 'year': 1888, 'organiser': 'Les XX (Les Vingt)', 'label': 'Les XX 1888', 'series': 'Les XX · Bruxelles', 'source': "Printed catalogue, transcribed from the page images of the scan: title page (leaf 3): « Catalogue / de la / Ve Exposition des XX / avec un Préambule / par / M. Octave Maus / [vignette: pineapple, motto « Inter folia fructus »] / Bruxelles / 1888 ». Imprint (leaf 71): « Imprimé par Mme Vve Monnom, rue de l'Industrie, 26, Bruxelles — Clichés exécutés par la Société des Arts graphiques, rue du Lombard, 23, Bruxelles ». Internet Archive scan, identifier cataloguedelavee00maus (Getty Research Institute copy, digitized by the Internet Archive in 2017); 74 PDF leaves.", 'notes': 'The fifth exhibition of Les XX, the Brussels avant-garde circle, with a Préambule by its secretary Octave Maus. The catalogue is a handwritten-facsimile book, organised by artist rather than in one continuous sequence: each artist has a single page, headed with the name and address as the artist wrote them, and the works are numbered from 1 within the page — the printed per-artist numbers are kept as printed. These records were transcribed in full from the page images, handwriting and all; 50 records are flagged where a hand was difficult to read. The front-matter list divides the exhibitors into “Vingtistes” and “Artistes invités”, carried here as the section. Three of the 32 listed artists have no page in this copy and so no records. The catalogue prints no prices; 11 records carry an ownership line. Its uncaptioned vignettes are part of the artists’ own pages and are not reproduced as plates. The catalogue’s Préambule and lists are carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 186, 'sections': {'Artistes invités': 94, 'Vingtistes': 92}, 'no_lender': 175, 'no_medium': 138, 'no_title': 0, 'no_artist': 0}},
    {'id': 'brussels-1905-retrospective', 'file': 'brussels-1905-retrospective.json', 'title': 'Exposition Rétrospective de l’Art Belge, 1905', 'printed_title': 'Exposition Rétrospective de l’Art Belge', 'subtitle': 'Catalogue illustré (Van Oest) · As printed in the original exhibition catalogue (1905)', 'venue': 'Bruxelles', 'dates': '15 July – 2 November 1905', 'year': 1905, 'organiser': 'Société Royale des Beaux-Arts de Bruxelles, sous le haut patronage et avec le concours du Gouvernement et de la Ville de Bruxelles', 'label': 'Brussels Retrospective 1905', 'series': 'Exposition rétrospective de l’art belge · Bruxelles', 'source': 'Internet Archive copy (identifier catalogueillustre00soci), digitised scan of the Van Oest illustrated catalogue, 296 leaves. Title page (leaf 1; a second impression at leaf 5) eye-read: title, organiser, patronage, honorary presidents, dates 15 juillet - 2 novembre 1905 and publisher as transcribed in catalogue_title_as_printed. The exhibition comprised works of deceased Belgian painters, sculptors, architects and engravers since 1830, with six exceptions for living artists (Avant-propos, leaf 19). A.-J.', 'notes': 'The Exposition Rétrospective de l’Art Belge of 1905, the survey of Belgian art since 1830 mounted by the Société Royale des Beaux-Arts de Bruxelles under the patronage of the Government and the City — its works almost all by deceased artists, with six exceptions for living artists named in its Avant-propos. These records are taken from the illustrated catalogue (Van Oest) and stand as it prints them: one alphabetical sequence of numbered entries, 1–1130, artists filed without the particles De, Van and Vander, as its Avant-propos directs, with the Portraits d’artistes section closing the book. Being a loan retrospective, it names owners freely: 898 records carry a lender. The catalogue prints no dimensions, and no per-entry medium — the medium sub-headings printed within an artist’s entries are carried as the section. The catalogue is illustrated: 71 of its plates are reproduced here, each cropped from the catalogue’s own pages and shown beside its record; 8 further plates, whose captions name an artist but tie to several entries or to none, are inventoried with the Atlas’s unattributed plates rather than attached on a guess. The catalogue’s Avant-propos and lists are carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1189, 'sections': {'': 798, 'Sculptures': 3, "Modèles des peintures exécutées, en 1864-69, pour la grande Salle de l'hôtel-de-ville d'Anvers": 15, "Modèles des peintures exécutées pour la salle à manger de l'hôtel Leys, à Anvers": 4, 'Peintures': 26, "Peintures a l'huile": 27, 'Pastels, Aquarelles, Dessins': 18, 'Sculpture': 1, 'Portraits, bustes, médaillons': 6, 'Sculptures diverses': 98, 'Dessins': 15, 'Aquarelles & Dessins rehaussés': 12, 'Ivoire gravé': 1, "Gravure a l'Eau forte, à la Pointe sèche, au Vernis mou, etc.": 43, 'Lithographies originales': 10, 'Esquisses': 1, "Portraits d'artistes": 111}, 'no_lender': 291, 'no_medium': 1189, 'no_title': 0, 'no_artist': 0}},
    {'id': 'ostende-1907', 'file': 'ostende-1907.json', 'title': 'Salon des beaux-arts d’Ostende, 1907', 'subtitle': 'As printed in the original exhibition catalogue (1907)', 'venue': 'Ostende', 'dates': 'July – September 1907', 'year': 1907, 'organiser': 'Ostende-Centre-d’Art', 'label': 'Ostende 1907', 'series': 'Salon des beaux-arts · Ostende', 'source': "Printed catalogue, parsed from the catalogue itself. Cover (leaf 1) and title page (leaf 5) read from the page images: « OSTENDE-CENTRE-D'ART — SINE ARTE, VOLUPTAS VULGARIS, LUXURIES ODIOSA — SANS L'ART QUI NIMBE TOUT D'UN ÉCLAT RADIEUX / LE PLAISIR EST VULGAIRE ET LE FASTE ODIEUX. — Salon des Beaux-Arts d'Ostende — 1907 — Juillet-Septembre — CATALOGUE » (the cover adds the word CATALOGUE).", 'notes': 'The Salon des Beaux-Arts d’Ostende of 1907, organised by Ostende-Centre-d’Art under its motto “Sine arte, voluptas vulgaris, luxuries odiosa”. These records are taken from the original catalogue and stand as it prints them: a single numbered sequence, 1–235, alphabetical by artist, with no sections — the 235 printed numbers yield 233 records, because nos. 150-151-152 are one printed entry (Jean Le Mayeur’s “Etudes”), kept as a single record under the combined number as printed. The catalogue prints no dimensions and no prices; 7 records carry an ownership line. The catalogue carries photographic portraits of its exhibiting artists; those portraits reproduce no work and are inventoried with the Atlas’s unattributed plates rather than shown beside records. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 233, 'sections': {'': 233}, 'no_lender': 226, 'no_medium': 184, 'no_title': 0, 'no_artist': 0}},
    {'id': 'dinant-1907', 'file': 'dinant-1907.json', 'title': 'Exposition d’art dinantais, 1907', 'subtitle': 'As printed in the original exhibition catalogue (1907)', 'venue': 'Dinant', 'dates': '1907', 'year': 1907, 'organiser': 'Ville de Dinant', 'label': 'Dinant 1907', 'series': 'Exposition d’art dinantais · Dinant', 'source': "Title page (leaf 5 of the scan, read from the page image): « VILLE DE DINANT — EXPOSITION D'ART DINANTAIS — 1907 — IMPRIMERIES JACQUES GODENNE, SOCIÉTÉ ANONYME, Jacques Godenne, directeur, 13, rue de Bruxelles, Namur ». Cover: « EXPOSITION D'ART DINANTAIS / DINANT 1907 » with the arms of Dinant. Source PDF: Internet Archive identifier expositiondartdi00tich (« Exposition d'art dinantais, 1907 », author metadata « Tichon, Aug »), 124 leaves;", 'notes': 'The Exposition d’Art Dinantais of 1907, the town of Dinant’s retrospective of its own art — paintings, dinanderie metalwork, furniture, photographs and local antiquities, much of it lent from local hands. These records are taken from the original catalogue and stand as it prints them: one continuous sequence, nos. 1–496, arranged by rooms and vitrines, the room and subsection carried as the section. Nine entries are unnumbered in print but occupy sequence positions, and thirteen are printed under a range of numbers, each kept as one record with the range as printed. Because the exhibition is arranged by room and object rather than by artist, many records name no artist — the catalogue often does not either — while 445 of the 482 records carry their lender, and 281 their size. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 482, 'sections': {'Vestibule': 7, 'Salle I — I. Portraits historiques': 12, 'Salle I — II. Meubles': 12, 'Salle I — III. Dinanderies': 25, 'Salle I — IV. Bustes': 3, 'Salle II — I. Photographies': 6, 'Salle II — II. Dinanderies': 9, 'Salle II — III. Couques et Moules': 1, 'Salle II — IV. Divers': 4, 'Salle III — Vitrine A': 12, 'Salle III — Vitrine B': 6, 'Salle III — Vitrine C': 1, 'Salle III — Vitrine D': 4, 'Salle III — Vitrine E': 18, 'Salle III — III. Peintures, Gravures, Photographies et Sculptures': 35, 'Salle IV — Statues et Pierres': 54, 'Salle IV — Vitrine A': 6, 'Salle IV — Vitrine B': 35, 'Salle IV — Vitrine C': 53, 'Salle IV — Vitrine D': 14, 'Salle IV — Vitrine E': 16, 'Salle IV — Vitrine F': 5, 'Salle IV — Tableaux': 144}, 'no_lender': 37, 'no_medium': 267, 'no_title': 0, 'no_artist': 307}},
    {'id': 'ghent-1886', 'file': 'ghent-1886.json', 'title': 'XXXIIIe Exposition triennale de Gand — Salon de 1886', 'subtitle': 'As printed in the original exhibition catalogue (1886)', 'venue': 'Casino, Gand', 'dates': '15 August – 24 October 1886', 'year': 1886, 'organiser': 'Société Royale pour l’Encouragement des Beaux-Arts à Gand', 'label': 'Ghent Salon 1886', 'series': 'Salon triennal · Gand', 'source': "Printed catalogue, parsed from the catalogue itself: 'XXXIIIe EXPOSITION TRIENNALE de Gand. SALON DE 1886. Notice sur les tableaux et objets d'art exposés au Casino. Gand, Imprimerie Eug. Vanderhaeghen, rue des Champs, 62. MDCCCLXXXVI.' Internet Archive scan, identifier xxxiiieexpositio00expo (164 leaves). The venue is evidenced by the book itself: the title page ('exposés au Casino') and art. 1er of the Règlement ('dans les salles du Casino'); leaf 5 is the 'PLAN DES SALONS' floor plan.", 'notes': 'The XXXIIIe Exposition triennale de Gand, the Ghent Salon of 1886, held at the Casino. These records are taken from the original catalogue and stand as it prints them: a single numbered sequence, alphabetical by artist within each section — Peinture; Aquarelles, Dessins, Pastels, Etc.; Gravures, Eaux-Fortes, Lithographies; Sculpture; Architecture. No. 643 is printed “943” in the book and stands as printed, flagged. The catalogue prints no prices and no dimensions; 22 records carry an ownership line. The catalogue’s règlement and lists are carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 783, 'sections': {'Peinture': 629, 'Aquarelles, Dessins, Pastels, Etc.': 52, 'Gravures, Eaux-Fortes, Lithographies': 17, 'Sculpture': 73, 'Architecture': 12}, 'no_lender': 761, 'no_medium': 665, 'no_title': 0, 'no_artist': 0}},
    {'id': 'ghent-1899', 'file': 'ghent-1899.json', 'title': 'Salon de Gand 1899 — XXXVIIe exposition', 'printed_title': 'Salon de 1899 — XXXVIIe exposition (Société royale pour l’encouragement des beaux-arts à Gand)', 'subtitle': 'As printed in the original exhibition catalogue (1899)', 'venue': 'Casino, Gand', 'dates': '13 August – 8 October 1899', 'year': 1899, 'organiser': 'Société Royale pour l’Encouragement des Beaux-Arts à Gand', 'label': 'Ghent Salon 1899', 'series': 'Salon triennal · Gand', 'source': "Printed catalogue, parsed from the catalogue itself: title page (leaf 5 of the scan) 'VILLE DE GAND. / XXXVIIe EXPOSITION. / SALON DE 1899. / Catalogue DES TABLEAUX ET OBJETS D'ART EXPOSÉS AU CASINO.' with the Dutch parallel title 'STAD GENT. / XXXVIIe TENTOONSTELLING. / SALON VAN 1899. / Catalogus DER SCHILDERIJEN EN KUNSTVOORWERPEN TEN TOON GESTELD IN HET CASINO.'; imprint 'IMPRIMERIE EUG. VANDER HAEGHEN, rue des Champs, 60, Gand. MDCCCXCIX.'; '3e ÉDITION. — 3e UITGAVE.' Internet Archive scan, identifier salondecatalogue37soci (Getty Research Institute copy, digitised 2017; 220 leaves).", 'notes': 'The XXXVIIe Exposition at Ghent, the Salon of 1899, held at the Casino from 13 August to 8 October 1899. These records are taken from the original catalogue (this copy the third edition) and stand as it prints them: one continuous numbering, 1–1114, in six sequences — Peinture; Aquarelles, Dessins, Pastels, etc.; Gravures, Eaux-fortes, Lithographies; Sculpture; Architecture; Supplément. Sixteen numbers are printed gaps — no entry appears under them and none has been invented — and five entries are numbered “bis” as printed: 1,114 numbered positions, less 16 gaps, plus 5 bis, make the 1,103 records. The catalogue is bilingual, French and Dutch; only the French text is recorded. The number or letter of the salle in which each work hung is carried in its record’s note. It prints no prices; 13 records carry an ownership line. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1103, 'sections': {'Peinture': 772, 'Aquarelles, Dessins, Pastels, etc.': 164, 'Gravures, Eaux-fortes, Lithographies': 33, 'Sculpture': 75, 'Architecture': 13, 'Supplément': 46}, 'no_lender': 1090, 'no_medium': 860, 'no_title': 0, 'no_artist': 0}},
    {'id': 'paris-1878-british-section', 'file': 'paris-1878-british-section.json', 'title': 'Exposition Universelle de 1878 à Paris — Catalogue Officiel de la Section Anglaise, 1ère Partie : Œuvres d’Art (Premier Groupe, Classes 1–5)', 'subtitle': 'Partial catalogue: the Œuvres d’Art division only · As printed in the official catalogue (1878)', 'venue': 'Paris', 'dates': '1878', 'year': 1878, 'organiser': 'Commission Royale pour la Grande Bretagne et l’Irlande', 'label': 'Paris 1878 British Section', 'series': 'Exposition universelle de 1878 — Section anglaise · Paris', 'source': "Title page (PDF p. 10, image-verified): 'Exposition Universelle de 1878 à Paris. Catalogue Officiel de la Section Anglaise. 1ère Partie. Publié par ordre de Son Altesse Royale Monseigneur le Prince de Galles, Chevalier du Très Noble Ordre de la Jarretière, Président de la Commission Royale pour la Grande Bretagne et l'Irlande. Londres : Imprimerie de George E. Eyre et William Spottiswoode, Imprimerie de S. M. la Reine d'Angleterre et Fournisseurs du Bureau de Papeterie. 1878.", 'notes': 'The British Section at the Paris Exposition Universelle of 1878 — this dataset records ONLY the Œuvres d’Art division of its official catalogue (1ère Partie, Premier Groupe, Classes 1–5: oil paintings; watercolours and drawings; sculpture and medal engraving; architectural drawings and models; engravings and lithographs), as the book itself defines that division on its classification page. Photography is not part of it: the book classes photographie as Classe 12 of its second group, and an earlier notice of this catalogue that placed photography inside Œuvres d’Art, and stated the section carried no lenders, was wrong on both counts — the volume prints an owners list and owner lines in the entries, and 354 of these 733 records carry a lender. Every record was re-read in full from the page images. The catalogue’s three listed illustrations are absent from this copy, so no plates are shown. The rest of the British Section catalogue — manufactures, machinery, education and the rest — is outside this dataset, as the catalogue’s own division directs. The classification matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 733, 'sections': {"Classe 1. Peintures à l'huile": 283, 'Classe 2. Aquarelles': 164, 'Classe 2. Dessins': 27, 'Classe 3. Sculptures et gravures sur médailles': 46, "Classe 4. Dessins et modèles d'architecture": 171, 'Classe 5. Gravures et lithographies': 42}, 'no_lender': 379, 'no_medium': 725, 'no_title': 0, 'no_artist': 0}},
    {'id': 'paris-1881-impressionistes-6e', 'file': 'paris-1881-impressionistes-6e.json', 'title': 'Catalogue de la 6me exposition de peinture, 1881', 'subtitle': 'The Sixth Impressionist Exhibition · As printed in the original exhibition catalogue (1881)', 'venue': '35, boulevard des Capucines, Paris', 'dates': '2 April – 1 May 1881', 'year': 1881, 'organiser': 'The exhibiting artists', 'label': 'Sixth Impressionist Exhibition 1881', 'series': 'Expositions impressionnistes · Paris', 'source': "Title page (PDF leaf 5, image-verified): 'CATALOGUE DE LA 6me EXPOSITION DE PEINTURE PAR Mlle Mary Cassatt — MM. Degas — Forain — MM. Gauguin — Guillaumin — Mme Berthe Morisot — MM. Pissarro — Raffaelli — Rouart — Tillot — Eug. Vidal — Vignon — Zandomeneghi. Du 2 Avril au 1er Mai 1881, de 10 heures à 6 heures. 35, boulevard des Capucines, 35, Paris.' Bibliothèque nationale de France copy, Gallica scan (PDF metadata: 'Catalogue de la 6e Exposition de peinture / par Mlle Mary Cassatt, MM. Degas, Forain...', creator Bibliothèque nationale de France, 2017);", 'notes': 'The Sixth Impressionist Exhibition, Paris, 2 April – 1 May 1881, at 35 boulevard des Capucines — the address of Nadar’s former studio. Its title page names the thirteen exhibitors: Mary Cassatt, Degas, Forain, Gauguin, Guillaumin, Berthe Morisot, Pissarro, Raffaelli, Rouart, Tillot, Eugène Vidal, Vignon and Zandomeneghi. These records are taken from the catalogue itself (the Bibliothèque nationale de France copy) and stand as it prints them: one continuous sequence, nos. 1–170, under the thirteen artist headings, with no sections. Every record was transcribed by eye from the page images, and an optical-reading cross-check of a full page found no substantive difference. The catalogue prints no dimensions; the medium is printed only sporadically and stands as printed, and its “id.” dittos are resolved within each artist’s list. 37 records carry an owner’s name. The catalogue’s title matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 170, 'sections': {'': 170}, 'no_lender': 133, 'no_medium': 132, 'no_title': 0, 'no_artist': 0}},
    {'id': 'amsterdam-1883-beaux-arts', 'file': 'amsterdam-1883-beaux-arts.json', 'title': 'Catalogue illustré officiel de la Section des beaux-arts de l’Exposition universelle d’Amsterdam (1883)', 'subtitle': 'As printed in the original exhibition catalogue (1883)', 'venue': 'Amsterdam', 'dates': '1 May – 31 October 1883', 'year': 1883, 'organiser': 'Exposition universelle d’Amsterdam — Section des beaux-arts', 'label': 'Amsterdam 1883', 'series': 'Exposition universelle de 1883 — Section des beaux-arts · Amsterdam', 'source': "Title page (leaf 4, image-verified at 200 dpi): '1883 / Catalogue illustré / OFFICIEL / DE LA SECTION DES BEAUX-ARTS / DE L'EXPOSITION UNIVERSELLE / D'AMSTERDAM / CONTENANT ENVIRON 200 REPRODUCTIONS / D'APRÈS LES DESSINS ORIGINAUX DES ARTISTES / PUBLIÉ SOUS LA DIRECTION DE / F.-G. DUMAS'; imprints: Paris, Librairie L. Baschet, boulevard St-Germain; Amsterdam, L. Van Bakkenes et Cie, 276, Heerengracht; Paris, K. Nilsson, 212, rue de Rivoli. Half-title at leaf 3. The dates are those printed in the French règlement (Article premier, leaf 59) for the 3e section;", 'notes': 'The fine-arts section of the Amsterdam Exposition Universelle of 1883 — the international, colonial and export exhibition — published under the direction of F.-G. Dumas as the Catalogue illustré officiel, its title page promising “environ 200 reproductions” after the artists’ own drawings (an earlier notice of this catalogue repeated a figure of some 300, and named the Paris publisher E. Nilsson; the book itself prints K. Nilsson, 212 rue de Rivoli, and the title page governs). These records stand as the book prints them: the numbering restarts in each national section — Pays-Bas, Belgique, France, Empire d’Allemagne, Italie — with a small Salon International whose numbers stand exactly as printed and form no sequence of their own. The catalogue is illustrated throughout: 124 of its plates are reproduced here, each cropped from the catalogue’s own pages and shown beside its record; 16 further plates were excluded for stated reasons, and two of the reproduced plates are poor reproductions, labelled as such. The scan lacks the règlement’s first page (printed p. 5). 78 records carry a lender line. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 1219, 'sections': {'Royaume des Pays-Bas': 366, 'Belgique': 282, 'France': 348, 'Empire d’Allemagne': 181, 'Italie': 28, 'Salon International': 14}, 'no_lender': 1141, 'no_medium': 1063, 'no_title': 0, 'no_artist': 0}},
    {'id': 'paris-1892-snba', 'file': 'paris-1892-snba.json', 'title': 'Paris-Salon (Champ de Mars) 1892', 'subtitle': 'Énault’s illustrated annual — no catalogue list · As printed in the annual (1892)', 'venue': 'Champ de Mars, Paris', 'dates': '1892', 'year': 1892, 'organiser': 'Société Nationale des Beaux-Arts', 'label': 'Paris-Salon SNBA 1892', 'series': 'Société Nationale des Beaux-Arts · Paris', 'source': 'Internet Archive scan parissalon1892pt2enau; local source file ~/workspace/salon-database/incoming/salons-ii/files/1892-livret-pt2.pdf (184 pp.)', 'notes': 'The Société Nationale des Beaux-Arts’ Salon du Champ de Mars of 1892 — recorded here from Louis Énault’s Paris-Salon 1892 (Champ de Mars), the illustrated annual of the exhibition, and NOT from a catalogue list: the annual prints a Préface, forty signed articles and forty phototypie plates, and no list of the exhibition’s works at all — no liste des ouvrages, no exhibitor list, no index (its own pages quote the livret, proving the livret is a different book). This dataset is therefore partial by construction: the 72 records are the works the annual itself individually identifies, in its Préface, its articles and its plates, and every record says so in its note and carries the flag “no catalogue list in source”. It is published in the Record of Exhibitions, as built, rather than as a Salon-database entry, because a Salon entry would imply a numbered, complete catalogue this source cannot supply. 41 of its plates are reproduced here, each cropped from the annual’s own pages and shown beside its record; the plates are uncaptioned, and each record’s plate line states the article evidence for the attribution. The annual’s Préface and Table des Matières are carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 72, 'sections': {"Exposition d'Art Industriel": 7, '': 65}, 'no_lender': 72, 'no_medium': 72, 'no_title': 0, 'no_artist': 0}},
    {'id': 'paris-1900-centennale', 'file': 'paris-1900-centennale.json', 'title': 'Exposition Centennale de l’Art Français (1800–1889)', 'subtitle': 'Catalogue Général Officiel, Œuvres d’Art · As printed in the original exhibition catalogue (1900)', 'venue': 'Grand Palais des Champs-Élysées, Paris', 'dates': '1900', 'year': 1900, 'organiser': 'Exposition Internationale Universelle de 1900 — Œuvres d’Art', 'label': 'Paris Centennale 1900', 'series': 'Exposition centennale de l’art français · Paris', 'source': "Title page (leaf 5): « Exposition Internationale Universelle de 1900 — Catalogue Général Officiel — Œuvres d'Art — Exposition Centennale de l'Art Français (1800–1889) — Imprimeries Lemercier, Paris / L. Danel, Lille ». Internet Archive identifier: cataloguegener00expo. Copy: 232 leaves; leaves 4, 8, 230, 231, 232 blank, leaves 2 and 6 near-blank; printed pagination = leaf − 2. The book prints no run dates and no street address; the venue is named on the Centennale title leaf (leaf 7).", 'notes': 'The Exposition Centennale de l’Art Français (1800–1889), the century survey of French art at the Exposition Internationale Universelle of 1900, shown at the Grand Palais. These records are taken from the Catalogue Général Officiel, Œuvres d’Art, and stand as it prints them: one continuous numbering, 1–3066, across thirteen sections — the number 2190 is printed twice, which is why 3,067 records stand under 3,066 numbers. Uniquely among the catalogues recorded here, each entry’s heading prints the artist’s birth and death dates and places, and the entries carry the work’s date and its earlier Salon showings in the note. The owners are named for most works: 1,871 records carry a lender; the 181 records that name no artist are the catalogue’s anonymous and decorative entries, recorded as printed. One honest limit: 450 records are flagged “reading uncertain” for character-level garbling in the scan’s text layer — their numbers, structure and lender routing are verified, and a fresh optical-reading pass is planned to clear most of the flags. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 3067, 'sections': {'Peinture': 672, 'Dessins': 686, 'Miniatures': 52, 'Sculpture': 420, 'Médailles': 262, 'Architecture': 166, "Gravure au burin et à l'eau-forte": 206, 'Lithographie': 211, 'Gravure sur bois': 107, "Objets d'art": 144, 'Mobilier': 78, "Bronzes d'ameublement": 44, 'Céramique': 19}, 'no_lender': 1196, 'no_medium': 2553, 'no_title': 0, 'no_artist': 181}},
    {'id': 'paris-1900-us-section', 'file': 'paris-1900-us-section.json', 'title': 'Exposition des beaux-arts — États-Unis d’Amérique (Exposition universelle de Paris 1900)', 'printed_title': 'Catalogue officiel illustré — Exposition des beaux-arts — États-Unis d’Amérique — Exposition universelle de Paris 1900', 'subtitle': 'As printed in the official catalogue (1900)', 'venue': 'Paris', 'dates': '1900', 'year': 1900, 'organiser': 'Section des beaux-arts des États-Unis, Exposition universelle de 1900', 'label': 'Paris 1900 United States Section', 'series': 'Exposition universelle de 1900 — Section des États-Unis · Paris', 'source': "Title page (scan leaf 7): « CATALOGUE OFFICIEL ILLUSTRÉ / EXPOSITION DES BEAUX-ARTS / États-Unis d'Amérique / Exposition Universelle de Paris 1900 / Boston, États-Unis / NOYES, PLATT et Cie. Éditeurs ». Half-title (leaf 5): « EXPOSITION UNIVERSELLE de 1900 PARIS — EXPOSITION des BEAUX-ARTS — ÉTATS-UNIS d'AMÉRIQUE ». Imprint (leaf 8): « Déposé par Noyes, Platt et Cie, 1900 — Imprimerie George H. Ellis, Boston, Etats-Unis ». Scan: Internet Archive, identifier catalogueofficie00unit (Getty Center Library copy;", 'notes': 'The United States fine-arts section at the Paris Exposition Universelle of 1900, from its Catalogue officiel illustré (Noyes, Platt et Cie, Boston). These records stand exactly as printed, nothing normalised: the catalogue is an inverted two-column list — number and title at the left, the artist’s name in italic at the right — with no artist headings, so each record’s heading repeats the entry’s printed attribution. Five separately numbered sequences (Peintures; Dessins et gravures; Miniatures; Sculpture; Architecture) are preceded by the unnumbered Décoration du Pavillon National page, whose ten entries carry no numbers, as printed. The catalogue prints no dimensions; 136 records carry a lender. It is illustrated: 46 of its plates are reproduced here, each cropped from the catalogue’s own pages and shown beside its record. The catalogue’s front matter is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 584, 'sections': {'Décoration du Pavillon National': 10, 'Peintures': 255, 'Dessins, gravures à l’eau-forte, et gravures': 160, 'Miniatures': 41, 'Sculpture': 62, 'Architecture': 56}, 'no_lender': 448, 'no_medium': 578, 'no_title': 0, 'no_artist': 0}},
    {'id': 'paris-1909-salon-automne-italien', 'file': 'paris-1909-salon-automne-italien.json', 'title': 'Section d’Art Moderne Italien au Salon d’Automne 1909', 'printed_title': 'Section d’Art Moderne Italien au Salon d’Automne 1909 — Catalogue des Ouvrages de Peinture, Sculpture, Dessin, Gravure, Eaux-fortes, Art Industriel exposés au Grand Palais des Champs-Élysées, du 1er Octobre au 8 Novembre 1909', 'subtitle': 'As printed in the original exhibition catalogue (1909)', 'venue': 'Grand Palais des Champs-Élysées, Paris', 'dates': '1er Octobre – 8 Novembre 1909', 'year': 1909, 'organiser': 'Salon d’Automne, Paris', 'label': 'Salon d’Automne Italian Section 1909', 'series': 'Salon d’Automne — Section italienne · Paris', 'source': "Title page (leaf 3, image-verified at 200 dpi): 'SECTION D'ART MODERNE ITALIEN au Salon d'Automne 1909 — CATALOGUE des Ouvrages de Peinture, Sculpture, Dessin, Gravure, Eaux-fortes, Art Industriel EXPOSÉS AU GRAND PALAIS DES CHAMPS-ÉLYSÉES du 1er Octobre au 8 Novembre 1909 — PARIS-PUTEAUX — IMPRIMERIE ITALIENNE V. MURACE — 1909.' Printed cover (leaf 2): 'SALON D'AUTOMNE 1909 — CATALOGUE DE LA SECTION D'ART MODERNE ITALIEN'. Binding cover (leaf 1): 'L'ART MODERNE ITALIEN — PARIS 1909', with the Institut National d'Histoire de l'Art label '8° H 2397' and barcode 090104066897 (INHA copy;", 'notes': 'The Italian modern-art section at the Paris Salon d’Automne of 1909, shown at the Grand Palais. These records are taken from the section’s own catalogue and stand as it prints them: one continuous numbering, 1–439, through a single alphabetical artist sequence — the body prints no section divisions, so the section field stands empty, honestly — with one “bis” number (129 bis), lettered sub-items, and the unnumbered Panneaux décoratifs group of Gaetano Previati as a parent record with its five sub-records. Every record was transcribed from the page images. One gap is the scan’s, not the book’s: leaf 30 is blacked out in this copy, so nos. 300–314 are absent here and have NOT been reconstructed from any secondary list — recovery needs another copy of the catalogue. 23 records carry an ownership line. The catalogue’s committee list, itself truncated mid-list by a scan defect, is carried in the built file’s apparatus block; the page does not yet display it.', 'expect': {'total': 440, 'sections': {'': 440}, 'no_lender': 417, 'no_medium': 436, 'no_title': 0, 'no_artist': 0}},
    # ——— Exhibitions 5 block (Dec 2026) ———
    # Entries generated from each parse’s own exhibition block
    # (title page the authority) with expect figures computed
    # from the records and cross-checked against the block’s
    # coordinator audit table. Duplicate witnesses (Chicago
    # annuals; SWA Chicago 1909/1910/1911) ship once, as the
    # primary copy named in each entry’s notes.
    {'id': 'augusta-maine-76-artists-1976', 'file': 'augusta-maine-76-artists-1976.json', 'title': '76 Maine Artists', 'subtitle': 'As printed in the original exhibition catalogue (1976)', 'venue': 'Maine State Museum', 'dates': 'July–August 1976', 'year': 1976, 'organiser': '', 'label': 'Maine State Museum 1976', 'source': "Printed catalogue, parsed from the catalogue itself. Title page (PDF p. 8): « 76 MAINE ARTISTS — Funded in part by — Maine State American Revolution Bicentennial Commission / Maine State Commission on the Arts and Humanities / Maine State Museum ». Cover (PDF p. 6): « 76 MAINE ARTISTS — August • Maine State Museum • Augusta — Graphic Design by George Riley / Plimsoll Productions / Wiscasset » (in this scan the cover's left edge is clipped, cutting the initial letters of “MAINE” and “August”). Scan: Google-digitised copy of the New York Public Library, distributed through HathiTrust (https://hdl.handle.net/2027/nyp.33433078580978; generated 2026-11-24). The NYPL copy is bound in library boards (PDF pp. 2 and 99), so the catalogue's back cover is not present in the scan; PDF p. 1 is the HathiTrust title sheet, not part of the book. Copy defects: a handwritten library marking (“SS-1915”, partly illegible) on the title page; the NYPL lion stamp on a front endleaf (PDF p. 7) and a “G. B. C. JUL 13 1988” stamp on a back endleaf (PDF p. 98); a speck obscures one letter of “MAINE” in the first line of the Acknowledgements in this copy (the reading is not in doubt); on PDF p. 69 the reproduction is split into three horizontal bands by white gaps, a scan stitching artefact. No leaves are missing: the entry pages run 1–76 in unbroken sequence and the Appendix repeats the sequence complete.", 'notes': "The catalogue presents the exhibition twice over: one entry page per artist (PDF pp. 14–89), each carrying a reproduction with a printed caption (artist heading and title), the artist's own statement where one was supplied, and the artist's number at the foot; and an Appendix (PDF pp. 91–94) listing the works under the same numbers 1–76 with title, medium, dimensions and the gallery or loan line. The RECORDS are the works. The catalogue lists exactly one work per artist, so the 76 printed numbers yield 76 records, no = the artist's printed number. (Had an artist shown several works, each work would have been a separate record carrying that artist number with its position within the entry stated in note; the four apparent multi-work cases are single works — no. 18 a triptych reproduced as three stacked panels, no. 34 one silkscreen in two panels, no. 51 one work in three diamond-shaped panels, no. 61 one circular painting with a compound title — each verified on its entry page.) Record fields (title, medium, size, lender) are taken from the Appendix, the catalogue's formal work list, read in full from the page images; the entry page supplies the plate and caption, the statement evidence recorded in note, and caption variants, which are noted where they differ from the Appendix (substantively at nos. 26 and 49). artist_heading is the Appendix heading as printed (name and Maine place); artist is the name alone. lender is the Appendix's final line verbatim: the gallery through which the work was shown (per the Appendix headnote, sales were handled directly through the artist or the artist's gallery), or a loan line (“Loaned by the artist”, “Loaned through the courtesy of …”); where the Appendix prints no such line the field is empty. No price is printed for any individual work: the Appendix headnote states that all works are for sale unless otherwise indicated, and no work is individually marked otherwise, so buyer, offer_price and sale_price are present and empty throughout. section is empty throughout (single-sequence volume). Plates: every entry page carries exactly one reproduction, captioned on the page with the artist heading and title; each is attached to its record on that caption evidence, with the full entry page kept in the plate archive. Method: the PDF's embedded text layer was used as a parse aid only — the Appendix and every entry page were read from the page images (all 76 headings, captions and statements verified on 200 dpi renders viewed in pairs; every dimension re-read from the Appendix images, whose fractions the text layer garbles), so no field rests on the text layer alone.", 'expect': {'total': 76, 'sections': {'': 76}, 'no_lender': 22, 'no_medium': 0, 'no_title': 0, 'no_artist': 0}, 'series': 'Maine State Museum · Augusta'},
    {'id': 'chicago-artists-1897', 'file': 'chicago-artists-1897.json', 'title': 'Catalogue of an Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1897)', 'venue': 'The Art Institute of Chicago', 'dates': 'January 26 – February 21, 1897', 'year': 1897, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1897', 'source': 'Title page: “The Art Institute of Chicago — Catalogue of an Exhibition of Works by Chicago Artists”, January twenty-sixth to February twenty-first, 1897; printed for the Art Institute, Chicago, 1897. Catalogue entries at PDF pp. 22–42 (printed pp. 11–31) of the bound-volume PDF. Source PDF: "1897- 1904.pdf" (385 pp.), the New York Public Library copy, digitised by Google through HathiTrust (handle https://hdl.handle.net/2027/nyp.33433082172127; generated at the New York Public Library through HathiTrust). PDF pp. 1–7 are HathiTrust/NYPL front matter, slips, blanks and covers of the bound volume. The 1897 catalogue is followed in the bound volume by a leaf naming the printers (PDF p. 43).', 'notes': 'Records transcribed as printed in the annual catalogue; the printed catalogue is the authority. Prices printed against a work are its asking price and are carried in offer_price; no buyer or sale price is printed in these catalogues. A medium is recorded only where the catalogue prints one against the work; where the catalogue head states that all works not otherwise designated are oil paintings, that convention is recorded in the apparatus and is not filled into medium. Lettered items under a number are separate records with no = the number plus the letter and sub_of = the number.', 'expect': {'total': 184, 'sections': {'': 184}, 'no_lender': 170, 'no_medium': 110, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1898', 'file': 'chicago-artists-1898.json', 'title': 'Catalogue of an Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1898)', 'venue': 'The Art Institute of Chicago', 'dates': 'February 1 – 27, 1898', 'year': 1898, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1898', 'source': 'Title page: “The Art Institute of Chicago — Catalogue of an Exhibition of Works by Chicago Artists”, February 1 to 27, 1898; printed for the Art Institute, Chicago, 1898. Catalogue entries at PDF pp. 58–79 of the bound-volume PDF. Source PDF: "1897- 1904.pdf" (385 pp.), the New York Public Library copy, digitised by Google through HathiTrust (handle https://hdl.handle.net/2027/nyp.33433082172127; generated at the New York Public Library through HathiTrust). PDF pp. 1–7 are HathiTrust/NYPL front matter, slips, blanks and covers of the bound volume.', 'notes': 'Records transcribed as printed in the annual catalogue; the printed catalogue is the authority. Prices printed against a work are its asking price and are carried in offer_price; no buyer or sale price is printed in these catalogues. A medium is recorded only where the catalogue prints one against the work; where the catalogue head states that all works not otherwise designated are oil paintings, that convention is recorded in the apparatus and is not filled into medium. Lettered items under a number are separate records with no = the number plus the letter and sub_of = the number.', 'expect': {'total': 239, 'sections': {'': 239}, 'no_lender': 231, 'no_medium': 167, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1901', 'file': 'chicago-artists-1901.json', 'title': 'Catalogue of an Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1901)', 'venue': 'The Art Institute of Chicago', 'dates': 'January 31 – February 24, 1901', 'year': 1901, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1901', 'source': 'Title page: “The Art Institute of Chicago — Catalogue of an Exhibition of Works by Chicago Artists”, January 31 to February 24, 1901; printed for the Art Institute, Chicago, 1901. Catalogue entries at PDF pp. 180–201 of the bound-volume PDF. Source PDF: "1897- 1904.pdf" (385 pp.), the New York Public Library copy, digitised by Google through HathiTrust (handle https://hdl.handle.net/2027/nyp.33433082172127; generated at the New York Public Library through HathiTrust). PDF pp. 1–7 are HathiTrust/NYPL front matter, slips, blanks and covers of the bound volume.', 'notes': 'Records transcribed as printed in the annual catalogue; the printed catalogue is the authority. Prices printed against a work are its asking price and are carried in offer_price; no buyer or sale price is printed in these catalogues. A medium is recorded only where the catalogue prints one against the work; where the catalogue head states that all works not otherwise designated are oil paintings, that convention is recorded in the apparatus and is not filled into medium. Lettered items under a number are separate records with no = the number plus the letter and sub_of = the number. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago and Vicinity” bound set, built as chicago-vicinity-1901) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list was built independently and stands at 215 records against this copy’s 227. The copy carried here is the primary witness (more complete copy (227 records against 215)).', 'expect': {'total': 227, 'sections': {'': 227}, 'no_lender': 218, 'no_medium': 159, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1902', 'file': 'chicago-artists-1902.json', 'title': 'Catalogue of an Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1902)', 'venue': 'The Art Institute of Chicago', 'dates': 'February 4 – March 2, 1902', 'year': 1902, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1902', 'source': 'Title page: “The Art Institute of Chicago — Catalogue of an Exhibition of Works by Chicago Artists”, February 4 to March 2, 1902; printed for the Art Institute, Chicago, 1902. Catalogue entries at PDF pp. 224–245 of the bound-volume PDF. Source PDF: "1897- 1904.pdf" (385 pp.), the New York Public Library copy, digitised by Google through HathiTrust (handle https://hdl.handle.net/2027/nyp.33433082172127; generated at the New York Public Library through HathiTrust). PDF pp. 1–7 are HathiTrust/NYPL front matter, slips, blanks and covers of the bound volume.', 'notes': 'Records transcribed as printed in the annual catalogue; the printed catalogue is the authority. Prices printed against a work are its asking price and are carried in offer_price; no buyer or sale price is printed in these catalogues. A medium is recorded only where the catalogue prints one against the work; where the catalogue head states that all works not otherwise designated are oil paintings, that convention is recorded in the apparatus and is not filled into medium. Lettered items under a number are separate records with no = the number plus the letter and sub_of = the number. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago and Vicinity” bound set, built as chicago-vicinity-1902) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list was built independently and stands at 310 records against this copy’s 311. The copy carried here is the primary witness (more complete copy (311 records against 310)).', 'expect': {'total': 311, 'sections': {'': 271, 'Society of Milwaukee Artists': 40}, 'no_lender': 311, 'no_medium': 262, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1903', 'file': 'chicago-artists-1903.json', 'title': 'Catalogue of an Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1903)', 'venue': 'The Art Institute of Chicago', 'dates': 'February 3 – March 1, 1903', 'year': 1903, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1903', 'source': 'Title page: “The Art Institute of Chicago — Catalogue of an Exhibition of Works by Chicago Artists”, February 3 to March 1, 1903; printed for the Art Institute, Chicago, 1903. Catalogue entries at PDF pp. 266–285 of the bound-volume PDF. Source PDF: "1897- 1904.pdf" (385 pp.), the New York Public Library copy, digitised by Google through HathiTrust (handle https://hdl.handle.net/2027/nyp.33433082172127; generated at the New York Public Library through HathiTrust). PDF pp. 1–7 are HathiTrust/NYPL front matter, slips, blanks and covers of the bound volume.', 'notes': 'Records transcribed as printed in the annual catalogue; the printed catalogue is the authority. Prices printed against a work are its asking price and are carried in offer_price; no buyer or sale price is printed in these catalogues. A medium is recorded only where the catalogue prints one against the work; where the catalogue head states that all works not otherwise designated are oil paintings, that convention is recorded in the apparatus and is not filled into medium. Lettered items under a number are separate records with no = the number plus the letter and sub_of = the number.', 'expect': {'total': 239, 'sections': {'': 239}, 'no_lender': 236, 'no_medium': 164, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1904', 'file': 'chicago-artists-1904.json', 'title': 'Catalogue of an Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1904)', 'venue': 'The Art Institute of Chicago', 'dates': 'January 28 – February 28, 1904', 'year': 1904, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1904', 'source': 'Title page: “The Art Institute of Chicago — Catalogue of an Exhibition of Works by Chicago Artists”, January 28 to February 28, 1904; printed for the Art Institute, Chicago, 1904. Catalogue entries at PDF pp. 308–327 of the bound-volume PDF. Source PDF: "1897- 1904.pdf" (385 pp.), the New York Public Library copy, digitised by Google through HathiTrust (handle https://hdl.handle.net/2027/nyp.33433082172127; generated at the New York Public Library through HathiTrust). PDF pp. 1–7 are HathiTrust/NYPL front matter, slips, blanks and covers of the bound volume. A divider leaf inscribed “1905” follows the 1904 gathering (PDF p. 338), but no 1905 catalogue is bound in the volume (PDF pp. 339–385 are blanks, the NYPL reference slip and the back cover).', 'notes': 'Records transcribed as printed in the annual catalogue; the printed catalogue is the authority. Prices printed against a work are its asking price and are carried in offer_price; no buyer or sale price is printed in these catalogues. A medium is recorded only where the catalogue prints one against the work; where the catalogue head states that all works not otherwise designated are oil paintings, that convention is recorded in the apparatus and is not filled into medium. Lettered items under a number are separate records with no = the number plus the letter and sub_of = the number. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago and Vicinity” bound set, built as chicago-vicinity-1904) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list agrees with this copy in count (274 records in each). The copy carried here is the primary witness (counts and plates tie exactly (274 records, 0 plates in each); the artists-set copy is carried for consistency across the tied years — both parses were built independently and cross-validated at the coordinator stage).', 'expect': {'total': 274, 'sections': {'': 274}, 'no_lender': 259, 'no_medium': 192, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1906', 'file': 'chicago-artists-1906.json', 'title': 'Catalogue of an Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1906)', 'venue': 'The Art Institute of Chicago', 'dates': 'January 30 – February 25, 1906', 'year': 1906, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1906', 'source': 'Title page (eye-verified from the page image, PDF p. 12): «THE ART INSTITUTE OF CHICAGO — CATALOGUE OF AN EXHIBITION OF WORKS BY CHICAGO ARTISTS — UNDER THE JOINT MANAGEMENT OF THE ART INSTITUTE AND THE MUNICIPAL ART LEAGUE OF CHICAGO — JANUARY 30 TO FEBRUARY 25, 1906 — PRINTED FOR THE ART INSTITUTE, CHICAGO, 1906». Catalogue entries at PDF pp. 46–69 of the bound-volume PDF. Source PDF: “1906 - 1911.pdf” (479 pp.), the New York Public Library copy, digitised by Google through HathiTrust (handle https://hdl.handle.net/2027/nyp.33433082172119). The volume binds the six annuals 1906–1911; all six are present and each is built as its own exhibition. These are the same Art Institute of Chicago annuals also held in the ‘Artists of Chicago and Vicinity’ bound set and built from that copy as chicago-vicinity-1906; this NYPL copy is built in full as printed, with no deduplication — duplicate-witness reconciliation is a release-stage decision. Copy defects and printed anomalies are listed in the build report.', 'notes': "Records as printed in this copy. Prices are the catalogue's printed right-hand column (works offered for sale); lender lines are given without the printed ‘Lent by’ / ‘Loaned by’ prefix, following the convention of the sibling chicago-artists and chicago-vicinity builds. Buyer is unprinted throughout and stays empty. The catalogue is a single numbered sequence; section is empty except for the two memorial sections at the end, which continue the main numbering. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago and Vicinity” bound set, built as chicago-vicinity-1906) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list was built independently and stands at 310 records against this copy’s 314. The copy carried here is the primary witness (more complete copy (314 records against 310)).", 'expect': {'total': 314, 'sections': {'': 275, 'Memorial Exhibition of Works of Roberto Benjamino Rascovich': 21, 'Memorial Exhibition of Works of Frank Russell Wadsworth': 18}, 'no_lender': 295, 'no_medium': 235, 'no_title': 3, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1907', 'file': 'chicago-artists-1907.json', 'title': 'Catalogue of an Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1907)', 'venue': 'The Art Institute of Chicago', 'dates': 'January 29 – February 24, 1907', 'year': 1907, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1907', 'source': 'Title page (eye-verified from the page image, PDF p. 84): «THE ART INSTITUTE OF CHICAGO — CATALOGUE OF AN EXHIBITION OF WORKS BY CHICAGO ARTISTS — UNDER THE JOINT MANAGEMENT OF THE ART INSTITUTE AND THE MUNICIPAL ART LEAGUE OF CHICAGO — JANUARY 29 TO FEBRUARY 24, 1907 — PRINTED FOR THE ART INSTITUTE, CHICAGO, 1907». Catalogue entries at PDF pp. 118–139 of the bound-volume PDF. Source PDF: “1906 - 1911.pdf” (479 pp.), the New York Public Library copy, digitised by Google through HathiTrust (handle https://hdl.handle.net/2027/nyp.33433082172119). The volume binds the six annuals 1906–1911; all six are present and each is built as its own exhibition. These are the same Art Institute of Chicago annuals also held in the ‘Artists of Chicago and Vicinity’ bound set and built from that copy as chicago-vicinity-1907; this NYPL copy is built in full as printed, with no deduplication — duplicate-witness reconciliation is a release-stage decision. Copy defects and printed anomalies are listed in the build report.', 'notes': "Records as printed in this copy. Prices are the catalogue's printed right-hand column (works offered for sale); lender lines are given without the printed ‘Lent by’ / ‘Loaned by’ prefix, following the convention of the sibling chicago-artists and chicago-vicinity builds. Buyer is unprinted throughout and stays empty. The catalogue is a single numbered sequence with no section divisions; section is empty throughout. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago and Vicinity” bound set, built as chicago-vicinity-1907) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list agrees with this copy in count (284 records in each). The copy carried here is the primary witness (counts and plates tie exactly (284 records, 12 plates in each); the artists-set copy is carried for consistency across the tied years — both parses were built independently and cross-validated at the coordinator stage).", 'expect': {'total': 284, 'sections': {'': 284}, 'no_lender': 274, 'no_medium': 209, 'no_title': 1, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1908', 'file': 'chicago-artists-1908.json', 'title': 'Catalogue of an Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1908)', 'venue': 'The Art Institute of Chicago', 'dates': 'February 4 – March 1, 1908', 'year': 1908, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1908', 'source': 'Title page (eye-verified from the page image, PDF p. 156): «THE ART INSTITUTE OF CHICAGO — CATALOGUE OF AN EXHIBITION OF WORKS BY CHICAGO ARTISTS — UNDER THE JOINT MANAGEMENT OF THE ART INSTITUTE AND THE MUNICIPAL ART LEAGUE OF CHICAGO — FEBRUARY 4 TO MARCH 1, 1908 — PRINTED FOR THE ART INSTITUTE, CHICAGO, 1908». Catalogue entries at PDF pp. 190–215 of the bound-volume PDF. Source PDF: “1906 - 1911.pdf” (479 pp.), the New York Public Library copy, digitised by Google through HathiTrust (handle https://hdl.handle.net/2027/nyp.33433082172119). The volume binds the six annuals 1906–1911; all six are present and each is built as its own exhibition. These are the same Art Institute of Chicago annuals also held in the ‘Artists of Chicago and Vicinity’ bound set and built from that copy as chicago-vicinity-1908; this NYPL copy is built in full as printed, with no deduplication — duplicate-witness reconciliation is a release-stage decision. Copy defects and printed anomalies are listed in the build report.', 'notes': "Records as printed in this copy. Prices are the catalogue's printed right-hand column (works offered for sale); lender lines are given without the printed ‘Lent by’ / ‘Loaned by’ prefix, following the convention of the sibling chicago-artists and chicago-vicinity builds. Buyer is unprinted throughout and stays empty. The catalogue is a single numbered sequence with no section divisions; section is empty throughout. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago and Vicinity” bound set, built as chicago-vicinity-1908) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list agrees with this copy in count (329 records in each). The copy carried here is the primary witness (counts and plates tie exactly (329 records, 12 plates in each); the artists-set copy is carried for consistency across the tied years — both parses were built independently and cross-validated at the coordinator stage).", 'expect': {'total': 329, 'sections': {'': 282, 'Sculpture': 47}, 'no_lender': 318, 'no_medium': 228, 'no_title': 1, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1909', 'file': 'chicago-artists-1909.json', 'title': 'Catalogue of an Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1909)', 'venue': 'The Art Institute of Chicago', 'dates': 'February 2 – February 28, 1909', 'year': 1909, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1909', 'source': 'Title page (eye-verified from the page image, PDF p. 232): «THE ART INSTITUTE OF CHICAGO — CATALOGUE OF AN EXHIBITION OF WORKS BY CHICAGO ARTISTS — UNDER THE JOINT MANAGEMENT OF THE ART INSTITUTE AND THE MUNICIPAL ART LEAGUE OF CHICAGO — FEBRUARY 2 TO FEBRUARY 28, 1909 — PRINTED FOR THE ART INSTITUTE, CHICAGO, 1909». Catalogue entries at PDF pp. 260–283 of the bound-volume PDF. Source PDF: “1906 - 1911.pdf” (479 pp.), the New York Public Library copy, digitised by Google through HathiTrust (handle https://hdl.handle.net/2027/nyp.33433082172119). The volume binds the six annuals 1906–1911; all six are present and each is built as its own exhibition. These are the same Art Institute of Chicago annuals also held in the ‘Artists of Chicago and Vicinity’ bound set and built from that copy as chicago-vicinity-1909; this NYPL copy is built in full as printed, with no deduplication — duplicate-witness reconciliation is a release-stage decision. Copy defects and printed anomalies are listed in the build report.', 'notes': "Records as printed in this copy. Prices are the catalogue's printed right-hand column (works offered for sale); lender lines are given without the printed ‘Lent by’ / ‘Loaned by’ prefix, following the convention of the sibling chicago-artists and chicago-vicinity builds. Buyer is unprinted throughout and stays empty. The catalogue is a single numbered sequence with no section divisions; section is empty throughout. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago and Vicinity” bound set, built as chicago-vicinity-1909) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list agrees with this copy in count (333 records in each). The copy carried here is the primary witness (counts and plates tie exactly (333 records, 10 plates in each); the artists-set copy is carried for consistency across the tied years — both parses were built independently and cross-validated at the coordinator stage).", 'expect': {'total': 333, 'sections': {'': 333}, 'no_lender': 317, 'no_medium': 222, 'no_title': 1, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1911', 'file': 'chicago-artists-1911.json', 'title': 'Catalogue of an Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1911)', 'venue': 'The Art Institute of Chicago', 'dates': 'January 31 – February 26, 1911', 'year': 1911, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1911', 'source': 'Title page (eye-verified from the page image, PDF p. 380): «THE ART INSTITUTE OF CHICAGO — CATALOGUE OF AN EXHIBITION OF WORKS BY CHICAGO ARTISTS — UNDER THE JOINT MANAGEMENT OF THE ART INSTITUTE AND THE MUNICIPAL ART LEAGUE OF CHICAGO — JANUARY 31 TO FEBRUARY 26, 1911 — PRINTED FOR THE ART INSTITUTE, CHICAGO, 1911». Catalogue entries at PDF pp. 422–450 of the bound-volume PDF. Source PDF: “1906 - 1911.pdf” (479 pp.), the New York Public Library copy, digitised by Google through HathiTrust (handle https://hdl.handle.net/2027/nyp.33433082172119). The volume binds the six annuals 1906–1911; all six are present and each is built as its own exhibition. These are the same Art Institute of Chicago annuals also held in the ‘Artists of Chicago and Vicinity’ bound set and built from that copy as chicago-vicinity-1911; this NYPL copy is built in full as printed, with no deduplication — duplicate-witness reconciliation is a release-stage decision. Copy defects and printed anomalies are listed in the build report.', 'notes': "Records as printed in this copy. Prices are the catalogue's printed right-hand column (works offered for sale); lender lines are given without the printed ‘Lent by’ / ‘Loaned by’ prefix, following the convention of the sibling chicago-artists and chicago-vicinity builds. Buyer is unprinted throughout and stays empty. The catalogue is divided into ‘Oil Paintings’ (headed ‘OIL PAINTINGS Unless otherwise designated’) and ‘Sculpture’ sections. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago and Vicinity” bound set, built as chicago-vicinity-1911) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list agrees with this copy in count (384 records in each). The copy carried here is the primary witness (counts and plates tie exactly (384 records, 16 plates in each); the artists-set copy is carried for consistency across the tied years — both parses were built independently and cross-validated at the coordinator stage).", 'expect': {'total': 384, 'sections': {'Oil Paintings': 328, 'Sculpture': 56}, 'no_lender': 369, 'no_medium': 282, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1912', 'file': 'chicago-artists-1912.json', 'title': 'Catalogue of the Annual Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1912)', 'venue': 'The Art Institute of Chicago', 'dates': 'February 1 to 28, 1912', 'year': 1912, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1912', 'source': 'Title page (cover): Catalogue of the Annual Exhibition of Works by Chicago Artists; catalogue title page: Catalogue of an Exhibition of Works by Chicago Artists under the joint management of the Art Institute and the Municipal Art League of Chicago, February 1 to February 28, 1912. Bound volume: Catalogue of an exhibition of works by Chicago artists, Art Institute of Chicago (HathiTrust nyp.33433082172101; NYPL copy, Google-digitized). The volume as scanned binds the annual catalogues for 1912, 1913, 1914, 1915 and 1916; all five are present. A single stray title leaf of the 1897 exhibition (Jan. 26 to Feb. 21, 1897) is bound in at the front of the volume (PDF p. 8), before the 1912 cover; it is a binding stray, not a constituent catalogue of this volume, and no 1897 exhibition is built from it. Copy defects: NYPL library stamps overprint several title and plate leaves; some leaves are scanned with offset text columns; plate leaves for the 1912 catalogue are interleaved with stamped verso leaves.', 'notes': "Records as printed in the catalogue's two sections (paintings, then sculpture). Fields the catalogue does not print (size, buyer, prices) are left empty; the catalogues print no prices — a notice in each catalogue directs enquiries about exhibits for sale to the desk/Secretary. Medium is recorded only where printed in the medium column. A small residue of sculpture records has no medium captured: the medium column on those leaves is stacked and the text layer does not align every medium to its entry; those mediums are left empty rather than guessed. Printed sequence runs 1–329 with one printed gap: no no. 328 is printed (the sequence on the final sculpture page runs 326, 327, 329). The catalogue prints the section heading “Oil Paintings — Unless otherwise designated”; works in that section with no medium printed are oils by that designation, but medium is left empty where unprinted, per the field standard. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago and Vicinity” bound set, built as chicago-vicinity-1912) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list agrees with this copy in count (328 records in each). The copy carried here is the primary witness (counts and plates tie exactly (328 records, 13 plates in each); the artists-set copy is carried for consistency across the tied years — both parses were built independently and cross-validated at the coordinator stage).", 'expect': {'total': 328, 'sections': {'Oil Paintings': 294, 'Sculpture': 34}, 'no_lender': 296, 'no_medium': 245, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1913', 'file': 'chicago-artists-1913.json', 'title': 'A Catalogue of an Exhibition of Works by Chicago Artists (Seventeenth Annual Exhibition of Works by Artists of Chicago and Vicinity)', 'subtitle': 'As printed in the original exhibition catalogue (1913)', 'venue': 'The Art Institute of Chicago', 'dates': 'January 28 to February 21, 1913', 'year': 1913, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1913', 'source': 'Title page (cover): A Catalogue of an Exhibition of Works by Chicago Artists (Seventeenth Annual Exhibition of Works by Artists of Chicago and Vicinity); catalogue title page: A Catalogue of an Exhibition of Works by Chicago Artists under the joint management of the Art Institute and the Municipal Art League of Chicago, January 28 to February 21, 1913. Bound volume: Catalogue of an exhibition of works by Chicago artists, Art Institute of Chicago (HathiTrust nyp.33433082172101; NYPL copy, Google-digitized). The volume as scanned binds the annual catalogues for 1912, 1913, 1914, 1915 and 1916; all five are present. A single stray title leaf of the 1897 exhibition (Jan. 26 to Feb. 21, 1897) is bound in at the front of the volume (PDF p. 8), before the 1912 cover; it is a binding stray, not a constituent catalogue of this volume, and no 1897 exhibition is built from it. Copy defects: NYPL library stamps overprint several title and plate leaves; some leaves are scanned with offset text columns; plate leaves for the 1912 catalogue are interleaved with stamped verso leaves.', 'notes': "Records as printed in the catalogue's two sections (paintings, then sculpture). Fields the catalogue does not print (size, buyer, prices) are left empty; the catalogues print no prices — a notice in each catalogue directs enquiries about exhibits for sale to the desk/Secretary. Medium is recorded only where printed in the medium column. A small residue of sculpture records has no medium captured: the medium column on those leaves is stacked and the text layer does not align every medium to its entry; those mediums are left empty rather than guessed. Printed sequence runs complete 1–332. The catalogue prints the section heading “Oil Paintings — Unless otherwise designated”; medium is left empty where unprinted, per the field standard. Group lines printed over Frederick C. Hibbard's Soldiers' Memorial figures (nos. 280–282, Princeton, Ill.; nos. 283–286, Wichita, Kan.) are carried in note. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago and Vicinity” bound set, built as chicago-vicinity-1913) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list agrees with this copy in count (332 records in each). The copy carried here is the primary witness (counts and plates tie exactly (332 records, 15 plates in each); the artists-set copy is carried for consistency across the tied years — both parses were built independently and cross-validated at the coordinator stage).", 'expect': {'total': 332, 'sections': {'Oil Paintings': 263, 'Sculpture': 69}, 'no_lender': 306, 'no_medium': 228, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1914', 'file': 'chicago-artists-1914.json', 'title': 'A Catalogue of the Eighteenth Annual Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1914)', 'venue': 'The Art Institute of Chicago', 'dates': 'February third to March first, nineteen fourteen (February 3 to March 1, 1914)', 'year': 1914, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1914', 'source': 'Title page (cover): A Catalogue of the Eighteenth Annual Exhibition of Works by Chicago Artists; catalogue title page: A Catalogue of the Eighteenth Annual Exhibition of Works by Chicago Artists, February third to March first, nineteen fourteen, under the joint management of the Art Institute and the Municipal Art League of Chicago. Bound volume: Catalogue of an exhibition of works by Chicago artists, Art Institute of Chicago (HathiTrust nyp.33433082172101; NYPL copy, Google-digitized). The volume as scanned binds the annual catalogues for 1912, 1913, 1914, 1915 and 1916; all five are present. A single stray title leaf of the 1897 exhibition (Jan. 26 to Feb. 21, 1897) is bound in at the front of the volume (PDF p. 8), before the 1912 cover; it is a binding stray, not a constituent catalogue of this volume, and no 1897 exhibition is built from it. Copy defects: NYPL library stamps overprint several title and plate leaves; some leaves are scanned with offset text columns; plate leaves for the 1912 catalogue are interleaved with stamped verso leaves.', 'notes': "Records as printed in the catalogue's two sections (paintings, then sculpture). Fields the catalogue does not print (size, buyer, prices) are left empty; the catalogues print no prices — a notice in each catalogue directs enquiries about exhibits for sale to the desk/Secretary. Medium is recorded only where printed in the medium column. A small residue of sculpture records has no medium captured: the medium column on those leaves is stacked and the text layer does not align every medium to its entry; those mediums are left empty rather than guessed. Printed sequence runs 1–384 with one printed anomaly: Lou C. Hankes's “December” is printed with the number 138 in sequence after 132 and before 134 (a misprint for 133); no no. 133 is printed, and a second, genuine no. 138 (Lucie Hartrath, “The street”) occurs later in the sequence. Both stand as printed; the Hankes record carries the flag number_as_printed_duplicate. Beatrix Sherman's nos. 267–268 print the single word “Miniature” in the title position, recorded as the title as printed. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago and Vicinity” bound set, built as chicago-vicinity-1914) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list agrees with this copy in count (384 records in each). The copy carried here is the primary witness (counts and plates tie exactly (384 records, 16 plates in each); the artists-set copy is carried for consistency across the tied years — both parses were built independently and cross-validated at the coordinator stage).", 'expect': {'total': 384, 'sections': {'Paintings': 337, 'Sculpture': 47}, 'no_lender': 345, 'no_medium': 281, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1915', 'file': 'chicago-artists-1915.json', 'title': 'A Catalogue of the Nineteenth Annual Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1915)', 'venue': 'The Art Institute of Chicago', 'dates': 'March two to March thirty-one, nineteen fifteen (March 2 to March 31, 1915)', 'year': 1915, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1915', 'source': 'Title page (cover): A Catalogue of the Nineteenth Annual Exhibition of Works by Chicago Artists; catalogue title page: A Catalogue of the Nineteenth Annual Exhibition of Works by Chicago Artists, March two to March thirty-one, nineteen fifteen, under the joint management of the Art Institute and the Municipal Art League of Chicago. Bound volume: Catalogue of an exhibition of works by Chicago artists, Art Institute of Chicago (HathiTrust nyp.33433082172101; NYPL copy, Google-digitized). The volume as scanned binds the annual catalogues for 1912, 1913, 1914, 1915 and 1916; all five are present. A single stray title leaf of the 1897 exhibition (Jan. 26 to Feb. 21, 1897) is bound in at the front of the volume (PDF p. 8), before the 1912 cover; it is a binding stray, not a constituent catalogue of this volume, and no 1897 exhibition is built from it. Copy defects: NYPL library stamps overprint several title and plate leaves; some leaves are scanned with offset text columns; plate leaves for the 1912 catalogue are interleaved with stamped verso leaves.', 'notes': "Records as printed in the catalogue's two sections (paintings, then sculpture). Fields the catalogue does not print (size, buyer, prices) are left empty; the catalogues print no prices — a notice in each catalogue directs enquiries about exhibits for sale to the desk/Secretary. Medium is recorded only where printed in the medium column. A small residue of sculpture records has no medium captured: the medium column on those leaves is stacked and the text layer does not align every medium to its entry; those mediums are left empty rather than guessed. Printed sequence runs 1–348 plus two fractional numbers printed in the sculpture section: 286½ (A. M. deBauvière) and 291½ (Sidney Bedore), each recorded with its printed fractional number and sub_of set to the parent number. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago and Vicinity” bound set, built as chicago-vicinity-1915) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list agrees with this copy in count (350 records in each). The copy carried here is the primary witness (counts tie at 350; primary carries more plates (16 against 15)).", 'expect': {'total': 350, 'sections': {'Paintings': 285, 'Sculpture': 65}, 'no_lender': 322, 'no_medium': 244, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1916', 'file': 'chicago-artists-1916.json', 'title': 'A Catalogue of the Twentieth Annual Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1916)', 'venue': 'The Art Institute of Chicago', 'dates': 'February eighth to March fifth, nineteen sixteen (February 8 to March 5, 1916)', 'year': 1916, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1916', 'source': 'Title page (cover): A Catalogue of the Twentieth Annual Exhibition of Works by Chicago Artists; catalogue title page: A Catalogue of the Twentieth Annual Exhibition of Works by Chicago Artists, February eighth to March fifth, nineteen sixteen. Bound volume: Catalogue of an exhibition of works by Chicago artists, Art Institute of Chicago (HathiTrust nyp.33433082172101; NYPL copy, Google-digitized). The volume as scanned binds the annual catalogues for 1912, 1913, 1914, 1915 and 1916; all five are present. A single stray title leaf of the 1897 exhibition (Jan. 26 to Feb. 21, 1897) is bound in at the front of the volume (PDF p. 8), before the 1912 cover; it is a binding stray, not a constituent catalogue of this volume, and no 1897 exhibition is built from it. Copy defects: NYPL library stamps overprint several title and plate leaves; some leaves are scanned with offset text columns; plate leaves for the 1912 catalogue are interleaved with stamped verso leaves.', 'notes': "Records as printed in the catalogue's two sections (paintings, then sculpture). Fields the catalogue does not print (size, buyer, prices) are left empty; the catalogues print no prices — a notice in each catalogue directs enquiries about exhibits for sale to the desk/Secretary. Medium is recorded only where printed in the medium column. A small residue of sculpture records has no medium captured: the medium column on those leaves is stacked and the text layer does not align every medium to its entry; those mediums are left empty rather than guessed. Printed sequence runs complete 1–386. The catalogue prints no section heading over the paintings sequence (the list follows the heading “Catalogue”); the section is recorded as Paintings, and the sculpture section is headed “Sculpture” as printed. The 1916 catalogue title page does not print the joint-management line with the Municipal Art League that the 1912–1915 catalogues print. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago and Vicinity” bound set, built as chicago-vicinity-1916) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list agrees with this copy in count (386 records in each). The copy carried here is the primary witness (counts tie at 386; primary carries more plates (17 against 16)).", 'expect': {'total': 386, 'sections': {'Paintings': 321, 'Sculpture': 65}, 'no_lender': 358, 'no_medium': 288, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1918', 'file': 'chicago-artists-1918.json', 'title': 'A Catalogue of the Twenty-Second Annual Exhibition of Works by Artists of Chicago and Vicinity', 'subtitle': 'As printed in the original exhibition catalogue (1918)', 'venue': 'The Art Institute of Chicago', 'dates': 'February Fourteen to March Seventeen, Nineteen Eighteen (February 14 to March 17, 1918)', 'year': 1918, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1918', 'source': 'Title page: "A Catalogue of the Twenty-Second Annual Exhibition of Works by Artists of Chicago and Vicinity. February Fourteen to March Seventeen, Nineteen Eighteen". Bound volume: Catalogue of an exhibition of works by Chicago artists, Art Institute of Chicago (HathiTrust nyp.33433082172093; New York Public Library copy, Google-digitized; PDF 359 pp.). The volume as scanned binds the annual catalogues for 1917, 1918, 1919, 1920 and 1921; all five are present, each with its own title page, and each is built here as its own exhibition. A sibling intake series, "Artists of Chicago and vicinity," covers overlapping years from its own volumes; this volume is built exactly as printed, without deduplication against that series. Copy defects: the printed catalogue itself skips number 313 (Eda Sterchi\'s entries run 312, 314) - a printer\'s numbering skip, not a missing record; verified on the page image. A reader\'s pencil ticks appear beside some headings. The embedded text layer of the scan is noisy OCR; readings were verified against page images (see schema_note).', 'notes': 'Records as printed in a single mixed sequence 1-358 (paintings, works on paper and sculpture together; no section headings). The printed sequence skips 313 (printer\'s skip, verified on the page image). The catalogue prints no prices: "Unless otherwise designated, the works in this catalogue are paintings in oil" (catalogue headnote); prices and further information were to be had from Miss Willard at the desk. Headings, titles and other all-caps printed matter are rendered in ordinary case. Parse method (deviation disclosed): as for 1917 - embedded text layer parse with full heading verification and a random sample of over 30 entries eye-verified against page images. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago and Vicinity” bound set, built as chicago-vicinity-1918) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list agrees with this copy in count (357 records in each). The copy carried here is the primary witness (counts and plates tie exactly (357 records, 16 plates in each); the artists-set copy is carried for consistency across the tied years — both parses were built independently and cross-validated at the coordinator stage).', 'expect': {'total': 357, 'sections': {'': 357}, 'no_lender': 357, 'no_medium': 282, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1919', 'file': 'chicago-artists-1919.json', 'title': 'A Catalogue of the Twenty-Third Annual Exhibition of Works by Artists of Chicago and Vicinity', 'subtitle': 'As printed in the original exhibition catalogue (1919)', 'venue': 'The Art Institute of Chicago', 'dates': 'February Thirteen to March Thirty, Nineteen Hundred Nineteen (February 13 to March 30, 1919)', 'year': 1919, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1919', 'source': 'Title page: "A Catalogue of the Twenty-Third Annual Exhibition of Works by Artists of Chicago and Vicinity. February Thirteen to March Thirty, Nineteen Hundred Nineteen". Bound volume: Catalogue of an exhibition of works by Chicago artists, Art Institute of Chicago (HathiTrust nyp.33433082172093; New York Public Library copy, Google-digitized; PDF 359 pp.). The volume as scanned binds the annual catalogues for 1917, 1918, 1919, 1920 and 1921; all five are present, each with its own title page, and each is built here as its own exhibition. A sibling intake series, "Artists of Chicago and vicinity," covers overlapping years from its own volumes; this volume is built exactly as printed, without deduplication against that series. Copy defects: a reader\'s pencil ticks appear beside many headings (e.g. PDF pp. 210, 215). The embedded text layer of the scan is noisy OCR; readings were verified against page images (see schema_note).', 'notes': 'Records as printed in a single mixed sequence 1-356. The catalogue prints no prices (apply to Miss Willard at her desk). An unnumbered "List of miniature painters of Chicago" printed after no. 356 names artists only; their works were shown in the Chicago Society of Miniature Painters exhibition and are not records of this catalogue. Headings, titles and other all-caps printed matter are rendered in ordinary case. Parse method (deviation disclosed): as for 1917. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago and Vicinity” bound set, built as chicago-vicinity-1919) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list agrees with this copy in count (356 records in each). The copy carried here is the primary witness (counts and plates tie exactly (356 records, 18 plates in each); the artists-set copy is carried for consistency across the tied years — both parses were built independently and cross-validated at the coordinator stage).', 'expect': {'total': 356, 'sections': {'': 356}, 'no_lender': 356, 'no_medium': 289, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1920', 'file': 'chicago-artists-1920.json', 'title': 'A Catalogue of the Twenty-Fourth Annual Exhibition of Works by Artists of Chicago and Vicinity', 'subtitle': 'As printed in the original exhibition catalogue (1920)', 'venue': 'The Art Institute of Chicago', 'dates': 'January Twenty-Nine to March Three, Nineteen Hundred and Twenty (January 29 to March 3, 1920)', 'year': 1920, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1920', 'source': 'Title page: "A Catalogue of the Twenty-Fourth Annual Exhibition of Works by Artists of Chicago and Vicinity / January Twenty-Nine to March Three, Nineteen Hundred and Twenty". Bound volume: Catalogue of an exhibition of works by Chicago artists, Art Institute of Chicago (HathiTrust nyp.33433082172093; New York Public Library copy, Google-digitized; PDF 359 pp.). The volume as scanned binds the annual catalogues for 1917, 1918, 1919, 1920 and 1921; all five are present, each with its own title page, and each is built here as its own exhibition. A sibling intake series, "Artists of Chicago and vicinity," covers overlapping years from its own volumes; this volume is built exactly as printed, without deduplication against that series. Copy defects: none in the catalogue leaves; the embedded text layer of the scan is noisy OCR and readings were verified against page images (see schema_note).', 'notes': 'Records as printed: a main sequence 1-338 followed by a headed Sculpture section continuing the same numbering, 339-384 (section "Sculpture"). No. 374A is a printed sub-item and is carried as its own record with sub_of 374. The catalogue prints no prices (apply to the sales agent at desk in Room 254). An asterisk before an artist\'s name in a heading marks a deceased artist (e.g. "* Anthony Henrie Stuffers"; cf. the heading note for Emil H. Thulin, "Died January Twenty-Fourth Nineteen Twenty"); the asterisk is retained in artist and artist_heading as printed. Headings, titles and other all-caps printed matter are rendered in ordinary case. Parse method (deviation disclosed): as for 1917. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago and Vicinity” bound set, built as chicago-vicinity-1920) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list agrees with this copy in count (385 records in each). The copy carried here is the primary witness (counts and plates tie exactly (385 records, 15 plates in each); the artists-set copy is carried for consistency across the tied years — both parses were built independently and cross-validated at the coordinator stage).', 'expect': {'total': 385, 'sections': {'': 338, 'Sculpture': 47}, 'no_lender': 385, 'no_medium': 328, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-artists-1921', 'file': 'chicago-artists-1921.json', 'title': 'Catalogue of the Twenty-Fifth Annual Exhibition by Artists of Chicago and Vicinity', 'subtitle': 'As printed in the original exhibition catalogue (1921)', 'venue': 'The Art Institute of Chicago', 'dates': 'January 25 to February 28, 1921', 'year': 1921, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1921', 'source': 'Title page: "Catalogue of the Twenty-Fifth Annual Exhibition by Artists of Chicago and Vicinity / The Art Institute of Chicago / January 25 to February 28, 1921". Bound volume: Catalogue of an exhibition of works by Chicago artists, Art Institute of Chicago (HathiTrust nyp.33433082172093; New York Public Library copy, Google-digitized; PDF 359 pp.). The volume as scanned binds the annual catalogues for 1917, 1918, 1919, 1920 and 1921; all five are present, each with its own title page, and each is built here as its own exhibition. A sibling intake series, "Artists of Chicago and vicinity," covers overlapping years from its own volumes; this volume is built exactly as printed, without deduplication against that series. Copy defects: the four sculpture leaves are bound/scanned out of order (PDF pp. 352, 353, 350, 351 carry entries 1-10, 11-19, 20-32, 33-41); the printed sculpture sequence 1-41 is complete and is built in its printed order. The embedded text layer of the scan is noisy OCR; readings were verified against page images (see schema_note).', 'notes': 'Records as printed in two sequences: the main catalogue ("Arranged by the Chicago Society of Artists") 1-349, then a headed Sculpture section restarting at 1-41 (section "Sculpture"; the sculpture numbers are the printed ones and repeat the main sequence numbers by design of the catalogue). The catalogue prints no prices (apply to the sales agent at desk in Room 254). An asterisk before an artist\'s name marks a deceased artist and is retained as printed (e.g. "* Anna Ames Mitchell"). Headings, titles and other all-caps printed matter are rendered in ordinary case. Parse method (deviation disclosed): as for 1917.', 'expect': {'total': 390, 'sections': {'': 349, 'Sculpture': 41}, 'no_lender': 390, 'no_medium': 316, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-vicinity-1899', 'file': 'chicago-vicinity-1899.json', 'title': 'Catalogue of an Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1899)', 'venue': 'The Art Institute of Chicago', 'dates': 'February 28 to March 19, 1899', 'year': 1899, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1899', 'source': "Title page (eye-verified from the page image): « THE ART INSTITUTE OF CHICAGO — CATALOGUE OF AN EXHIBITION OF WORKS BY CHICAGO ARTISTS — FEBRUARY 28 TO MARCH 19 1899 — PRINTED FOR THE ART INSTITUTE, CHICAGO, 1899 ». Scan: HathiTrust / University of Chicago copy (hdl.handle.net/2027/chi.43324305), Google-digitized, bound volume 'Artists of Chicago and vicinity: annual exhibition', 589 PDF pages for the 1899–1909 volume; this catalogue is one of ten annuals bound in it (1899, 1900, 1901, 1902, 1904, 1905, 1906, 1907, 1908, 1909 — the 1903 annual is ABSENT from the volume). Copy defects: the scan's embedded text layer is noisy OCR and is wholly empty for the 1907 catalogue's first entry leaf (PDF p. 402, printed p. 11), whose entries 1–15 were eye-transcribed from the page image; library stamp/plate-list leaves and blank versos occur throughout; perforated library stamps overlay some title pages.", 'notes': "Single numbered sequence in one alphabetical artist order (section is empty except where the catalogue itself divides: the 1902 Society of Milwaukee Artists appendix and the 1906 memorial exhibitions). The catalogue headnote prints 'All works not otherwise designated are oil paintings' — medium is recorded only where the catalogue prints one against the entry; the unmarked default is NOT written into the medium field. Prices printed against works are the catalogue's asking prices (the catalogue directs buyers to Miss Willard at the desk; payments to the Secretary of the Art Institute) and are recorded in offer_price exactly as printed; sale_price is unprinted throughout. Lettered sub-items of a numbered group (cases of miniatures) carry their printed letter as no with sub_of set to the parent number. Records were parsed from the scan's text layer under the documented deviation regime (Salons II findings §5): the page image arbitrated every reconciliation anomaly, the absorbed-heading and number-verification passes, and a 30+-record sample re-read; residual uncertain readings carry flags. See BUILD-REPORT.md in the work dir. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago” bound set, built as chicago-artists-1899) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list was built independently and stands at 227 records against this copy’s 228. The copy carried here is the primary witness (more complete copy (228 records against 227)).", 'expect': {'total': 228, 'sections': {'': 228}, 'no_lender': 224, 'no_medium': 153, 'no_title': 1, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-vicinity-1900', 'file': 'chicago-vicinity-1900.json', 'title': 'Catalogue of an Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1900)', 'venue': 'The Art Institute of Chicago', 'dates': 'February 27 to March 16, 1900', 'year': 1900, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1900', 'source': "Title page (eye-verified from the page image): « THE ART INSTITUTE OF CHICAGO — CATALOGUE OF AN EXHIBITION OF WORKS BY CHICAGO ARTISTS — UNDER THE JOINT MANAGEMENT OF THE ART INSTITUTE AND THE ART ASSOCIATION OF CHICAGO — FEBRUARY 27 TO MARCH 16 1900 — PRINTED FOR THE ART INSTITUTE, CHICAGO, 1900 ». Scan: HathiTrust / University of Chicago copy (hdl.handle.net/2027/chi.43324305), Google-digitized, bound volume 'Artists of Chicago and vicinity: annual exhibition', 589 PDF pages for the 1899–1909 volume; this catalogue is one of ten annuals bound in it (1899, 1900, 1901, 1902, 1904, 1905, 1906, 1907, 1908, 1909 — the 1903 annual is ABSENT from the volume). Copy defects: the scan's embedded text layer is noisy OCR and is wholly empty for the 1907 catalogue's first entry leaf (PDF p. 402, printed p. 11), whose entries 1–15 were eye-transcribed from the page image; library stamp/plate-list leaves and blank versos occur throughout; perforated library stamps overlay some title pages.", 'notes': "Single numbered sequence in one alphabetical artist order (section is empty except where the catalogue itself divides: the 1902 Society of Milwaukee Artists appendix and the 1906 memorial exhibitions). The catalogue headnote prints 'All works not otherwise designated are oil paintings' — medium is recorded only where the catalogue prints one against the entry; the unmarked default is NOT written into the medium field. Prices printed against works are the catalogue's asking prices (the catalogue directs buyers to Miss Willard at the desk; payments to the Secretary of the Art Institute) and are recorded in offer_price exactly as printed; sale_price is unprinted throughout. Lettered sub-items of a numbered group (cases of miniatures) carry their printed letter as no with sub_of set to the parent number. Records were parsed from the scan's text layer under the documented deviation regime (Salons II findings §5): the page image arbitrated every reconciliation anomaly, the absorbed-heading and number-verification passes, and a 30+-record sample re-read; residual uncertain readings carry flags. See BUILD-REPORT.md in the work dir. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago” bound set, built as chicago-artists-1900) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list was built independently and stands at 277 records against this copy’s 278. The copy carried here is the primary witness (more complete copy (278 records against 277)).", 'expect': {'total': 278, 'sections': {'': 278}, 'no_lender': 276, 'no_medium': 180, 'no_title': 2, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-vicinity-1905', 'file': 'chicago-vicinity-1905.json', 'title': 'Catalogue of an Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1905)', 'venue': 'The Art Institute of Chicago', 'dates': 'January 31 to February 26, 1905', 'year': 1905, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1905', 'source': "Title page (eye-verified from the page image): « THE ART INSTITUTE OF CHICAGO — CATALOGUE OF AN EXHIBITION OF WORKS BY CHICAGO ARTISTS — UNDER THE JOINT MANAGEMENT OF THE ART INSTITUTE AND THE MUNICIPAL ART LEAGUE OF CHICAGO — JANUARY 31 TO FEBRUARY 26 1905 — PRINTED FOR THE ART INSTITUTE, CHICAGO, 1905 ». Scan: HathiTrust / University of Chicago copy (hdl.handle.net/2027/chi.43324305), Google-digitized, bound volume 'Artists of Chicago and vicinity: annual exhibition', 589 PDF pages for the 1899–1909 volume; this catalogue is one of ten annuals bound in it (1899, 1900, 1901, 1902, 1904, 1905, 1906, 1907, 1908, 1909 — the 1903 annual is ABSENT from the volume). Copy defects: the scan's embedded text layer is noisy OCR and is wholly empty for the 1907 catalogue's first entry leaf (PDF p. 402, printed p. 11), whose entries 1–15 were eye-transcribed from the page image; library stamp/plate-list leaves and blank versos occur throughout; perforated library stamps overlay some title pages.", 'notes': "Single numbered sequence in one alphabetical artist order (section is empty except where the catalogue itself divides: the 1902 Society of Milwaukee Artists appendix and the 1906 memorial exhibitions). The catalogue headnote prints 'All works not otherwise designated are oil paintings' — medium is recorded only where the catalogue prints one against the entry; the unmarked default is NOT written into the medium field. Prices printed against works are the catalogue's asking prices (the catalogue directs buyers to Miss Willard at the desk; payments to the Secretary of the Art Institute) and are recorded in offer_price exactly as printed; sale_price is unprinted throughout. Lettered sub-items of a numbered group (cases of miniatures) carry their printed letter as no with sub_of set to the parent number. Records were parsed from the scan's text layer under the documented deviation regime (Salons II findings §5): the page image arbitrated every reconciliation anomaly, the absorbed-heading and number-verification passes, and a 30+-record sample re-read; residual uncertain readings carry flags. See BUILD-REPORT.md in the work dir.", 'expect': {'total': 292, 'sections': {'': 292}, 'no_lender': 278, 'no_medium': 226, 'no_title': 4, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-vicinity-1910', 'file': 'chicago-vicinity-1910.json', 'title': 'Catalogue of an Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1910)', 'venue': 'The Art Institute of Chicago, Lake Front, opposite Adams Street, Chicago', 'dates': 'January 4 to January 30, 1910', 'year': 1910, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1910', 'source': "Bound volume 'Artists of Chicago and vicinity' (1910–1912), University of Chicago Library copy, Google-digitized via HathiTrust (hdl.handle.net/2027/chi.43143895), PDF pp. 8–87", 'notes': "Records transcribed as printed in the catalogue: artist headings verbatim (1910 headings include the artist's address as printed); titles as printed; mediums as printed where the catalogue designates them (unmarked paintings are oil per the catalogue's own headnote); lenders verbatim without the 'Lent by'/'Loaned by' prefix. No prices are printed in these catalogues; works for sale were handled through the Institute's desk, so buyer, offer_price and sale_price are empty throughout. Single numbered sequence, nos. 1–321; no sections. Headnote as printed: 'All works not otherwise designated are oil paintings.' Printed numbering: no. 217 is not used, and no. 219 is printed twice (John G. Prasuhn, Portrait bust; Wm. G. Purvis, Afternoon). 321 records. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago” bound set, built as chicago-artists-1910) is a duplicate witness of the same exhibition, not a separate showing. its catalogue list agrees with this copy in count (321 records in each). The copy carried here is the primary witness (counts tie at 321; primary carries more plates (13 against 12)).", 'expect': {'total': 321, 'sections': {'': 321}, 'no_lender': 308, 'no_medium': 232, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-vicinity-1917', 'file': 'chicago-vicinity-1917.json', 'title': 'Twenty-First Annual Exhibition of Works by Chicago Artists', 'subtitle': 'As printed in the original exhibition catalogue (1917)', 'venue': 'The Art Institute of Chicago', 'dates': 'February 1 to March 4, 1917', 'year': 1917, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1917', 'source': "Catalogue as printed in '1917 - 1920.pdf'. Bound volume of the 1917–1920 annuals (University of Chicago copy, HathiTrust chi.23983797), Google-digitized; embedded text layer used as parse aid with page-image verification.", 'notes': "Records as printed: artist heading (with the artist's address as printed, 1917–1920), title, medium where printed separately, lender, and price as printed (offer_price; the early catalogues head their lists with a note that the paintings in the exhibition which are for sale have prices given opposite their titles). Buyer and sale_price are not printed in these catalogues and are left empty. Headings and titles are printed in capitals or small caps and are rendered in ordinary case. This annual was digitised twice, in two bound sets of the Art Institute of Chicago annuals; the second copy (the “Artists of Chicago” bound set, built as chicago-artists-1917) is a duplicate witness of the same exhibition, not a separate showing. The vicinity copy is complete at 405 records; the artists-set copy lacks one leaf (entries 214–230), leaving it at 388. The copy carried here is the primary witness (more complete copy (405 records against 388)).", 'expect': {'total': 405, 'sections': {'': 338, 'Sculpture': 67}, 'no_lender': 371, 'no_medium': 311, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-vicinity-1925', 'file': 'chicago-vicinity-1925.json', 'title': 'Twenty-Ninth Annual Exhibition by Artists of Chicago and Vicinity', 'subtitle': 'As printed in the original exhibition catalogue (1925)', 'venue': 'The Art Institute of Chicago', 'dates': 'January 30 to March 10, 1925', 'year': 1925, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1925', 'source': "Catalogue as printed in '1925.pdf'. University of Illinois copy (HathiTrust uiug.30112064212019), Google-digitized; embedded text layer used as parse aid with page-image verification.", 'notes': "Records as printed: artist heading (with the artist's address as printed, 1917–1920), title, medium where printed separately, lender, and price as printed (offer_price; the early catalogues head their lists with a note that the paintings in the exhibition which are for sale have prices given opposite their titles). Buyer and sale_price are not printed in these catalogues and are left empty. Headings and titles are printed in capitals or small caps and are rendered in ordinary case.", 'expect': {'total': 230, 'sections': {'Paintings': 205, 'Sculpture': 25}, 'no_lender': 230, 'no_medium': 185, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-vicinity-1939', 'file': 'chicago-vicinity-1939.json', 'title': 'Forty-Third Annual Exhibition by Artists of Chicago and Vicinity', 'subtitle': 'As printed in the original exhibition catalogue (1939)', 'venue': 'The Art Institute of Chicago', 'dates': 'February 9 to March 12, 1939', 'year': 1939, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1939', 'source': "Catalogue as printed in '1939.pdf'. University of California, Santa Cruz copy (HathiTrust uc1.32106020698871), Google-digitized; embedded text layer used as parse aid with page-image verification.", 'notes': "Records as printed: artist heading (with the artist's address as printed, 1917–1920), title, medium where printed separately, lender, and price as printed (offer_price; the early catalogues head their lists with a note that the paintings in the exhibition which are for sale have prices given opposite their titles). Buyer and sale_price are not printed in these catalogues and are left empty. Headings and titles are printed in capitals or small caps and are rendered in ordinary case.", 'expect': {'total': 258, 'sections': {'Paintings': 232, 'Sculpture': 26}, 'no_lender': 251, 'no_medium': 258, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-vicinity-1960', 'file': 'chicago-vicinity-1960.json', 'title': 'Sixty-Third Annual Exhibition by Artists of Chicago and Vicinity', 'subtitle': 'As printed in the original exhibition catalogue (1960)', 'venue': 'The Art Institute of Chicago', 'dates': 'June 8 to August 14, 1960', 'year': 1960, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1960', 'source': "Catalogue as printed in '1960.pdf'. University of California, Santa Cruz copy (HathiTrust uc1.32106020698889), Google-digitized; embedded text layer used as parse aid with page-image verification.", 'notes': "Records as printed: artist heading (with the artist's address as printed, 1917–1920), title, medium where printed separately, lender, and price as printed (offer_price; the early catalogues head their lists with a note that the paintings in the exhibition which are for sale have prices given opposite their titles). Buyer and sale_price are not printed in these catalogues and are left empty. Headings and titles are printed in capitals or small caps and are rendered in ordinary case.", 'expect': {'total': 108, 'sections': {'': 108}, 'no_lender': 106, 'no_medium': 14, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-vicinity-1961', 'file': 'chicago-vicinity-1961.json', 'title': 'Sixty-Fourth Annual Exhibition by Artists of Chicago and Vicinity', 'subtitle': 'As printed in the original exhibition catalogue (1961)', 'venue': 'The Art Institute of Chicago', 'dates': 'March 31 to May 28, 1961', 'year': 1961, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1961', 'source': "Catalogue as printed in '1961.pdf'. University of California, Santa Cruz copy (HathiTrust uc1.32106020698897), Google-digitized. This copy carries extensive manuscript annotations in ink by a previous owner (names and prices written against entries); the annotations are not printed matter and were not transcribed.", 'notes': "Records as printed: artist heading (with the artist's address as printed, 1917–1920), title, medium where printed separately, lender, and price as printed (offer_price; the early catalogues head their lists with a note that the paintings in the exhibition which are for sale have prices given opposite their titles). Buyer and sale_price are not printed in these catalogues and are left empty. Headings and titles are printed in capitals or small caps and are rendered in ordinary case.", 'expect': {'total': 152, 'sections': {'': 152}, 'no_lender': 149, 'no_medium': 17, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-vicinity-1964', 'file': 'chicago-vicinity-1964.json', 'title': 'Sixty-Seventh Annual Exhibition by Artists of Chicago and Vicinity', 'subtitle': 'As printed in the original exhibition catalogue (1964)', 'venue': 'The Art Institute of Chicago', 'dates': 'May 1 to May 31, 1964', 'year': 1964, 'organiser': 'Art Institute of Chicago', 'label': 'Chicago Artists 1964', 'source': "Catalogue as printed in '1964.pdf'. University of California, Santa Cruz copy (HathiTrust uc1.32106020698905), Google-digitized; embedded text layer used as parse aid with page-image verification.", 'notes': "Records as printed: artist heading (with the artist's address as printed, 1917–1920), title, medium where printed separately, lender, and price as printed (offer_price; the early catalogues head their lists with a note that the paintings in the exhibition which are for sale have prices given opposite their titles). Buyer and sale_price are not printed in these catalogues and are left empty. Headings and titles are printed in capitals or small caps and are rendered in ordinary case.", 'expect': {'total': 74, 'sections': {'': 74}, 'no_lender': 72, 'no_medium': 7, 'no_title': 0, 'no_artist': 0}, 'series': 'Annual Exhibition of Works by Chicago Artists · Chicago'},
    {'id': 'chicago-western-artists-1909', 'file': 'chicago-western-artists-1909.json', 'title': 'Catalogue of the Thirteenth Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1909)', 'venue': 'Art Institute of Chicago', 'dates': 'January 5-24, 1909', 'year': 1909, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Chicago 1909', 'source': "Bound volume of Society of Western Artists annual exhibition catalogues; HathiTrust scan (Columbia University, Avery Library copy; digitized by Google; the Avery Library stamp on the volume reads '1-5.13-16 18'). Received as the single PDF file 'Catalogue.pdf' (329 pp.). The annuals present are the 1st-5th, 13th, 14th, 15th (two catalogues), 16th and 18th; the 6th-12th and 17th annuals are NOT in this volume. Entry list: PDF pp. 146-161 of the bound volume.", 'notes': "Records as printed in the catalogue, permanently: catalogue numbers (including printed anomalies, flagged in record notes), artist headings with addresses as printed, titles, mediums and lenders as printed. The scan's embedded text layer was used as the parse aid (the regime sanctioned by the Exhibitions 5 SPEC for VM contention); every doubtful reading, absorbed heading and sequence break was arbitrated against the rendered page image. 'artist' is derived from the printed heading (inverted form; natural order in the 18th annual) and never replaces it. No sizes are printed in these catalogues, so 'size' is empty throughout; no buyers or prices are printed, so 'buyer', 'offer_price' and 'sale_price' are empty throughout (works were offered for sale by the artists - see apparatus). This Chicago showing was digitised twice, in two bound volumes of Society of Western Artists annuals; the second copy (built as western-artists-1909, with city-neutral slugs) is a duplicate witness of the same showing, not a separate one. Its catalogue list was built independently and agrees with this copy in count (182 records, 0 plates in each). The copy carried here is the primary witness (counts and plates tie exactly (182 records, 0 plates in each); the venue-specific slug is carried, per the build’s slug-regularisation recommendation (FINDINGS §9)).", 'expect': {'total': 182, 'sections': {'': 182}, 'no_lender': 182, 'no_medium': 182, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'chicago-western-artists-1910', 'file': 'chicago-western-artists-1910.json', 'title': 'Catalogue of the Fourteenth Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1910)', 'venue': 'Art Institute of Chicago', 'dates': 'February 8-27, 1910', 'year': 1910, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Chicago 1910', 'source': "Bound volume of Society of Western Artists annual exhibition catalogues; HathiTrust scan (Columbia University, Avery Library copy; digitized by Google; the Avery Library stamp on the volume reads '1-5.13-16 18'). Received as the single PDF file 'Catalogue.pdf' (329 pp.). The annuals present are the 1st-5th, 13th, 14th, 15th (two catalogues), 16th and 18th; the 6th-12th and 17th annuals are NOT in this volume. Entry list: PDF pp. 192-207 of the bound volume; plate leaves PDF pp. 176-191.", 'notes': "Records as printed in the catalogue, permanently: catalogue numbers (including printed anomalies, flagged in record notes), artist headings with addresses as printed, titles, mediums and lenders as printed. The scan's embedded text layer was used as the parse aid (the regime sanctioned by the Exhibitions 5 SPEC for VM contention); every doubtful reading, absorbed heading and sequence break was arbitrated against the rendered page image. 'artist' is derived from the printed heading (inverted form; natural order in the 18th annual) and never replaces it. No sizes are printed in these catalogues, so 'size' is empty throughout; no buyers or prices are printed, so 'buyer', 'offer_price' and 'sale_price' are empty throughout (works were offered for sale by the artists - see apparatus). This Chicago showing was digitised twice, in two bound volumes of Society of Western Artists annuals; the second copy (built as western-artists-1910, with city-neutral slugs) is a duplicate witness of the same showing, not a separate one. Its catalogue list was built independently and agrees with this copy in count (202 records, 22 plates in each). The copy carried here is the primary witness (counts and plates tie exactly (202 records, 22 plates in each); the venue-specific slug is carried, per the build’s slug-regularisation recommendation (FINDINGS §9)).", 'expect': {'total': 202, 'sections': {'': 170, 'Sculpture': 32}, 'no_lender': 200, 'no_medium': 162, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'chicago-western-artists-1911', 'file': 'chicago-western-artists-1911.json', 'title': 'Catalogue of the Fifteenth Annual Exhibition of the Society of Western Artists (Illustrated Edition)', 'subtitle': 'As printed in the original exhibition catalogue (1911)', 'venue': 'Art Institute of Chicago', 'dates': 'April 4-30, 1911', 'year': 1911, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Chicago 1911', 'source': "Bound volume of Society of Western Artists annual exhibition catalogues; HathiTrust scan (Columbia University, Avery Library copy; digitized by Google; the Avery Library stamp on the volume reads '1-5.13-16 18'). Received as the single PDF file 'Catalogue.pdf' (329 pp.). The annuals present are the 1st-5th, 13th, 14th, 15th (two catalogues), 16th and 18th; the 6th-12th and 17th annuals are NOT in this volume. Entry list: PDF pp. 258-276 of the bound volume; plate leaves PDF pp. 246-255.", 'notes': "Records as printed in the catalogue, permanently: catalogue numbers (including printed anomalies, flagged in record notes), artist headings with addresses as printed, titles, mediums and lenders as printed. The scan's embedded text layer was used as the parse aid (the regime sanctioned by the Exhibitions 5 SPEC for VM contention); every doubtful reading, absorbed heading and sequence break was arbitrated against the rendered page image. 'artist' is derived from the printed heading (inverted form; natural order in the 18th annual) and never replaces it. No sizes are printed in these catalogues, so 'size' is empty throughout; no buyers or prices are printed, so 'buyer', 'offer_price' and 'sale_price' are empty throughout (works were offered for sale by the artists - see apparatus). This Chicago showing was digitised twice, in two bound volumes of Society of Western Artists annuals; the second copy (built as western-artists-1911, with city-neutral slugs) is a duplicate witness of the same showing, not a separate one. Its catalogue list was built independently and agrees with this copy in count (233 records, 14 plates in each). The copy carried here is the primary witness (counts and plates tie exactly (233 records, 14 plates in each); the venue-specific slug is carried, per the build’s slug-regularisation recommendation (FINDINGS §9)).", 'expect': {'total': 233, 'sections': {'': 233}, 'no_lender': 233, 'no_medium': 144, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'cincinnati-western-artists-1897-first', 'file': 'cincinnati-western-artists-1897-first.json', 'title': 'Catalogue of the First Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1897)', 'venue': 'Art Museum', 'dates': 'February 7-28, 1897', 'year': 1897, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Cincinnati 1897', 'source': "Bound volume of Society of Western Artists annual exhibition catalogues; HathiTrust scan (Columbia University, Avery Library copy; digitized by Google; the Avery Library stamp on the volume reads '1-5.13-16 18'). Received as the single PDF file 'Catalogue.pdf' (329 pp.). The annuals present are the 1st-5th, 13th, 14th, 15th (two catalogues), 16th and 18th; the 6th-12th and 17th annuals are NOT in this volume. Entry list: PDF pp. 20-37 of the bound volume.", 'notes': "Records as printed in the catalogue, permanently: catalogue numbers (including printed anomalies, flagged in record notes), artist headings with addresses as printed, titles, mediums and lenders as printed. The scan's embedded text layer was used as the parse aid (the regime sanctioned by the Exhibitions 5 SPEC for VM contention); every doubtful reading, absorbed heading and sequence break was arbitrated against the rendered page image. 'artist' is derived from the printed heading (inverted form; natural order in the 18th annual) and never replaces it. No sizes are printed in these catalogues, so 'size' is empty throughout; no buyers or prices are printed, so 'buyer', 'offer_price' and 'sale_price' are empty throughout (works were offered for sale by the artists - see apparatus).", 'expect': {'total': 262, 'sections': {'': 226, 'Sculpture': 20, 'Pottery': 16}, 'no_lender': 262, 'no_medium': 192, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'cincinnati-western-artists-1897-second', 'file': 'cincinnati-western-artists-1897-second.json', 'title': 'Catalogue of the Second Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1897)', 'venue': 'Art Museum', 'dates': 'October 17-November 8, 1897', 'year': 1897, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Cincinnati 1897', 'source': "Bound volume of Society of Western Artists annual exhibition catalogues; HathiTrust scan (Columbia University, Avery Library copy; digitized by Google; the Avery Library stamp on the volume reads '1-5.13-16 18'). Received as the single PDF file 'Catalogue.pdf' (329 pp.). The annuals present are the 1st-5th, 13th, 14th, 15th (two catalogues), 16th and 18th; the 6th-12th and 17th annuals are NOT in this volume. Entry list: PDF pp. 52-60 of the bound volume.", 'notes': "Records as printed in the catalogue, permanently: catalogue numbers (including printed anomalies, flagged in record notes), artist headings with addresses as printed, titles, mediums and lenders as printed. The scan's embedded text layer was used as the parse aid (the regime sanctioned by the Exhibitions 5 SPEC for VM contention); every doubtful reading, absorbed heading and sequence break was arbitrated against the rendered page image. 'artist' is derived from the printed heading (inverted form; natural order in the 18th annual) and never replaces it. No sizes are printed in these catalogues, so 'size' is empty throughout; no buyers or prices are printed, so 'buyer', 'offer_price' and 'sale_price' are empty throughout (works were offered for sale by the artists - see apparatus).", 'expect': {'total': 145, 'sections': {'': 1, 'Pictures': 132, 'Sculpture and Other Work': 12}, 'no_lender': 143, 'no_medium': 115, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'cincinnati-western-artists-1898-99', 'file': 'cincinnati-western-artists-1898-99.json', 'title': 'Catalogue of the Third Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1898)', 'venue': 'Art Museum', 'dates': 'December 24, 1898-January 15, 1899', 'year': 1898, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Cincinnati 1898', 'source': "Bound volume of Society of Western Artists annual exhibition catalogues; HathiTrust scan (Columbia University, Avery Library copy; digitized by Google; the Avery Library stamp on the volume reads '1-5.13-16 18'). Received as the single PDF file 'Catalogue.pdf' (329 pp.). The annuals present are the 1st-5th, 13th, 14th, 15th (two catalogues), 16th and 18th; the 6th-12th and 17th annuals are NOT in this volume. Entry list: PDF pp. 74-86 of the bound volume.", 'notes': "Records as printed in the catalogue, permanently: catalogue numbers (including printed anomalies, flagged in record notes), artist headings with addresses as printed, titles, mediums and lenders as printed. The scan's embedded text layer was used as the parse aid (the regime sanctioned by the Exhibitions 5 SPEC for VM contention); every doubtful reading, absorbed heading and sequence break was arbitrated against the rendered page image. 'artist' is derived from the printed heading (inverted form; natural order in the 18th annual) and never replaces it. No sizes are printed in these catalogues, so 'size' is empty throughout; no buyers or prices are printed, so 'buyer', 'offer_price' and 'sale_price' are empty throughout (works were offered for sale by the artists - see apparatus).", 'expect': {'total': 186, 'sections': {'': 163, 'Sculpture': 13, 'Rookwood Pottery': 10}, 'no_lender': 185, 'no_medium': 142, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'cincinnati-western-artists-1900', 'file': 'cincinnati-western-artists-1900.json', 'title': 'Catalogue of the Fourth Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1900)', 'venue': 'Art Museum', 'dates': 'January 28-February 18, 1900', 'year': 1900, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Cincinnati 1900', 'source': "Bound volume of Society of Western Artists annual exhibition catalogues; HathiTrust scan (Columbia University, Avery Library copy; digitized by Google; the Avery Library stamp on the volume reads '1-5.13-16 18'). Received as the single PDF file 'Catalogue.pdf' (329 pp.). The annuals present are the 1st-5th, 13th, 14th, 15th (two catalogues), 16th and 18th; the 6th-12th and 17th annuals are NOT in this volume. Entry list: PDF pp. 102-108 of the bound volume.", 'notes': "Records as printed in the catalogue, permanently: catalogue numbers (including printed anomalies, flagged in record notes), artist headings with addresses as printed, titles, mediums and lenders as printed. The scan's embedded text layer was used as the parse aid (the regime sanctioned by the Exhibitions 5 SPEC for VM contention); every doubtful reading, absorbed heading and sequence break was arbitrated against the rendered page image. 'artist' is derived from the printed heading (inverted form; natural order in the 18th annual) and never replaces it. No sizes are printed in these catalogues, so 'size' is empty throughout; no buyers or prices are printed, so 'buyer', 'offer_price' and 'sale_price' are empty throughout (works were offered for sale by the artists - see apparatus).", 'expect': {'total': 102, 'sections': {'': 102}, 'no_lender': 102, 'no_medium': 85, 'no_title': 3, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'cincinnati-western-artists-1900-01', 'file': 'cincinnati-western-artists-1900-01.json', 'title': 'Catalogue of the Fifth Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1900)', 'venue': 'Art Museum', 'dates': 'December 8, 1900-January 1, 1901', 'year': 1900, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Cincinnati 1900', 'source': "Bound volume of Society of Western Artists annual exhibition catalogues; HathiTrust scan (Columbia University, Avery Library copy; digitized by Google; the Avery Library stamp on the volume reads '1-5.13-16 18'). Received as the single PDF file 'Catalogue.pdf' (329 pp.). The annuals present are the 1st-5th, 13th, 14th, 15th (two catalogues), 16th and 18th; the 6th-12th and 17th annuals are NOT in this volume. Entry list: PDF pp. 126-132 of the bound volume.", 'notes': "Records as printed in the catalogue, permanently: catalogue numbers (including printed anomalies, flagged in record notes), artist headings with addresses as printed, titles, mediums and lenders as printed. The scan's embedded text layer was used as the parse aid (the regime sanctioned by the Exhibitions 5 SPEC for VM contention); every doubtful reading, absorbed heading and sequence break was arbitrated against the rendered page image. 'artist' is derived from the printed heading (inverted form; natural order in the 18th annual) and never replaces it. No sizes are printed in these catalogues, so 'size' is empty throughout; no buyers or prices are printed, so 'buyer', 'offer_price' and 'sale_price' are empty throughout (works were offered for sale by the artists - see apparatus).", 'expect': {'total': 104, 'sections': {'': 104}, 'no_lender': 104, 'no_medium': 95, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'cincinnati-western-artists-1911', 'file': 'cincinnati-western-artists-1911.json', 'title': 'Catalogue of the Sixteenth Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1911)', 'venue': 'Art Museum: Eden Park', 'dates': 'December 2-24, 1911', 'year': 1911, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Cincinnati 1911', 'source': "Bound volume of Society of Western Artists annual exhibition catalogues; HathiTrust scan (Columbia University, Avery Library copy; digitized by Google; the Avery Library stamp on the volume reads '1-5.13-16 18'). Received as the single PDF file 'Catalogue.pdf' (329 pp.). The annuals present are the 1st-5th, 13th, 14th, 15th (two catalogues), 16th and 18th; the 6th-12th and 17th annuals are NOT in this volume. Entry list: PDF pp. 288-302 of the bound volume.", 'notes': "Records as printed in the catalogue, permanently: catalogue numbers (including printed anomalies, flagged in record notes), artist headings with addresses as printed, titles, mediums and lenders as printed. The scan's embedded text layer was used as the parse aid (the regime sanctioned by the Exhibitions 5 SPEC for VM contention); every doubtful reading, absorbed heading and sequence break was arbitrated against the rendered page image. 'artist' is derived from the printed heading (inverted form; natural order in the 18th annual) and never replaces it. No sizes are printed in these catalogues, so 'size' is empty throughout; no buyers or prices are printed, so 'buyer', 'offer_price' and 'sale_price' are empty throughout (works were offered for sale by the artists - see apparatus).", 'expect': {'total': 214, 'sections': {'': 172, 'Rookwood Pottery': 42}, 'no_lender': 214, 'no_medium': 163, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'cincinnati-western-artists-1913', 'file': 'cincinnati-western-artists-1913.json', 'title': 'Catalogue of the Eighteenth Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1913)', 'venue': 'Art Museum: Eden Park', 'dates': 'November 30-December 24, 1913', 'year': 1913, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Cincinnati 1913', 'source': "Bound volume of Society of Western Artists annual exhibition catalogues; HathiTrust scan (Columbia University, Avery Library copy; digitized by Google; the Avery Library stamp on the volume reads '1-5.13-16 18'). Received as the single PDF file 'Catalogue.pdf' (329 pp.). The annuals present are the 1st-5th, 13th, 14th, 15th (two catalogues), 16th and 18th; the 6th-12th and 17th annuals are NOT in this volume. Entry list: PDF pp. 314-321 of the bound volume.", 'notes': "Records as printed in the catalogue, permanently: catalogue numbers (including printed anomalies, flagged in record notes), artist headings with addresses as printed, titles, mediums and lenders as printed. The scan's embedded text layer was used as the parse aid (the regime sanctioned by the Exhibitions 5 SPEC for VM contention); every doubtful reading, absorbed heading and sequence break was arbitrated against the rendered page image. 'artist' is derived from the printed heading (inverted form; natural order in the 18th annual) and never replaces it. No sizes are printed in these catalogues, so 'size' is empty throughout; no buyers or prices are printed, so 'buyer', 'offer_price' and 'sale_price' are empty throughout (works were offered for sale by the artists - see apparatus).", 'expect': {'total': 109, 'sections': {'': 109}, 'no_lender': 109, 'no_medium': 109, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'detroit-scarab-1915', 'file': 'detroit-scarab-1915.json', 'title': "The Scarab Club's Annual Exhibition of Pictures by Michigan Artists", 'subtitle': 'As printed in the original exhibition catalogue (1915)', 'venue': 'Detroit Museum of Art', 'dates': 'December 1st–20th, 1915', 'year': 1915, 'organiser': 'Scarab Club', 'label': 'Scarab Club, Detroit 1915', 'source': "Title page as printed: THE SCARAB CLUB'S ANNUAL EXHIBITION OF PICTURES BY MICHIGAN ARTISTS — DETROIT MUSEUM OF ART — DEC. 1ST-20TH 1915 (cover title page, PDF p. 2). Bound in the NYPL copy (HathiTrust nyp.33433100859408, Google-digitised, public domain) of 'The Scarab Club's annual exhibition of pictures by Michigan artists', which binds the annuals for 1915–1922 and 1924–1928 in one volume (253 PDF pages). No catalogue for 1923 is present in the bound volume: the sequence runs from December 1922 directly to February 1924, and no 1923 title page or catalogue appears anywhere in the scan (the only '1923' in the 1924 catalogue is the Marvin Preston Prize eligibility date, 'made since January first, 1923'). Copy defects: NYPL stamps and manuscript shelf-marks on several title pages; some leaves lightly skewed; printed page folios occasionally resemble catalogue numbers and were excluded by position checks.", 'notes': "Single numbered sequence 1–242 as printed (no section division). Works marked with an asterisk in the catalogue carry the note 'Marked with an asterisk as printed.'; the catalogue nowhere defines the asterisk in the matter scanned. Medium and size are not printed in this catalogue and are left empty; lender is printed only exceptionally (inline '(Loaned by …)' lines are recorded in the note/lender as printed). Twenty-two plates from the printed List of Illustrations are attached to their records. Advertisements (28 records) were extracted from the advertising gathering bound with this catalogue only.", 'expect': {'total': 242, 'sections': {'': 242}, 'no_lender': 242, 'no_medium': 242, 'no_title': 0, 'no_artist': 0}},
    {'id': 'detroit-scarab-1916', 'file': 'detroit-scarab-1916.json', 'title': 'Catalogue of Scarab Club Annual Exhibition for Michigan Artists', 'subtitle': 'As printed in the original exhibition catalogue (1916)', 'venue': 'Detroit Museum of Art', 'dates': 'December, 1916', 'year': 1916, 'organiser': 'Scarab Club', 'label': 'Scarab Club, Detroit 1916', 'source': "Title page as printed: CATALOGUE OF SCARAB CLUB ANNUAL EXHIBITION FOR MICHIGAN ARTISTS — DETROIT MUSEUM OF ART — DECEMBER, 1916 (PDF p. 72). Bound in the NYPL copy (HathiTrust nyp.33433100859408, Google-digitised, public domain) of 'The Scarab Club's annual exhibition of pictures by Michigan artists', which binds the annuals for 1915–1922 and 1924–1928 in one volume (253 PDF pages). No catalogue for 1923 is present in the bound volume: the sequence runs from December 1922 directly to February 1924, and no 1923 title page or catalogue appears anywhere in the scan (the only '1923' in the 1924 catalogue is the Marvin Preston Prize eligibility date, 'made since January first, 1923'). Copy defects: NYPL stamps and manuscript shelf-marks on several title pages; some leaves lightly skewed; printed page folios occasionally resemble catalogue numbers and were excluded by position checks.", 'notes': 'Single numbered sequence 1–164 as printed (no section division). Medium, size, lender and prices are not printed and are left empty.', 'expect': {'total': 164, 'sections': {'': 164}, 'no_lender': 164, 'no_medium': 164, 'no_title': 0, 'no_artist': 0}},
    {'id': 'detroit-scarab-1917', 'file': 'detroit-scarab-1917.json', 'title': 'Catalogue of Scarab Club Annual Exhibition for Michigan Artists and Group Exhibition of Paintings by Ernest Lawson, Hayley Lever, Karl Anderson and Leopold Seyffert', 'subtitle': 'As printed in the original exhibition catalogue (1917)', 'venue': 'Detroit Museum of Art', 'dates': 'December, 1917', 'year': 1917, 'organiser': 'Scarab Club', 'label': 'Scarab Club, Detroit 1917', 'source': "Title page as printed: CATALOGUE OF SCARAB CLUB ANNUAL EXHIBITION FOR MICHIGAN ARTISTS AND GROUP EXHIBITION OF PAINTINGS BY ERNEST LAWSON, HAYLEY LEVER, KARL ANDERSON AND LEOPOLD SEYFFERT — DETROIT MUSEUM OF ART — DECEMBER, 1917 (PDF p. 88). Bound in the NYPL copy (HathiTrust nyp.33433100859408, Google-digitised, public domain) of 'The Scarab Club's annual exhibition of pictures by Michigan artists', which binds the annuals for 1915–1922 and 1924–1928 in one volume (253 PDF pages). No catalogue for 1923 is present in the bound volume: the sequence runs from December 1922 directly to February 1924, and no 1923 title page or catalogue appears anywhere in the scan (the only '1923' in the 1924 catalogue is the Marvin Preston Prize eligibility date, 'made since January first, 1923'). Copy defects: NYPL stamps and manuscript shelf-marks on several title pages; some leaves lightly skewed; printed page folios occasionally resemble catalogue numbers and were excluded by position checks.", 'notes': "Two lists in one catalogue: the annual exhibition, nos. 1–127, and the Group Exhibition of Paintings by Ernest Lawson, Hayley Lever, Karl Anderson and Leopold Seyffert, nos. 128–157 (section 'Group Exhibition'; its headings are printed 'By ERNEST LAWSON' etc.). The annual list prints a price against most works in a right-hand column; prices are recorded in offer_price as the printed figure in dollars (the '$' sign is printed only sporadically, e.g. on the first price of a page, and has been normalised away; the figures themselves are as printed). Medium, size and lender are not printed.", 'expect': {'total': 157, 'sections': {'': 127, 'Group Exhibition': 30}, 'no_lender': 157, 'no_medium': 157, 'no_title': 0, 'no_artist': 0}},
    {'id': 'detroit-scarab-1918', 'file': 'detroit-scarab-1918.json', 'title': 'Annual Exhibition for Michigan Artists under the Auspices of the Scarab Club', 'subtitle': 'As printed in the original exhibition catalogue (1918)', 'venue': 'Detroit Museum of Art', 'dates': 'November 20th to December 31st, 1918', 'year': 1918, 'organiser': 'Scarab Club', 'label': 'Scarab Club, Detroit 1918', 'source': "Title page as printed: ANNUAL EXHIBITION FOR MICHIGAN ARTISTS UNDER THE AUSPICES OF THE SCARAB CLUB — DETROIT MUSEUM OF ART — NOVEMBER 20th TO DECEMBER 31st 1918 (PDF p. 102). Bound in the NYPL copy (HathiTrust nyp.33433100859408, Google-digitised, public domain) of 'The Scarab Club's annual exhibition of pictures by Michigan artists', which binds the annuals for 1915–1922 and 1924–1928 in one volume (253 PDF pages). No catalogue for 1923 is present in the bound volume: the sequence runs from December 1922 directly to February 1924, and no 1923 title page or catalogue appears anywhere in the scan (the only '1923' in the 1924 catalogue is the Marvin Preston Prize eligibility date, 'made since January first, 1923'). Copy defects: NYPL stamps and manuscript shelf-marks on several title pages; some leaves lightly skewed; printed page folios occasionally resemble catalogue numbers and were excluded by position checks.", 'notes': 'Single numbered sequence 1–137 as printed (no section division). Medium, size, lender and prices are not printed and are left empty.', 'expect': {'total': 137, 'sections': {'': 137}, 'no_lender': 128, 'no_medium': 137, 'no_title': 0, 'no_artist': 0}},
    {'id': 'detroit-scarab-1919', 'file': 'detroit-scarab-1919.json', 'title': 'Annual Exhibition for Michigan Artists under the Auspices of the Scarab Club', 'subtitle': 'As printed in the original exhibition catalogue (1919)', 'venue': 'Detroit Institute of Arts', 'dates': 'December 3rd to December 31st, 1919', 'year': 1919, 'organiser': 'Scarab Club', 'label': 'Scarab Club, Detroit 1919', 'source': "Title page as printed: ANNUAL EXHIBITION FOR MICHIGAN ARTISTS UNDER THE AUSPICES OF THE SCARAB CLUB — DETROIT INSTITUTE OF ARTS — DECEMBER 3rd TO DECEMBER 31st 1919 (PDF p. 114). Bound in the NYPL copy (HathiTrust nyp.33433100859408, Google-digitised, public domain) of 'The Scarab Club's annual exhibition of pictures by Michigan artists', which binds the annuals for 1915–1922 and 1924–1928 in one volume (253 PDF pages). No catalogue for 1923 is present in the bound volume: the sequence runs from December 1922 directly to February 1924, and no 1923 title page or catalogue appears anywhere in the scan (the only '1923' in the 1924 catalogue is the Marvin Preston Prize eligibility date, 'made since January first, 1923'). Copy defects: NYPL stamps and manuscript shelf-marks on several title pages; some leaves lightly skewed; printed page folios occasionally resemble catalogue numbers and were excluded by position checks.", 'notes': "Numbered sequence 1–142, followed by a Sculpture section continuing the same numbering, 143–154. Two sub-items carry printed letter labels: 25A (sub_of 25) and 136A (sub_of 136). The first sequence carries no printed section heading; section is left empty for it and 'Sculpture' is as printed. Medium, size and lender are not printed except where an 'Awarded …' line is recorded in the note.", 'expect': {'total': 156, 'sections': {'': 144, 'Sculpture': 12}, 'no_lender': 156, 'no_medium': 156, 'no_title': 0, 'no_artist': 0}},
    {'id': 'detroit-scarab-1920', 'file': 'detroit-scarab-1920.json', 'title': 'Annual Exhibition for Michigan Artists under the Auspices of the Scarab Club', 'subtitle': 'As printed in the original exhibition catalogue (1920)', 'venue': 'Detroit Institute of Arts', 'dates': 'December 1st to December 31st, 1920', 'year': 1920, 'organiser': 'Scarab Club', 'label': 'Scarab Club, Detroit 1920', 'source': "Title page as printed: ANNUAL EXHIBITION FOR MICHIGAN ARTISTS UNDER THE AUSPICES OF THE SCARAB CLUB — DETROIT INSTITUTE OF ARTS — DECEMBER 1st TO DECEMBER 31st 1920 (PDF p. 126). Bound in the NYPL copy (HathiTrust nyp.33433100859408, Google-digitised, public domain) of 'The Scarab Club's annual exhibition of pictures by Michigan artists', which binds the annuals for 1915–1922 and 1924–1928 in one volume (253 PDF pages). No catalogue for 1923 is present in the bound volume: the sequence runs from December 1922 directly to February 1924, and no 1923 title page or catalogue appears anywhere in the scan (the only '1923' in the 1924 catalogue is the Marvin Preston Prize eligibility date, 'made since January first, 1923'). Copy defects: NYPL stamps and manuscript shelf-marks on several title pages; some leaves lightly skewed; printed page folios occasionally resemble catalogue numbers and were excluded by position checks.", 'notes': 'Numbered sequence 1–132, followed by a Sculpture section with its own numbering 1–9. Sub-items 6a (sub_of 6) and 67a (sub_of 67) carry printed letter labels. The first sequence carries no printed section heading; section is left empty for it. A printed lender line occurs at no. 67a.', 'expect': {'total': 143, 'sections': {'': 134, 'Sculpture': 9}, 'no_lender': 141, 'no_medium': 143, 'no_title': 0, 'no_artist': 0}},
    {'id': 'detroit-scarab-1921', 'file': 'detroit-scarab-1921.json', 'title': 'Annual Exhibition for Michigan Artists under the Auspices of the Scarab Club', 'subtitle': 'As printed in the original exhibition catalogue (1921)', 'venue': 'Detroit Institute of Arts', 'dates': 'December 2nd to December 31st, 1921', 'year': 1921, 'organiser': 'Scarab Club', 'label': 'Scarab Club, Detroit 1921', 'source': "Title page as printed: ANNUAL EXHIBITION FOR MICHIGAN ARTISTS UNDER THE AUSPICES OF THE SCARAB CLUB — DETROIT INSTITUTE OF ARTS — DECEMBER 2nd TO DECEMBER 31st 1921 (PDF p. 138). Bound in the NYPL copy (HathiTrust nyp.33433100859408, Google-digitised, public domain) of 'The Scarab Club's annual exhibition of pictures by Michigan artists', which binds the annuals for 1915–1922 and 1924–1928 in one volume (253 PDF pages). No catalogue for 1923 is present in the bound volume: the sequence runs from December 1922 directly to February 1924, and no 1923 title page or catalogue appears anywhere in the scan (the only '1923' in the 1924 catalogue is the Marvin Preston Prize eligibility date, 'made since January first, 1923'). Copy defects: NYPL stamps and manuscript shelf-marks on several title pages; some leaves lightly skewed; printed page folios occasionally resemble catalogue numbers and were excluded by position checks.", 'notes': "Numbered sequence 1–159 — no. 52 is skipped in print (the sequence runs 49, 50, 51, 53 under Albert E. Hemeryck) and no record is created for it — followed by a Sculpture section with its own numbering 1–10. The first sequence carries no printed section heading; section is left empty for it. 'Awarded …' and 'Loaned by …' lines are recorded in note/lender as printed.", 'expect': {'total': 168, 'sections': {'': 158, 'Sculpture': 10}, 'no_lender': 164, 'no_medium': 168, 'no_title': 0, 'no_artist': 0}},
    {'id': 'detroit-scarab-1922', 'file': 'detroit-scarab-1922.json', 'title': 'Annual Exhibition for Michigan Artists under the Auspices of the Scarab Club', 'subtitle': 'As printed in the original exhibition catalogue (1922)', 'venue': 'Detroit Institute of Arts', 'dates': 'December 5th to December 31st, 1922', 'year': 1922, 'organiser': 'Scarab Club', 'label': 'Scarab Club, Detroit 1922', 'source': "Title page as printed: ANNUAL EXHIBITION FOR MICHIGAN ARTISTS UNDER THE AUSPICES OF THE SCARAB CLUB — DETROIT INSTITUTE OF ARTS — DECEMBER 5th TO DECEMBER 31st 1922 (PDF p. 150). Bound in the NYPL copy (HathiTrust nyp.33433100859408, Google-digitised, public domain) of 'The Scarab Club's annual exhibition of pictures by Michigan artists', which binds the annuals for 1915–1922 and 1924–1928 in one volume (253 PDF pages). No catalogue for 1923 is present in the bound volume: the sequence runs from December 1922 directly to February 1924, and no 1923 title page or catalogue appears anywhere in the scan (the only '1923' in the 1924 catalogue is the Marvin Preston Prize eligibility date, 'made since January first, 1923'). Copy defects: NYPL stamps and manuscript shelf-marks on several title pages; some leaves lightly skewed; printed page folios occasionally resemble catalogue numbers and were excluded by position checks.", 'notes': "Two printed sections: Paintings, nos. 1–149, and Sculpture, nos. 150–164 (the numbering continues across the section heading). 'Awarded …' and 'Loaned by …' lines are recorded in note/lender as printed.", 'expect': {'total': 164, 'sections': {'Paintings': 149, 'Sculpture': 15}, 'no_lender': 163, 'no_medium': 164, 'no_title': 0, 'no_artist': 0}},
    {'id': 'detroit-scarab-1924', 'file': 'detroit-scarab-1924.json', 'title': 'Annual Exhibition for Michigan Artists under the Auspices of the Scarab Club', 'subtitle': 'As printed in the original exhibition catalogue (1924)', 'venue': 'Detroit Institute of Arts', 'dates': 'February 4th to 29th, 1924', 'year': 1924, 'organiser': 'Scarab Club', 'label': 'Scarab Club, Detroit 1924', 'source': "Title page as printed: ANNUAL EXHIBITION FOR MICHIGAN ARTISTS UNDER THE AUSPICES OF THE SCARAB CLUB — DETROIT INSTITUTE OF ARTS — FEBRUARY 4th TO 29th, 1924 (PDF p. 162). Bound in the NYPL copy (HathiTrust nyp.33433100859408, Google-digitised, public domain) of 'The Scarab Club's annual exhibition of pictures by Michigan artists', which binds the annuals for 1915–1922 and 1924–1928 in one volume (253 PDF pages). No catalogue for 1923 is present in the bound volume: the sequence runs from December 1922 directly to February 1924, and no 1923 title page or catalogue appears anywhere in the scan (the only '1923' in the 1924 catalogue is the Marvin Preston Prize eligibility date, 'made since January first, 1923'). Copy defects: NYPL stamps and manuscript shelf-marks on several title pages; some leaves lightly skewed; printed page folios occasionally resemble catalogue numbers and were excluded by position checks.", 'notes': "Two printed sections: Paintings, nos. 1–203 — no. 186 is skipped in print (the Glen Tracy sequence runs 185, 187) and no record is created for it — and Sculpture, nos. 204–212. The printed PAINTINGS heading appears after the first artist's three entries (nos. 1–3); those records are assigned to Paintings accordingly. There is no 1923 catalogue in the bound volume (see source note).", 'expect': {'total': 211, 'sections': {'Paintings': 202, 'Sculpture': 9}, 'no_lender': 201, 'no_medium': 211, 'no_title': 0, 'no_artist': 0}},
    {'id': 'detroit-scarab-1925', 'file': 'detroit-scarab-1925.json', 'title': 'Annual Exhibition for Michigan Artists under the Auspices of the Scarab Club', 'subtitle': 'As printed in the original exhibition catalogue (1925)', 'venue': 'Detroit Institute of Arts', 'dates': 'February 2nd to 28th, 1925', 'year': 1925, 'organiser': 'Scarab Club', 'label': 'Scarab Club, Detroit 1925', 'source': "Title page as printed: ANNUAL EXHIBITION FOR MICHIGAN ARTISTS UNDER THE AUSPICES OF THE SCARAB CLUB — DETROIT INSTITUTE OF ARTS — FEBRUARY 2nd TO 28th, 1925 (PDF p. 178). Bound in the NYPL copy (HathiTrust nyp.33433100859408, Google-digitised, public domain) of 'The Scarab Club's annual exhibition of pictures by Michigan artists', which binds the annuals for 1915–1922 and 1924–1928 in one volume (253 PDF pages). No catalogue for 1923 is present in the bound volume: the sequence runs from December 1922 directly to February 1924, and no 1923 title page or catalogue appears anywhere in the scan (the only '1923' in the 1924 catalogue is the Marvin Preston Prize eligibility date, 'made since January first, 1923'). Copy defects: NYPL stamps and manuscript shelf-marks on several title pages; some leaves lightly skewed; printed page folios occasionally resemble catalogue numbers and were excluded by position checks.", 'notes': 'Two printed sections: Paintings, nos. 1–283 — nos. 269 and 281 are skipped in print and no records are created for them — with a sub-item 283a (sub_of 283, Marie Perrault), and Sculpture, nos. 284–300 (numbering continues). The heading at nos. 16–19 (Gerrit A. Beneker) is verified from the page image.', 'expect': {'total': 300, 'sections': {'Paintings': 283, 'Sculpture': 17}, 'no_lender': 300, 'no_medium': 300, 'no_title': 0, 'no_artist': 0}},
    {'id': 'detroit-scarab-1926', 'file': 'detroit-scarab-1926.json', 'title': 'Annual Exhibition for Michigan Artists under the Auspices of the Scarab Club', 'subtitle': 'As printed in the original exhibition catalogue (1926)', 'venue': 'Detroit Institute of Arts', 'dates': 'January 4th to 31st, 1926', 'year': 1926, 'organiser': 'Scarab Club', 'label': 'Scarab Club, Detroit 1926', 'source': "Title page as printed: ANNUAL EXHIBITION FOR MICHIGAN ARTISTS UNDER THE AUSPICES OF THE SCARAB CLUB — DETROIT INSTITUTE OF ARTS — JANUARY 4th to 31st 1926 (PDF p. 198). Bound in the NYPL copy (HathiTrust nyp.33433100859408, Google-digitised, public domain) of 'The Scarab Club's annual exhibition of pictures by Michigan artists', which binds the annuals for 1915–1922 and 1924–1928 in one volume (253 PDF pages). No catalogue for 1923 is present in the bound volume: the sequence runs from December 1922 directly to February 1924, and no 1923 title page or catalogue appears anywhere in the scan (the only '1923' in the 1924 catalogue is the Marvin Preston Prize eligibility date, 'made since January first, 1923'). Copy defects: NYPL stamps and manuscript shelf-marks on several title pages; some leaves lightly skewed; printed page folios occasionally resemble catalogue numbers and were excluded by position checks.", 'notes': "Two printed sections: Paintings, nos. 1–323, with a sub-item 96a (sub_of 96), and Sculpture, nos. 324–330 (numbering continues). Printed lender lines ('Lent by Mr. Albert Beck') occur at nos. 118–119.", 'expect': {'total': 331, 'sections': {'Paintings': 324, 'Sculpture': 7}, 'no_lender': 328, 'no_medium': 331, 'no_title': 0, 'no_artist': 0}},
    {'id': 'detroit-scarab-1927', 'file': 'detroit-scarab-1927.json', 'title': 'Annual Exhibition for Michigan Artists under the Auspices of the Scarab Club', 'subtitle': 'As printed in the original exhibition catalogue (1927)', 'venue': 'Detroit Institute of Arts', 'dates': 'January 7th to 31st, 1927', 'year': 1927, 'organiser': 'Scarab Club', 'label': 'Scarab Club, Detroit 1927', 'source': "Title page as printed: ANNUAL EXHIBITION FOR MICHIGAN ARTISTS UNDER THE AUSPICES OF THE SCARAB CLUB — DETROIT INSTITUTE OF ARTS — JANUARY 7th to 31st 1927 (PDF p. 218). Bound in the NYPL copy (HathiTrust nyp.33433100859408, Google-digitised, public domain) of 'The Scarab Club's annual exhibition of pictures by Michigan artists', which binds the annuals for 1915–1922 and 1924–1928 in one volume (253 PDF pages). No catalogue for 1923 is present in the bound volume: the sequence runs from December 1922 directly to February 1924, and no 1923 title page or catalogue appears anywhere in the scan (the only '1923' in the 1924 catalogue is the Marvin Preston Prize eligibility date, 'made since January first, 1923'). Copy defects: NYPL stamps and manuscript shelf-marks on several title pages; some leaves lightly skewed; printed page folios occasionally resemble catalogue numbers and were excluded by position checks.", 'notes': "Two printed sections: Paintings, nos. 1–244 — nos. 72–75 and 172–173 are skipped in print and no records are created for them — with sub-items 56.a (sub_of 56, printed with a point), 97a (sub_of 97) and 240a (sub_of 240), and Sculpture, nos. 245–252 (numbering continues). Pictures marked with an asterisk 'were admitted without submission to the jury, in accordance with the rules' (printed note at the head of the list, PDF p. 224); asterisked records carry the note 'Marked with an asterisk as printed.'", 'expect': {'total': 249, 'sections': {'Paintings': 241, 'Sculpture': 8}, 'no_lender': 249, 'no_medium': 249, 'no_title': 0, 'no_artist': 0}},
    {'id': 'detroit-scarab-1928', 'file': 'detroit-scarab-1928.json', 'title': 'Annual Exhibition for Michigan Artists under the Auspices of the Scarab Club', 'subtitle': 'As printed in the original exhibition catalogue (1928)', 'venue': 'Detroit Institute of Arts', 'dates': 'January 4th to 31st, 1928', 'year': 1928, 'organiser': 'Scarab Club', 'label': 'Scarab Club, Detroit 1928', 'source': "Title page as printed: ANNUAL EXHIBITION FOR MICHIGAN ARTISTS UNDER THE AUSPICES OF THE SCARAB CLUB — DETROIT INSTITUTE OF ARTS — JANUARY 4th to 31st 1928 (PDF p. 234). Bound in the NYPL copy (HathiTrust nyp.33433100859408, Google-digitised, public domain) of 'The Scarab Club's annual exhibition of pictures by Michigan artists', which binds the annuals for 1915–1922 and 1924–1928 in one volume (253 PDF pages). No catalogue for 1923 is present in the bound volume: the sequence runs from December 1922 directly to February 1924, and no 1923 title page or catalogue appears anywhere in the scan (the only '1923' in the 1924 catalogue is the Marvin Preston Prize eligibility date, 'made since January first, 1923'). Copy defects: NYPL stamps and manuscript shelf-marks on several title pages; some leaves lightly skewed; printed page folios occasionally resemble catalogue numbers and were excluded by position checks.", 'notes': "Numbered sequence 1–223 with no printed section heading for the paintings sequence (section left empty), followed by a Sculpture section, nos. 224–246 (numbering continues). No. 63 is printed twice for two different works by Louise Higinbotham ('Still Life' and 'Composition') and no. 64 is never used; both records stand as printed, the second flagged number_as_printed_duplicate.", 'expect': {'total': 246, 'sections': {'': 223, 'Sculpture': 23}, 'no_lender': 246, 'no_medium': 246, 'no_title': 0, 'no_artist': 0}},
    {'id': 'gill-gallery-1892', 'file': 'gill-gallery-1892.json', 'title': "Fifteenth Annual Exhibition of American Paintings at Gill's Art Galleries", 'subtitle': 'As printed in the original exhibition catalogue (1892)', 'venue': "Gill's Art Galleries", 'dates': 'On view during February, 8.30 a.m. until 9.30 p.m.', 'year': 1892, 'organiser': 'James D. Gill', 'label': 'Gill’s Art Galleries, Springfield 1892', 'source': "Title page (scan leaf 6): «Fifteenth Annual Exhibition of American Paintings at Gill's Art Galleries, Springfield, Mass. 1892. On view during February, 8.30 a.m. until 9.30 p.m. The United Electric Light Company's incandescent system of lighting the galleries insures a good light without heat. Entrance through Gill's Art Store, corner Main and Bridge Streets». Cover (leaf 4): «Gill's Fifteenth Annual Exhibition». Verso of title (leaf 7): printer's device of the Springfield Printing and Binding Company, Springfield, Mass.; «Copyright, 1892, by James D. Gill». Scan: HathiTrust, handle https://hdl.handle.net/2027/uva.x001927702 (University of Virginia, Fiske Kimball Fine Arts Library copy; Google-digitized through New York Public Library); PDF 65 leaves, md5 177b992af46f832d78ad0f84a467dbe3. Copy features: library stamps and shelfmark labels on leaves 2, 3, 5, 61–64; the catalogue proper runs leaves 6–60 (printed pp. 5–55, the last leaf unnumbered).", 'notes': "One work per record, transcribed exactly as printed; nothing normalised. Single numbered sequence 1–123, complete, no gaps or duplicates. Layout per entry: catalogue number, title, price, artist's name in capitals, at the artist's first entry an address line and a biographical/collectors' note in prose (not transcribed into the record; it is apparatus-like matter printed with the entry). The price printed with each entry is recorded in offer_price: the catalogue is a selling exhibition and its headnote states «Catalogue price includes the frame and delivery within 200 miles». No medium or dimensions are printed anywhere in the volume; section is empty throughout (single sequence). artist_heading gives the artist's heading block as printed at the headed entry (name, with the printed N. A. / A. N. A. suffix, and the printed address line), in ordinary case, and is applied to all of that artist's records; where a repeated entry prints the name with a different suffix, the headed entry governs. 15 entries are illustrated with a halftone printed on the entry page itself; each such record carries a plates entry whose caption is the entry heading printed on that page. One lender is recorded (no. 8), from the foreword and the entry note as printed. Parse regime: the scan's embedded text layer was parsed by entry-number anchoring and every correction was arbitrated on the 200 dpi page images; the whole entry sequence was surveyed on contact sheets and the sample re-read in full from the page images (see BUILD-REPORT.md).", 'expect': {'total': 123, 'sections': {'': 123}, 'no_lender': 122, 'no_medium': 123, 'no_title': 0, 'no_artist': 0}, 'series': 'Gill’s Art Galleries — Annual Exhibitions · Springfield, Massachusetts'},
    {'id': 'gill-gallery-1904', 'file': 'gill-gallery-1904.json', 'title': "The Twenty-seventh Annual Exhibition of American Artists' Pictures", 'subtitle': 'As printed in the original exhibition catalogue (1904)', 'venue': "Stadden's Art Galleries, 18 and 20 Fort Street", 'dates': 'Opens Thursday, February the Eleventh; will close Saturday evening, March Fifth, Nineteen Hundred and Four', 'year': 1904, 'organiser': 'James D. Gill', 'label': 'Gill’s Art Galleries, Springfield 1904', 'source': "Title page (scan leaf 12): «The Twenty-seventh Annual Exhibition of American Artists' Pictures, conducted by James D. Gill, will be given in Stadden's Art Galleries, 18 and 20 Fort Street, Springfield, Mass. Opens Thursday, February the Eleventh; will close Saturday evening, March Fifth, Nineteen Hundred and Four. Admission 25 cents. Catalogue 25 cents. Open daily, 9 a.m. until 6 p.m., and Wednesday and Saturday evenings, 7 until 10. Copyright, 1904, by James D. Gill». Cover (leaf 4): «Gill's Twenty-seventh Annual Exhibition — Original Paintings — 1904 — Stadden's Art Galleries, Springfield, Mass.». Colophon (leaf 91): Springfield Printing and Binding Company. Scan: HathiTrust, handle https://hdl.handle.net/2027/uva.x000770510 (University of Virginia, Fine Arts Library copy; Google-digitized through New York Public Library); PDF 93 leaves, md5 698b70232fe16206cda5e58c17d65f0a. Copy features: library stamps/labels on leaves 2, 3, 5, 13, 89, 92; leaf 7 blank; leaf 88 is essentially blank in the scan (faint show-through only) and leaf 90 carries only a stray folio mark; no catalogue leaf is missing — the entry sequence leaves 22–81 is complete and the advertising gatherings before and after it are accounted for leaf by leaf in the build report.", 'notes': "One work per record, transcribed exactly as printed; nothing normalised. Single numbered sequence 1–150, complete, no gaps or duplicates. Layout per entry as in the 1892 annual: number, title, price, artist's name in capitals, at the artist's first entry an address line (not printed in this volume — the 1904 entries carry no address lines) and a biographical/collectors' note in prose (not transcribed into the record). The price printed with each entry is recorded in offer_price; the headnote states «Catalogue prices include frame and delivery». No medium or dimensions are printed; section is empty throughout (single sequence). artist_heading gives the artist's heading as printed at the headed entry (name with the printed suffix), in ordinary case, applied to all of that artist's records. Illustrations: 13 entries carry a halftone printed on the entry page itself, and 5 further works are reproduced on inserted plate leaves with printed captions («No. 30 Evening on the Delaware William A. Coffin» etc.); every illustrated record carries a plates entry. Three of the plate leaves (nos. 30, 116, 133) are printed sideways in the book; their crops and web copies are rotated to the work's upright orientation, the archive full pages unrotated, as scanned. Six leaves of facsimile artists' signatures (leaves 13–18) precede the catalogue; they are not plates of works and are recorded in the apparatus only. Parse regime as for 1892 (see BUILD-REPORT.md).", 'expect': {'total': 150, 'sections': {'': 150}, 'no_lender': 150, 'no_medium': 150, 'no_title': 0, 'no_artist': 0}, 'series': 'Gill’s Art Galleries — Annual Exhibitions · Springfield, Massachusetts'},
    {'id': 'indianapolis-herron-1908', 'file': 'indianapolis-herron-1908.json', 'title': 'A Collection of Paintings, Drawings and Works of Sculpture by Resident Indiana Artists', 'subtitle': 'As printed in the original exhibition catalogue (1908)', 'venue': 'Main Gallery, John Herron Art Institute', 'dates': 'April 3 – May 4, 1908', 'year': 1908, 'organiser': 'John Herron Art Institute', 'label': 'Herron, Indianapolis 1908', 'source': "Title page (PDF p. 8, image-verified): 'A COLLECTION OF / PAINTINGS DRAWINGS / AND WORKS OF / SCULPTURE / BY / Resident Indiana Artists / ON EXHIBITION / IN THE MAIN GALLERY OF / THE JOHN HERRON ART INSTITUTE / INDIANAPOLIS / April 3 to May 4, 1908'. Bound volume: 'Catalogues of the John Herron Art Institute exhibitions, 1908–1922', University of Illinois copy (spine: 708.1 In2e 1908-22), digitised by Google; HathiTrust item uiug.30112113997255.", 'notes': "Records as printed: catalogue number, artist heading as printed (name, place), title, medium where printed as a trailing qualifier in the title line, lender where a 'Lent by' line is printed. No dimensions are printed in this catalogue. Works are for sale (notice, PDF p. 9) but no prices are printed, so offer_price and sale_price are empty throughout.", 'expect': {'total': 118, 'sections': {'': 118}, 'no_lender': 117, 'no_medium': 118, 'no_title': 0, 'no_artist': 0}, 'series': 'John Herron Art Institute — Annual Exhibitions of Works by Indiana Artists · Indianapolis'},
    {'id': 'indianapolis-herron-1910', 'file': 'indianapolis-herron-1910.json', 'title': 'Exhibition of Works by Indiana Artists', 'subtitle': 'As printed in the original exhibition catalogue (1910)', 'venue': 'John Herron Art Institute', 'dates': 'May 1910', 'year': 1910, 'organiser': 'John Herron Art Institute', 'label': 'Herron, Indianapolis 1910', 'source': "Title page (PDF p. 18): 'Art Association of Indianapolis / The John Herron Art Institute / Exhibition of Works / by / Indiana Artists / During the Month of May, 1910'. Bound volume: 'Catalogues of the John Herron Art Institute exhibitions, 1908–1922', University of Illinois copy (spine: 708.1 In2e 1908-22), digitised by Google; HathiTrust item uiug.30112113997255.", 'notes': "Records as printed. Headings in this catalogue are printed surname-first ('ADAMS, WAYMAN E.'); artist_heading preserves the printed inversion and artist gives the name in natural order. Numbers 115, 189 and 190 are skipped in the printed sequence (see build report). No dimensions or prices are printed.", 'expect': {'total': 192, 'sections': {'': 192}, 'no_lender': 192, 'no_medium': 133, 'no_title': 0, 'no_artist': 0}, 'series': 'John Herron Art Institute — Annual Exhibitions of Works by Indiana Artists · Indianapolis'},
    {'id': 'indianapolis-herron-1911', 'file': 'indianapolis-herron-1911.json', 'title': 'Fourth Annual Exhibition of Works by Indiana Artists', 'subtitle': 'As printed in the original exhibition catalogue (1911)', 'venue': 'John Herron Art Institute', 'dates': 'May 6 – June 4, 1911', 'year': 1911, 'organiser': 'John Herron Art Institute', 'label': 'Herron, Indianapolis 1911', 'source': "Title page (PDF pp. 30 and 32, the title leaf bound twice): 'FOURTH / ANNUAL EXHIBITION / OF WORKS / BY / INDIANA ARTISTS / ART ASSOCIATION / OF INDIANAPOLIS / INCORPORATED / 1883 / JOHN HERRON ART INSTITUTE / INDIANAPOLIS / MAY SIXTH TO JUNE FOURTH / NINETEEN HUNDRED ELEVEN'. Bound volume: 'Catalogues of the John Herron Art Institute exhibitions, 1908–1922', University of Illinois copy (spine: 708.1 In2e 1908-22), digitised by Google; HathiTrust item uiug.30112113997255.", 'notes': "Records as printed. The catalogue states (PDF p. 34): 'ALL WORKS NOT OTHERWISE DESIGNATED ARE OIL PAINTINGS' — records with an empty medium are oil paintings by that rule; the medium field is filled only where the catalogue prints one. Lettered sub-numbers (5a, 143a, 220a, 269a–d) are printed as shown and carry sub_of.", 'expect': {'total': 314, 'sections': {'': 222, 'Sculpture': 11, 'Applied Arts': 81}, 'no_lender': 314, 'no_medium': 231, 'no_title': 0, 'no_artist': 0}, 'series': 'John Herron Art Institute — Annual Exhibitions of Works by Indiana Artists · Indianapolis'},
    {'id': 'indianapolis-herron-1912', 'file': 'indianapolis-herron-1912.json', 'title': 'Fifth Annual Exhibition of Works by Indiana Artists', 'subtitle': 'As printed in the original exhibition catalogue (1912)', 'venue': 'John Herron Art Institute', 'dates': 'April 13 – May 5, 1912', 'year': 1912, 'organiser': 'John Herron Art Institute', 'label': 'Herron, Indianapolis 1912', 'source': "Title page (PDF pp. 48 and 50): 'FIFTH / ANNUAL EXHIBITION / OF WORKS / BY / INDIANA ARTISTS / ART ASSOCIATION / OF INDIANAPOLIS / INCORPORATED / 1883 / JOHN HERRON ART INSTITUTE / INDIANAPOLIS / APRIL THIRTEENTH TO MAY FIFTH / NINETEEN HUNDRED TWELVE'. Bound volume: 'Catalogues of the John Herron Art Institute exhibitions, 1908–1922', University of Illinois copy (spine: 708.1 In2e 1908-22), digitised by Google; HathiTrust item uiug.30112113997255.", 'notes': "Records as printed. The catalogue states (PDF p. 52): 'ALL WORKS NOT OTHERWISE SPECIFIED ARE OIL PAINTINGS' — records with an empty medium are oil paintings by that rule.", 'expect': {'total': 237, 'sections': {'Paintings and Drawings': 160, 'Sculpture': 18, 'Applied Arts': 59}, 'no_lender': 237, 'no_medium': 176, 'no_title': 0, 'no_artist': 0}, 'series': 'John Herron Art Institute — Annual Exhibitions of Works by Indiana Artists · Indianapolis'},
    {'id': 'indianapolis-herron-1913', 'file': 'indianapolis-herron-1913.json', 'title': 'Sixth Annual Exhibition of Works by Indiana Artists', 'subtitle': 'As printed in the original exhibition catalogue (1913)', 'venue': 'John Herron Art Institute', 'dates': 'March 4 – 30, 1913', 'year': 1913, 'organiser': 'John Herron Art Institute', 'label': 'Herron, Indianapolis 1913', 'source': "Announcement leaf (PDF p. 64): 'ART ASSOCIATION OF INDIANAPOLIS, INDIANA / MARCH EXHIBITIONS / SIXTH ANNUAL / EXHIBITION OF / WORKS / BY INDIANA ARTISTS / MARCH 4 TO MARCH 30 / NATIONAL PARK PHOTOGRAPHS / (SPECIAL FREE CATALOGUE) / MARCH 4 TO MARCH 20 / PAINTINGS / BY HENRY O. TANNER / MARCH 20 TO MARCH 30 / THE JOHN HERRON ART INSTITUTE / SIXTEENTH AND PENNSYLVANIA STREETS'. Bound volume: 'Catalogues of the John Herron Art Institute exhibitions, 1908–1922', University of Illinois copy (spine: 708.1 In2e 1908-22), digitised by Google; HathiTrust item uiug.30112113997255.", 'notes': "Records as printed. The main sequence runs 1–216 (no. 157 is skipped in print, between the paintings list and Sculpture); the Henry O. Tanner special exhibit, a separate concurrent exhibition within the same catalogue, is numbered 225–245 in print (217–224 are never used) and is recorded here in the section 'Special Exhibit'.", 'expect': {'total': 236, 'sections': {'Paintings and Drawings': 156, 'Sculpture': 20, 'Applied Arts': 39, 'Special Exhibit': 21}, 'no_lender': 236, 'no_medium': 171, 'no_title': 0, 'no_artist': 0}, 'series': 'John Herron Art Institute — Annual Exhibitions of Works by Indiana Artists · Indianapolis'},
    {'id': 'indianapolis-herron-1914', 'file': 'indianapolis-herron-1914.json', 'title': 'Seventh Annual Exhibition of Works by Indiana Artists', 'subtitle': 'As printed in the original exhibition catalogue (1914)', 'venue': 'John Herron Art Institute', 'dates': 'March 6 – April 5, 1914', 'year': 1914, 'organiser': 'John Herron Art Institute', 'label': 'Herron, Indianapolis 1914', 'source': "Title page (PDF p. 78): 'ART ASSOCIATION OF INDIANAPOLIS, INDIANA / SEVENTH / ANNUAL EXHIBITION OF / WORKS BY INDIANA ARTISTS / MARCH 6 TO APRIL 5 / 1914 / THE JOHN HERRON ART INSTITUTE / SIXTEENTH AND PENNSYLVANIA STREETS'. Bound volume: 'Catalogues of the John Herron Art Institute exhibitions, 1908–1922', University of Illinois copy (spine: 708.1 In2e 1908-22), digitised by Google; HathiTrust item uiug.30112113997255.", 'notes': "Records as printed. The catalogue states (PDF p. 80): 'All works not otherwise specified are oil paintings' — records with an empty medium are oil paintings by that rule. Catalogue no. 1 (Wayman Adams, 'Carl Lieber') is printed with the roman numeral 'I'.", 'expect': {'total': 176, 'sections': {'Paintings and Drawings': 153, 'Sculpture': 11, 'Applied Arts': 12}, 'no_lender': 176, 'no_medium': 114, 'no_title': 0, 'no_artist': 0}, 'series': 'John Herron Art Institute — Annual Exhibitions of Works by Indiana Artists · Indianapolis'},
    {'id': 'indianapolis-herron-1915', 'file': 'indianapolis-herron-1915.json', 'title': 'The Eighth Annual Exhibition of Works by Indiana Artists', 'subtitle': 'As printed in the original exhibition catalogue (1915)', 'venue': 'John Herron Art Institute', 'dates': 'March 4 – April 5, 1915', 'year': 1915, 'organiser': 'John Herron Art Institute', 'label': 'Herron, Indianapolis 1915', 'source': "Title page (PDF p. 94): 'ART ASSOCIATION OF INDIANAPOLIS, INDIANA / THE EIGHTH / ANNUAL EXHIBITION / OF WORKS / BY INDIANA / ARTISTS / MARCH 4 TO APRIL 5 / 1915 / THE JOHN HERRON ART INSTITUTE / SIXTEENTH AND PENNSYLVANIA STREETS'. Bound volume: 'Catalogues of the John Herron Art Institute exhibitions, 1908–1922', University of Illinois copy (spine: 708.1 In2e 1908-22), digitised by Google; HathiTrust item uiug.30112113997255.", 'notes': 'Records as printed. No dimensions or prices are printed in this catalogue.', 'expect': {'total': 178, 'sections': {'': 178}, 'no_lender': 178, 'no_medium': 120, 'no_title': 0, 'no_artist': 0}, 'series': 'John Herron Art Institute — Annual Exhibitions of Works by Indiana Artists · Indianapolis'},
    {'id': 'indianapolis-herron-1916', 'file': 'indianapolis-herron-1916.json', 'title': 'Catalog of the Ninth Annual Exhibition of Works by Artists of Indiana', 'subtitle': 'As printed in the original exhibition catalogue (1916)', 'venue': 'John Herron Art Institute', 'dates': 'March 17 – April 16, 1916', 'year': 1916, 'organiser': 'John Herron Art Institute', 'label': 'Herron, Indianapolis 1916', 'source': "Title page (PDF p. 110): 'CATALOG / OF THE / NINTH ANNUAL / EXHIBITION / OF WORKS BY / ARTISTS OF INDIANA / AT THE / JOHN HERRON / ART INSTITUTE / INDIANAPOLIS / MARCH 17 TO APRIL 16 / 1916'. Bound volume: 'Catalogues of the John Herron Art Institute exhibitions, 1908–1922', University of Illinois copy (spine: 708.1 In2e 1908-22), digitised by Google; HathiTrust item uiug.30112113997255.", 'notes': 'Records as printed. No dimensions or prices are printed in this catalogue.', 'expect': {'total': 262, 'sections': {'Paintings': 197, 'Sculpture': 25, 'Applied Arts': 40}, 'no_lender': 239, 'no_medium': 173, 'no_title': 0, 'no_artist': 0}, 'series': 'John Herron Art Institute — Annual Exhibitions of Works by Indiana Artists · Indianapolis'},
    {'id': 'indianapolis-herron-1917', 'file': 'indianapolis-herron-1917.json', 'title': 'Catalog of the Tenth Annual Exhibition of Works by Artists of Indiana', 'subtitle': 'As printed in the original exhibition catalogue (1917)', 'venue': 'John Herron Art Institute', 'dates': 'March 9 – April 8, 1917', 'year': 1917, 'organiser': 'John Herron Art Institute', 'label': 'Herron, Indianapolis 1917', 'source': "Title page (PDF p. 134): 'CATALOG / OF THE / TENTH ANNUAL / EXHIBITION / OF WORKS BY / ARTISTS OF / INDIANA / AT THE / JOHN HERRON / ART INSTITUTE / INDIANAPOLIS / MARCH 9 TO APRIL 8 / 1917'. The foreword leaf is printed at the end of this catalogue (PDF p. 149); an identical foreword leaf is bound again at PDF p. 211, inside the Thirteenth Annual's segment — a binder's displacement, not part of the Thirteenth Annual (see the 1920 source note). Bound volume: 'Catalogues of the John Herron Art Institute exhibitions, 1908–1922', University of Illinois copy (spine: 708.1 In2e 1908-22), digitised by Google; HathiTrust item uiug.30112113997255.", 'notes': 'Records as printed. No dimensions or prices are printed in this catalogue.', 'expect': {'total': 201, 'sections': {'': 116, 'Sculpture': 22, 'Applied Arts': 63}, 'no_lender': 191, 'no_medium': 147, 'no_title': 0, 'no_artist': 0}, 'series': 'John Herron Art Institute — Annual Exhibitions of Works by Indiana Artists · Indianapolis'},
    {'id': 'indianapolis-herron-1918', 'file': 'indianapolis-herron-1918.json', 'title': 'The Eleventh Annual Exhibition of Works by Indiana Artists', 'subtitle': 'As printed in the original exhibition catalogue (1918)', 'venue': 'John Herron Art Institute', 'dates': 'March 10 – April 7, 1918', 'year': 1918, 'organiser': 'John Herron Art Institute', 'label': 'Herron, Indianapolis 1918', 'source': "Title page (PDF p. 150, image-verified): printed 'THE TENTH ANNUAL / EXHIBITION OF WORKS BY / INDIANA ARTISTS' with 'TENTH' struck through and 'Eleventh' written in by hand — the volume's own correction; the exhibition is the Eleventh Annual (the Tenth was 1917), March 10 to April 7, 1918, at the John Herron Art Institute, Indianapolis. The title page carries the frontispiece illustration of T. C. Steele's 'Soldiers Monument, Midwinter' (catalogue no. 129). Bound volume: 'Catalogues of the John Herron Art Institute exhibitions, 1908–1922', University of Illinois copy (spine: 708.1 In2e 1908-22), digitised by Google; HathiTrust item uiug.30112113997255.", 'notes': "Records as printed. This is the first Herron annual to illustrate entries: halftone illustrations at the heads of entry pages are recorded in the plates field of the entries they caption. Two illustrations are group photographs captioning several entries (PDF pp. 168, 170); one caption on p. 170 (Louise E. Zaring, 'Batik') matches no single entry and is staged in the work directory's unattributed-plates.json.", 'expect': {'total': 227, 'sections': {'Paintings': 162, 'Sculpture': 25, 'Applied Arts': 40}, 'no_lender': 221, 'no_medium': 177, 'no_title': 0, 'no_artist': 0}, 'series': 'John Herron Art Institute — Annual Exhibitions of Works by Indiana Artists · Indianapolis'},
    {'id': 'indianapolis-herron-1919', 'file': 'indianapolis-herron-1919.json', 'title': 'The Twelfth Annual Exhibition of Works by Indiana Artists', 'subtitle': 'As printed in the original exhibition catalogue (1919)', 'venue': 'John Herron Art Institute', 'dates': 'March 9 – April 20, 1919', 'year': 1919, 'organiser': 'John Herron Art Institute', 'label': 'Herron, Indianapolis 1919', 'source': "Title page (PDF p. 172, image-verified), carrying a plate of Olive Rush's 'On the Balcony' (catalogue no. 207): Twelfth Annual Exhibition of Works by Indiana Artists, John Herron Art Institute, Indianapolis, March 9 to April 20, 1919. COPY DEFECT: in this bound copy the numbered sequence as bound begins at no. 101 (Wayman Adams, 'Little Blue Girl'); nos. 1–100 are nowhere in the volume — the leaves carrying them are absent from this copy (see build report). Bound volume: 'Catalogues of the John Herron Art Institute exhibitions, 1908–1922', University of Illinois copy (spine: 708.1 In2e 1908-22), digitised by Google; HathiTrust item uiug.30112113997255.", 'notes': "Records as printed. Halftone illustrations at the heads of entry pages are recorded in the plates field of the entries they caption; the group photograph captioned 'POTTERY — THE MISSES OVERBECK' (PDF p. 192) matches no single entry and is staged in the work directory's unattributed-plates.json. Numbers 269, 297 and 348 are skipped in the printed sequence.", 'expect': {'total': 249, 'sections': {'Paintings': 148, 'Sculpture': 11, 'Applied Arts': 8, 'Indiana Keramic Club': 82}, 'no_lender': 233, 'no_medium': 195, 'no_title': 0, 'no_artist': 0}, 'series': 'John Herron Art Institute — Annual Exhibitions of Works by Indiana Artists · Indianapolis'},
    {'id': 'indianapolis-herron-1920', 'file': 'indianapolis-herron-1920.json', 'title': 'Catalog of the Thirteenth Annual Exhibition of Works by Artists of Indiana', 'subtitle': 'As printed in the original exhibition catalogue (1920)', 'venue': 'John Herron Art Institute', 'dates': 'March 7 – April 4, 1920', 'year': 1920, 'organiser': 'John Herron Art Institute', 'label': 'Herron, Indianapolis 1920', 'source': "Title page (PDF p. 196): 'CATALOG / OF THE / THIRTEENTH / ANNUAL / EXHIBITION / OF WORKS BY / ARTISTS OF / INDIANA / AT THE / JOHN HERRON / ART INSTITUTE / INDIANAPOLIS / MARCH 7 TO APRIL 4 / 1920'. A foreword leaf headed 'The Tenth Annual Exhibition…' bound at PDF p. 211, after this catalogue's last entries, is a duplicate of the Tenth Annual's (1917) foreword leaf — a binder's displacement; it is not part of this catalogue and is documented under the 1917 exhibition. The Fourteenth Annual (1921) is NOT in this bound volume: no 1921 catalogue is bound between this Thirteenth Annual and the Fifteenth Annual of 1922, although the 1922 catalogue's prize lists record the 1921 awards, so the exhibition was held. Bound volume: 'Catalogues of the John Herron Art Institute exhibitions, 1908–1922', University of Illinois copy (spine: 708.1 In2e 1908-22), digitised by Google; HathiTrust item uiug.30112113997255.", 'notes': "Records as printed. The catalogue states (PDF p. 199): 'All works not otherwise specified are oil paintings' — records with an empty medium are oil paintings by that rule. No foreword or jury-committee leaf is printed in this catalogue as bound.", 'expect': {'total': 221, 'sections': {'Paintings': 152, 'Applied Arts': 63, 'Sculpture': 6}, 'no_lender': 208, 'no_medium': 158, 'no_title': 0, 'no_artist': 0}, 'series': 'John Herron Art Institute — Annual Exhibitions of Works by Indiana Artists · Indianapolis'},
    {'id': 'indianapolis-herron-1922', 'file': 'indianapolis-herron-1922.json', 'title': 'Catalog of the Fifteenth Annual Exhibition of Works by Indiana Artists', 'subtitle': 'As printed in the original exhibition catalogue (1922)', 'venue': 'John Herron Art Institute', 'dates': 'March 5 – April 22, 1922', 'year': 1922, 'organiser': 'John Herron Art Institute', 'label': 'Herron, Indianapolis 1922', 'source': "Title page (PDF p. 212): 'CATALOG / OF THE / FIFTEENTH / ANNUAL / EXHIBITION OF WORKS / BY INDIANA ARTISTS / AT THE / JOHN HERRON ART INSTITUTE / INDIANAPOLIS, MARCH FIFTH / TO APRIL TWENTY-SECOND / NINETEEN TWENTY-TWO'. The Fourteenth Annual (1921) is NOT in this bound volume — this Fifteenth Annual follows the Thirteenth (1920) directly; this catalogue's own prize lists (PDF pp. 214–215) record the 1921 Holcomb and Art Association awards, so the Fourteenth Annual was held but its catalogue is not bound here. Bound volume: 'Catalogues of the John Herron Art Institute exhibitions, 1908–1922', University of Illinois copy (spine: 708.1 In2e 1908-22), digitised by Google; HathiTrust item uiug.30112113997255.", 'notes': "Records as printed. No. 59 is printed twice (Bessie Hendricks, 'Coreopsis' and 'Sunny Weather') and no. 58 is never printed; both records stand as printed with the flag number_as_printed_duplicate. The catalogue is illustrated by a single plate, Wayman Adams's 'The Art Jury' (PDF p. 213), recorded in the plates field of catalogue no. 2.", 'expect': {'total': 197, 'sections': {'Paintings': 137, 'Sculpture': 3, 'Applied Arts': 57}, 'no_lender': 190, 'no_medium': 153, 'no_title': 0, 'no_artist': 0}, 'series': 'John Herron Art Institute — Annual Exhibitions of Works by Indiana Artists · Indianapolis'},
    {'id': 'indianapolis-western-artists-1910', 'file': 'indianapolis-western-artists-1910.json', 'title': 'Catalogue of the Fifteenth Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1910)', 'venue': 'John Herron Art Institute', 'dates': 'December 4-25, 1910', 'year': 1910, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Indianapolis 1910', 'source': "Bound volume of Society of Western Artists annual exhibition catalogues; HathiTrust scan (Columbia University, Avery Library copy; digitized by Google; the Avery Library stamp on the volume reads '1-5.13-16 18'). Received as the single PDF file 'Catalogue.pdf' (329 pp.). The annuals present are the 1st-5th, 13th, 14th, 15th (two catalogues), 16th and 18th; the 6th-12th and 17th annuals are NOT in this volume. Entry list: PDF pp. 219-231 of the bound volume.", 'notes': "Records as printed in the catalogue, permanently: catalogue numbers (including printed anomalies, flagged in record notes), artist headings with addresses as printed, titles, mediums and lenders as printed. The scan's embedded text layer was used as the parse aid (the regime sanctioned by the Exhibitions 5 SPEC for VM contention); every doubtful reading, absorbed heading and sequence break was arbitrated against the rendered page image. 'artist' is derived from the printed heading (inverted form; natural order in the 18th annual) and never replaces it. No sizes are printed in these catalogues, so 'size' is empty throughout; no buyers or prices are printed, so 'buyer', 'offer_price' and 'sale_price' are empty throughout (works were offered for sale by the artists - see apparatus).", 'expect': {'total': 231, 'sections': {'': 231}, 'no_lender': 231, 'no_medium': 140, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'london-institute-painters-1894', 'file': 'london-institute-painters-1894.json', 'title': 'Institute of Painters in Oil Colours. A Catalogue of the 12th Exhibition containing Illustrations by the Artists', 'subtitle': 'As printed in the original exhibition catalogue (1894)', 'venue': 'The Galleries, Piccadilly', 'dates': '1894–5 (title page: “Published at the Galleries, 1894-5”; no opening or closing dates are printed in the catalogue)', 'year': 1894, 'organiser': '', 'label': 'Institute of Painters in Oil Colours 1894', 'source': "Title page (PDF p. 20, read from the page image): “Institute of Painters in Oil Colours. A Catalogue of the 12th Exhibition containing Illustrations by the Artists. Piccadilly, London, W. Published at the Galleries, 1894-5. Price One Shilling.” Scan: Getty Research Institute copy via HathiTrust (gri.ark:/13960/t4dn8w652), digitised by the Internet Archive at the New York Public Library. The source file's name, “Annual exhibition of the New Society of Artists 2.pdf”, is FALSE: the book is the Institute of Painters in Oil Colours catalogue and has no relationship to any New Society of Artists catalogue. Copy defects: pencil tick marks beside a number of entries (among them nos. 118, 128, 144, 163, 467, 473, 484, 498, 505); an ink manuscript annotation “Cowper” above entry no. 423; the fore-edge of the Frederick Hollyer advertisement leaf (printed p. x) is clipped in the scan, losing some line-ends; no leaves are missing and the printed pagination is continuous.", 'notes': 'Records as printed in the catalogue, in the order and numbering printed (nos. 1–605, continuous across the West, Central and East Galleries). artist_heading is the artist line exactly as printed, including postnominals; artist is the same name without the postnominal tail. The catalogue prints no lenders, medium, dimensions or prices in the entries (prices of unsold pictures were obtainable from the Secretary under the printed conditions of sale), so lender, medium, size, buyer, offer_price and sale_price are empty throughout. “M.” after a name = Member of the Institute of Painters in Oil Colours; “R.I.” = Member of the Royal Institute of Painters in Water Colours (see the printed Catalogue Abbreviations in the apparatus).', 'expect': {'total': 605, 'sections': {'West Gallery': 184, 'Central Gallery': 205, 'East Gallery': 216}, 'no_lender': 605, 'no_medium': 605, 'no_title': 0, 'no_artist': 0}, 'series': 'Institute of Painters in Oil Colours · London'},
    {'id': 'london-ra-swedish-1924', 'file': 'london-ra-swedish-1924.json', 'title': 'Exhibition of Works by Swedish Artists 1880—1900', 'subtitle': 'As printed in the original exhibition catalogue (1924)', 'venue': 'Royal Academy of Arts', 'dates': 'January 15—February 15, 1924', 'year': 1924, 'organiser': '', 'label': 'Royal Academy Swedish Exhibition 1924', 'source': "Title page (PDF p. 8, image-verified at 200 dpi): 'ROYAL ACADEMY OF ARTS / EXHIBITION OF WORKS BY SWEDISH ARTISTS / 1880—1900 / LONDON / January 15—February 15 / 1924'. Colophon (title-page verso): 'Of this catalogue 15 copies are printed on Van Gelder paper'; 'STOCKHOLM 1924 / Kungl. Boktryckeriet. P. A. Norstedt & Söner / 233930'. Copy: New York Public Library copy, digitised by Google through HathiTrust (handle 2027/nyp.33433066216684), public domain. 117 PDF pages; entries on PDF pp. 30–79, plates on PDF pp. 80–111 (plate n on PDF p. 79+n).", 'notes': "Entries are arranged by room (Gallery No. 3, Gallery No. 4, Gallery No. 2, South Room, Gallery No. 1, Sculpture) and numbered continuously 1–411 across the whole catalogue; the room is recorded as the section. Within each room artists are alphabetical, each under a heading giving the artist's name and a short biographical note; artist_heading reproduces name and note as printed. The owner line is printed as 'Owner: X' after the title; where the catalogue prints ditto marks (» ») the lender is expanded from the preceding entry, per the Salons II / Amsterdam precedent. A trailing medium phrase printed as part of the entry line (e.g. '…, Bronze') is split into the medium field; titles are otherwise as printed. The catalogue prints no dimensions and no prices: size, buyer, offer_price and sale_price are empty throughout. A plate citation printed with an entry ('(Plate No. X)') is moved to the note field as 'Plate No. X.'. Parse regime (disclosed deviation): the records were parsed from the PDF's embedded HathiTrust text layer, geometrically re-sorted, under the SPEC's text-layer regime; every artist heading and every entry page (PDF pp. 30–79) was verified against the page image, and every plate caption was read from the image.", 'expect': {'total': 411, 'sections': {'Gallery No. 3': 106, 'Gallery No. 4': 64, 'Gallery No. 2': 58, 'South Room': 97, 'Gallery No. 1': 42, 'Sculpture': 44}, 'no_lender': 1, 'no_medium': 348, 'no_title': 0, 'no_artist': 0}, 'series': 'Royal Academy — Exhibition of Swedish Art · London'},
    {'id': 'london-tooth-18c-portraits', 'file': 'london-tooth-18c-portraits.json', 'title': 'Exhibition of 18th Century English Portraits', 'subtitle': 'As printed in the original exhibition catalogue', 'venue': '', 'dates': '', 'year': 1921, 'organiser': 'Arthur Tooth & Sons', 'label': 'Tooth — 18th-Century English Portraits', 'source': "Printed exhibition catalogue (title page: 'ARTHUR TOOTH & SONS LTD. — Exhibition of 18th Century English Portraits — London, 155 New Bond Street, W. — New York, 709 Fifth Avenue'), parsed from the catalogue itself. Scan: Frick Art Reference Library copy (perforated 'FRICK ART REFERENCE LIBRARY NEW YORK' stamp on every leaf; barcode label 3 1072 00149226 5; call-number label 'fmb E N48 T61 1921'), PDF produced by Adobe Acrobat 10.1.3 Paper Capture Plug-in, 8 June 2012. Four PDF pages only: title leaf, two catalogue leaves (nos. 1-7 and 8-14), and a blank back leaf carrying only library marks. Two copies of the scan were supplied (file md5 849838b0b575e5d336b74417e0f60e8a, 1,816,038 bytes; and 'Copy', md5 6a4731e3e09743610437a0d6d7313701, 1,815,715 bytes); compared page by page, their embedded page images (pixel-sample md5s), embedded text layers and 200 dpi renders are identical on all four pages, so the md5 difference is in the PDF container only. The first-named (original) copy was parsed. Copy defects: horizontal and vertical fold creases across the leaves; the perforated library stamp shows through at the head of both catalogue leaves, partially obscuring the first artist heading on each (both headings nonetheless legible at 300 dpi) and the end of the title of no. 1 (flagged reading_uncertain on that record).", 'notes': "The book prints no year, no dates and no holding gallery; those fields stand empty in the records. It is filed in the index under 1921 — the date in the Frick Art Reference Library call number of this copy — as a filing year only, not a printed one. Single numbered sequence, nos. 1-14, one work per artist heading, no sections (section is empty throughout), no sub-items. Field mapping: artist = the heading name in natural order as printed; artist_heading = the heading name line as printed, in ordinary case; the life-dates line printed directly under each heading is carried in artist_dates, exactly as printed (including the abbreviated forms '1727-88' and '1701-79'). Title as printed, including the descriptive continuations set on the title line ('Painted 1767', 'Painted 1785'); the separate printed lines that follow the size (engraving history, Royal Academy exhibition history, former collection) are carried in note. Medium is printed nowhere in the catalogue and is empty throughout. Size as printed (e.g. '50 x 40'; no unit is printed). Lender = the printed 'From the Collection of ...' line verbatim; four entries (nos. 4, 6, 8, 11) print no lender line and lender is empty. Buyer, offer_price and sale_price are present and empty: the catalogue prints no prices and no buyers. The title page prints no year, no exhibition dates and no statement of which of the firm's two galleries (London, 155 New Bond Street, W.; New York, 709 Fifth Avenue) held the exhibition, so year, dates, venue and place are honestly empty; the pencilled '1921' and the pencilled New York cataloguing note on the title page are Frick Art Reference Library annotations, not printed matter, and are recorded in the apparatus only.", 'expect': {'total': 14, 'sections': {'': 14}, 'no_lender': 4, 'no_medium': 14, 'no_title': 0, 'no_artist': 0}, 'series': 'Arthur Tooth & Sons · London'},
    {'id': 'manchester-royal-institution-modern-artists', 'file': 'manchester-royal-institution-modern-artists.json', 'title': 'The Exhibition of the Royal Manchester Institution, MDCCCXXXII: Modern Artists', 'subtitle': 'As printed in the original exhibition catalogue (1832)', 'venue': '', 'dates': 'MDCCCXXXII [1832]', 'year': 1832, 'organiser': '', 'label': 'Royal Manchester Institution 1832', 'source': "Title page as printed: 'THE EIGHTH / EXHIBITION / OF THE / ROYAL MANCHESTER INSTITUTION / MDCCCXXXII. / MODERN ARTISTS. / ADMITTANCE ONE SHILLING—CATALOGUE SIX-PENCE. / MANCHESTER: PRINTED BY LEECH AND CHEETHAM, MARKET-STREET.' Scan: HathiTrust gri.ark:/13960/t9870440m, Getty Research Institute copy, digitised by Internet Archive, generated at New York Public Library through HathiTrust 2026-11-24; PDF of 31 pages. The catalogue itself occupies PDF pp. 4-29 (title page, governors' admission terms, officers list, donations leaf, catalogue printed pp. 3-22, Exhibitors list printed pp. 23-26). Copy defects: two stray leaves (printed pp. 27-28, the tail of the Exhibitors list of a different, preceding bound catalogue whose entries run only to c. 399) are scanned BEFORE this catalogue's title page at PDF pp. 2-3 and are not part of this exhibition; PDF p. 30 is a blank leaf with show-through of a following bound item and PDF p. 31 is blank. This copy is heavily annotated in ink by a contemporary hand (plus-marks, crosses and verdicts against many entries, a long note at the head of printed p. 9), and carries one manuscript catalogue addition, no. 534, written below the printed FINIS.", 'notes': "Single continuous printed number sequence 1-533 across four room sections (First Room 1-213; Second Room 214-348; Great Room 349-524; Sculpture, &c. 525-533), plus one manuscript addition (no. 534) in this copy. The catalogue prints no artist headings: each entry is set title-first with the artist's name as a trailing attribution in italic, so 'artist' is that trailing attribution exactly as printed and 'artist_heading' repeats it (there is no fuller heading in the source). The catalogue prints no medium, size, lender or price fields as separate matter; descriptive matter printed within an entry (e.g. 'a Sketch in Clay', 'painted from Pebbles') stays in the title as printed, and small-type descriptive or verse matter printed under an entry is carried in 'note'. Governors who exhibit are distinguished in the catalogue by capital letters (headnote, printed p. 3); that distinction is recorded in the affected records' notes, the artist field itself being given in ordinary case throughout. Dates: the title page gives only the year MDCCCXXXII; no opening or closing dates are printed anywhere in the catalogue, and the venue is never named in the catalogue (the Institution's building is not mentioned), so venue and exact dates stay empty/unprinted rather than imported.", 'expect': {'total': 534, 'sections': {'First Room': 213, 'Second Room': 135, 'Great Room': 176, 'Sculpture, &c.': 10}, 'no_lender': 534, 'no_medium': 534, 'no_title': 0, 'no_artist': 1}, 'series': 'Royal Manchester Institution · Manchester'},
    {'id': 'midwest-faculty-artists-1976', 'file': 'midwest-faculty-artists-1976.json', 'title': 'Paintings and Sculpture by Midwest Faculty-Artists', 'subtitle': 'As printed in the original exhibition catalogue (1976)', 'venue': 'Krannert Art Museum, University of Illinois, Urbana-Champaign; Indiana University Art Museum, Bloomington Campus', 'dates': 'Krannert Art Museum, April 4 — May 2, 1976; Indiana University Art Museum, May 18 — July 3, 1976', 'year': 1976, 'organiser': '', 'label': 'Midwest Faculty Artists 1976', 'source': "Title page (PDF p. 6): “PAINTINGS AND SCULPTURE BY MIDWEST FACULTY-ARTISTS — An Exhibition — Krannert Art Museum, University of Illinois, Urbana-Champaign — April 4 — May 2, 1976 — Indiana University Art Museum, Bloomington Campus — May 18 — July 3, 1976.” NOTE: the Indiana closing date is July 3 as printed on the title page; the HathiTrust/CIP data printed on PDF p. 1 gives “May 18–July 5, 1976” and the Nov 24, 2026 intake inventory repeated July 5 — the title page arbitrates: July 3. Published [Urbana]: University of Illinois Office of Campus Publications, [1976] (CIP, PDF p. 1; colophon, PDF p. 73: production by the University of Illinois Office of Campus Publication [sic], printing by Andromeda Printing and Graphics). Scan: HathiTrust uiug.30112120097008, Google-digitised, University of Illinois at Urbana-Champaign copy, generated 2026-11-24 through the New York Public Library; PDF 77 pages, 24,493,901 bytes, md5 efc993e30d93449e60617dda8e1dd65e (identical in incoming/2026-11-24/ and incoming/2026-11-26-exhibitions-5/). Copy defects: PDF pp. 4, 5, 70, 74, 75, 76 are blank leaves; p. 3 is the owning library's stamp leaf and p. 77 its barcode leaf; the scan carries the HathiTrust/Google furniture on every leaf. Three reproductions reproduce extremely faintly in the scan (Donald King, Richard Lazzaro, Hylarie McMahon). No printed pagination anywhere in the book.", 'notes': "ONE exhibition with TWO showings, both recorded in the exhibition object as printed on the title page; the same 60 works are catalogued once. The catalogue prints NO catalogue numbers: each artist occupies one page (PDF pp. 10–69, alphabetical by artist) carrying a full-page reproduction above a three-column text block — artist heading (left), biographical note (centre, not a record field), and the work block (right): title in italics, then medium, dimensions and a “Lent by …” line. Records are therefore unnumbered by design: no = “” with flag “unnumbered_as_printed” throughout, and the sequence reconciles by page and alphabet, 60 pages = 60 artists = 60 works. Numbers that look like catalogue numbers in three titles (“Structurist Relief #106”, “Performing Sculpture #3”, “Untitled Iowa City Landscape #15”, “Construction Number 224”, “The Artist in Search of a Myth # 4”) are parts of the titles as printed and are recorded in title, never in no. lender = the printed “Lent by …” line without the words “Lent by”; where the line continues “: Courtesy of …”, the whole line is lender, as printed. section = “” throughout (single sequence, no sections). Prices: none printed; buyer / offer_price / sale_price empty throughout. Plates: the reproduction on each entry page is the work's plate — the page itself is the caption evidence (heading + work block on the same page); caption in the plate entry is the work block as printed, prefixed by the artist's name.", 'expect': {'total': 60, 'sections': {'': 60}, 'no_lender': 0, 'no_medium': 0, 'no_title': 0, 'no_artist': 0}, 'series': 'Midwest Faculty Artists · 1976'},
    {'id': 'modern-belgian-artists', 'file': 'modern-belgian-artists.json', 'title': 'Catalogue of an Exhibition of Work by Modern Belgian Artists', 'subtitle': 'As printed in the original exhibition catalogue (1915)', 'venue': 'Public Art Galleries, Brighton', 'dates': 'April to July, 1915', 'year': 1915, 'organiser': '', 'label': 'Modern Belgian Artists, Brighton 1915', 'source': "Title page (PDF p. 8; the same title is repeated on the front cover, PDF p. 4): « PUBLIC ART GALLERIES, BRIGHTON. CATALOGUE OF AN Exhibition of Work BY Modern Belgian Artists. Under the Patronage of HIS MAJESTY THE KING OF THE BELGIANS. APRIL TO JULY, 1915. Price 3d. » The Notice (PDF pp. 10–11), signed Henry D. Roberts, Director, states the exhibition would open to the public on April 26th for about three months. Scan: HathiTrust (hdl.handle.net/2027/uc2.ark:/13960/t8v988t6v), generated at New York Public Library through HathiTrust 2026-11-24; original from the University of California (UC-NRLF copy, barcode B 3 837 343, shelfmark N6968 B7); file 'Catalogue of an exhibition of work by modern Belgian artists.pdf', 18,175,372 bytes, md5 b4192bc4b71d77a8814cb9fe61788455, 55 PDF pages; Exhibitions 5 intake, Nov 26, 2026. Copy defects: the copy is bound in library boards, so the catalogue's own covers are not present as publisher's wrappers — the front board carries the UC ex-libris bookplate (PDF p. 3) and the back board the UC Berkeley loan slip and charge pocket (PDF pp. 53–54); faint perforated-stamp show-through on the title and committee leaves; two blank leaves before the frontispiece (PDF pp. 5–6) and one blank leaf after the Index (PDF p. 52); light show-through throughout. The copy is otherwise complete: all leaves present and the catalogue sequence 1–158 intact.", 'notes': "Single continuous printed sequence 1–158 (PDF pp. 29–41, printed pp. 22–34), divided by the catalogue's own room and class headings into six sections, recorded in the section field as printed: Room I — Oils (nos. 1–40); Room II — Oils, &c. (nos. 41–77); Room III — Water Colours, Etchings, &c. (nos. 78–134); Statuary — Room I (nos. 135–145); Statuary — Room II (nos. 146–152); Statuary — Room III (nos. 153–158). Each entry stands under a printed artist heading (the artist's name alone, in bold, with no birthplace, teacher or address matter); artist_heading is that heading verbatim and artist is the same name in natural order, with the prefix 'The late' — part of five headings — carried in artist_heading only. A parenthetical medium or format printed as part of the entry line (e.g. '(Etching)', '(Bronze)', '(three in one frame)') is kept in title as printed, house practice for this catalogue form; the catalogue prints no separate medium or dimension field for any entry, so medium and size are empty throughout. It prints no prices against entries (the Notice states that practically all the exhibits were for sale, with a 10 per cent deposit — a general statement, not a per-work price), so buyer, offer_price and sale_price are empty throughout. Only two entries print a lender line: no. 19 ('Lent by the Royal Museum, Brussels') and no. 60 ('Lent by Dr. Vintras'), recorded verbatim in lender. Indented commentary paragraphs printed under an entry are transcribed in note. No. 29's heading is printed 'A. Deiaunois' (for Delaunois, correctly printed at nos. 4, 35, 48 and 100) and nos. 29 and 35 carry the identical title 'Benedictine life (three in one frame)' — both stand as printed. No. 124 prints the American spelling '(Colored etching)' against '(Coloured etching)' elsewhere — as printed.", 'expect': {'total': 158, 'sections': {'Room I — Oils': 40, 'Room II — Oils, &c.': 37, 'Room III — Water Colours, Etchings, &c.': 57, 'Statuary — Room I': 11, 'Statuary — Room II': 7, 'Statuary — Room III': 6}, 'no_lender': 156, 'no_medium': 158, 'no_title': 0, 'no_artist': 0}, 'series': 'Modern Belgian Artists · Brighton'},
    {'id': 'montreal-1889-english-loan', 'file': 'montreal-1889-english-loan.json', 'title': 'Catalogue — Loan Exhibition of Oil Paintings by English Artists', 'subtitle': 'As printed in the original exhibition catalogue (1889)', 'venue': '', 'dates': 'December, 1889', 'year': 1889, 'organiser': '', 'label': 'Montreal English Loan Exhibition 1889', 'source': 'Cover (PDF p. 6; there is no separate title page): « Art Association of Montreal. Catalogue — Loan Exhibition of Oil Paintings by English Artists. December, 1889. » Cover verso imprint (PDF p. 7): « Printed by D. Bentley & Co., Fine Job Printers, 1746 Notre Dame Street, Montreal. » Scan: HathiTrust handle aeu.ark:/13960/t8mc9qt26, a CIHM/ICMH microfiche reproduction (© 1987) of the University of Alberta copy, digitised by Internet Archive; 58 PDF pages. Copy defects: blank microfiche frames are interleaved between the catalogue leaves at PDF pp. 11, 13, 15, 17, 19, 21, 23, 25, 27, 29, 31, 33, 35, 37, 39 and 41 (the intake inventory named only PDF pp. 15, 17, 35, 39, 41); the printed pagination of the catalogue proper runs continuously 3–19 across them, the prose and the entry sequence run unbroken across every frame boundary, and the frames visually confirmed blank (PDF pp. 11, 13, 15, 17, 35, 41) are empty leaves — fiche spacers, not missing text. Microfiche image quality is soft throughout. Printed pagination: Introduction unpaginated (PDF pp. 8–9); catalogue proper printed pp. 3–19; officers printed p. 20; advertisements printed pp. 21–32 and on the back cover.', 'notes': "A prose catalogue: artists in alphabetical order, each with a biographical essay, the works numbered continuously 1–35 inside the text. Two printed section headings divide the sequence: “Oil Paintings.” (printed p. 3, nos. 1–34) and “Drawing.” (printed p. 19, no. 35 only); section is recorded as printed (“Oil Paintings” / “Drawing”). The catalogue prints no lender, medium or dimensions against any entry — lenders are thanked collectively in the Introduction (see apparatus) — so lender, medium and size are empty throughout; buyer, offer_price and sale_price are empty throughout. Pictures for sale are marked with an asterisk (*) before the number; the Introduction states the convention (“Pictures marked with an asterisk (*) are for sale, particulars to be obtained from the Secretary”), and it is recorded in the note of each asterisked record (nos. 3, 6, 7, 16, 17, 19, 20, 21, 24, 27, 31) — no price figure is printed anywhere, and none is invented. Notes carry only matter printed with or directly about the individual work (exhibition history, subject explanations, quotations); the biographical essays themselves are not republished in the records but stand behind the artist_heading transcriptions. The catalogue never names its venue, so venue is empty (see apparatus venue_note). Records were transcribed from the page images, read in full for every leaf; the PDF's embedded text layer served as a cross-check only.", 'expect': {'total': 35, 'sections': {'Oil Paintings': 34, 'Drawing': 1}, 'no_lender': 35, 'no_medium': 35, 'no_title': 0, 'no_artist': 0}, 'series': 'Art Association of Montreal — Loan Exhibition · Montreal'},
    {'id': 'new-york-dickens-centenary-1912', 'file': 'new-york-dickens-centenary-1912.json', 'title': 'Dickens Centenary Exhibition of Old Masters: Catalogue of Paintings', 'subtitle': 'As printed in the original exhibition catalogue (1912)', 'venue': 'The New Allom Galleries, 19 East 52nd Street', 'dates': '1912', 'year': 1912, 'organiser': '', 'label': 'Dickens Centenary, New York 1912', 'source': "Title page (PDF p. 1) transcribed from the page image: 'Dickens Centenary Exhibition of Old Masters / CATALOGUE OF PAINTINGS / At The New Allom Galleries / 19 East 52nd Street / New York / 1912'. The embedded text layer garbles the gallery name ('The New All om Galleries'); the page image reads 'The New Allom Galleries' unambiguously, confirmed by the manuscript library note on the same leaf ('New york (City). Allom galleries [Catalogues]') and by lender Charles Allom, Esq. (No. 19). No exhibition run dates, organising body, committee, printer or catalogue price are printed anywhere in the volume; dates are therefore recorded only as the title-page year 1912. Scan provenance: Frick Art Reference Library copy (perforated stamp 'FRICK ART REFERENCE LIBRARY NEW YORK' on title leaf and p. 15, show-through on versos); PDF producer Adobe Acrobat 10.1.3 Paper Capture Plug-in, created 2012-06-08. Two PDF copies held (see BUILD-REPORT.md copy comparison): file md5 8fa1e3f5444bf626cc83d533fa5c435c (8,523,880 bytes, parsed) and md5 e8ec202badeaeb7ad51a8a248c7a9d7d (8,523,716 bytes, ' Copy'); all 16 pages render pixel-identical between the copies at 72 dpi, so the md5 difference is confined to file structure/metadata and no content differs. Copy defects: Frick perforated stamp overlays the artist line of No. 65 (read through the perforations); manuscript pencil annotations (library filing note on title page; check marks against Nos. 23, 51, 52; 'Thomas' written above the printed 'James' Hudson at No. 58); show-through of the perforated stamp on blank versos (PDF pp. 2 and 16); p. 3 carries a manuscript '2043' at head and a vertical gift inscription in the left margin. No leaves missing; printed pagination 3-15 continuous.", 'notes': "Single numbered sequence 1-70 plus one inserted sub-item 9a (own record, sub_of='9'), hung in five named rooms; section gives the room in force at each entry as printed (Chippendale Room, Georgian Room, William and Mary Room, Jacobean Room, Vestibule). The catalogue's layout is inverted against the usual pattern: number + title at left, artist name in italic at right with the artist's dates beneath, lender in italic centred below, followed by descriptive text. There are no separate artist headings; artist_heading here = the printed artist line plus its printed dates, verbatim. The catalogue prints no medium and no dimensions for any entry, so medium and size are empty throughout; it prints no prices, so buyer/offer_price/sale_price are empty throughout. note carries the entry's work-specific printed statements (exhibited history, collection/provenance lines, identifying remarks) transcribed from the page image with line-break hyphenation resolved; the catalogue's generic biographical essays on each artist are not transcribed in full (see BUILD-REPORT.md). No. 30 artist surname is printed 'Barbissi' and No. 51 'Soddoma' (double d) as printed. The Jacobean Room heading (p. 8) carries the sub-heading 'From the Turin Exhibition'.", 'expect': {'total': 71, 'sections': {'Chippendale Room': 10, 'Georgian Room': 13, 'William and Mary Room': 19, 'Jacobean Room': 19, 'Vestibule': 10}, 'no_lender': 5, 'no_medium': 71, 'no_title': 0, 'no_artist': 2}, 'series': 'Dickens Centenary Exhibition · New York'},
    {'id': 'new-york-new-society-1920', 'file': 'new-york-new-society-1920.json', 'title': 'Second Annual Exhibition of the New Society of Artists', 'subtitle': 'As printed in the original exhibition catalogue (1920)', 'venue': 'Galleries of E. Gimpel & Wildenstein, 647 Fifth Avenue', 'dates': 'November 8 to November 27', 'year': 1920, 'organiser': '', 'label': 'New Society of Artists, New York 1920', 'source': "Title page (PDF p. 4, printed p. 3): « SECOND ANNUAL EXHIBITION / of the / NEW SOCIETY OF ARTISTS / November 8 to November 27 / At the Galleries of / E. GIMPEL & WILDENSTEIN / 647 FIFTH AVENUE, NEW YORK ». The title page prints NO year. The year 1920 rests on: (1) the Ohio State University library call number « N600 N55 1920 » written at the head of the catalogue list (printed p. 4) and printed on the OSU barcode label on the back cover (« ANNUAL EXHIBITION / N600N55 / 001 / 1920 »); and (2) the HathiTrust record for this copy (Ohio State University, osu.32435019293638, https://hdl.handle.net/2027/osu.32435019293638). Scan: HathiTrust / Google-digitised copy of the Ohio State University Library exemplar, 61 PDF pages; file 'Annual exhibition of the New Society of Artists.pdf', 7,080,692 bytes, md5 42d84ae6db981578657a3d085276f2b3; Exhibitions 5 intake, Nov 26, 2026. Copy defects: the left column of printed p. 4 is badly faded — the printed numbers of nos. 5, 7, 9, 11 and 12 are illegible and are restored from the unbroken sequence (flagged number_inferred on those records), and several headings/titles on that page are faint though legible; a library date-due slip (DEMCO) pasted over the advertisement on printed p. 58 hides most of that page (see advertisements); Ohio State University library stamps and labels on PDF pp. 1–3 and the back cover; library accession stamp « A 62788 » at the foot of printed p. 5. The copy is otherwise complete: binding covers, title page, the full catalogue list (printed pp. 4–7), the whole plate section (printed pp. 8–57, 50 leaves) and the final advertisement leaf (printed p. 58) are all present.", 'notes': "Single continuous printed sequence 1–117 under the heading « Catalog of the Exhibition » (printed pp. 4–7, PDF pp. 5–8), arranged under artist headings in two columns per page; the heading order is as printed and is not strictly alphabetical (the list opens with Robinson–Young before Beach–Frieseke). Each entry prints only its number and title: the catalogue prints no lender, medium, dimensions or prices, so lender, medium, size, buyer, offer_price and sale_price are empty throughout, and there are no section divisions, so section is empty throughout. Headings and titles are printed in capitals / bold and are recorded in ordinary case with wording and punctuation as printed; the terminal full stop of each printed title is treated as catalogue punctuation and dropped. The catalogue's plate section (printed pp. 8–57) reproduces one work per leaf, captioned « <title> by <artist> » without catalogue numbers; most plates reproduce works OTHER than the exhibited entries. A plate is attached to a record only where its caption's artist and title match the entry (21 of 50); the 29 unattached plates, with their captions and reasons, are listed in the build report. Dates are as printed on the title page, which names no year; year 1920 is supplied on the basis stated in the source field.", 'expect': {'total': 117, 'sections': {'': 117}, 'no_lender': 117, 'no_medium': 117, 'no_title': 0, 'no_artist': 0}, 'series': 'New Society of Artists · New York'},
    {'id': 'new-york-union-league-paintings', 'file': 'new-york-union-league-paintings.json', 'title': 'A General Exhibition of Paintings', 'subtitle': 'As printed in the original exhibition catalogue (1902)', 'venue': 'The Union League Club', 'dates': 'April the Tenth, Eleventh and Twelfth, MCMII', 'year': 1902, 'organiser': '', 'label': 'Union League Club, New York 1902', 'source': "Cover: « A GENERAL EXHIBITION OF PAINTINGS / THE UNION LEAGUE CLUB / NEW YORK » beneath the Club's 'ULC' seal. Title page (PDF p. 3): « A GENERAL EXHIBITION OF PAINTINGS / THE UNION LEAGUE CLUB / NEW YORK / APRIL THE TENTH, ELEVENTH AND TWELFTH, MCMII » — i.e. 10, 11 and 12 April 1902. Scan: Frick Art Reference Library copy, 16 PDF pages (ABBYY FineReader 10 PDF, 2011); file 'A general exhibition of paintings - The Union League.pdf', 7,308,847 bytes, md5 c81a5d5456315812fde5926b998e7142; Exhibitions 5 intake, Nov 26, 2026. Copy defects: perforated stamp 'FRICK ART REFERENCE LIBRARY / NEW YORK' across the title page; Frick barcode sticker '3 1072 00225364 1' on the back cover; pencil library call number 'E= N48 Un3 1902' and pencilled heading 'New York. Union league club.' on the cover; blue ink number '62179' stamped over the CATALOGUE heading (PDF p. 5); pencil inscription 'Gift Henry S. Leachman, 1/16/51' (surname reading uncertain) in the left margin of the first catalogue page; deckle edges and show-through on the blank leaves. The copy is otherwise complete: all 16 leaves present and the catalogue sequence 1–53 intact.", 'notes': "Single continuous printed sequence 1–53 under the heading « CATALOGUE » (PDF pp. 5–11), arranged alphabetically by artist (Abbey–Wyant). Each entry prints its number, title, artist name and a lender line of the form 'LOANED BY …'; the lender field records the party named after that prefix, in ordinary case, exactly as printed — 'The Artist' where the work was lent by its artist. There are no separate artist headings: the artist name is printed within each entry, so artist_heading repeats the artist name as printed. Titles and artist names are printed in capitals and are recorded in ordinary case, with wording, punctuation and accents as printed. The catalogue prints no medium, dimensions or prices, so medium, size, buyer, offer_price and sale_price are empty throughout. There are no section divisions, so section is empty throughout.", 'expect': {'total': 53, 'sections': {'': 53}, 'no_lender': 0, 'no_medium': 53, 'no_title': 0, 'no_artist': 0}, 'series': 'Union League Club · New York'},
    {'id': 'poland-spring-1902', 'file': 'poland-spring-1902.json', 'title': 'Eighth Annual Exhibition of Paintings by Prominent Artists at the Poland Spring Art Gallery, Maine State Building, South Poland, Maine, 1902', 'subtitle': 'As printed in the original exhibition catalogue (1902)', 'venue': 'Poland Spring Art Gallery, Maine State Building', 'dates': '1902', 'year': 1902, 'organiser': 'Poland Spring Art Gallery', 'label': 'Poland Spring 1902', 'source': 'Title page (PDF p12): «EIGHTH ANNUAL EXHIBITION OF PAINTINGS... By Prominent Artists At the Poland Spring Art Gallery Maine State Building South Poland, Maine, 1902 HIRAM RICKER & SONS (Incorporated)». Scan: HathiTrust hdl.handle.net/2027/hvd.32044034898296, Harvard University (Fine Arts Library, Fogg Art Museum) copy, 55 PDF pages. Copy: Harvard Fine Arts Library stamp dated AUG 20 1974 on the notices leaf (PDF p13); the plate leaves are interleaved through the Index to Artists; six plate leaves are printed sideways in the book (see build report); the copy is otherwise complete and legible. Bound alone (not with another annual).', 'notes': "One numbered sequence of paintings, nos. 1–102, plus two sub-numbered miniatures printed as “54, A” and “54 B” (records 54A and 54B, each with sub_of “54”). A centred location line printed under some entries (Head of Stairway / Stairway / Balcony / First Balcony) is carried in note. A trailing parenthetical that is a medium alone — (Miniature) / (Miniatures), nos. 51–54B — is carried in medium. The unnumbered Casts list (printed pp. 11–12) follows the paintings: 8 records under 5 artist headings, no = “” (unnumbered by design), section “Casts”, each with its printed location line (Alcove B / Alcove E / Alcove D / Stairway) in note; a trailing (Bas-Relief) parenthetical is carried in medium. The catalogue prints no dimensions and no prices (prices were given at the Library, per the notices leaf), so size, buyer, offer_price and sale_price are empty throughout. There are no artist headings in the paintings list — the artist is printed per entry in the right column; artist_heading repeats the entry's printed attribution. Titles were printed in capitals and are recorded in ordinary (title) case; wording and spelling stand as printed. The Index to Artists that follows (biographical entries keyed to catalogue numbers) is apparatus, not records; it was used only as an internal cross-check and nothing was imported from it.", 'expect': {'total': 112, 'sections': {'': 104, 'Casts': 8}, 'no_lender': 112, 'no_medium': 102, 'no_title': 0, 'no_artist': 0}, 'series': 'Poland Spring Art Gallery — Annual Exhibitions · South Poland, Maine'},
    {'id': 'poland-spring-1908', 'file': 'poland-spring-1908.json', 'title': 'Fourteenth Annual Exhibition of Paintings by Prominent Artists at the Poland Spring Art Gallery, Maine State Building, South Poland, Maine, 1908', 'subtitle': 'As printed in the original exhibition catalogue (1908)', 'venue': 'Poland Spring Art Gallery, Maine State Building', 'dates': '1908', 'year': 1908, 'organiser': 'Poland Spring Art Gallery', 'label': 'Poland Spring 1908', 'source': 'Title page (PDF p12 of the bound 1908–1909 volume): «Fourteenth Annual Exhibition of Paintings By Prominent Artists At the Poland Spring Art Gallery Maine State Building South Poland, Maine 1908 Hiram Ricker & Sons (Incorporated)». Scan: HathiTrust hdl.handle.net/2027/hvd.32044034898288, Harvard University copy, bound volume of 167 PDF pages containing the 1908 annual (PDF pp. 8–89) followed by the 1909 annual (PDF pp. 90–159); library leaves at both ends. Copy: Harvard College Library stamp dated JUL 27 1908 on the notices leaf (PDF p13); one plate leaf is printed sideways in the book (PDF p86, no. 9); the copy is otherwise complete and legible.', 'notes': "One numbered sequence of paintings, nos. 1–167, followed by a lettered Sculpture sequence A–N under the printed heading “Sculpture” (PDF p31). A “Miniatures” heading printed before no. 139 (PDF p27) governs nos. 139–167 without interruption until the Sculpture heading; those records carry section “Miniatures”, the rest of the paintings section “”. Lender lines printed in parentheses under an entry are carried in lender without the outer parentheses. The catalogue prints no dimensions and no prices (prices were given at the Library, per the notices leaf), so size, buyer, offer_price and sale_price are empty throughout. There are no artist headings in the list — the artist is printed per entry in the right column; artist_heading repeats the entry's printed attribution. Titles were printed in capitals and are recorded in ordinary (title) case; wording and spelling stand as printed. The Index to Artists that follows the list (biographical entries keyed to catalogue numbers, plate leaves interleaved) is apparatus, not records; it was used only as an internal cross-check and nothing was imported from it.", 'expect': {'total': 181, 'sections': {'': 138, 'Miniatures': 29, 'Sculpture': 14}, 'no_lender': 175, 'no_medium': 181, 'no_title': 0, 'no_artist': 0}, 'series': 'Poland Spring Art Gallery — Annual Exhibitions · South Poland, Maine'},
    {'id': 'poland-spring-1909', 'file': 'poland-spring-1909.json', 'title': 'Fifteenth Annual Exhibition of Paintings by Prominent Artists at the Poland Spring Art Gallery, Maine State Building, South Poland, Maine, 1909', 'subtitle': 'As printed in the original exhibition catalogue (1909)', 'venue': 'Poland Spring Art Gallery, Maine State Building', 'dates': '1909', 'year': 1909, 'organiser': 'Poland Spring Art Gallery', 'label': 'Poland Spring 1909', 'source': 'Title page (PDF p94 of the bound 1908–1909 volume): «Fifteenth Annual Exhibition of Paintings By Prominent Artists At the Poland Spring Art Gallery Maine State Building South Poland, Maine 1909 Hiram Ricker & Sons (Incorporated)». Scan: HathiTrust hdl.handle.net/2027/hvd.32044034898288, Harvard University copy, bound volume of 167 PDF pages containing the 1908 annual (PDF pp. 8–89) followed by the 1909 annual (PDF pp. 90–159); library leaves at both ends. Copy: Harvard College Library stamp dated JUL 27 1909 and the word “Gratis” on the notices leaf (PDF p95); three plate leaves are printed sideways in the book (PDF pp. 98, 118, 130); the copy is otherwise complete and legible.', 'notes': "One numbered sequence of paintings, nos. 1–164, followed by a lettered Sculpture sequence A–I under the printed heading “Sculpture” (PDF p113). A “Miniatures” heading printed before no. 144 (PDF p109) governs nos. 144–164 without interruption until the Sculpture heading; those records carry section “Miniatures”, the rest of the paintings section “”. Lender lines printed in parentheses under an entry are carried in lender without the outer parentheses. The plate caption for no. 60 adds “Permanent Poland Spring Collection”, carried in that record's note. The catalogue prints no dimensions and no prices (prices were given at the Library, per the notices leaf), so size, buyer, offer_price and sale_price are empty throughout. There are no artist headings in the list — the artist is printed per entry in the right column; artist_heading repeats the entry's printed attribution. Titles were printed in capitals and are recorded in ordinary (title) case; wording and spelling stand as printed — including the artist spelling “Rhoda Holmes Nichoils” at no. 5 (elsewhere in the volume “Nicholls”). The Index to Artists that follows the list (biographical entries keyed to catalogue numbers, plate leaves interleaved) is apparatus, not records; it was used only as an internal cross-check and nothing was imported from it.", 'expect': {'total': 173, 'sections': {'': 143, 'Miniatures': 21, 'Sculpture': 9}, 'no_lender': 171, 'no_medium': 173, 'no_title': 0, 'no_artist': 0}, 'series': 'Poland Spring Art Gallery — Annual Exhibitions · South Poland, Maine'},
    {'id': 'poland-spring-1910', 'file': 'poland-spring-1910.json', 'title': 'Sixteenth Annual Exhibition of Paintings and Sculpture by Prominent Painters and Sculptors', 'subtitle': 'As printed in the original exhibition catalogue (1910)', 'venue': 'Poland Spring Art Gallery, Maine State Building', 'dates': '1910', 'year': 1910, 'organiser': 'Poland Spring Art Gallery', 'label': 'Poland Spring 1910', 'source': 'Title page: « Sixteenth Annual Exhibition of Paintings and Sculpture By Prominent Painters and Sculptors At the Poland Spring Art Gallery, Maine State Building, South Poland, Maine, 1910. Hiram Ricker & Sons (Incorporated) ». Cover title: « Exhibition of American Art, Poland Spring, Maine, 1910, Maine State Building ». Scan: HathiTrust / Harvard University (Fine Arts Library, Fogg Art Museum) copy, bound volume « 1910 1911.pdf », PDF pp. 8–82 of the bound volume (cover, title page, catalogue pp. 5–15, Index pp. 16–43). Copy defects: Harvard library stamps and shelfmarks on front matter; a pasted newspaper notice precedes the 1913 title page; plate leaves are bound in among the catalogue pages, each followed by a blank verso; the scans are otherwise complete and legible.', 'notes': "Catalogue list in three (1910, 1911) or four (1912, 1913, with Water Colors and Pastels) separately numbered sequences: the main Third Floor list (arabic numbers), Miniatures (arabic numbers restarting at 1), Water Colors and Pastels where present (arabic, restarting at 1), and Sculpture (letters A–X in 1910/1911; arabic numbers in 1912/1913). Numbers repeat across sections by design and are distinguished by the section field. The catalogue prints no medium, size or price per entry; prices were given at the Library (see apparatus). Lender lines are printed in parentheses under the entry. Records parsed from the HathiTrust text layer by word coordinates and verified against page images (see BUILD-REPORT.md); the OCR reads the printed arabic 1 and 11 in some fonts as I / II — verified as arabic numerals on the page images. Titles are transcribed in ordinary case from the catalogue's display capitals.", 'expect': {'total': 177, 'sections': {'': 138, 'Miniatures': 17, 'Sculpture': 22}, 'no_lender': 170, 'no_medium': 177, 'no_title': 0, 'no_artist': 0}, 'series': 'Poland Spring Art Gallery — Annual Exhibitions · South Poland, Maine'},
    {'id': 'poland-spring-1911', 'file': 'poland-spring-1911.json', 'title': 'Seventeenth Annual Exhibition of Paintings and Sculpture by Prominent Painters and Sculptors', 'subtitle': 'As printed in the original exhibition catalogue (1911)', 'venue': 'Poland Spring Art Gallery, Maine State Building', 'dates': '1911', 'year': 1911, 'organiser': 'Poland Spring Art Gallery', 'label': 'Poland Spring 1911', 'source': 'Title page: « Seventeenth Annual Exhibition of Paintings and Sculpture By Prominent Painters and Sculptors At the Poland Spring Art Gallery, Maine State Building, South Poland, Maine, 1911. Hiram Ricker & Sons (Incorporated) ». Cover title: « Exhibition of American Art, Poland Spring, Maine, 1911, Maine State Building ». Scan: HathiTrust / Harvard University (Fine Arts Library, Fogg Art Museum) copy, bound volume « 1910 1911.pdf », PDF pp. 90–169 of the bound volume (cover, title page, catalogue pp. 5–16, Index pp. 17–42). Copy defects: Harvard library stamps and shelfmarks on front matter; a pasted newspaper notice precedes the 1913 title page; plate leaves are bound in among the catalogue pages, each followed by a blank verso; the scans are otherwise complete and legible.', 'notes': "Catalogue list in three (1910, 1911) or four (1912, 1913, with Water Colors and Pastels) separately numbered sequences: the main Third Floor list (arabic numbers), Miniatures (arabic numbers restarting at 1), Water Colors and Pastels where present (arabic, restarting at 1), and Sculpture (letters A–X in 1910/1911; arabic numbers in 1912/1913). Numbers repeat across sections by design and are distinguished by the section field. The catalogue prints no medium, size or price per entry; prices were given at the Library (see apparatus). Lender lines are printed in parentheses under the entry. Records parsed from the HathiTrust text layer by word coordinates and verified against page images (see BUILD-REPORT.md); the OCR reads the printed arabic 1 and 11 in some fonts as I / II — verified as arabic numerals on the page images. Titles are transcribed in ordinary case from the catalogue's display capitals.", 'expect': {'total': 173, 'sections': {'': 128, 'Miniatures': 21, 'Sculpture': 24}, 'no_lender': 163, 'no_medium': 173, 'no_title': 0, 'no_artist': 1}, 'series': 'Poland Spring Art Gallery — Annual Exhibitions · South Poland, Maine'},
    {'id': 'poland-spring-1912', 'file': 'poland-spring-1912.json', 'title': 'Eighteenth Annual Exhibition of Paintings and Sculpture by Prominent Painters and Sculptors', 'subtitle': 'As printed in the original exhibition catalogue (1912)', 'venue': 'Poland Spring Art Gallery, Maine State Building', 'dates': '1912', 'year': 1912, 'organiser': 'Poland Spring Art Gallery', 'label': 'Poland Spring 1912', 'source': 'Title page: « Eighteenth Annual Exhibition of Paintings and Sculpture By Prominent Painters and Sculptors At the Poland Spring Art Gallery, Maine State Building, South Poland, Maine, 1912. Hiram Ricker & Sons (Incorporated) ». Cover title: « Exhibition of American Art, Poland Spring, Maine, 1912, Maine State Building ». Scan: HathiTrust / Harvard University (Fine Arts Library, Fogg Art Museum) copy, bound volume « 1912 1913.pdf », PDF pp. 6–84 of the bound volume (cover, title page, catalogue pp. 5–16, Index pp. 17–47). Copy defects: Harvard library stamps and shelfmarks on front matter; a pasted newspaper notice precedes the 1913 title page; plate leaves are bound in among the catalogue pages, each followed by a blank verso; the scans are otherwise complete and legible.', 'notes': "Catalogue list in three (1910, 1911) or four (1912, 1913, with Water Colors and Pastels) separately numbered sequences: the main Third Floor list (arabic numbers), Miniatures (arabic numbers restarting at 1), Water Colors and Pastels where present (arabic, restarting at 1), and Sculpture (letters A–X in 1910/1911; arabic numbers in 1912/1913). Numbers repeat across sections by design and are distinguished by the section field. The catalogue prints no medium, size or price per entry; prices were given at the Library (see apparatus). Lender lines are printed in parentheses under the entry. Records parsed from the HathiTrust text layer by word coordinates and verified against page images (see BUILD-REPORT.md); the OCR reads the printed arabic 1 and 11 in some fonts as I / II — verified as arabic numerals on the page images. Titles are transcribed in ordinary case from the catalogue's display capitals.", 'expect': {'total': 185, 'sections': {'': 101, 'Water Colors and Pastels': 30, 'Miniatures': 24, 'Sculpture': 30}, 'no_lender': 176, 'no_medium': 185, 'no_title': 0, 'no_artist': 2}, 'series': 'Poland Spring Art Gallery — Annual Exhibitions · South Poland, Maine'},
    {'id': 'poland-spring-1913', 'file': 'poland-spring-1913.json', 'title': 'Nineteenth Annual Exhibition of Paintings and Sculpture by Prominent Painters and Sculptors', 'subtitle': 'As printed in the original exhibition catalogue (1913)', 'venue': 'Poland Spring Art Gallery, Maine State Building', 'dates': '1913', 'year': 1913, 'organiser': 'Poland Spring Art Gallery', 'label': 'Poland Spring 1913', 'source': 'Title page: « Nineteenth Annual Exhibition of Paintings and Sculpture By Prominent Painters and Sculptors At the Poland Spring Art Gallery, Maine State Building, South Poland, Maine, 1913. Hiram Ricker & Sons (Incorporated) ». Cover title: « Exhibition of American Art, Poland Spring, Maine, 1913, Maine State Building ». Scan: HathiTrust / Harvard University (Fine Arts Library, Fogg Art Museum) copy, bound volume « 1912 1913.pdf », PDF pp. 88–169 of the bound volume (cover, title page, newspaper notice of the catalogue pasted in, catalogue pp. 5–16, Index pp. 17–46). Copy defects: Harvard library stamps and shelfmarks on front matter; a pasted newspaper notice precedes the 1913 title page; plate leaves are bound in among the catalogue pages, each followed by a blank verso; the scans are otherwise complete and legible.', 'notes': "Catalogue list in three (1910, 1911) or four (1912, 1913, with Water Colors and Pastels) separately numbered sequences: the main Third Floor list (arabic numbers), Miniatures (arabic numbers restarting at 1), Water Colors and Pastels where present (arabic, restarting at 1), and Sculpture (letters A–X in 1910/1911; arabic numbers in 1912/1913). Numbers repeat across sections by design and are distinguished by the section field. The catalogue prints no medium, size or price per entry; prices were given at the Library (see apparatus). Lender lines are printed in parentheses under the entry. Records parsed from the HathiTrust text layer by word coordinates and verified against page images (see BUILD-REPORT.md); the OCR reads the printed arabic 1 and 11 in some fonts as I / II — verified as arabic numerals on the page images. Titles are transcribed in ordinary case from the catalogue's display capitals.", 'expect': {'total': 178, 'sections': {'': 104, 'Water Colors and Pastels': 29, 'Miniatures': 24, 'Sculpture': 21}, 'no_lender': 167, 'no_medium': 178, 'no_title': 0, 'no_artist': 2}, 'series': 'Poland Spring Art Gallery — Annual Exhibitions · South Poland, Maine'},
    {'id': 'poland-spring-1915', 'file': 'poland-spring-1915.json', 'title': 'Twenty-First Annual Exhibition of Paintings and Sculpture by Prominent Painters and Sculptors', 'subtitle': 'As printed in the original exhibition catalogue (1915)', 'venue': 'Poland Spring Art Gallery, Maine State Building', 'dates': '1915', 'year': 1915, 'organiser': 'Poland Spring Art Gallery', 'label': 'Poland Spring 1915', 'source': "Title page (PDF p. 12 of the bound volume): « Twenty-First Annual Exhibition of Paintings and Sculpture By Prominent Painters and Sculptors At the Poland Spring Art Gallery Maine State Building South Poland, Maine 1915 Hiram Ricker & Sons (Incorporated) ». Cover: « Exhibition of American Art, Poland Spring, Maine, 1915, Maine State Building ». Scan: HathiTrust hvd.32044034898254 (Harvard University / Fogg Art Museum, Fine Arts Library copy), digitised by Google; the library copy is bound with the 1916 annual (shelfmark FA 60.30 (1915-16) written on leaves). The source file is named '1914 1915.pdf' but contains NO 1914 catalogue: its two title pages read 1915 and 1916 (see schema_note). Copy defects: library stamps and shelfmarks on several leaves; a stray show-through numeral '32' on the first catalogue leaf (not part of the text).", 'notes': "The bound volume filed as '1914 1915' in fact binds the Twenty-First Annual Exhibition (1915) and the Twenty-Second (1916); no 1914 annual is present in this volume, and 1914 is NOT built from it. Each annual is built as its own exhibition. The catalogue list is in four separately numbered sequences, each restarting at 1: Third Floor (paintings, 1–120), Water Colors and Pastels (1–28), Miniatures (1–14), Sculpture (1–22); the section field names the sequence. Entries print number, title and artist only — no medium, size or price is printed in the list (prices were given at the Library, per the printed notice); medium/size/price fields are therefore empty throughout. Lender lines are printed parenthetically for six entries. Artist lines are blank as printed for Water Colors and Pastels nos. 2–4 and Sculpture no. 13 (the name Marcia Oakes Woodbury is printed against Water Colors no. 5 only and has not been carried up). Titles are printed in capitals and are rendered in ordinary case; wording and spelling stand as printed. Plates are attached only where the plate caption names the catalogue number, title and artist.", 'expect': {'total': 184, 'sections': {'Third Floor': 120, 'Water Colors and Pastels': 28, 'Miniatures': 14, 'Sculpture': 22}, 'no_lender': 178, 'no_medium': 184, 'no_title': 0, 'no_artist': 4}, 'series': 'Poland Spring Art Gallery — Annual Exhibitions · South Poland, Maine'},
    {'id': 'poland-spring-1916', 'file': 'poland-spring-1916.json', 'title': 'Twenty-Second Annual Exhibition of Paintings and Sculpture by Prominent Painters and Sculptors', 'subtitle': 'As printed in the original exhibition catalogue (1916)', 'venue': 'Poland Spring Art Gallery, Maine State Building', 'dates': '1916', 'year': 1916, 'organiser': 'Poland Spring Art Gallery', 'label': 'Poland Spring 1916', 'source': "Title page (PDF p. 94 of the bound volume): « Twenty-Second Annual Exhibition of Paintings and Sculpture By Prominent Painters and Sculptors At the Poland Spring Art Gallery Maine State Building South Poland, Maine 1916 Hiram Ricker & Sons (Incorporated) ». Cover: « Exhibition of American Art, Poland Spring, Maine, 1916, Maine State Building ». Scan: HathiTrust hvd.32044034898254 (Harvard University / Fogg Art Museum, Fine Arts Library copy), digitised by Google; Harvard College Library receipt stamp dated JUL 25 1916 on the leaf before the catalogue list; the copy is bound with the 1915 annual (shelfmark FA 60.30 (1915-16)). The source file is named '1914 1915.pdf' but contains NO 1914 catalogue: its two title pages read 1915 and 1916 (see schema_note). Copy defects: library stamps and shelfmarks on several leaves; no printer's colophon leaf is present in this copy of the 1916 annual.", 'notes': "The bound volume filed as '1914 1915' in fact binds the Twenty-First Annual Exhibition (1915) and the Twenty-Second (1916); no 1914 annual is present in this volume, and 1914 is NOT built from it. Each annual is built as its own exhibition. The catalogue list is in four separately numbered sequences, each restarting at 1: Third Floor (paintings, 1–128), Water Colors and Pastels (1–28), Miniatures (1–22), Sculpture (1–31); the section field names the sequence. One further Sculpture entry, 'Ancient Egyptian Bowl' by Catherine Poillion, is printed WITHOUT a catalogue number between nos. 19 and 20; it is recorded in place with no number and flagged unnumbered_in_source. Entries print number, title and artist only — no medium, size or price is printed in the list (prices were given at the Library, per the printed notice); medium/size/price fields are therefore empty throughout. Lender lines are printed parenthetically for six entries (all Sculpture, all loans by The Gorham Company). Artist lines are blank as printed for Water Colors and Pastels nos. 1–4 and Sculpture no. 18. Miniatures no. 21 is printed without the usual full stop after the number. Titles are printed in capitals and are rendered in ordinary case; wording and spelling stand as printed (including 'Lonfgellow' in Sculpture no. 9 and 'Boylston' in Third Floor no. 23). Plates are attached only where the plate caption names the catalogue number, title and artist.", 'expect': {'total': 210, 'sections': {'Third Floor': 128, 'Water Colors and Pastels': 28, 'Miniatures': 22, 'Sculpture': 32}, 'no_lender': 205, 'no_medium': 210, 'no_title': 0, 'no_artist': 5}, 'series': 'Poland Spring Art Gallery — Annual Exhibitions · South Poland, Maine'},
    {'id': 'saa-1894', 'file': 'saa-1894.json', 'title': 'Sixteenth Annual Exhibition of the Society of American Artists', 'subtitle': 'As printed in the original exhibition catalogue (1894)', 'venue': 'Galleries of the American Fine Arts Society, 215 West Fifty-Seventh Street', 'dates': 'Monday, March Twelfth, to Saturday, April Fourteenth, 1894', 'year': 1894, 'organiser': 'Society of American Artists', 'label': 'Society of American Artists 1894', 'source': "Title page: 'Society of American Artists — Catalogue of the Sixteenth Exhibition — 1894'; exhibition leaf: 'Sixteenth Annual Exhibition of the Society of American Artists at the Galleries of the American Fine Arts Society, 215 West Fifty-Seventh Street.' HathiTrust scan (generated at the New York Public Library, 24 November 2026), digitized by the Internet Archive in 2017 with funding from the Getty Research Institute; original from the Getty Research Institute (Getty Center Library copy, its stamp on the copyright leaf). Internet Archive: annualexhibition16soci_0; https://hdl.handle.net/2027/gri.ark:/13960/t04z19s1k. Copy defects: pencil shelf-mark annotations on the title page; plate leaves printed with versos blank; four plates (PDF pp.54, 56, 60, 62) are printed sideways on the leaf and are stored rotated to the work's true orientation in crops/ and web/.", 'notes': "Records follow the printed catalogue exactly. The catalogue is one continuous numbered sequence (1–317) arranged by gallery; 'section' gives the gallery heading as printed (South, West, Vanderbilt, Central). No prices are printed against entries: the catalogue directs buyers to the Society's representative at the desk (see apparatus sales note), so offer_price and sale_price are empty throughout. Lender lines are printed as 'Owner, …'. In the Central Gallery (sculpture) the medium printed after an em dash in the entry line is carried in 'medium'; parenthetical media elsewhere remain in the title as printed. Titles are given in ordinary case; hyphenation across printed line-breaks has been closed up. Artist headings are the full printed heading in ordinary case.", 'expect': {'total': 317, 'sections': {'South Gallery': 117, 'West Gallery': 59, 'Vanderbilt Gallery': 128, 'Central Gallery': 13}, 'no_lender': 289, 'no_medium': 308, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of American Artists — Annual Exhibitions · New York'},
    {'id': 'saa-1895', 'file': 'saa-1895.json', 'title': 'Seventeenth Annual Exhibition of the Society of American Artists', 'subtitle': 'As printed in the original exhibition catalogue (1895)', 'venue': 'Galleries of the American Fine Arts Society, 215 West Fifty-Seventh Street', 'dates': 'Monday, March Twenty-fifth, to Saturday, April Twenty-seventh, 1895', 'year': 1895, 'organiser': 'Society of American Artists', 'label': 'Society of American Artists 1895', 'source': "Title page: 'Society of American Artists — Catalogue of the Seventeenth Exhibition — 1895'; exhibition leaf: 'Seventeenth Annual Exhibition of the Society of American Artists at the Galleries of the American Fine Arts Society, 215 West Fifty-Seventh Street.' HathiTrust scan (generated at the New York Public Library, 24 November 2026), digitized by the Internet Archive in 2017 with funding from the Getty Research Institute; original from the Getty Research Institute (Getty Center Library copy, its stamp on the copyright leaf). Internet Archive: annualexhibition17soci; https://hdl.handle.net/2027/gri.ark:/13960/t6zw7gk05. Copy defects: pencil inscription ('Cut / N.Y. / So') on the title page. Five plates (PDF pp.38, 46, 56, 66, 68) are printed sideways on the leaf and are stored rotated to the work's true orientation in crops/ and web/; no.223's plate carries the two panels of the work on one leaf.", 'notes': "Records follow the printed catalogue exactly. The catalogue is one continuous numbered sequence (1–289) arranged by gallery; 'section' gives the gallery heading as printed (South, Central, Vanderbilt, Sculpture). No.91 does not exist as a plain number: the printer numbered four miniatures 91a, 91b, 91c, 91d (kept as printed, each with sub_of '91'). No prices are printed against entries (see apparatus sales note), so offer_price and sale_price are empty throughout. Lender lines are printed as 'Owner, …'. Parenthetical media remain in the title as printed. Titles are given in ordinary case; hyphenation across printed line-breaks has been closed up.", 'expect': {'total': 292, 'sections': {'South Gallery': 106, 'Central Gallery': 45, 'Vanderbilt Gallery': 128, 'Sculpture': 13}, 'no_lender': 268, 'no_medium': 292, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of American Artists — Annual Exhibitions · New York'},
    {'id': 'saa-1896', 'file': 'saa-1896.json', 'title': 'Eighteenth Annual Exhibition of the Society of American Artists', 'subtitle': 'As printed in the original exhibition catalogue (1896)', 'venue': 'Galleries of the American Fine Arts Society, 215 West Fifty-Seventh Street', 'dates': 'Saturday, March Twenty-eighth, to Saturday, May Second, 1896', 'year': 1896, 'organiser': 'Society of American Artists', 'label': 'Society of American Artists 1896', 'source': "Title page: 'Society of American Artists — Catalogue of the Eighteenth Exhibition — 1896'; exhibition leaf: 'Eighteenth Annual Exhibition of the Society of American Artists at the Galleries of the American Fine Arts Society, 215 West Fifty-Seventh Street.' HathiTrust scan (generated at the New York Public Library, 24 November 2026), digitized by the Internet Archive in 2017 with funding from the Getty Research Institute; original from the Getty Research Institute (Getty Center Library copy, its stamp on the copyright leaf). Internet Archive: annualexhibition18soci; https://hdl.handle.net/2027/gri.ark:/13960/t24b94m43. Copy defects: none noted; the scan is clean and complete (79 PDF pages).", 'notes': "Records follow the printed catalogue exactly. The catalogue is one continuous numbered sequence (1–246) arranged by gallery; 'section' gives the gallery heading as printed (South, Central, Vanderbilt). No prices are printed against entries (see apparatus sales note), so offer_price and sale_price are empty throughout. Lender lines are printed as 'Owner, …'. Parenthetical media remain in the title as printed. Titles are given in ordinary case; hyphenation across printed line-breaks has been closed up. Where the catalogue prints an artist's heading once for a run of that artist's works, the following entries carry the governing heading with the flag 'heading_not_repeated_in_source'.", 'expect': {'total': 246, 'sections': {'South Gallery': 97, 'Central Gallery': 25, 'Vanderbilt Gallery': 124}, 'no_lender': 219, 'no_medium': 246, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of American Artists — Annual Exhibitions · New York'},
    {'id': 'saa-1901', 'file': 'saa-1901.json', 'title': 'Twenty-Third Annual Exhibition of the Society of American Artists', 'subtitle': 'As printed in the original exhibition catalogue (1901)', 'venue': 'Galleries of the American Fine Arts Society, 215 West Fifty-Seventh Street', 'dates': 'Saturday, March Thirtieth, to Saturday, May Fourth, 1901', 'year': 1901, 'organiser': 'Society of American Artists', 'label': 'Society of American Artists 1901', 'source': "Title page: 'Society of American Artists — Catalogue of the Twenty-Third Exhibition — 1901'; exhibition leaf: 'Twenty-Third Annual Exhibition of the Society of American Artists at the Galleries of the American Fine Arts Society, 215 West Fifty-seventh Street.' HathiTrust scan (generated at the New York Public Library, 24 November 2026), digitized by the Internet Archive in 2017 with funding from the Getty Research Institute; original from the Getty Research Institute (Getty Center Library copy, its stamp on the copyright leaf). Internet Archive: annualexhibition23soci; https://hdl.handle.net/2027/gri.ark:/13960/t7jq71q4b. INTAKE NOTE: this volume arrived in the Exhibitions 5 intake under the filename 'Annual exhibition of the Society of American Artists 1897.pdf'; the book itself is the Twenty-Third Annual Exhibition of 1901 (cover label 'v. 23 / 1901'; cover 'Catalogue MCMI'; title page and copyright 1901), and it is built under its true identity as saa-1901. Copy defects: pencil bookseller's mark '$25.' on the exhibition leaf; a pencil annotation '3000-X' in the margin of printed p.24; an illegible pencil scrawl beside no.300. This copy's OCR text layer is heavily corrupted; all readings were verified against the page images.", 'notes': "Records follow the printed catalogue exactly. The catalogue is one continuous numbered sequence (1–355) arranged by gallery; 'section' gives the gallery heading as printed (South, Central, West, East, Vanderbilt). No prices are printed against entries (see apparatus sales note), so offer_price and sale_price are empty throughout. Lender lines are printed as 'Owner, …'. Parenthetical media remain in the title as printed. Titles are given in ordinary case; hyphenation across printed line-breaks has been closed up. Where the catalogue prints an artist's heading once for a run of that artist's works, the following entries carry the governing heading with the flag 'heading_not_repeated_in_source'.", 'expect': {'total': 355, 'sections': {'South Gallery': 94, 'Central Gallery': 63, 'West Gallery': 41, 'East Gallery': 42, 'Vanderbilt Gallery': 115}, 'no_lender': 316, 'no_medium': 355, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of American Artists — Annual Exhibitions · New York'},
    {'id': 'saa-1903', 'file': 'saa-1903.json', 'title': 'Twenty-fifth Annual Exhibition of the Society of American Artists', 'subtitle': 'As printed in the original exhibition catalogue (1903)', 'venue': 'Galleries of the American Fine Arts Society, 215 West Fifty-seventh Street', 'dates': 'From Saturday, March Twenty-eighth to Sunday, May Third, 1903', 'year': 1903, 'organiser': 'Society of American Artists', 'label': 'Society of American Artists 1903', 'source': "Title page (as printed): 'TWENTY-FIFTH ANNUAL EXHIBITION OF THE Society of American Artists, At the Galleries of the AMERICAN FINE ARTS SOCIETY, 215 West Fifty-seventh Street, FROM SATURDAY, MARCH TWENTY-EIGHTH TO SUNDAY, MAY THIRD, 1903 1903; hours 10 A.M. to 6 P.M. and 8 to 10 P.M., Sundays 1 to 6 P.M.' Scan: HathiTrust / Internet Archive digitisation (Getty Research Institute original; ark:/13960/t80k8fb17; IA annualexhibition25soci), 97 PDF pages. Printer not named in the copy (the HathiTrust catalogue record gives the Knickerbocker Press, New York). Copy defects: none affecting the catalogue text; some leaves show light show-through. The Society's address is printed throughout as 215 West Fifty-seventh Street, New York.", 'notes': "Records follow the printed catalogue: one continuous numbered sequence (gallery sections are recorded in 'section'; the numbering is not restarted). The catalogue prints no medium, size or price for any entry — prices were obtained from the Society's representative at the desk in the Vanderbilt Gallery (printed notice) — so medium, size, buyer, offer_price and sale_price are empty throughout. 'lender' transcribes the catalogue's 'Owner, …' line verbatim, without the word 'Owner'. 'artist_heading' is the catalogue's full printed heading, verbatim, in ordinary case (including the 'S.A.A.' membership suffix where printed). Section headings printed in the book: South, Central, West and East Galleries and the Vanderbilt Gallery.", 'expect': {'total': 379, 'sections': {'South Gallery': 93, 'Central Gallery': 38, 'West Gallery': 48, 'East Gallery': 48, 'Vanderbilt Gallery': 152}, 'no_lender': 341, 'no_medium': 379, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of American Artists — Annual Exhibitions · New York'},
    {'id': 'saa-1904', 'file': 'saa-1904.json', 'title': 'Twenty-sixth Annual Exhibition of the Society of American Artists', 'subtitle': 'As printed in the original exhibition catalogue (1904)', 'venue': 'Galleries of the American Fine Arts Society, 215 West Fifty-seventh Street', 'dates': 'From Saturday, March Twenty-sixth to Sunday, May First, 1904', 'year': 1904, 'organiser': 'Society of American Artists', 'label': 'Society of American Artists 1904', 'source': "Title page (as printed): 'TWENTY-SIXTH ANNUAL EXHIBITION OF THE Society of American Artists, At the Galleries of the AMERICAN FINE ARTS SOCIETY, 215 West Fifty-seventh Street, FROM SATURDAY, MARCH TWENTY-SIXTH TO SUNDAY, MAY FIRST, 1904 1904; hours 10 A.M. to 6 P.M. and 8 to 10 P.M., Sundays 1 to 6 P.M.' Scan: HathiTrust / Internet Archive digitisation (Getty Research Institute original; ark:/13960/t9w154f9d; IA annualexhibition26soci), 97 PDF pages. Irving Press, New York (imprint leaf). Copy defects: none affecting the catalogue text; some leaves show light show-through. The Society's address is printed throughout as 215 West Fifty-seventh Street, New York.", 'notes': "Records follow the printed catalogue: one continuous numbered sequence (gallery sections are recorded in 'section'; the numbering is not restarted). The catalogue prints no medium, size or price for any entry — prices were obtained from the Society's representative at the desk in the Vanderbilt Gallery (printed notice) — so medium, size, buyer, offer_price and sale_price are empty throughout. 'lender' transcribes the catalogue's 'Owner, …' line verbatim, without the word 'Owner'. 'artist_heading' is the catalogue's full printed heading, verbatim, in ordinary case (including the 'S.A.A.' membership suffix where printed). Section headings printed in the book: South, Central, West and East Galleries and the Vanderbilt Gallery.", 'expect': {'total': 405, 'sections': {'South Gallery': 116, 'Central Gallery': 45, 'West Gallery': 46, 'East Gallery': 61, 'Vanderbilt Gallery': 137}, 'no_lender': 358, 'no_medium': 405, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of American Artists — Annual Exhibitions · New York'},
    {'id': 'saa-1905', 'file': 'saa-1905.json', 'title': 'Twenty-seventh Annual Exhibition of the Society of American Artists', 'subtitle': 'As printed in the original exhibition catalogue (1905)', 'venue': 'Galleries of the American Fine Arts Society, 215 West Fifty-seventh Street', 'dates': 'From Saturday, March Twenty-fifth to Sunday, April Thirtieth, 1905', 'year': 1905, 'organiser': 'Society of American Artists', 'label': 'Society of American Artists 1905', 'source': "Title page (as printed): 'TWENTY-SEVENTH ANNUAL EXHIBITION OF THE Society of American Artists, At the Galleries of the AMERICAN FINE ARTS SOCIETY, 215 West Fifty-seventh Street, FROM SATURDAY, MARCH TWENTY-FIFTH TO SUNDAY, APRIL THIRTIETH, 1905 1905; hours 10 A.M. to 6 P.M. and 8 to 10 P.M., Sundays 1 to 6 P.M.' Scan: HathiTrust / Internet Archive digitisation (Getty Research Institute original; ark:/13960/t7vn09r70; IA annualexhibition27soci), 105 PDF pages. Irving Press, New York (imprint leaf). Copy defects: none affecting the catalogue text; some leaves show light show-through. The Society's address is printed throughout as 215 West Fifty-seventh Street, New York.", 'notes': "Records follow the printed catalogue: one continuous numbered sequence (gallery sections are recorded in 'section'; the numbering is not restarted). The catalogue prints no medium, size or price for any entry — prices were obtained from the Society's representative at the desk in the Vanderbilt Gallery (printed notice) — so medium, size, buyer, offer_price and sale_price are empty throughout. 'lender' transcribes the catalogue's 'Owner, …' line verbatim, without the word 'Owner'. 'artist_heading' is the catalogue's full printed heading, verbatim, in ordinary case (including the 'S.A.A.' membership suffix where printed). Section headings printed in the book: South, Central, West and East Galleries, the Vanderbilt Gallery and the Society's Room.", 'expect': {'total': 479, 'sections': {'South Gallery': 120, 'Central Gallery': 42, 'West Gallery': 58, 'East Gallery': 66, 'Vanderbilt Gallery': 137, "Society's Room": 56}, 'no_lender': 444, 'no_medium': 479, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of American Artists — Annual Exhibitions · New York'},
    {'id': 'saa-1906', 'file': 'saa-1906.json', 'title': 'Twenty-eighth Annual Exhibition of the Society of American Artists', 'subtitle': 'As printed in the original exhibition catalogue (1906)', 'venue': 'Galleries of the American Fine Arts Society, 215 West Fifty-seventh Street', 'dates': 'From Saturday, March Seventeenth to Sunday, April Twenty-second, 1906', 'year': 1906, 'organiser': 'Society of American Artists', 'label': 'Society of American Artists 1906', 'source': "Title page (as printed): 'TWENTY-EIGHTH ANNUAL EXHIBITION OF THE Society of American Artists, At the Galleries of the AMERICAN FINE ARTS SOCIETY, 215 West Fifty-seventh Street, FROM SATURDAY, MARCH SEVENTEENTH TO SUNDAY, APRIL TWENTY-SECOND, 1906 1906; hours 10 A.M. to 6 P.M. and 8 to 10 P.M., Sundays 1 to 6 P.M.' Scan: HathiTrust / Internet Archive digitisation (Getty Research Institute original; ark:/13960/t8gf6vt9j; IA annualexhibition28soci), 105 PDF pages. Irving Press, New York (imprint leaf and final leaf). Copy defects: none affecting the catalogue text; some leaves show light show-through. The Society's address is printed throughout as 215 West Fifty-seventh Street, New York.", 'notes': "Records follow the printed catalogue: one continuous numbered sequence (gallery sections are recorded in 'section'; the numbering is not restarted). The catalogue prints no medium, size or price for any entry — prices were obtained from the Society's representative at the desk in the Vanderbilt Gallery (printed notice) — so medium, size, buyer, offer_price and sale_price are empty throughout. 'lender' transcribes the catalogue's 'Owner, …' line verbatim, without the word 'Owner'. 'artist_heading' is the catalogue's full printed heading, verbatim, in ordinary case (including the 'S.A.A.' membership suffix where printed). Section headings printed in the book: South, Central, West and East Galleries, the Vanderbilt Gallery, the Society's Room and the Hall.", 'expect': {'total': 448, 'sections': {'South Gallery': 111, 'Central Gallery': 45, 'West Gallery': 52, 'East Gallery': 59, 'Vanderbilt Gallery': 123, "Society's Room": 56, 'Hall': 2}, 'no_lender': 394, 'no_medium': 448, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of American Artists — Annual Exhibitions · New York'},
    {'id': 'st-louis-western-artists-1914', 'file': 'st-louis-western-artists-1914.json', 'title': 'The Nineteenth Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1914)', 'venue': 'The City Art Museum, St. Louis (Forest Park Art Building, Galleries 30 and 31)', 'dates': 'Opening Sunday, December 6th, 1914 (1914-1915)', 'year': 1914, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, St. Louis 1914', 'source': "Title pages (PDF pp. 50 and 72 of '1897 - 1898.pdf'): 'SPECIAL EXHIBITION CATALOGUE, Series 1914, No. 16 / THE CITY ART MUSEUM, ST. LOUIS / NINETEENTH ANNUAL EXHIBITION OF THE SOCIETY OF WESTERN ARTISTS / 1914-1915 / OPENING SUNDAY MORNING, DECEMBER 6TH, 1914, AT TEN O'CLOCK, IN GALLERIES 30 AND 31, IN THE WEST WING, AT THE FOREST PARK ART BUILDING.' The catalogue is bound in the NYPL volume '1897 - 1898.pdf' at PDF pp. 70-95 (a first copy of its cover and gallery plan appears at PDF pp. 50-51, interleaved with an unrelated catalogue fragment — see the build report). The work list is headed 'ARTISTS AND TITLES IN THE NINETEENTH ANNUAL EXHIBITION OF THE SOCIETY OF WESTERN ARTISTS / INSTALLATION IN GALLERIES 30 AND 31 / ALL WORKS NOT OTHERWISE DESIGNATED ARE OIL PAINTINGS.' No plates are printed in this catalogue (plate survey: nil). Re-issue note: this exhibition was originally delivered under the slug western-artists-1914 and is re-issued under the slug st-louis-western-artists-1914 after a slug collision with the Eighteenth Annual Exhibition of the Society of Western Artists at the Art Institute of Chicago of the same season, which retains the western-artists-1914 slug.", 'notes': "Single sequence, nos. 1-121; no gaps, no duplicates (see build report for the sequence reconciliation). Each artist's heading carries a printed biographical notice (born / pupil / member / awarded / previous showings in the City Art Museum); those notices are transcribed in the apparatus (artist_biographies, 71 notices) rather than repeated on every record. Titles are printed in capitals and are recorded as printed. Medium is recorded where a parenthetical designates it; all other works are oil paintings by the catalogue's own headnote, which is recorded here rather than on each record. DECLARED SUBSTITUTION (sanctioned for this block): the records were parsed from the scan's embedded text layer, reconstructed by printed line from the text layer's word positions, and verified against page images — title pages read at 200 dpi, a number-verification pass over the whole sequence, heading-by-heading review, and image resolution of every doubtful reading (each image-verified correction is noted on its record or in the build report). Readings that remain uncertain are disclosed in the build report. Re-issue note: this exhibition was originally delivered under the slug western-artists-1914 and is re-issued under the slug st-louis-western-artists-1914 after a slug collision with the Eighteenth Annual Exhibition of the Society of Western Artists at the Art Institute of Chicago of the same season, which retains the western-artists-1914 slug.", 'expect': {'total': 121, 'sections': {'': 121}, 'no_lender': 121, 'no_medium': 96, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'thirteenth-annual-winter-exhibition', 'file': 'thirteenth-annual-winter-exhibition.json', 'title': 'Thirteenth Annual Winter Exhibition of Pictures, the Contributions of British Artists', 'subtitle': 'As printed in the original exhibition catalogue (1865)', 'venue': 'The French Gallery, 120, Pall Mall, opposite the Opera Colonnade', 'dates': '1865', 'year': 1865, 'organiser': '', 'label': 'French Gallery Winter Exhibition 1865', 'source': "Title page (PDF page 4): « 1865. THIRTEENTH ANNUAL WINTER EXHIBITION OF PICTURES, THE Contributions of British Artists, OPEN DAILY FROM TEN O'CLOCK UNTIL FIVE, AT THE FRENCH GALLERY, 120, PALL MALL, OPPOSITE THE OPERA COLONNADE. ADMISSION ... ONE SHILLING. Catalogues, Sixpence. SEASON TICKETS, FIVE SHILLINGS. » No opening or closing dates are printed anywhere in the catalogue; the year 1865 and the daily hours are all the title page gives. Scan: HathiTrust (hdl.handle.net/2027/gri.ark:/13960/t8gf88817), digitised by Internet Archive, original from the Getty Research Institute; generated at New York Public Library through HathiTrust, 2026-11-24. 21 PDF pages: HathiTrust cover sheet (p. 1), the printed wrapper with “1865” written in manuscript (p. 2), blank leaf (p. 3), title page (p. 4), title verso with the admission rules signed by the Secretary (p. 5), catalogue printed pp. 3–16 (pp. 6–19), blank leaf (p. 20) and blank back wrapper (p. 21). Copy defects: a white rectangular label pasted on printed p. 16 partly covers blank paper below No. 121 but obscures no text; heavy show-through from the thin paper throughout; a vertical centre crease on most leaves; a small insect speck on the title verso. The copy is otherwise complete and legible.", 'notes': "Single printed number sequence 1–121 in one alphabetical run of artist headings (the catalogue states “The Names of the Artists are arranged alphabetically”), printed pp. 3–14 (Nos. 1–113, section left empty), followed by a second headed section, “DECORATIVE ART” (printed pp. 15–16, Nos. 114–121, section recorded as “Decorative Art”), whose eight entries are the eight panels of one collective work, “A Dining Room Screen in Eight Panels, representing the Preparations for a Banquet in the Sixteenth Century”; that collective description is carried in each of the eight records' notes. The catalogue prints no medium, size, lender or price for any work: medium, size, lender, buyer, offer_price and sale_price are empty throughout, as printed. Prices were not printed by design — the catalogue head note states the Secretary will give information as to prices, and the title verso states that an artist wishing to sell has his price entered in a separate list kept on the table. Verse and prose quotations printed under an entry are carried in note, with their printed attributions. Titles keep their printed terminal full stops; Nos. 65, 73 and 83 print none and are so recorded. Every heading and every entry was read from the page images (100% eye-verification). Cross-check regime (disclosed deviation): fresh tesseract OCR of the 300 dpi renders proved impracticable under VM contention in this session, so the PDF's embedded HathiTrust text layer was used as the cross-check instead, with the page image arbitrating every disagreement (the documented Salons II findings §5 regime).", 'expect': {'total': 121, 'sections': {'': 113, 'Decorative Art': 8}, 'no_lender': 121, 'no_medium': 121, 'no_title': 0, 'no_artist': 0}, 'series': 'French Gallery — Annual Winter Exhibition · London'},
    {'id': 'toronto-osa-1905', 'file': 'toronto-osa-1905.json', 'title': 'Ontario Society of Artists — Thirty-Third Annual Exhibition (1905)', 'subtitle': 'As printed in the original exhibition catalogue (1905)', 'venue': 'Art Gallery, 165 King Street West, Toronto', 'dates': 'Open from Saturday, Feb. 25 to Saturday, Mar. 18, 1905', 'year': 1905, 'organiser': 'Ontario Society of Artists', 'label': 'Ontario Society of Artists 1905', 'source': 'Bound volume of Ontario Society of Artists annual exhibition catalogues, 1905–1909; New York Public Library copy, digitized by Google (HathiTrust item nyp.33433105912855). Page evidence: Title leaf PDF p.12; officers and members PDF pp.16–17; catalogue PDF pp.20–32; Exhibitors’ Addresses PDF p.33.', 'notes': "Records transcribe the printed catalogue: artist headings as printed (surname first, with postnominals and, 1907–1909, the printed address); titles as printed; the price column is carried in offer_price exactly as printed (a dollar sign appears only where the catalogue prints one) and is repeated in the spreadsheet Note as “Price as printed”. The catalogue prints no medium or size for any entry, so those fields are empty throughout. Sub-records (no empty, sub_of set) are the individual works listed under a single group catalogue number. Plates are the catalogue’s own illustrations, attached only where the printed caption names the artist (and, except as flagged, the catalogue number). Coordinator normalisation (Dec 1, 2026): slug renamed osa-1905 -> toronto-osa-1905 for series consistency with the 1910-1917 volume; house exhibition fields (id/title/place/series) added alongside the build agent's survey fields, which are preserved; record plate_* fields rewritten to the renamed archive and a house-format plates[] array added; buyer/sale_price keys added empty where the build omitted them.", 'expect': {'total': 152, 'sections': {'': 152}, 'no_lender': 150, 'no_medium': 152, 'no_title': 0, 'no_artist': 0}, 'series': 'Ontario Society of Artists — Annual Exhibitions · Toronto', 'printed_title': '33rd Annual Exhibition of The Ontario Society of Artists, Catalogue 1905'},
    {'id': 'toronto-osa-1906', 'file': 'toronto-osa-1906.json', 'title': 'Ontario Society of Artists — Thirty-Fourth Annual Exhibition (1906)', 'subtitle': 'As printed in the original exhibition catalogue (1906)', 'venue': 'Art Gallery, 165 King Street West, Toronto', 'dates': 'Open from February 24 to March 24, 1906', 'year': 1906, 'organiser': 'Ontario Society of Artists', 'label': 'Ontario Society of Artists 1906', 'source': 'Bound volume of Ontario Society of Artists annual exhibition catalogues, 1905–1909; New York Public Library copy, digitized by Google (HathiTrust item nyp.33433105912855). Page evidence: Title leaf PDF p.40; officers and members PDF pp.42–43; catalogue PDF pp.44–53; Artists’ Addresses PDF p.82.', 'notes': "Records transcribe the printed catalogue: artist headings as printed (surname first, with postnominals and, 1907–1909, the printed address); titles as printed; the price column is carried in offer_price exactly as printed (a dollar sign appears only where the catalogue prints one) and is repeated in the spreadsheet Note as “Price as printed”. The catalogue prints no medium or size for any entry, so those fields are empty throughout. Sub-records (no empty, sub_of set) are the individual works listed under a single group catalogue number. Plates are the catalogue’s own illustrations, attached only where the printed caption names the artist (and, except as flagged, the catalogue number). Coordinator normalisation (Dec 1, 2026): slug renamed osa-1906 -> toronto-osa-1906 for series consistency with the 1910-1917 volume; house exhibition fields (id/title/place/series) added alongside the build agent's survey fields, which are preserved; record plate_* fields rewritten to the renamed archive and a house-format plates[] array added; buyer/sale_price keys added empty where the build omitted them.", 'expect': {'total': 149, 'sections': {'': 146, 'Sculpture': 3}, 'no_lender': 149, 'no_medium': 149, 'no_title': 0, 'no_artist': 0}, 'series': 'Ontario Society of Artists — Annual Exhibitions · Toronto', 'printed_title': 'Catalogue of the Thirty-Fourth Annual Exhibition of the Ontario Society of Artists'},
    {'id': 'toronto-osa-1907', 'file': 'toronto-osa-1907.json', 'title': 'Ontario Society of Artists — Thirty-Fifth Annual Exhibition (1907)', 'subtitle': 'As printed in the original exhibition catalogue (1907)', 'venue': '', 'dates': 'Open from February 23 to March 20, 1907', 'year': 1907, 'organiser': 'Ontario Society of Artists', 'label': 'Ontario Society of Artists 1907', 'source': 'Bound volume of Ontario Society of Artists annual exhibition catalogues, 1905–1909; New York Public Library copy, digitized by Google (HathiTrust item nyp.33433105912855). Page evidence: Printed cover (title) PDF p.84; officers and members PDF pp.88–89; catalogue PDF pp.90–98.', 'notes': "Records transcribe the printed catalogue: artist headings as printed (surname first, with postnominals and, 1907–1909, the printed address); titles as printed; the price column is carried in offer_price exactly as printed (a dollar sign appears only where the catalogue prints one) and is repeated in the spreadsheet Note as “Price as printed”. The catalogue prints no medium or size for any entry, so those fields are empty throughout. Sub-records (no empty, sub_of set) are the individual works listed under a single group catalogue number. Plates are the catalogue’s own illustrations, attached only where the printed caption names the artist (and, except as flagged, the catalogue number). Coordinator normalisation (Dec 1, 2026): slug renamed osa-1907 -> toronto-osa-1907 for series consistency with the 1910-1917 volume; house exhibition fields (id/title/place/series) added alongside the build agent's survey fields, which are preserved; record plate_* fields rewritten to the renamed archive and a house-format plates[] array added; buyer/sale_price keys added empty where the build omitted them.", 'expect': {'total': 161, 'sections': {'': 156, 'Sculpture': 5}, 'no_lender': 160, 'no_medium': 161, 'no_title': 0, 'no_artist': 0}, 'series': 'Ontario Society of Artists — Annual Exhibitions · Toronto', 'printed_title': 'Catalogue of the Thirty-Fifth Annual Exhibition of the Ontario Society of Artists'},
    {'id': 'toronto-osa-1908', 'file': 'toronto-osa-1908.json', 'title': 'Ontario Society of Artists — Thirty-Sixth Annual Exhibition (1908)', 'subtitle': 'As printed in the original exhibition catalogue (1908)', 'venue': 'Art Gallery, 165 King Street West, Toronto', 'dates': 'Open from February 22 to March 14, 1908', 'year': 1908, 'organiser': 'Ontario Society of Artists', 'label': 'Ontario Society of Artists 1908', 'source': 'Bound volume of Ontario Society of Artists annual exhibition catalogues, 1905–1909; New York Public Library copy, digitized by Google (HathiTrust item nyp.33433105912855). Page evidence: Title leaf PDF p.126; officers and members PDF pp.128–129; catalogue PDF pp.130–138.', 'notes': "Records transcribe the printed catalogue: artist headings as printed (surname first, with postnominals and, 1907–1909, the printed address); titles as printed; the price column is carried in offer_price exactly as printed (a dollar sign appears only where the catalogue prints one) and is repeated in the spreadsheet Note as “Price as printed”. The catalogue prints no medium or size for any entry, so those fields are empty throughout. Sub-records (no empty, sub_of set) are the individual works listed under a single group catalogue number. Plates are the catalogue’s own illustrations, attached only where the printed caption names the artist (and, except as flagged, the catalogue number). Coordinator normalisation (Dec 1, 2026): slug renamed osa-1908 -> toronto-osa-1908 for series consistency with the 1910-1917 volume; house exhibition fields (id/title/place/series) added alongside the build agent's survey fields, which are preserved; record plate_* fields rewritten to the renamed archive and a house-format plates[] array added; buyer/sale_price keys added empty where the build omitted them.", 'expect': {'total': 149, 'sections': {'': 146, 'Sculpture': 3}, 'no_lender': 149, 'no_medium': 149, 'no_title': 0, 'no_artist': 0}, 'series': 'Ontario Society of Artists — Annual Exhibitions · Toronto', 'printed_title': 'Catalogue of the Thirty-Sixth Annual Exhibition of the Ontario Society of Artists'},
    {'id': 'toronto-osa-1909', 'file': 'toronto-osa-1909.json', 'title': 'Ontario Society of Artists — Thirty-Seventh Annual Exhibition (1909)', 'subtitle': 'As printed in the original exhibition catalogue (1909)', 'venue': '', 'dates': 'Open from February 20 to March 20, 1909', 'year': 1909, 'organiser': 'Ontario Society of Artists', 'label': 'Ontario Society of Artists 1909', 'source': 'Bound volume of Ontario Society of Artists annual exhibition catalogues, 1905–1909; New York Public Library copy, digitized by Google (HathiTrust item nyp.33433105912855). Page evidence: Printed cover (title) PDF p.176; catalogue PDF pp.178–184.', 'notes': "Records transcribe the printed catalogue: artist headings as printed (surname first, with postnominals and, 1907–1909, the printed address); titles as printed; the price column is carried in offer_price exactly as printed (a dollar sign appears only where the catalogue prints one) and is repeated in the spreadsheet Note as “Price as printed”. The catalogue prints no medium or size for any entry, so those fields are empty throughout. Sub-records (no empty, sub_of set) are the individual works listed under a single group catalogue number. Plates are the catalogue’s own illustrations, attached only where the printed caption names the artist (and, except as flagged, the catalogue number). Coordinator normalisation (Dec 1, 2026): slug renamed osa-1909 -> toronto-osa-1909 for series consistency with the 1910-1917 volume; house exhibition fields (id/title/place/series) added alongside the build agent's survey fields, which are preserved; record plate_* fields rewritten to the renamed archive and a house-format plates[] array added; buyer/sale_price keys added empty where the build omitted them.", 'expect': {'total': 135, 'sections': {'': 134, 'Sculpture': 1}, 'no_lender': 135, 'no_medium': 135, 'no_title': 0, 'no_artist': 0}, 'series': 'Ontario Society of Artists — Annual Exhibitions · Toronto', 'printed_title': 'Catalogue of The Thirty-Seventh Annual Exhibition of the Ontario Society of Artists'},
    {'id': 'toronto-osa-1910', 'file': 'toronto-osa-1910.json', 'title': 'Ontario Society of Artists — Thirty-eighth Annual Exhibition (1910)', 'subtitle': 'As printed in the original exhibition catalogue (1910)', 'venue': 'Galleries of the Art Museum of Toronto, Public Library Building, College St., Toronto', 'dates': 'Open from March 5th, 1910 (no closing date printed)', 'year': 1910, 'organiser': 'Ontario Society of Artists', 'label': 'Ontario Society of Artists 1910', 'source': {'file': 'nyp-33433105912863-1795456790 Copy.pdf', 'copy': 'New York Public Library copy, Google-digitised (HathiTrust nyp.33433105912863), bound volume of Ontario Society of Artists annual exhibition catalogues', 'segment_note': "The scan opens with cradle photographs of the spines of several OSA bound volumes (PDF pp. 2–5) before this volume's binding; those leaves belong to no exhibition.", 'pdf_pages': '10–53'}, 'notes': "Single numbered sequence 1–147 as printed (no. 37 is a printed gap — the sequence passes from no. 36 to no. 38 — so 146 records). Sub-sections within the sequence: 'Miniature on Ivory' (nos. 139–140, under M. E. Wrinch) and 'SCULPTURE' (nos. 141–147). Prices are printed in a right-hand column and are carried in offer_price as printed (bare dollars; the $ sign is printed only occasionally, e.g. no. 1 '$150'); no. 140's price column prints 'Loaned'. No sizes or lenders are printed. Plates (PDF pp. 25–53) are captioned with title and artist only, without catalogue numbers, and are attached on artist + title evidence.", 'expect': {'total': 146, 'sections': {'': 139, 'Sculpture': 7}, 'no_lender': 146, 'no_medium': 146, 'no_title': 0, 'no_artist': 0}, 'series': 'Ontario Society of Artists — Annual Exhibitions · Toronto'},
    {'id': 'toronto-osa-1911', 'file': 'toronto-osa-1911.json', 'title': 'Ontario Society of Artists — Thirty-ninth Annual Exhibition (1911)', 'subtitle': 'As printed in the original exhibition catalogue (1911)', 'venue': 'Art Museum of Toronto, Public Reference Library, College St., Toronto', 'dates': 'March 31st to April 29th, 1911', 'year': 1911, 'organiser': 'Ontario Society of Artists', 'label': 'Ontario Society of Artists 1911', 'source': {'file': 'nyp-33433105912863-1795456790 Copy.pdf', 'copy': 'New York Public Library copy, Google-digitised (HathiTrust nyp.33433105912863), bound volume of Ontario Society of Artists annual exhibition catalogues', 'segment_note': "The scan opens with cradle photographs of the spines of several OSA bound volumes (PDF pp. 2–5) before this volume's binding; those leaves belong to no exhibition.", 'pdf_pages': '54–103'}, 'notes': "Single numbered sequence 1–200, complete as printed. No prices are printed in the list: every entry page is footed 'For prices apply at the Secretary's desk'. A trailing medium printed after an em dash in an entry (e.g. '—Etching', '—Pen and Ink') is carried in medium; a printed ditto mark repeats the preceding medium of the same artist's entries and is noted. No sizes or lenders are printed. An 'Exhibiting Artists' list follows the entries (PDF pp. 80–82). Plates (PDF pp. 84–101) are captioned with artist and title only, without catalogue numbers, and are attached on artist + title evidence.", 'expect': {'total': 200, 'sections': {'': 200}, 'no_lender': 200, 'no_medium': 196, 'no_title': 0, 'no_artist': 0}, 'series': 'Ontario Society of Artists — Annual Exhibitions · Toronto'},
    {'id': 'toronto-osa-1912', 'file': 'toronto-osa-1912.json', 'title': 'Ontario Society of Artists — Fortieth Annual Exhibition (1912)', 'subtitle': 'As printed in the original exhibition catalogue (1912)', 'venue': '', 'dates': '1912 (no dates printed in the catalogue)', 'year': 1912, 'organiser': 'Ontario Society of Artists', 'label': 'Ontario Society of Artists 1912', 'source': {'file': 'nyp-33433105912863-1795456790 Copy.pdf', 'copy': 'New York Public Library copy, Google-digitised (HathiTrust nyp.33433105912863), bound volume of Ontario Society of Artists annual exhibition catalogues', 'segment_note': "The scan opens with cradle photographs of the spines of several OSA bound volumes (PDF pp. 2–5) before this volume's binding; those leaves belong to no exhibition.", 'pdf_pages': '104–151'}, 'notes': 'Numbering runs 1–198 as printed, covered by 193 records: two group entries are printed under combined numbers as single entries — nos. 77-8-9-80 (\'Four Drawings of Indians—Pastel\', Halliday) and nos. 94-5-6 (\'Illustrations for "A Sense of Humor" by Arthur Stringer—Pencil\', Jefferys) — each carried as one record with the number as printed; no. 163 is printed with a comma anchor (\'163, In the Garden\'). No prices are printed (\'For prices apply at the Secretary\'s desk\' is footed on the entry pages). A trailing medium after an em dash is carried in medium; printed ditto marks repeat the preceding medium and are noted. An \'Exhibiting Artists\' list follows the entries (PDF pp. 130–133). Plates (PDF pp. 136–151) are captioned WITH catalogue numbers and are attached by number, verified against artist and title; the plates for nos. 36 and 34 are bound out of order (PDF p. 138 before p. 139).', 'expect': {'total': 193, 'sections': {'': 193}, 'no_lender': 193, 'no_medium': 160, 'no_title': 0, 'no_artist': 0}, 'series': 'Ontario Society of Artists — Annual Exhibitions · Toronto'},
    {'id': 'toronto-osa-1913', 'file': 'toronto-osa-1913.json', 'title': 'Ontario Society of Artists — Forty-first Annual Exhibition (1913)', 'subtitle': 'As printed in the original exhibition catalogue (1913)', 'venue': 'Art Museum of Toronto, Public Reference Library, College St., Toronto', 'dates': 'April 5th to April 26th, 1913', 'year': 1913, 'organiser': 'Ontario Society of Artists', 'label': 'Ontario Society of Artists 1913', 'source': {'file': 'nyp-33433105912863-1795456790 Copy.pdf', 'copy': 'New York Public Library copy, Google-digitised (HathiTrust nyp.33433105912863), bound volume of Ontario Society of Artists annual exhibition catalogues', 'segment_note': "The scan opens with cradle photographs of the spines of several OSA bound volumes (PDF pp. 2–5) before this volume's binding; those leaves belong to no exhibition.", 'pdf_pages': '152–201'}, 'notes': "Numbering runs 1–151 as printed with five printed skips — nos. 82, 124, 126, 133 and 150 do not appear (verified on the page images) — so 146 records. The section heading 'BLACK AND WHITE AND SCULPTURE' (PDF p. 175, printed p. 20) begins at no. 92 and the numbering continues across it; the section name is carried as printed. No prices are printed ('For prices apply at the Secretary's desk'). A trailing medium after an em dash is carried in medium. No. 107's lender is printed as a parenthetical ownership line, '(Owned by E. L. Ruddy, Esq.)'. An 'Exhibiting Artists' list follows the entries (PDF pp. 182–185). Plates (PDF pp. 186–199) are captioned WITH catalogue numbers and are attached by number, verified against artist and title.", 'expect': {'total': 146, 'sections': {'': 90, 'Black and White and Sculpture': 56}, 'no_lender': 145, 'no_medium': 146, 'no_title': 0, 'no_artist': 0}, 'series': 'Ontario Society of Artists — Annual Exhibitions · Toronto'},
    {'id': 'toronto-osa-1914', 'file': 'toronto-osa-1914.json', 'title': 'Ontario Society of Artists: Forty-Second Annual Exhibition', 'subtitle': 'As printed in the original exhibition catalogue (1914)', 'venue': 'Art Museum of Toronto, Public Reference Library, College St.', 'dates': 'March 14th to April 11th, 1914', 'year': 1914, 'organiser': 'Ontario Society of Artists', 'label': 'Ontario Society of Artists 1914', 'source': "Title page (PDF p. 206): “Forty-Second Annual Exhibition. From March 14th to April 11th, 1914 … Held at the Art Museum of Toronto, Public Reference Library, College St.” Cover (PDF p. 202): “Ontario Society of Artists — Catalogue of the Forty-Second Annual Exhibition — 1914.” Scan: bound volume of Ontario Society of Artists annual exhibition catalogues, New York Public Library copy, digitized by Google through HathiTrust (handle nyp.33433105912863); PDF 403 pp. Copy defects: NYPL bookplate/stamps on divider leaves; heavy verso show-through on the 1915 entry pages (PDF pp. 263–272), which were therefore transcribed from the page images; occasional stray binder's leaves between annuals.", 'notes': "Records transcribed as printed: catalogue numbers exactly as printed (including suffixed numbers and printed gaps, which are noted, never renumbered); artist headings verbatim in ordinary case in artist_heading, natural order in artist; prices exactly as printed in offer_price — the catalogue prints the $ sign only sporadically (often only on the first price of a page), and none has been supplied where not printed. No medium, size or lender is printed for ordinary entries in these catalogues, so those fields are empty except where the catalogue itself prints a lender/owner line. Method note: the scan's embedded text layer was used as the parse aid and every defective or flagged page was read from the 200-dpi page image, which arbitrated all readings (see BUILD-REPORT.md); no fresh OCR pass was run.", 'expect': {'total': 200, 'sections': {'Paintings': 150, 'Works in Black and White': 42, 'Sculpture': 8}, 'no_lender': 199, 'no_medium': 200, 'no_title': 0, 'no_artist': 0}, 'series': 'Ontario Society of Artists — Annual Exhibitions · Toronto'},
    {'id': 'toronto-osa-1915', 'file': 'toronto-osa-1915.json', 'title': 'Ontario Society of Artists: Forty-Third Annual Exhibition', 'subtitle': 'As printed in the original exhibition catalogue (1915)', 'venue': 'Art Museum of Toronto, Public Reference Library, College St.', 'dates': 'March 13th to April 10th, 1915', 'year': 1915, 'organiser': 'Ontario Society of Artists', 'label': 'Ontario Society of Artists 1915', 'source': "Title page (PDF p. 256): Forty-Third Annual Exhibition, March 13th to April 10th, 1915, held at the Art Museum of Toronto, Public Reference Library, College St. Scan: bound volume of Ontario Society of Artists annual exhibition catalogues, New York Public Library copy, digitized by Google through HathiTrust (handle nyp.33433105912863); PDF 403 pp. Copy defects: NYPL bookplate/stamps on divider leaves; heavy verso show-through on the 1915 entry pages (PDF pp. 263–272), which were therefore transcribed from the page images; occasional stray binder's leaves between annuals.", 'notes': "Records transcribed as printed: catalogue numbers exactly as printed (including suffixed numbers and printed gaps, which are noted, never renumbered); artist headings verbatim in ordinary case in artist_heading, natural order in artist; prices exactly as printed in offer_price — the catalogue prints the $ sign only sporadically (often only on the first price of a page), and none has been supplied where not printed. No medium, size or lender is printed for ordinary entries in these catalogues, so those fields are empty except where the catalogue itself prints a lender/owner line. Method note: the scan's embedded text layer was used as the parse aid and every defective or flagged page was read from the 200-dpi page image, which arbitrated all readings (see BUILD-REPORT.md); no fresh OCR pass was run.", 'expect': {'total': 191, 'sections': {'Paintings': 142, 'Drawings, Etchings, &c.': 40, 'Sculpture': 9}, 'no_lender': 191, 'no_medium': 191, 'no_title': 0, 'no_artist': 0}, 'series': 'Ontario Society of Artists — Annual Exhibitions · Toronto'},
    {'id': 'toronto-osa-1916', 'file': 'toronto-osa-1916.json', 'title': 'Ontario Society of Artists: Forty-Fourth Annual Exhibition', 'subtitle': 'As printed in the original exhibition catalogue (1916)', 'venue': 'Art Museum of Toronto, Public Reference Library, College St.', 'dates': 'March 11th to April 15th, 1916', 'year': 1916, 'organiser': 'Ontario Society of Artists', 'label': 'Ontario Society of Artists 1916', 'source': "Title page (PDF p. 304): Forty-Fourth Annual Exhibition, March 11th to April 15th, 1916, held at the Art Museum of Toronto, Public Reference Library, College St. Scan: bound volume of Ontario Society of Artists annual exhibition catalogues, New York Public Library copy, digitized by Google through HathiTrust (handle nyp.33433105912863); PDF 403 pp. Copy defects: NYPL bookplate/stamps on divider leaves; heavy verso show-through on the 1915 entry pages (PDF pp. 263–272), which were therefore transcribed from the page images; occasional stray binder's leaves between annuals.", 'notes': "Records transcribed as printed: catalogue numbers exactly as printed (including suffixed numbers and printed gaps, which are noted, never renumbered); artist headings verbatim in ordinary case in artist_heading, natural order in artist; prices exactly as printed in offer_price — the catalogue prints the $ sign only sporadically (often only on the first price of a page), and none has been supplied where not printed. No medium, size or lender is printed for ordinary entries in these catalogues, so those fields are empty except where the catalogue itself prints a lender/owner line. Method note: the scan's embedded text layer was used as the parse aid and every defective or flagged page was read from the 200-dpi page image, which arbitrated all readings (see BUILD-REPORT.md); no fresh OCR pass was run.", 'expect': {'total': 187, 'sections': {'Paintings': 137, 'Drawings, Etchings, Etc.': 38, 'Sculpture': 12}, 'no_lender': 187, 'no_medium': 187, 'no_title': 0, 'no_artist': 0}, 'series': 'Ontario Society of Artists — Annual Exhibitions · Toronto'},
    {'id': 'toronto-osa-1917', 'file': 'toronto-osa-1917.json', 'title': 'Ontario Society of Artists: Forty-Fifth Annual Exhibition', 'subtitle': 'As printed in the original exhibition catalogue (1917)', 'venue': 'Public Reference Library, College St.', 'dates': '1917', 'year': 1917, 'organiser': 'Ontario Society of Artists', 'label': 'Ontario Society of Artists 1917', 'source': "Title page (PDF p. 352): “Forty-Fifth Annual Exhibition, 1917” — the title page prints opening hours only; it gives NO run dates and does NOT name the Art Museum of Toronto, giving only “Public Reference Library, College St.” Dates and venue are therefore recorded exactly as printed (this corrects the intake map, which described all eight annuals in the volume as held at the Art Museum of Toronto). Scan: bound volume of Ontario Society of Artists annual exhibition catalogues, New York Public Library copy, digitized by Google through HathiTrust (handle nyp.33433105912863); PDF 403 pp. Copy defects: NYPL bookplate/stamps on divider leaves; heavy verso show-through on the 1915 entry pages (PDF pp. 263–272), which were therefore transcribed from the page images; occasional stray binder's leaves between annuals.", 'notes': "Records transcribed as printed: catalogue numbers exactly as printed (including suffixed numbers and printed gaps, which are noted, never renumbered); artist headings verbatim in ordinary case in artist_heading, natural order in artist; prices exactly as printed in offer_price — the catalogue prints the $ sign only sporadically (often only on the first price of a page), and none has been supplied where not printed. No medium, size or lender is printed for ordinary entries in these catalogues, so those fields are empty except where the catalogue itself prints a lender/owner line. Method note: the scan's embedded text layer was used as the parse aid and every defective or flagged page was read from the 200-dpi page image, which arbitrated all readings (see BUILD-REPORT.md); no fresh OCR pass was run.", 'expect': {'total': 178, 'sections': {'Paintings': 138, 'Works in Black and White, Etc.': 33, 'Sculpture': 7}, 'no_lender': 172, 'no_medium': 178, 'no_title': 0, 'no_artist': 0}, 'series': 'Ontario Society of Artists — Annual Exhibitions · Toronto'},
    {'id': 'western-artists-1897', 'file': 'western-artists-1897.json', 'title': 'The Second Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1897)', 'venue': 'St. Louis Museum of Fine Arts', 'dates': 'November 19 to December 10, 1897', 'year': 1897, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, St. Louis 1897', 'source': "Title page (PDF p. 4): 'THE SECOND ANNUAL EXHIBITION OF THE SOCIETY OF WESTERN ARTISTS / PAINTINGS, SCULPTURE, AND OTHER OBJECTS AT THE ST. LOUIS MUSEUM OF FINE ARTS / FROM NOVEMBER 19 TO DECEMBER 10, 1897. / St. Louis.' Scan: New York Public Library copy, Google-digitised (HathiTrust nyp.33433115876900), bound in the volume '1897 - 1898.pdf' (95 PDF pages) at PDF pp. 2-23. Copy defects: the scans are complete for this catalogue; blank and wrapper leaves are noted in the build report. No plates are printed in this catalogue (plate survey: nil).", 'notes': "Two sequences as printed: 'Catalogue of the Pictures' (nos. 1-139) and 'Sculpture and Other Work' (nos. 140-153 plus the group entry printed '154 to 159', one record). Medium is recorded where the catalogue prints it (e.g. 'Water color', 'Plaster', 'Bronze'); no dimensions or prices are printed, so size, buyer, offer_price and sale_price are empty throughout. Lender is recorded where an 'Owned by' line is printed. DECLARED SUBSTITUTION (sanctioned for this block): the records were parsed from the scan's embedded text layer, reconstructed by printed line from the text layer's word positions, and verified against page images — title pages read at 200 dpi, a number-verification pass over the whole sequence, heading-by-heading review, and image resolution of every doubtful reading (each image-verified correction is noted on its record or in the build report). Readings that remain uncertain are disclosed in the build report.", 'expect': {'total': 154, 'sections': {'Pictures': 139, 'Sculpture and Other Work': 15}, 'no_lender': 152, 'no_medium': 129, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'western-artists-1898', 'file': 'western-artists-1898.json', 'title': 'The Third Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1898)', 'venue': 'St. Louis Museum of Fine Arts', 'dates': 'November 22 to December 13, 1898', 'year': 1898, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, St. Louis 1898', 'source': "Title pages (PDF pp. 24 and 28): 'THIRD ANNUAL EXHIBITION / THE SOCIETY OF WESTERN ARTISTS / IN THE ST. LOUIS MUSEUM OF FINE ARTS / FROM NOVEMBER 22 TO DECEMBER 13 1898.' and 'THE THIRD ANNUAL EXHIBITION OF THE SOCIETY OF WESTERN ARTISTS / PAINTINGS AND SCULPTURE AT THE ST. LOUIS MUSEUM OF FINE ARTS, FROM NOVEMBER 22 TO DECEMBER 13, 1898.' Scan: NYPL copy, bound in '1897 - 1898.pdf' at PDF pp. 24-49. PDF p. 30 is a memorial leaf for Emil H. Wuertz, 'Active Member Western Artists' Association, Deceased July 3d, 1898.' Copy defects: the scans are complete for this catalogue; blank and wrapper leaves are noted in the build report. No plates are printed in this catalogue (plate survey: nil).", 'notes': "Three sequences as printed under one numbering: 'Catalogue of the Pictures' (nos. 1-162), 'Sculpture' (nos. 163-175) and 'Rookwood Pottery' (nos. 176-186). No. 6-a is printed as such and is its own record. Medium and 'Owned by' lender lines are recorded as printed; no dimensions or prices are printed. DECLARED SUBSTITUTION (sanctioned for this block): the records were parsed from the scan's embedded text layer, reconstructed by printed line from the text layer's word positions, and verified against page images — title pages read at 200 dpi, a number-verification pass over the whole sequence, heading-by-heading review, and image resolution of every doubtful reading (each image-verified correction is noted on its record or in the build report). Readings that remain uncertain are disclosed in the build report.", 'expect': {'total': 187, 'sections': {'Pictures': 164, 'Sculpture': 13, 'Rookwood Pottery': 10}, 'no_lender': 185, 'no_medium': 137, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'western-artists-1899', 'file': 'western-artists-1899.json', 'title': 'The Third Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1899)', 'venue': 'The Art Institute of Chicago', 'dates': 'February 28 to March 19, 1899', 'year': 1899, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Chicago 1899', 'source': "Title page (PDF p. 10): 'THIRD ANNUAL EXHIBITION OF THE SOCIETY OF WESTERN ARTISTS / PAINTINGS SCULPTURE AND OTHER OBJECTS / FEBRUARY 28 TO MARCH 19, 1899 / THE ART INSTITUTE OF CHICAGO.' Scan: University of Chicago copy, Google-digitised (HathiTrust chi.098031574), bound in '1899 - 1905.pdf' (183 PDF pages) at PDF pp. 10-39. Copy defects: the scans are complete for this catalogue; blank and wrapper leaves are noted in the build report. No plates are printed in this catalogue (plate survey: nil).", 'notes': "One numbering in three parts as printed: main catalogue (nos. 1-162), 'Sculpture' (nos. 163-175) and 'Rookwood Pottery' (nos. 176-185). Medium and lender lines as printed; no dimensions or prices are printed. DECLARED SUBSTITUTION (sanctioned for this block): the records were parsed from the scan's embedded text layer, reconstructed by printed line from the text layer's word positions, and verified against page images — title pages read at 200 dpi, a number-verification pass over the whole sequence, heading-by-heading review, and image resolution of every doubtful reading (each image-verified correction is noted on its record or in the build report). Readings that remain uncertain are disclosed in the build report.", 'expect': {'total': 185, 'sections': {'': 162, 'Sculpture': 13, 'Rookwood Pottery': 10}, 'no_lender': 183, 'no_medium': 149, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'western-artists-1901', 'file': 'western-artists-1901.json', 'title': 'Fifth Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1901)', 'venue': 'The Art Institute of Chicago', 'dates': 'February 28 to March 13, 1901', 'year': 1901, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Chicago 1901', 'source': "Title page (PDF p. 40): 'FIFTH ANNUAL EXHIBITION OF THE SOCIETY OF WESTERN ARTISTS / THE ART INSTITUTE OF CHICAGO / FEBRUARY 28 TO MARCH 13, 1901.' Bound in '1899 - 1905.pdf' at PDF pp. 40-49. Copy defects: the scans are complete for this catalogue; blank and wrapper leaves are noted in the build report. No plates are printed in this catalogue (plate survey: nil).", 'notes': "Single sequence, nos. 1-106, no sections printed (section empty throughout). Medium as printed; no dimensions, lenders or prices are printed in the catalogue list. DECLARED SUBSTITUTION (sanctioned for this block): the records were parsed from the scan's embedded text layer, reconstructed by printed line from the text layer's word positions, and verified against page images — title pages read at 200 dpi, a number-verification pass over the whole sequence, heading-by-heading review, and image resolution of every doubtful reading (each image-verified correction is noted on its record or in the build report). Readings that remain uncertain are disclosed in the build report.", 'expect': {'total': 106, 'sections': {'': 106}, 'no_lender': 106, 'no_medium': 102, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'western-artists-1902', 'file': 'western-artists-1902.json', 'title': 'Sixth Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1902)', 'venue': 'The Art Institute of Chicago', 'dates': 'March 4 to March 20, 1902', 'year': 1902, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Chicago 1902', 'source': "Title page (PDF p. 48): 'SIXTH ANNUAL EXHIBITION OF THE SOCIETY OF WESTERN ARTISTS / THE ART INSTITUTE OF CHICAGO / MARCH 4 TO MARCH 20, 1902.' Bound in '1899 - 1905.pdf' at PDF pp. 48-71; the touring price list for the 1901-2 exhibition is bound immediately before the catalogue at PDF pp. 50-53. Copy defects: the scans are complete for this catalogue; blank and wrapper leaves are noted in the build report. No plates are printed in this catalogue (plate survey: nil).", 'notes': "Single sequence, nos. 1-143, no sections printed. Medium as printed. Prices come from the separately bound printed price list for the 1901-2 exhibition (see source note) and are carried as offer_price. The last two artists in the book (Nowottny, nos. 137-140; Potthast, nos. 141-143) are printed after Wuerpel at the end of the catalogue, out of alphabetical order, as printed. DECLARED SUBSTITUTION (sanctioned for this block): the records were parsed from the scan's embedded text layer, reconstructed by printed line from the text layer's word positions, and verified against page images — title pages read at 200 dpi, a number-verification pass over the whole sequence, heading-by-heading review, and image resolution of every doubtful reading (each image-verified correction is noted on its record or in the build report). Readings that remain uncertain are disclosed in the build report.", 'expect': {'total': 143, 'sections': {'': 143}, 'no_lender': 140, 'no_medium': 108, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'western-artists-1903', 'file': 'western-artists-1903.json', 'title': 'Seventh Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1903)', 'venue': 'The Art Institute of Chicago', 'dates': 'January 15 to January 28, 1903', 'year': 1903, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Chicago 1903', 'source': "Title page (PDF p. 72): 'SEVENTH ANNUAL EXHIBITION OF THE SOCIETY OF WESTERN ARTISTS / THE ART INSTITUTE OF CHICAGO / JANUARY 15 TO JANUARY 28, 1903.' Bound in '1899 - 1905.pdf' at PDF pp. 72-99. Printer's imprint leaf (Libby & Sherwood Printing Company) at PDF p. 97. Copy defects: the scans are complete for this catalogue; blank and wrapper leaves are noted in the build report. No plates are printed in this catalogue (plate survey: nil).", 'notes': "Single sequence, nos. 1-245, no sections printed. Two printed range entries: no. '185-212' (A. R. Valentien, 'Studies of Black Forest wild flowers', Water colors, 28 numbers) and no. '236-245' (L. H. Meakin, 'Etchings', 10 numbers, the last entry in the book); each is one record with the range as its no, as printed. Medium as printed; no dimensions or prices in the catalogue list. DECLARED SUBSTITUTION (sanctioned for this block): the records were parsed from the scan's embedded text layer, reconstructed by printed line from the text layer's word positions, and verified against page images — title pages read at 200 dpi, a number-verification pass over the whole sequence, heading-by-heading review, and image resolution of every doubtful reading (each image-verified correction is noted on its record or in the build report). Readings that remain uncertain are disclosed in the build report.", 'expect': {'total': 209, 'sections': {'': 209}, 'no_lender': 205, 'no_medium': 187, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'western-artists-1903-04', 'file': 'western-artists-1903-04.json', 'title': 'Eighth Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1903)', 'venue': 'The Art Institute of Chicago', 'dates': 'December 29, 1903, to January 24, 1904', 'year': 1903, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Chicago 1903', 'source': "Title page (PDF p. 100): 'EIGHTH ANNUAL EXHIBITION OF THE SOCIETY OF WESTERN ARTISTS / THE ART INSTITUTE OF CHICAGO / DECEMBER 29, 1903, TO JANUARY 24, 1904.' Bound in '1899 - 1905.pdf' at PDF pp. 100-127. The slug carries the season (1903-04) because the exhibition straddles the year boundary. Copy defects: the scans are complete for this catalogue; blank and wrapper leaves are noted in the build report. No plates are printed in this catalogue (plate survey: nil).", 'notes': "Single sequence, nos. 1-178, no sections printed. The catalogue heads the list 'ALL WORKS NOT OTHERWISE DESIGNATED ARE OIL PAINTINGS'; medium is recorded only where the catalogue designates it. No dimensions or prices are printed. DECLARED SUBSTITUTION (sanctioned for this block): the records were parsed from the scan's embedded text layer, reconstructed by printed line from the text layer's word positions, and verified against page images — title pages read at 200 dpi, a number-verification pass over the whole sequence, heading-by-heading review, and image resolution of every doubtful reading (each image-verified correction is noted on its record or in the build report). Readings that remain uncertain are disclosed in the build report.", 'expect': {'total': 180, 'sections': {'': 180}, 'no_lender': 180, 'no_medium': 152, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'western-artists-1904', 'file': 'western-artists-1904.json', 'title': 'Ninth Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1904)', 'venue': 'The Art Institute of Chicago', 'dates': 'December 6 to December 25, 1904', 'year': 1904, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Chicago 1904', 'source': "Title page (PDF p. 128): 'NINTH ANNUAL EXHIBITION OF THE SOCIETY OF WESTERN ARTISTS / THE ART INSTITUTE OF CHICAGO / DECEMBER 6 TO DECEMBER 25, 1904.' Bound in '1899 - 1905.pdf' at PDF pp. 128-151. Copy defects: the scans are complete for this catalogue; blank and wrapper leaves are noted in the build report. No plates are printed in this catalogue (plate survey: nil).", 'notes': "Single sequence, nos. 1-184, no sections printed. Medium as printed; no dimensions or prices in the catalogue list. No. 184 (Zolnay) is a single entry for five photographs in one frame whose printed subject list is carried in the title. DECLARED SUBSTITUTION (sanctioned for this block): the records were parsed from the scan's embedded text layer, reconstructed by printed line from the text layer's word positions, and verified against page images — title pages read at 200 dpi, a number-verification pass over the whole sequence, heading-by-heading review, and image resolution of every doubtful reading (each image-verified correction is noted on its record or in the build report). Readings that remain uncertain are disclosed in the build report.", 'expect': {'total': 184, 'sections': {'': 184}, 'no_lender': 184, 'no_medium': 145, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'western-artists-1905', 'file': 'western-artists-1905.json', 'title': 'Tenth Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1905)', 'venue': 'The Art Institute of Chicago', 'dates': 'December 5 to December 25, 1905', 'year': 1905, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Chicago 1905', 'source': "Title page (PDF p. 152): 'TENTH ANNUAL EXHIBITION OF THE SOCIETY OF WESTERN ARTISTS / THE ART INSTITUTE OF CHICAGO / DECEMBER 5 TO DECEMBER 25, 1905.' Bound in '1899 - 1905.pdf' at PDF pp. 152-181. Copy defects: the scans are complete for this catalogue; blank and wrapper leaves are noted in the build report. No plates are printed in this catalogue (plate survey: nil).", 'notes': "Single sequence, nos. 1-183, no sections printed. The catalogue heads the list 'ALL WORKS NOT OTHERWISE DESIGNATED ARE OIL PAINTINGS' (Tenth Annual, PDF p. 160); medium is recorded only where designated. No dimensions or prices are printed. DECLARED SUBSTITUTION (sanctioned for this block): the records were parsed from the scan's embedded text layer, reconstructed by printed line from the text layer's word positions, and verified against page images — title pages read at 200 dpi, a number-verification pass over the whole sequence, heading-by-heading review, and image resolution of every doubtful reading (each image-verified correction is noted on its record or in the build report). Readings that remain uncertain are disclosed in the build report.", 'expect': {'total': 183, 'sections': {'': 183}, 'no_lender': 183, 'no_medium': 167, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'western-artists-1912', 'file': 'western-artists-1912.json', 'title': 'Catalogue of the Sixteenth Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1912)', 'venue': 'The Art Institute of Chicago', 'dates': 'March 5 to March 27, 1912', 'year': 1912, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Chicago 1912', 'source': 'Title page (PDF p. 128): “CATALOGUE / OF THE / Sixteenth Annual Exhibition / OF THE / SOCIETY OF WESTERN ARTISTS / THE ART INSTITUTE OF CHICAGO / MARCH 5 TO MARCH 27, 1912.” Scan: HathiTrust digital copy of the University of Chicago Library exemplar, digitized by Google (HathiTrust handle chi.098031639), bound volume of the Society of Western Artists annual exhibition catalogues. Copy defects: the scan is complete for the five annuals present; plate leaves are printed on coated stock and several are rotated in the scan; library binding and circulation marks appear on endleaves only.', 'notes': 'Single numbered sequence 1–170 under the head “OIL PAINTINGS UNLESS OTHERWISE DESIGNATED”; the medium, where designated, is printed in a right-hand column and is recorded in the medium field. One entry is printed as a range: Victor S. Holm’s “59-61 Three photographs of sculpture” is a single printed entry covering three numbers and is recorded once, under no. “59-61”. One entry (no. 102, Ruth Pratt, “The Spanish shawl”) carries an unparenthesised “Owned by Art Association of Indianapolis” line, recorded as lender. No sale notice or priced desk catalogue is printed in this annual as scanned. The annual collection toured in 1911–12 to Cincinnati, Detroit, Indianapolis, Chicago, Des Moines and St. Louis; this catalogue is the Chicago (Art Institute) edition. One plate leaf (L. H. Meakin, “Mt. Denis, Kicking Horse Valley”) is bound before the title page; its caption records the Fine Arts Building Corporation Prize of 1911. ABSENT YEAR: the bound volume contains no Seventeenth Annual Exhibition catalogue (1913); it passes directly from this Sixteenth Annual (1912) to the Eighteenth Annual (1914).', 'expect': {'total': 168, 'sections': {'': 168}, 'no_lender': 167, 'no_medium': 107, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
    {'id': 'western-artists-1914', 'file': 'western-artists-1914.json', 'title': 'Catalogue of the Eighteenth Annual Exhibition of the Society of Western Artists', 'subtitle': 'As printed in the original exhibition catalogue (1914)', 'venue': 'The Art Institute of Chicago', 'dates': 'December 31, 1913 to January 25, 1914', 'year': 1914, 'organiser': 'Society of Western Artists', 'label': 'Society of Western Artists, Chicago 1914', 'source': 'Title page (PDF p. 166): “CATALOGUE / OF THE / Eighteenth Annual Exhibition / OF THE / SOCIETY OF WESTERN ARTISTS / THE ART INSTITUTE OF CHICAGO / December thirty-first to January twenty-fifth, nineteen hundred and fourteen.” Scan: HathiTrust digital copy of the University of Chicago Library exemplar, digitized by Google (HathiTrust handle chi.098031639), bound volume of the Society of Western Artists annual exhibition catalogues. Copy defects: the scan is complete for the five annuals present; plate leaves are printed on coated stock and several are rotated in the scan; library binding and circulation marks appear on endleaves only.', 'notes': 'Single numbered sequence 1–101 under the heading “TITLES”. Artist headings are printed in natural order (given name first), unlike the surname-first headings of 1909–1912. No mediums, sizes, lenders or prices are printed against entries, and no sale notice appears in this annual as scanned. The annual collection toured in 1913–14: St. Louis (November), Cincinnati (Nov. 30–Dec. 24), Chicago (Dec. 31–Jan. 25), Indianapolis (Feb. 3–28), Toledo (Mar. 6–31) and Louisville (Apr. 7–30, 1914); this catalogue is the Chicago (Art Institute) edition. Fifteen plate leaves precede the catalogue; captions give title and artist only. ABSENT YEAR: the Seventeenth Annual Exhibition (1913) is not in the bound volume, which passes from the Sixteenth Annual (1912) directly to this Eighteenth Annual; the Society’s 1913 annual is therefore absent from this source, and the exhibition numbering confirms a 1913 exhibition was held (the 1914 annual is the eighteenth).', 'expect': {'total': 101, 'sections': {'': 101}, 'no_lender': 101, 'no_medium': 101, 'no_title': 0, 'no_artist': 0}, 'series': 'Society of Western Artists — Annual Exhibitions'},
]


# ——— Slate order ———
# The Record of Exhibitions index (and all.json, which follows it)
# lists the exhibitions grouped by series, chronological within each
# series. The registry above is kept in the order the catalogues were
# parsed and is NOT the display order; the sort below enforces the
# slate on every build, wherever in the registry an entry sits.
# Series are ordered by the year of their first exhibition — National
# Academy of Design 1826, American Water Color Society 1891, then the
# two series beginning in 1892 alphabetically (Guildhall before the
# Salon de la Rose+Croix). When a new series is first recorded, add it
# to SERIES in first-year order. A series missing from SERIES sorts
# after the listed ones, by its first year and then its prefix, so
# the output stays deterministic.
SERIES = [
    ('nad-', 'National Academy of Design'),
    ('aws-', 'American Water Color Society'),
    ('guildhall-', 'Guildhall'),
    ('rose-croix-', 'Salon de la Rose+Croix'),
    ('detroit-', 'Detroit Institute of Arts'),
]

# Display heading for each series, shown as the group heading on the
# Record of Exhibitions page; the summaries carry it as 'series'.
SERIES_HEADINGS = {
    'nad-': 'National Academy of Design — Annual Exhibitions · New York',
    'aws-': 'American Water Color Society — Annual Exhibitions · New York',
    'guildhall-': 'Guildhall Art Gallery — Loan Exhibitions · London',
    'rose-croix-': 'Salons de la Rose+Croix · Paris',
    'detroit-': 'Detroit Institute of Arts — Annual and Loan Exhibitions · Detroit',
}


def _series_heading(ex):
    # An entry may state its own series heading outright (the 2026
    # Belgian and Salons II entries, whose ids are city-keyed and so
    # cannot carry the series in a prefix); it governs when present.
    if ex.get('series'):
        return ex['series']
    for prefix, heading in SERIES_HEADINGS.items():
        if ex['id'].startswith(prefix):
            return heading
    return ex['id'].split('-')[0]


def _series_rank(ex):
    for rank, (prefix, _name) in enumerate(SERIES):
        if ex['id'].startswith(prefix):
            return rank
    return len(SERIES)


_unlisted_first_year = {}
for _ex in EXHIBITIONS:
    if _series_rank(_ex) == len(SERIES):
        _prefix = _ex['id'].split('-')[0]
        _unlisted_first_year[_prefix] = min(
            _unlisted_first_year.get(_prefix, _ex['year']), _ex['year'])

# First year of each entry-stated series, for the slate sort below:
# stated series sort after the listed ones, by first year and then
# by heading, chronological within the series.
_explicit_first_year = {}
for _ex in EXHIBITIONS:
    if _ex.get('series'):
        _explicit_first_year[_ex['series']] = min(
            _explicit_first_year.get(_ex['series'], _ex['year']),
            _ex['year'])


def _slate_key(ex):
    # An entry may carry 'slate_sort' to state its place among
    # same-year exhibitions of its series (the two Detroit loan
    # exhibitions both opened in 1944, February before December);
    # it defaults to the exhibition id.
    if ex.get('series'):
        return (len(SERIES), _explicit_first_year[ex['series']],
                ex['series'], ex['year'], ex.get('slate_sort', ex['id']))
    rank = _series_rank(ex)
    if rank < len(SERIES):
        return (rank, 0, '', ex['year'], ex.get('slate_sort', ex['id']))
    prefix = ex['id'].split('-')[0]
    return (rank, _unlisted_first_year[prefix], prefix,
            ex['year'], ex.get('slate_sort', ex['id']))


EXHIBITIONS.sort(key=_slate_key)


def _is_plain(no):
    """A plain catalogue number: an int, or a string of digits."""
    return isinstance(no, int) or (isinstance(no, str) and no.isdigit())


def verify(ex, recs):
    exp = ex['expect']
    problems = []
    if len(recs) != exp['total']:
        problems.append(f"total {len(recs)} != expected {exp['total']}")
    sections = Counter(r['section'] for r in recs)
    if dict(sections) != exp['sections']:
        problems.append(f"sections {dict(sections)} != expected {exp['sections']}")
    present = {str(r['no']) for r in recs}
    for n in exp.get('absent_numbers', []):
        if str(n) in present:
            problems.append(f"catalogue no. {n} present but should not exist")
    if 'plain_range' in exp:
        lo, hi = exp['plain_range']
        plain = {int(r['no']) for r in recs if _is_plain(r['no'])}
        # Numbers the printed catalogue itself skips (listed under
        # absent_numbers) are not expected in the range.
        expected = set(range(lo, hi + 1)) - set(exp.get('absent_numbers', []))
        if plain != expected:
            missing = sorted(expected - plain)
            extra = sorted(plain - expected)
            problems.append(f"plain numbers != {lo}–{hi} exactly "
                            f"(missing {missing}, extra {extra})")
    if 'duplicated' in exp:
        # Plain numbers the printed catalogue itself repeats, with
        # their exact occurrence counts (the set check above cannot
        # see repetitions). Any other repetition fails the build.
        counts = Counter(str(r['no']) for r in recs if _is_plain(r['no']))
        dups = {n: c for n, c in counts.items() if c > 1}
        if dups != exp['duplicated']:
            problems.append(f"duplicated numbers {dups} != "
                            f"expected {exp['duplicated']}")
    if exp.get('no_numbers'):
        numbered = [r for r in recs if str(r.get('no') or '') != '']
        if numbered:
            problems.append(f"{len(numbered)} records carry a catalogue number "
                            f"but the catalogue prints none")
    if 'lettered' in exp:
        lettered = {str(r['no']) for r in recs
                    if str(r.get('no') or '') != '' and not _is_plain(r['no'])}
        if lettered != exp['lettered']:
            problems.append(f"lettered inserts {sorted(lettered)} != "
                            f"expected {sorted(exp['lettered'])}")
    if 'no_lender' in exp:
        n = sum(1 for r in recs if not r.get('lender'))
        if n != exp['no_lender']:
            problems.append(f"{n} records with no lender != expected {exp['no_lender']}")
    if 'no_title' in exp:
        n = sum(1 for r in recs if not r.get('title'))
        if n != exp['no_title']:
            problems.append(f"{n} records with no title != expected {exp['no_title']}")
    if 'no_artist' in exp:
        n = sum(1 for r in recs if not r.get('artist'))
        if n != exp['no_artist']:
            problems.append(f"{n} records with no artist != expected {exp['no_artist']}")
    if 'no_medium' in exp:
        n = sum(1 for r in recs if not r.get('medium'))
        if n != exp['no_medium']:
            problems.append(f"{n} records with no medium != expected {exp['no_medium']}")
    if problems:
        raise SystemExit(f"VERIFY FAILED for {ex['id']}: " + '; '.join(problems))
    # Section order for the summary: the registry's expected order.
    ordered = Counter()
    for name in exp['sections']:
        ordered[name] = sections[name]
    return ordered


os.makedirs(OUT, exist_ok=True)

# Catalogue-plate images: where a catalogue itself prints an
# illustration with a caption attributing artist and title, the plate
# is cropped from the catalogue's own pages and attached to the record
# (the catalogue is the evidence — no external identity matching).
# The archive of record (full-resolution crops, full plate pages and
# the caption index) lives in the record-of-exhibitions workspace at
# data/plate-archive/<exhibition-id>/index.json; the site carries the
# web-sized crops under public/images/exhibitions/<exhibition-id>/.
PLATE_ARCHIVE_DIR = os.path.expanduser(
    '~/workspace/record-of-exhibitions/data/plate-archive')


def apply_plates(ex, recs):
    path = os.path.join(PLATE_ARCHIVE_DIR, ex['id'], 'index.json')
    if not os.path.exists(path):
        # The 2026 Belgian and Salons II parses carry their plate
        # attachments on the records themselves ('plates': [{file,
        # caption, ...}], the file named inside the archive's web/
        # dir) and keep no archive index.json. Convert each such
        # attachment to the same image/plate fields the index route
        # below produces, checking the web copy exists in the
        # archive, and drop the archive-relative 'plates' reference,
        # which would not resolve on the site.
        matched = 0
        for r in recs:
            plates = r.get('plates')
            if not plates:
                # An empty attachment list (the SNBA 1892 parse
                # carries one on its unplated records) is dropped:
                # the built record simply has no plate.
                r.pop('plates', None)
                continue
            if len(plates) != 1:
                raise SystemExit(f"PLATES FAILED for {ex['id']}: record "
                                 f"{r.get('no')} carries {len(plates)} "
                                 f"plates; the site shows one per record")
            p = plates[0]
            fname = os.path.basename(p['file'])
            if not os.path.exists(os.path.join(
                    PLATE_ARCHIVE_DIR, ex['id'], 'web', fname)):
                raise SystemExit(f"PLATES FAILED for {ex['id']}: web "
                                 f"copy {fname} not in the archive")
            label = p.get('caption') or ''
            if p.get('attribution'):
                label = (label + ' ' if label else '') + p['attribution']
            for extra_key in ('note', 'quality'):
                if p.get(extra_key):
                    label += f" ({p[extra_key]})"
            r['image'] = f"/images/exhibitions/{ex['id']}/{fname}"
            r['plate'] = label
            del r['plates']
            matched += 1
        if matched:
            print(f"{ex['id']}: attached {matched} catalogue plates "
                  f"(record-carried)")
        return
    index = json.load(open(path))
    plates = {str(e['no']): e for e in index}
    matched = 0
    for r in recs:
        e = plates.get(str(r['no']))
        if e:
            web = e['web']
            if web.startswith('web/'):
                # The Detroit archives record the web copy's place
                # inside the archive ('web/2.jpg'); the site carries
                # it under /images/exhibitions/<id>/ — the form the
                # earlier archives record directly in their own ways
                # (with or without the leading slash), and those stand
                # exactly as recorded.
                web = f"/images/exhibitions/{ex['id']}/{os.path.basename(web)}"
            r['image'] = web
            r['plate'] = e['plate']
            matched += 1
    if matched != len(plates):
        raise SystemExit(f"PLATES FAILED for {ex['id']}: matched "
                         f"{matched} of {len(plates)} archived plates")
    print(f"{ex['id']}: attached {matched} catalogue plates")


def adapt_object_records(recs):
    """Display adaptation for the field-standard source shape
    ({exhibition, records, apparatus} — the Detroit parses first).
    Formatting-level only: every source field stays on the built
    record; two things change for display.

    * A lettered insert's suffix folds into the catalogue number
      (no 13 with no_suffix 'a' becomes '13a'), the form the other
      catalogues' lettered numbers already take.
    * The printed lines that have no column of their own — the work's
      printed date, COLLECTIONS / EXHIBITED / DESCRIBED lines, a shared
      group heading, prize awards and the not-in-competition flag —
      are appended to the record's note, where the exhibition page
      shows them under the title (the same home the owner and price
      lines take in the American Water Color Society records).
    """
    out = []
    for r in recs:
        r = dict(r)
        if r.get('no_suffix'):
            r['no'] = f"{r['no']}{r['no_suffix']}"
        extra = []
        if r.get('work_date'):
            extra.append(f"Dated {r['work_date']}.")
        if r.get('collections'):
            extra.append(f"{r.get('collections_label') or 'COLLECTIONS'}: "
                         f"{r['collections']}")
        if r.get('exhibited'):
            extra.append(f"EXHIBITED: {r['exhibited']}")
        if r.get('described'):
            extra.append(f"DESCRIBED: {r['described']}")
        if r.get('group'):
            extra.append(f"Shown in the group “{r['group']}”.")
        for a in r.get('award') or []:
            extra.append(f"Award: {a}.")
        if r.get('not_in_competition'):
            extra.append('Not in competition.')
        if extra:
            base = (r.get('note') or '').strip()
            r['note'] = (base + ' ' if base else '') + ' '.join(extra)
        out.append(r)
    return out


summaries = []
all_works = []
for ex in EXHIBITIONS:
    raw = json.load(open(os.path.join(SRC_DIR, ex['file'])))
    apparatus = None
    if isinstance(raw, dict) and 'records' in raw:
        # The field-standard source shape: the records are adapted
        # for display and the apparatus block is carried into the
        # built file beside them (see the output write below).
        recs = adapt_object_records(raw['records'])
        apparatus = raw.get('apparatus')
    else:
        recs = raw
    if ex.get('notes_plural'):
        # This parse stores the record note under 'notes' and carries
        # working 'price' and 'page' fields; the built file carries
        # the standard eight fields, in the standard order.
        recs = [{'no': r['no'], 'artist': r['artist'], 'title': r['title'],
                 'medium': r['medium'], 'size': r['size'],
                 'lender': r['lender'], 'section': r['section'],
                 'note': r['notes']} for r in recs]
    if ex.get('no_as_string'):
        for r in recs:
            r['no'] = str(r['no'])
    sections = verify(ex, recs)
    apply_plates(ex, recs)
    with open(os.path.join(OUT, ex.get('out_file', ex['file'])), 'w') as f:
        if apparatus is not None:
            json.dump({'records': recs, 'apparatus': apparatus}, f,
                      ensure_ascii=False)
        else:
            json.dump(recs, f, ensure_ascii=False)
    summaries.append({
        'id': ex['id'],
        'title': ex['title'],
        'subtitle': ex['subtitle'],
        'venue': ex['venue'],
        'dates': ex['dates'],
        'year': ex['year'],
        'organiser': ex['organiser'],
        'label': ex['label'],
        'series': _series_heading(ex),
        'works': len(recs),
        'sections': [{'name': name, 'works': n} for name, n in sections.items()],
        'source': ex['source'],
        'notes': ex['notes'] + (f" The catalogue’s own title is "
                                f"«{ex['printed_title']}»."
                                if ex.get('printed_title') else ''),
    })
    for r in recs:
        row = dict(r)
        row['exhibition'] = ex['id']
        row['label'] = ex['label']
        all_works.append(row)
    print(f"{ex['id']}: verified {len(recs)} works, "
          f"sections {dict(sections)}")

with open(os.path.join(OUT, 'index.json'), 'w') as f:
    json.dump(summaries, f, ensure_ascii=False)
_half = (len(all_works) + 1) // 2
with open(os.path.join(OUT, 'all-1.json'), 'w') as f:
    json.dump({'works': all_works[:_half]}, f, ensure_ascii=False)
with open(os.path.join(OUT, 'all-2.json'), 'w') as f:
    json.dump({'works': all_works[_half:]}, f, ensure_ascii=False)

print(f"wrote index.json ({len(summaries)} exhibitions), "
      f"all-1.json + all-2.json ({len(all_works)} works) to {OUT}")
