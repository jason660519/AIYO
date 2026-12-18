"""Read the standard Inputs sheet of a financial workbook into design parameters.

The financial model templates under `templates/financial_models/ carry an
`Inputs` sheet with one row per parameter: `parameter_key | value | unit | description`.
This module reads that sheet and turns it into the parameter block that drives
the G2 massing preview, so the G2-G3 loop never depends on cell coordinates.

`openpyxl` is an optional dependency. It is imported inside the functions that
need it, so the rest of the package works without it.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

INPUTS_SHEET = 'Inputs'
HEADER_KEY = 'parameter_key'
HEADER_VALUE = 'value'
HEADER_UNIT = 'unit'
HEADER_DESCRIPTION = 'description'
HEADERS = (HEADER_KEY, HEADER_VALUE, HEADER_UNIT, HEADER_DESCRIPTION)

# Land and design parameters read by the G2 massing preview.
LAND_AND_DESIGN_KEYS = (
    'site_area_sqm',
    'fsr',
    'site_coverage_pct',
    'landscaping_pct',
    'storeys',
    'floor_height_m',
    'basement_levels',
    'parking_spaces',
    'dwellings',
)

# Financial assumptions read by the G3 financial model.
FINANCIAL_KEYS = (
    'design_fee_pct',
    'agent_fee_pct',
    'interest_rate_pct',
    'discount_rate_pct',
)

KNOWN_KEYS = LAND_AND_DESIGN_KEYS + FINANCIAL_KEYS

#: Default footprint aspect ratio (width : depth) used to derive a rectangular
#: parcel outline from `site_area_sqm`.
DEFAULT_ASPECT_RATIO = 4.0 / 3.0


class ExcelInputsError(ValueError):
    """Raised when an Inputs sheet is missing, malformed, or holds unknown keys."""


@dataclass(frozen=True)
class InputRow:
    key: str
    value: float | str
    unit: str
    description: str


def _load_workbook(path: Path):
    try:
        import openpyxl
    except ImportError as exc:  # pragma: no cover - depends on the environment
        raise ExcelInputsError(
            'Reading a workbook needs openpyxl. Install it with: uv pip install openpyxl'
        ) from exc
    return openpyxl.load_workbook(path, data_only=True)


import csv

SIDECAR_SUFFIX = '.inputs.csv'


def read_input_rows(path: str | Path) -> list[InputRow]:
    """Read every data row of the `Inputs` sheet, in sheet order."""
    path = Path(path)
    if not path.is_file():
        raise ExcelInputsError(f'workbook not found: {path}')
    workbook = _load_workbook(path)
    if INPUTS_SHEET not in workbook.sheetnames:
        raise ExcelInputsError(
            f'{path.name} has no {INPUTS_SHEET!r} sheet; expected columns '
            f'{" | ".join(HEADERS)}'
        )
    sheet = workbook[INPUTS_SHEET]
    rows: list[InputRow] = []
    header: list[str] = []
    for raw in sheet.iter_rows(values_only=True):
        values = ['' if v is None else str(v).strip() for v in raw]
        if not any(values):
            continue
        if not header:
            header = [v.lower() for v in values[:4]]
            if header[:4] != list(HEADERS):
                raise ExcelInputsError(
                    f'{path.name} {INPUTS_SHEET} sheet must start with '
                    f'{" | ".join(HEADERS)}; found {" | ".join(values[:4])}'
                )
            continue
        if len(values) < 2:
            continue
        key, raw_value = values[0], values[1]
        if not key:
            continue
        if key not in KNOWN_KEYS:
            raise ExcelInputsError(
                f'{path.name} {INPUTS_SHEET} sheet holds an unknown parameter key {key!r}; '
                f'known keys are: {", ".join(KNOWN_KEYS)}'
            )
        value: float | str
        if isinstance(raw_value, (int, float)) and not isinstance(raw_value, bool):
            value = float(raw_value)
        else:
            try:
                value = float(str(raw_value).replace(',', ''))
            except ValueError:
                value = str(raw_value)
        unit = values[2] if len(values) > 2 else ''
        description = values[3] if len(values) > 3 else ''
        rows.append(InputRow(key=key, value=value, unit=unit, description=description))
    if not rows:
        raise ExcelInputsError(f'{path.name} {INPUTS_SHEET} sheet holds no parameter rows')
    return rows


def read_inputs(path: str | Path) -> dict[str, float | str]:
    """Read the parameters of a workbook or sidecar into a `{key: value}` mapping."""
    path = Path(path)
    if path.suffix.lower() == '.csv':
        rows = read_csv_input_rows(path)
    else:
        rows, _ = read_parameters(path)
    return {row.key: row.value for row in rows}


def _number(inputs: dict[str, float | str], key: str, *, default: float | None = None) -> float:
    value = inputs.get(key, default)
    if value is None:
        raise ExcelInputsError(f'parameter {key!r} is required but missing')
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ExcelInputsError(f'parameter {key!r} must be a number, got {value!r}')
    return float(value)


def _footprint(site_area_sqm: float, aspect_ratio: float = DEFAULT_ASPECT_RATIO) -> tuple[float, float]:
    """Derive a rectangular parcel outline (west, south, east, north) from its area."""
    if site_area_sqm <= 0:
        raise ExcelInputsError('site_area_sqm must be greater than zero')
    width = (site_area_sqm * aspect_ratio) ** 0.5
    depth = site_area_sqm / width
    return 0.0, 0.0, width, depth


def design_parameters(
    inputs: dict[str, float | str],
    *,
    project_id: str,
    aspect_ratio: float = DEFAULT_ASPECT_RATIO,
) -> dict:
    """Turn a parameter mapping into the design parameters used by G2 and G3.

    The result is the parameter block of `design_parameters.json`: the site
    metrics, the envelope, and the per-floor outlines that the 3D massing
    preview consumes.
    """
    site_area_sqm = _number(inputs, 'site_area_sqm')
    fsr = _number(inputs, 'fsr')
    storeys = _number(inputs, 'storeys')
    floor_height_m = _number(inputs, 'floor_height_m')
    basement_levels = _number(inputs, 'basement_levels', default=0)
    coverage_pct = _number(inputs, 'site_coverage_pct', default=100.0)

    if storeys <= 0:
        raise ExcelInputsError('storeys must be greater than zero')
    if floor_height_m <= 0:
        raise ExcelInputsError('floor_height_m must be greater than zero')

    gfa_m2 = site_area_sqm * fsr
    footprint_area = site_area_sqm * coverage_pct / 100.0
    west, south, east, north = _footprint(footprint_area, aspect_ratio)
    outline = [[west, south], [east, south], [east, north], [west, north]]

    floors = []
    for level in range(int(storeys)):
        floors.append({
            'id': f'L{level + 1}',
            'outline_m': outline,
            'elevation_m': round(level * floor_height_m, 4),
            'height_m': floor_height_m,
        })

    parameters: dict = {
        'project_id': project_id,
        'levels': int(storeys),
        'floor_height_m': floor_height_m,
        'basement_levels': int(basement_levels),
        'height_m': round(storeys * floor_height_m, 4),
        'site_area_sqm': round(site_area_sqm, 4),
        'fsr': round(fsr, 6),
        'assumed_fsr': round(fsr, 6),
        'assumed_gfa_m2': round(gfa_m2, 2),
        'envelope_area_m2': round(footprint_area, 2),
        'parking_spaces': int(inputs.get('parking_spaces', 0) or 0),
        'dwellings': int(inputs.get('dwellings', 0) or 0),
        'floors': floors,
    }
    for key in FINANCIAL_KEYS:
        if key in inputs:
            parameters[key] = inputs[key]
    parameters['input_hash'] = input_hash(inputs)
    return parameters


def input_hash(inputs: dict[str, float | str]) -> str:
    """A stable digest of the parameter mapping, so a result can be traced."""
    payload = json.dumps(
        {key: inputs[key] for key in sorted(inputs)},
        sort_keys=True, separators=(',', ':'), allow_nan=False,
    )
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()


def write_design_parameters(parameters: dict, path: str | Path) -> Path:
    """Write the design parameters to `path` as JSON, creating parent folders."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(parameters, indent=2, sort_keys=False, allow_nan=False), encoding='utf-8')
    return path

