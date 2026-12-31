# BNBC 2020 Façade and Glazing Wind Load Calculator

**Governing code:** BNBC 2020 (Part 6 Chapters 1–2; Part 4 for glazing fire rules)  
**Status:** Software specification / calculation engine – **not a design approval**  
**Release 1:** Façade wall pressures, parapets, deflection and movement checks

## Scope (Release 1)

- Façade wall C&C pressures (Eqs 6.2.24 / 6.2.25)
- Parapet net pressures (Eq 6.2.26)
- Exposure / Kz, velocity pressure, importance factor
- Debris-region flags and enclosure classification (`classify`)
- Mullion deflection limits (BNBC Table 6.1.2 + AAMA TIR-A11)
- Joint movement (Sec 1.7.3.2)

**OUTSIDE_SCOPE:** open buildings; free-standing walls/signs; unusual shapes; across-wind / vortex / galloping / flutter; channelling or wake buffeting; special wind regions without site study.

## Project layout

```
facade_wind/
  data/bnbc/          # reviewed figure data (GCp curves – to be digitised)
  data/external/
  provenance/
  src/
    wind/core.py      # tested core (Kz, q, Ri, GCp interp, wall/parapet, classify, limits)
    exposure/
    debris/
    enclosure/
    cc_pressure/
    parapet/
    deflection/
    movement/
    report/
    cli/
  tests/
    unit/             # pytest suite matching master-plan §10
```

## Quick start

```bash
cd facade_wind
python -m pytest tests/unit -v

# Dhaka check example (§11)
python -c "
import sys; sys.path.insert(0,'src')
from wind.core import kz_cc, velocity_pressure
for z in [3,9.14,15,30,60]:
    kz=kz_cc(z,'A'); q=velocity_pressure(65.7,kz,1.0,1.0)
    print(f'{z:5.2f}  {kz:.3f}  {q:.3f}')
"

# Wall pressure (GCp values MUST come from reviewed BNBC figures)
PYTHONPATH=src python -m cli.main pressure \
  --h 20 --V 65.7 --I 1.0 --exposure A --kzt 1.0 \
  --gcp-pos 0.9 --gcp-neg -1.1 --enclosure enclosed
```

## Core API (selected)

| Function | Purpose |
|----------|---------|
| `kz_cc(z, exposure)` | Table 6.2.11 Case 1 |
| `velocity_pressure(V, kz, I, kzt, kd=0.85)` | Eq 6.2.17 |
| `ri_factor(vi, aog)` | Eq 6.2.18 |
| `gcp_interp(area, points)` | Linear in log10(A) |
| `wall_cc_pressure(...)` | Eq 6.2.24 / 6.2.25 + minimum ±0.5 |
| `parapet_net(...)` | Eq 6.2.26 Cases A/B |
| `classify(walls, ...)` | Open / partially enclosed / enclosed |
| `mullion_limits_mm(span, brittle)` | BNBC + AAMA limits |
| `importance_factor(category, cyclone, V)` | Occupancy × cyclone branch |

All results carry status `CALCULATED – ENGINEERING REVIEW REQUIRED`.

## Code hierarchy

- BNBC governs where it has a provision.
- ASCE 7-05 may be used only to interpret BNBC wind clauses (do not mix later ASCE editions).
- Gap standards (ASTM E1300, AAMA TIR-A11, etc.) only as listed in the master-plan gap register; every result stores standard, edition, clause and reason.

## Verification

- Unit tests reproduce master-plan §10 assertions (Kz table, Dhaka q, height branches, minimum, classify, limits).
- §11 Dhaka table matches to 3 decimal places.
- GCp curve values are **inputs**; they must be digitised from controlled BNBC figures and reviewed before use.

## Roadmap (from master plan §12)

| Phase | Deliverable |
|-------|-------------|
| 0 | Adopted standards list, verified data tables |
| 1 | Wind pressures (Exposure A/B/C, floors, topography) |
| 2 | Enclosure, walls, parapets, debris |
| 3 | Load take-down, deflection, movement |
| 4 | ASTM E1300 glass |
| 5 | Silicone, brackets, anchors |
| 6 | Reports, UI, roofs / MWFRS |

## Disclaimer

This software is a calculation aid. It does not constitute design approval. The Engineer of Record remains responsible for all inputs, GCp selection, topography assessment, gap-standard adoption, and final acceptance of results.
