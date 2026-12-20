# NSW Construction Cost Rates

One table of sourced rates for every NSW feasibility study. Studies read it through `aiyo_au_nsw_shared.functions.construction_costs.load_rates()`; they do not keep their own rates.

| File | Holds |
| --- | --- |
| `rates.csv` | One row per rate: low, high, unit, price date, source and page |
| `sources.csv` | Publisher, link and date of each source, and how it was read |
| `escalation.json` | The ABS index, the quarter rates are brought to, and the review threshold |

## Rules

1. No source, no rate. `load_rates()` refuses a row without a source, link and page.
2. Keep published low and high figures as printed. Studies use the midpoint and show the range.
3. `escalate: yes` rates are brought from their price date to `applied_quarter` with the ABS NSW index for other residential building construction.
4. `access` says how the figure was checked: `read` (the document itself), `read_local_copy` (an official file saved in a case folder) or `search_extract` (the page refuses automated reading, so confirm it before relying on it).
5. Do not commit source PDFs. They belong to their publishers.

## Updating

The [quarterly check](../../../../scripts/scheduled/README.md) opens an issue when the index has moved by more than the threshold, or when a source is over 13 months old. Then:

1. Add the new quarter to `escalation.json` and set `applied_quarter`.
2. If a source has a new edition, update its rows in `rates.csv` and `sources.csv`.
3. Run the tests, then rerun the studies that use the changed rates.