def read_csv_input_rows(path: str | Path) -> list[InputRow]:
    """Read the parameter rows of a `.inputs.csv` sidecar.

    The sidecar is the text form of the same contract as the `Inputs` sheet:
    a header line `parameter_key,value,unit,description` followed by one row
    per parameter. It lets a template carry its default parameter set without
    the workbook itself being rewritten.
    """
    path = Path(path)
    if not path.is_file():
        raise ExcelInputsError(f'sidecar not found: {path}')
    rows: list[InputRow] = []
    with path.open(encoding='utf-8', newline='') as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if [h.strip().lower() for h in header[:4]] != list(HEADERS):
            raise ExcelInputsError(
                f'{path.name} must start with {", ".join(HEADERS)}; '
                f'found {", ".join(header or [])}'
            )
        for raw in reader:
            if not raw or not raw[0].strip():
                continue
            key = raw[0].strip()
            if key not in KNOWN_KEYS:
                raise ExcelInputsError(
                    f'{path.name} holds an unknown parameter key {key!r}; '
                    f'known keys are: {", ".join(KNOWN_KEYS)}'
                )
            raw_value = raw[1] if len(raw) > 1 else ''
            try:
                value: float | str = float(str(raw_value).replace(',', ''))
            except ValueError:
                value = str(raw_value).strip()
            unit = raw[2].strip() if len(raw) > 2 else ''
            description = raw[3].strip() if len(raw) > 3 else ''
            rows.append(InputRow(key=key, value=value, unit=unit, description=description))
    if not rows:
        raise ExcelInputsError(f'{path.name} holds no parameter rows')
    return rows


def sidecar_path(path: str | Path) -> Path:
    """The sidecar path that belongs to a workbook."""
    path = Path(path)
    return path.with_name(path.stem + SIDECAR_SUFFIX)


def has_inputs_sheet(path: str | Path) -> bool:
    """Whether the workbook carries an `Inputs` sheet.

    A workbook that cannot be opened, for example because `openpyxl` is not
    installed, is treated as carrying no sheet. The sidecar is then used, so
    reading a template never needs a spreadsheet library.
    """
    path = Path(path)
    if not path.is_file():
        return False
    try:
        workbook = _load_workbook(path)
    except ExcelInputsError:
        return False
    return INPUTS_SHEET in workbook.sheetnames


def read_parameters(path: str | Path) -> tuple[list[InputRow], str]:
    """Read the parameters of a workbook, and say where they came from.

    The `Inputs` sheet wins when the workbook carries one. Otherwise the
    sidecar next to the workbook is used. The source is returned so a report
    can state which one was read.
    """
    path = Path(path)
    if has_inputs_sheet(path):
        return read_input_rows(path), 'workbook'
    sidecar = sidecar_path(path)
    if sidecar.is_file():
        return read_csv_input_rows(sidecar), 'sidecar'
    raise ExcelInputsError(
        f'{path.name} has no {INPUTS_SHEET!r} sheet and no sidecar at {sidecar.name}'
    )
