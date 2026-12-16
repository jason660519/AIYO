# AIYO Property — PRD §8 Independent Blind-Test Protocol (G1 Commercial Release)

Status: Active / Preferred / Draft (2026-12-16). Scope: AIYO Property, Development Feasibility (G1 Screening).

## 1. Release threshold summary

Before G1 screening can be offered commercially in any jurisdiction (starting with NSW), all six conditions must pass simultaneously via [blind_test.py](../src/aiyo_au_nsw_feasibility_report/screening/blind_test.py):

| Gate | Requirement | Enforced by |
|---|---|---|
| Sample size | At least 10 unique addresses (`unique_addresses >= 10`), independent from historical backtests | `evaluate_benchmark` |
| Scenario coverage | Must cover `strata`, `flood`, `heritage` plus at least 2 distinct dwelling categories (`single_dwelling`, `secondary_dwelling`, `dual_occupancy`, `townhouse`, `apartment`, `shop_top_housing`) | `evaluate_blind_test_pack` |
| Planner agreement | >= 95% agreement with independent town planner judgement, reporting `unknown_rate` and `sample_size` | `evaluate_benchmark` |
| Zero critical defects | `critical_limit_misses == 0`, `parcel_mismatches == 0`, `cross_account_leaks == 0` | `evaluate_benchmark` |
| Non-synthetic provenance | `governance.synthetic == False`; synthetic dry-run matrices cannot unlock commercial release | `evaluate_blind_test_pack` |
| Governance signoff | Independent planner ID, review date, confirmed commercial data licence reference and formal owner release approval | `BlindTestGovernance` |

## 2. Recommended 10-address NSW sampling matrix

| Slot | Target scenario tags | Primary risk / edge case tested |
|---|---|---|
| BT-01 | `single_dwelling`, clean baseline | Standard low-density residential lot with consistent controls |
| BT-02 | `secondary_dwelling`, `flood` | Flood planning overlay interaction with housing policy |
| BT-03 | `dual_occupancy`, `heritage` | Heritage item or heritage conservation area constraint |
| BT-04 | `townhouse`, `strata` | Existing strata title or multi-dwelling subdivision constraint |
| BT-05 | `apartment`, `strata`, `flood` | High-density residential lot with combined strata and flood checks |
| BT-06 | `shop_top_housing`, `heritage` | Mixed-use centre zoning with height/FSR and heritage adjacency |
| BT-07 | `apartment`, `unknown_risk` | Missing critical layer must block delivery rather than clear risk (flood map gaps are disclosed instead, see [PRD §8](prd.md)) |
| BT-08 | `townhouse`, `conflict_control` | Conflicting height/FSR sources must surface `conditional_on_conflict` |
| BT-09 | `single_dwelling`, `flood`, excluded | Confirmed prohibition or severe exclusion returns `likely_excluded` |
| BT-10 | `dual_occupancy`, `strata`, `heritage` | Combined boundary-touch GIS layer check (`candidate_with_boundary_touch`) |

## 3. Execution workflow

1. **Select 10 unseen NSW addresses** outside the 9 Penrith apartment backtest cases and `64 Union Road`.
2. **Independent planner baseline:** commission a qualified NSW town planner to record expected control statuses, critical flags, option outcomes and delivery-block expectations before seeing AIYO output.
3. **AIYO blind run:** run G0 intake, NSW public data retrieval with `--overlap` GIS analysis, and G1 screening for all 10 addresses under isolated account IDs.
4. **Evaluate:** execute `evaluate_blind_test_pack(cases, actuals, governance)` and archive the JSON report locally (never commit client or paid third-party data to Git).
5. **Signoff:** verify commercial data licence basis (NSW Spatial, ePlanning, Online DA) and obtain owner release approval before setting `release_ready = True` for the verified jurisdiction.
