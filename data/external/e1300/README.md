# ASTM E1300 data (licensed only)

Place **controlled, licensed** digitised Non-Factored Load (NFL) charts and
any project-specific factor overrides here.

## Required before production use

1. Purchase ASTM E1300-24 (and supporting C1036, C1048, C1172).
2. Digitise Annex A1 NFL charts under a documented process (two-person check).
3. Store provenance: edition, figure numbers, digitisation date, reviewer.
4. Wire the lookup into `glass_e1300.analysis` (replace the `nfl_kpa` input path).

## Do not

- Scrape or hard-code charts from unofficial PDFs or web summaries.
- Ship the calculator with fabricated NFL values.

## Suggested layout (once licensed)

```
e1300/
  provenance.json          # edition, source, reviewers, hash
  nfl_4side/               # one file or table per nominal thickness
  nfl_2side/
  deflection/
```

Until data exists, the module accepts a caller-supplied `nfl_kpa` + `nfl_source`
string so hand calculations or fabricator software results can be recorded
with full traceability.
