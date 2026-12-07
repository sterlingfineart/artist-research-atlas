'use strict';
/*
 * lib/attested.js — the Attested Artists layer (pilot).
 *
 * Some artists in the Atlas's own corpora have no authority-file record
 * at all: no Wikidata item, no Getty ULAN entry, so name search — which
 * resolves through authority candidates — can never find them, however
 * often our own catalogues print their names. This module is the
 * registry of those artists (data/attested/artists.json). An artist
 * enters on the strength of ONE primary-source attestation (here, a
 * printed exhibition catalogue), carries that attestation as the
 * record's citation, and is labelled on the page for exactly how much
 * stands behind the name:
 *
 *   "Attested by [source, years]. No ULAN or Wikidata record found as
 *    of [month year]."
 *
 * The record carries ONLY what the attestation carries: the name as
 * printed, the appearances the source records, and the appearances
 * that flow from our own corpora through the wire (lib/wire.js).
 * No life dates, biography or other facts are invented or imported.
 * Name-only searches of external indexes (OpenAlex, museum APIs, …)
 * are deliberately NOT run for attested artists: with no life dates
 * to gate them, they would credit namesakes. See
 * ~/workspace/attested-artists/SCOPE.md for the layer's full rules.
 */
const fs = require('fs');
const path = require('path');
const { norm } = require('./util');
const wire = require('./wire');

const REGISTRY_FILE = path.join(__dirname, '..', 'data', 'attested', 'artists.json');
let registry = null;
function load() {
  if (!registry) {
    try {
      registry = JSON.parse(fs.readFileSync(REGISTRY_FILE, 'utf8'));
    } catch (e) {
      registry = { artists: [] };
    }
  }
  return registry;
}

function byId(id) {
  return load().artists.find((a) => a.id === id) || null;
}

function appearancesOf(entry) {
  const apps = entry.attestation.appearances || [];
  return {
    exhibitions: apps.length,
    works: apps.reduce((n, a) => n + (a.catalogueNos || []).length, 0),
    yearsLabel: entry.attestation.years && entry.attestation.years.length === 2
      ? `${entry.attestation.years[0]}–${entry.attestation.years[1]}`
      : String((entry.attestation.years || [])[0] || ''),
  };
}

/* Match a search query against one registry entry. Conservative by
 * design: an exact full-name match, a match on a printed variant, or a
 * surname-only query against the entry's surname. A different given
 * name never matches — a name alone never merges two people. */
function matchEntry(query, entry) {
  const nq = norm(query);
  if (!nq) return null;
  if (nq === norm(entry.name)) return 'exact';
  for (const v of entry.variants || []) if (nq === norm(v)) return 'exact';
  const q = wire.parseName(query);
  const e = wire.parseName(entry.name);
  if (!q.surname || q.surname !== e.surname) return null;
  if (!(q.givens || []).length) return 'surname';
  const [qg, qInit] = q.givens[0];
  const [eg, eInit] = (e.givens || [])[0] || [];
  if (!eg) return null;
  if (!qInit && !eInit) return qg === eg ? 'partial' : null;
  return qg[0] === eg[0] ? 'partial' : null;
}

/** Attested matches for a name search, in the search-candidate shape
 * plus the attestation. Returned separately from authority candidates
 * (the /api/search route adds them as their own `attested` group). */
function searchAttested(rawQuery) {
  const out = [];
  for (const entry of load().artists) {
    const match = matchEntry(rawQuery, entry);
    if (!match) continue;
    out.push({
      id: entry.id,
      attested: true,
      name: entry.name,
      match,
      matchedName: entry.name,
      qualification: entry.attestation.statement,
      attestation: {
        source: entry.attestation.source,
        years: entry.attestation.years,
        checkedAsOf: entry.authorityCheck ? entry.authorityCheck.checkedAsOf : null,
      },
      appearances: appearancesOf(entry),
      sources: ['Atlas records'],
    });
  }
  return out;
}

/** The report profile for an attested artist, in exactly the shape
 * lib/report.js profile() returns for authority-backed artists — with
 * everything the attestation does not carry honestly empty. */
function profile(entry) {
  return {
    ids: { wikidata: null, ulan: null, attested: entry.id },
    name: entry.name,
    description: '',
    ulanDescription: null,
    births: [],
    deaths: [],
    birthYear: null,
    deathYear: null,
    living: false,
    floruit: null,
    birthPlace: null,
    deathPlace: null,
    image: null,
    signature: null,
    variants: (entry.variants || []).map((name) => ({ name, lang: '' })),
    facts: {},
    ulan: null,
    wikipedia: null,
    wikiquote: null,
    sitelinks: [],
    externalIds: [],
    describedBy: [],
    wikidataCite: null,
    errors: [],
    attested: {
      id: entry.id,
      qualification: entry.attestation.statement,
      source: entry.attestation.source,
      years: entry.attestation.years,
      checkedAsOf: entry.authorityCheck ? entry.authorityCheck.checkedAsOf : null,
      appearances: entry.attestation.appearances || [],
    },
  };
}

module.exports = { searchAttested, byId, profile, appearancesOf };
