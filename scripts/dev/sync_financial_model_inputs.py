#!/usr/bin/env python3
"""Turn a financial model workbook into design parameters.

Reads the `Inputs` sheet of the workbook, or the `.inputs.csv` sidecar next
to it when the workbook carries no sheet, and writes `design_parameters.json`.

    uv run --all-packages python scripts/dev/sync_financial_model_inputs.py \
        packages/All_Countries_Shared/templates/financial_models/Apartments_BuildToSell_Feasibility_CashFlow_Model.xlsx \
        --output local_workspace/<case>/output/01_parameters/design_parameters.json

`openpyxl` is only needed when the workbook carries an Inputs sheet.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'packages' / 'All_Countries_Shared' / 'src'))

from aiyo_all_countries_shared.financial import (  # noqa: E402
    KNOWN_KEYS,
    ExcelInputsError,
    design_parameters,
    read_parameters,
    write_design_parameters,
)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('workbook', help='path to the .xlsx financial model')
    parser.add_argument(
        '-o', '--output', default=None,
        help='path of the design parameters JSON to write (default: stdout)',
    )
    parser.add_argument(
        '--project-id', default=None,
        help='project identifier recorded in the output; defaults to the workbook stem',
    )
    parser.add_argument(
        '--list-keys', action='store_true',
        help='print the parameter keys this script understands and exit',
    )
    args = parser.parse_args(argv)

    if args.list_keys:
        for key in KNOWN_KEYS:
            print(key)
        return 0

    workbook = Path(args.workbook)
    try:
        rows, source = read_parameters(workbook)
        inputs = {row.key: row.value for row in rows}
        project_id = args.project_id or workbook.stem
        parameters = design_parameters(inputs, project_id=project_id)
    except ExcelInputsError as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 1

    if args.output:
        path = write_design_parameters(parameters, args.output)
        print(f'wrote {path} (parameters from {source})')
    else:
        print(json.dumps(parameters, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
