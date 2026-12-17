# Development Scripts

Helper scripts used while building AIYO. They are not part of the published
packages and are not installed as commands.

| Script | Purpose |
| --- | --- |
| `sync_financial_model_inputs.py` | Read a financial model workbook and write `design_parameters.json` for the G2 massing preview and the G3 financial model. |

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
