# Development Scripts

Helper scripts used while building AIYO. They are not part of the published
packages and are not installed as commands.

| Script | Purpose |
| --- | --- |
| `sync_financial_model_inputs.py` | Read a financial model workbook and write `design_parameters.json` for the G2 massing preview and the G3 financial model. |
| `repoint_terminology_links.py` | Rewrite links left behind by the removed terminology index so they point at the registry that owns the term. |

## sync_financial_model_inputs.py

```bash
uv run --all-packages python scripts/dev/sync_financial_model_inputs.py \
    packages/All_Countries_Shared/templates/financial_models/Apartments_BuildToSell_Feasibility_CashFlow_Model.xlsx \
    --output local_workspace/<case>/output/01_parameters/design_parameters.json
```

Where the parameters come from, in order of preference:

1. The `Inputs` sheet of the workbook, with columns `parameter_key | value | unit | description`.
2. The `.inputs.csv` sidecar next to the workbook, with the same columns as CSV.

The shared templates are never rewritten by this script. A workbook round trip
through `openpyxl` drops embedded drawings, so the templates keep their
original bytes and their default parameter set lives in the sidecar. When a
maintainer adds an `Inputs` sheet to a workbook in Excel, that sheet wins.

Run `--list-keys` to print every parameter key the script understands.

## repoint_terminology_links.py

```bash
python3 scripts/dev/repoint_terminology_links.py           # dry run
python3 scripts/dev/repoint_terminology_links.py --apply   # write
```

The script reads the registries under `terminology/` to learn which file owns
each anchor, then rewrites the three broken forms left by the removed index: a
folder plus an anchor, the current directory plus an anchor, and a
`TECHNICAL_TERMS.md` target. Only the path changes; the fragment is never
rewritten, so a migrated link can be reviewed by comparing the path alone.
Links to a note file inside the old folder are left alone, and the script
refuses to write when an anchor has no owner.
