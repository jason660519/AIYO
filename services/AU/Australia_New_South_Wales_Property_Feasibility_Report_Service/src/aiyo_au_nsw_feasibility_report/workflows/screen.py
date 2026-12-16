"""End-to-end NSW G0-G1 live public data screening pipeline.

Resolves an NSW address to cadastral parcel(s), intersects live NSW Planning
Portal EPI layers with pure-Python GIS overlap classification, applies honest
G1 screening rules, and optionally emits the Stage 1 report bundle.

All outputs are explicitly marked as unverified public data
(`synthetic: false`, `verification: 'not_verified'`, `release_ready: false`).
Never substitutes for a section 10.7 certificate or a planner's advice.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict
from datetime import date, datetime, timezone
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import sys

from aiyo_au_nsw_feasibility_report.reports.domain import assemble, validate
from aiyo_au_nsw_shared.functions.land_use import (
    LandUse, LandUseTables, RESIDENTIAL_USES, ZoneTable, land_use,
)
from aiyo_all_countries_shared.evidence.domain import (
    ControlAssessment,
    ControlStatus,
    EvidenceStatus,
    ScreeningResult,
)
from aiyo_all_countries_shared.evidence.engine import screen, summarise

from aiyo_au_nsw_shared.functions.adapter import NswAtlas
from aiyo_au_nsw_shared.functions.casepack import VERSION, casepack_from_dict
from aiyo_au_nsw_shared.functions.public_data import (
    FLOOD_COVERAGE_METRES,
    SCREENING_LAYERS,
    SOURCES,
    PublicData,
    validate_address_query,
)
from aiyo_au_nsw_shared.councils.penrith_city_council_shared.flood_references import (
    FLOOD_REFERENCES,
)
from aiyo_au_nsw_shared.councils.penrith_city_council_shared.land_use_table import PenrithLandUseTables
from aiyo_au_nsw_shared.functions.spatial import classify_layer_overlaps, polygon_overlap

LAYER_SPEC: dict[str, tuple[str, bool, str, str]] = {
    'zone': ('zoning', True, 'NSW-ZONE', 'Land Zoning Map'),
    'height': ('height', True, 'NSW-HOB', 'Height of Buildings Map'),
    'fsr': ('fsr', True, 'NSW-FSR', 'Floor Space Ratio Map'),
    'heritage': ('heritage', True, 'NSW-HERITAGE', 'Heritage Map'),
    'flood': ('flood', True, 'NSW-FLOOD', 'Flood Planning Map'),
}

S107_ABSENT_NOTE = (
    'Not mapped on NSW EPI layer; s10.7 certificate still required before commercial use'
)
FLOOD_ABSENT_NOTE = (
    'Not mapped on NSW statewide EPI Flood Planning layer (non-exhaustive across LGAs; '
    'council flood study and s10.7 certificate mandatory — not confirmed flood-free)'
)
FLOOD_UNCOVERED_NOTE = (
    'NSW EPI Flood Planning layer has no mapping under this LEP within '
    f'{FLOOD_COVERAGE_METRES / 1000:g} km of the parcel, so a miss is not evidence; '
    'council flood study and s10.7 certificate required'
)
HEIGHT_ADDITIONAL_ID = 'NSW-HOB-ADD'
LAND_USE_ID = 'NSW-LEP-LUT'
SEPP_ID = 'NSW-SEPP'
STATE_HERITAGE_ID = 'NSW-SHR'


def _clean_text(value: object) -> str:
    if value is None:
        return ''
    return ' '.join(str(value).strip().split())


def _validate_iso_date(raw: str) -> str:
    if not isinstance(raw, str):
        raise ValueError('Expected YYYY-MM-DD date in as_of')
    try:
        parsed = date.fromisoformat(raw).isoformat()
    except ValueError as exc:
        raise ValueError(f'Expected YYYY-MM-DD date in as_of: {raw!r}') from exc
    if parsed != raw:
        raise ValueError(f'Expected YYYY-MM-DD date in as_of: {raw!r}')
    return raw


def _format_effective_date(attrs: dict | None, fallback: str = 'not_stated') -> str:
    if not isinstance(attrs, dict):
        return fallback
    for key in ('CURRENCY_DATE', 'COMMENCED_DATE'):
        raw = attrs.get(key)
        if raw is None:
            continue
        if isinstance(raw, (int, float)) and not isinstance(raw, bool) and math.isfinite(raw):
            try:
                return datetime.fromtimestamp(raw / 1000.0, tz=timezone.utc).date().isoformat()
            except (OSError, OverflowError, ValueError):
                continue
        if isinstance(raw, str):
            text = raw.strip()
            if len(text) >= 10:
                try:
                    return date.fromisoformat(text[:10]).isoformat()
                except ValueError:
                    continue
    return fallback


def _provenance(*, strata: bool = False, extra_note: str = '') -> dict:
    notes = [
        'Unverified NSW Spatial Services and NSW Planning Portal public map layers; '
        'screening only, not a planning approval or s10.7 certificate.'
    ]
    if strata:
        notes.append(
            'Strata or stratum title detected on cadastre; collective owners-corporation '
            'consent may apply.'
        )
    if extra_note:
        notes.append(extra_note)
    return {
        'data_source': 'NSW Spatial Services & NSW Planning Portal ArcGIS REST',
        'verification': 'not_verified',
        'release_ready': False,
        'note': ' '.join(notes),
    }


def _is_strata_lot(attrs: dict) -> bool:
    planlabel = _clean_text(attrs.get('planlabel')).upper()
    lotid = _clean_text(attrs.get('lotidstring')).upper()
    hasstratum = attrs.get('hasstratum')
    # NSW Spatial WS1_DmC_Boolean coded domain: 0=Undefined, 1=False, 2=True.
    return (
        planlabel.startswith('SP')
        or '/SP' in lotid
        or hasstratum == 2
        or hasstratum is True
    )


def _extract_layer_value(layer: str, attrs: dict) -> str:
    if layer == 'zone':
        label = _clean_text(attrs.get('LABEL'))
        purpose = _clean_text(attrs.get('PURPOSE'))
        if label and purpose:
            if purpose.casefold().startswith(label.casefold()):
                return purpose
            if purpose.casefold() in label.casefold():
                return label
            return f'{label} {purpose}'
        return label or purpose or 'Mapped (unlabelled)'

    if layer == 'height':
        max_bh = _clean_text(attrs.get('MAX_B_H'))
        units = _clean_text(attrs.get('UNITS'))
        max_m = attrs.get('MAX_B_H_M')
        max_rl = attrs.get('MAX_B_H_RL')
        if max_bh:
            if units and units.casefold() not in max_bh.casefold():
                return f'{max_bh} {units}'
            return max_bh
        if max_m is not None and _clean_text(max_m):
            return f'{_clean_text(max_m)} m'
        if max_rl is not None and _clean_text(max_rl):
            return f'RL {_clean_text(max_rl)}'
        return 'Mapped (unlabelled)'

    if layer == 'fsr':
        label = _clean_text(attrs.get('LABEL'))
        fsr = attrs.get('FSR')
        if fsr is not None and _clean_text(fsr):
            text = _clean_text(fsr)
            ratio_text = text if ':' in text else f'{text}:1'
            if label and label.casefold() not in (text.casefold(), ratio_text.casefold()):
                return f'{ratio_text} (map code {label})'
            return ratio_text
        if label:
            return label
        return 'Mapped (unlabelled)'

    if layer == 'heritage':
        lay_class = _clean_text(attrs.get('LAY_CLASS'))
        h_id = _clean_text(attrs.get('H_ID'))
        h_name = _clean_text(attrs.get('H_NAME'))
        sig = _clean_text(attrs.get('SIG'))
        head = ' '.join(p for p in (lay_class, h_id) if p)
        tail = f'{h_name} ({sig})' if (h_name and sig) else (h_name or sig)
        combined = ': '.join(p for p in (head, tail) if p)
        return combined or 'Mapped heritage overlay'

    if layer == 'flood':
        lay_class = _clean_text(attrs.get('LAY_CLASS'))
        comment = _clean_text(attrs.get('COMMENT'))
        if lay_class and comment and comment.casefold() != lay_class.casefold():
            return f'{lay_class} ({comment})'
        return lay_class or comment or 'Flood Planning Area'

    return 'Mapped'


def _format_touches(layer: str, touches: list[dict]) -> str:
    parts = []
    for row in touches:
        value = _extract_layer_value(layer, row)
        ratio = row.get('overlap', {}).get('coverage_ratio')
        if isinstance(ratio, (int, float)):
            parts.append(f'{value} ({ratio * 100:.2f}%)')
        else:
            parts.append(value)
    return ', '.join(parts)


def _jurisdiction_code(layer_results: dict[str, dict]) -> tuple[str, str]:
    for layer in SCREENING_LAYERS:
        features = layer_results.get(layer, {}).get('features') or []
        for row in features:
            lga = _clean_text(row.get('LGA_NAME'))
            if lga:
                slug = re.sub(r'[^A-Z0-9]+', '-', lga.upper()).strip('-')
                if slug:
                    return f'NSW-{slug}', f'NSW LGA: {lga}'
    return 'NSW', 'NSW Planning Portal public layers'


def _select_address_candidate(features: list[dict], cleaned_query: str) -> tuple[str, dict | None, list[dict]]:
    grouped: dict[str, dict] = {}
    for feature in features:
        attrs = feature.get('attributes') or {}
        geom = feature.get('geometry') or {}
        address = _clean_text(attrs.get('address'))
        x, y = geom.get('x'), geom.get('y')
        if (not address or isinstance(x, bool) or isinstance(y, bool)
                or not isinstance(x, (int, float)) or not isinstance(y, (int, float))
                or not (math.isfinite(x) and math.isfinite(y))):
            continue
        norm = address.upper()
        if norm not in grouped:
            grouped[norm] = {
                'address': address,
                'housenumber': attrs.get('housenumber'),
                'gurasid': attrs.get('gurasid'),
                'lastupdate': attrs.get('lastupdate'),
                'lon': float(x),
                'lat': float(y),
            }

    candidates = [grouped[k] for k in sorted(grouped)]
    if not candidates:
        return 'not_found', None, []
    if len(candidates) == 1:
        return 'matched', candidates[0], candidates
    if cleaned_query in grouped:
        return 'matched', grouped[cleaned_query], candidates
    return 'confirmation_required', None, candidates


def _select_primary_rings(lot_features: list[dict]) -> list | None:
    best_rings = None
    best_area = -1.0
    for feature in lot_features:
        geom = feature.get('geometry')
        rings = geom.get('rings') if isinstance(geom, dict) else None
        if not rings:
            continue
        metrics = polygon_overlap(rings, rings)
        area = metrics['parcel_area_m2'] if metrics else 0.0
        if best_rings is None or area > best_area:
            best_rings = rings
            best_area = area
    return best_rings


def _make_source_entry(layer: str, source_id: str, default_clause: str, as_of: str, row: dict | None = None) -> dict:
    title = _clean_text(row.get('EPI_NAME')) if row else ''
    clause = _clean_text(row.get('LEGIS_REF_CLAUSE')) if (row and layer in ('heritage', 'height_additional')) else ''
    return {
        'source_id': source_id,
        'title': title or f'NSW Planning Portal {layer} layer',
        'clause': clause or default_clause,
        'effective_date': _format_effective_date(row),
        'retrieved_at': as_of,
        'url': SOURCES[layer].endpoint,
    }


def _flood_coverage(client: PublicData, rings: list, zone_result: dict) -> dict:
    """Decide whether a flood layer miss is evidence for this parcel."""
    instruments = {
        _clean_text(row.get('EPI_NAME')).casefold() for row in zone_result.get('features') or []
        if row.get('overlap', {}).get('relation') != 'boundary_touch'
    } - {''}
    try:
        nearby = client.flood_mapping_nearby(rings)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return {'status': 'unavailable', 'error': type(exc).__name__, 'instruments': None}
    covered = any(_clean_text(name).casefold() in instruments for name in nearby)
    return {'status': 'covered' if covered else 'not_covered', 'instruments': nearby}


def _supplementary_layer(client: PublicData, layer: str, rings: list) -> dict:
    try:
        raw = client.intersect(layer, rings, include_geometry=True)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return {'status': 'unavailable', 'error': type(exc).__name__, 'features': None}
    status, rows = classify_layer_overlaps(rings, raw)
    return {'status': status, 'features': rows}


def _apply_additional_height(
    additional: dict, control: dict, as_of: str, base_note: str,
) -> tuple[dict | None, str]:
    """Stop a height reading from passing when a further clause also sets the limit."""
    rows = [r for r in additional.get('features') or []
            if r.get('overlap', {}).get('relation') != 'boundary_touch']
    if additional['status'] == 'unavailable':
        status = EvidenceStatus.SOURCE_ERROR.value
        note = f'additional height controls query failed ({additional["error"]})'
    elif rows:
        status = EvidenceStatus.UNKNOWN.value
        areas = []
        for row in rows:
            parts = [_clean_text(row.get('LABEL')) or 'unlabelled area',
                     _clean_text(row.get('LEGIS_REF_CLAUSE')), _clean_text(row.get('LEGIS_REF_VALUE'))]
            if _clean_text(row.get('MAX_B_H_M')):
                parts.append(f'{_clean_text(row["MAX_B_H_M"])} m')
            if _clean_text(row.get('MAX_B_H_RL')):
                parts.append(f'RL {_clean_text(row["MAX_B_H_RL"])}')
            areas.append(', '.join(p for p in parts if p))
        note = ('additional height control applies: ' + '; '.join(dict.fromkeys(areas))
                + '; the operative limit must be read from the LEP clause')
    else:
        return None, base_note

    confirmed = {f['value'] for f in control['findings']
                 if f['status'] == EvidenceStatus.CONFIRMED.value}
    finding = {'source_id': HEIGHT_ADDITIONAL_ID, 'status': status, 'value': '', 'detail': note}
    if len(confirmed) > 1:
        control['findings'].append(finding)
        note = f'{base_note}; {note}' if base_note else note
    else:
        failed = any(f['status'] == EvidenceStatus.SOURCE_ERROR.value for f in control['findings'])
        base = ', '.join(sorted(confirmed)) or ('not retrieved' if failed else 'none')
        note = f'{note}; base map height: {base}'
        finding['detail'] = note
        control['findings'] = [finding] + [
            f for f in control['findings'] if f['status'] == EvidenceStatus.SOURCE_ERROR.value]
    source = _make_source_entry('height_additional', HEIGHT_ADDITIONAL_ID,
                                'Height of Buildings Map, additional controls', as_of,
                                rows[0] if rows else None)
    return source, note


def _is_conservation_area(row: dict) -> bool:
    return 'conservation area' in _clean_text(row.get('LAY_CLASS')).casefold()


def _apply_state_heritage(
    register: dict, rows: list[dict], control: dict, as_of: str, base_note: str,
) -> tuple[dict | None, str]:
    """Add the State Heritage Register check and lead with any listing on the lot."""
    def on_lot(row):
        return row.get('overlap', {}).get('relation') != 'boundary_touch'

    def label(row):
        name = _clean_text(row.get('ITEMNAME')) or 'unnamed item'
        number = _clean_text(row.get('LISTINGNO'))
        return f'State Heritage Register{" " + number if number else ""}: {name}'

    found = register.get('features') or []
    listed = list(dict.fromkeys(label(r) for r in found if on_lot(r)))
    touches = list(dict.fromkeys(label(r) for r in found if not on_lot(r)))
    notes = []
    if listed:
        notes.append('CRITICAL LIMIT: State Heritage Register listing on the lot; '
                     'Heritage Act 1977 approval may be required')
    elif any(on_lot(r) and not _is_conservation_area(r) for r in rows):
        notes.append('CRITICAL LIMIT: listed heritage item on the lot')
    if base_note:
        notes.append(base_note)
    if touches:
        notes.append('boundary_touch (<1%) preserved: ' + ', '.join(touches))

    source = _make_source_entry('state_heritage', STATE_HERITAGE_ID,
                                'State Heritage Register Curtilage', as_of)
    if register['status'] == 'unavailable':
        known = '; '.join(f['value'] for f in control['findings'] if f['value'])
        notes.append(f'State Heritage Register query failed ({register["error"]})')
        if known:
            notes.append(f'EPI heritage: {known}')
        control['findings'] = [{
            'source_id': STATE_HERITAGE_ID, 'status': EvidenceStatus.SOURCE_ERROR.value,
            'value': '', 'detail': '; '.join(notes),
        }]
    elif any(f['status'] == EvidenceStatus.SOURCE_ERROR.value for f in control['findings']):
        # A register result must not turn a failed EPI query into a confirmed control.
        notes.extend(listed)
    else:
        if listed:
            # Both layers describe one cumulative protection, so they share a value.
            value = ' + '.join(listed + [f['value'] for f in control['findings'] if f['value']])
            for finding in control['findings']:
                finding.update(status=EvidenceStatus.CONFIRMED.value, value=value)
            control['findings'].append({
                'source_id': STATE_HERITAGE_ID, 'status': EvidenceStatus.CONFIRMED.value,
                'value': value, 'detail': notes[0],
            })
        else:
            control['findings'].append({
                'source_id': STATE_HERITAGE_ID, 'status': EvidenceStatus.CONFIRMED_ABSENT.value,
                'value': '', 'detail': 'No State Heritage Register curtilage on the lot',
            })
    return source, '; '.join(notes)


def _build_layer_controls(
    layer_results: dict[str, dict],
    as_of: str,
) -> tuple[list[dict], list[dict], dict[str, str]]:
    sources_list: list[dict] = []
    controls_list: list[dict] = []
    detail_notes: dict[str, str] = {}

    for layer in SCREENING_LAYERS:
        control_name, critical, base_source_id, default_clause = LAYER_SPEC[layer]
        entry = layer_results[layer]
        status = entry['status']
        rows = entry.get('features') or []

        if status == 'unavailable':
            sources_list.append(_make_source_entry(layer, base_source_id, default_clause, as_of))
            reason = entry.get('error') or 'SourceError'
            controls_list.append({
                'name': control_name,
                'critical': critical,
                'findings': [{
                    'source_id': base_source_id,
                    'status': EvidenceStatus.SOURCE_ERROR.value,
                    'value': '',
                    'detail': f'Public source query failed ({reason})',
                }],
            })
            detail_notes[control_name] = f'public source query failed: {reason}'
            continue

        coverage = entry.get('coverage')
        if status == 'no_result' and coverage and coverage['status'] != 'covered':
            failed = coverage['status'] == 'unavailable'
            note = (f'flood map coverage query failed ({coverage["error"]})' if failed
                    else FLOOD_UNCOVERED_NOTE)
            sources_list.append(_make_source_entry(layer, base_source_id, default_clause, as_of))
            controls_list.append({
                'name': control_name,
                'critical': critical,
                'findings': [{
                    'source_id': base_source_id,
                    'status': (EvidenceStatus.SOURCE_ERROR if failed else EvidenceStatus.UNKNOWN).value,
                    'value': '',
                    'detail': note,
                }],
            })
            detail_notes[control_name] = note
            continue

        if status == 'no_result':
            sources_list.append(_make_source_entry(layer, base_source_id, default_clause, as_of))
            if layer == 'zone':
                controls_list.append({
                    'name': control_name,
                    'critical': critical,
                    'findings': [{
                        'source_id': base_source_id,
                        'status': EvidenceStatus.UNKNOWN.value,
                        'value': '',
                        'detail': 'No zoning polygon returned for parcel',
                    }],
                })
                detail_notes[control_name] = 'no zoning polygon returned for parcel'
            else:
                absent_note = FLOOD_ABSENT_NOTE if layer == 'flood' else S107_ABSENT_NOTE
                controls_list.append({
                    'name': control_name,
                    'critical': critical,
                    'findings': [{
                        'source_id': base_source_id,
                        'status': EvidenceStatus.CONFIRMED_ABSENT.value,
                        'value': '',
                        'detail': absent_note,
                    }],
                })
                detail_notes[control_name] = absent_note
            continue

        if status == 'boundary_touch_only':
            touch_note = f'boundary_touch (<1%): {_format_touches(layer, rows)}'
            sources_list.append(_make_source_entry(layer, base_source_id, default_clause, as_of, rows[0]))
            if layer == 'zone':
                controls_list.append({
                    'name': control_name,
                    'critical': critical,
                    'findings': [{
                        'source_id': base_source_id,
                        'status': EvidenceStatus.UNKNOWN.value,
                        'value': '',
                        'detail': f'No material zone coverage; {touch_note}',
                    }],
                })
                detail_notes[control_name] = f'no material zone coverage; {touch_note}'
            else:
                note = f'{S107_ABSENT_NOTE}; {touch_note}'
                controls_list.append({
                    'name': control_name,
                    'critical': critical,
                    'findings': [{
                        'source_id': base_source_id,
                        'status': EvidenceStatus.CONFIRMED_ABSENT.value,
                        'value': '',
                        'detail': note,
                    }],
                })
                detail_notes[control_name] = note
            continue

        if status in ('candidate', 'candidate_with_boundary_touch'):
            if status == 'candidate_with_boundary_touch':
                material = [r for r in rows if r.get('overlap', {}).get('relation') != 'boundary_touch']
                touches = [r for r in rows if r.get('overlap', {}).get('relation') == 'boundary_touch']
            else:
                material = list(rows)
                touches = []
            row = material[0]
            value = _extract_layer_value(layer, row)
            sources_list.append(_make_source_entry(layer, base_source_id, default_clause, as_of, row))
            parts = []
            ratio = row.get('overlap', {}).get('coverage_ratio')
            if isinstance(ratio, (int, float)):
                parts.append(f'coverage {ratio * 100:.1f}%')
            if touches:
                parts.append(f'boundary_touch (<1%) preserved: {_format_touches(layer, touches)}')
            detail = '; '.join(parts)
            controls_list.append({
                'name': control_name,
                'critical': critical,
                'findings': [{
                    'source_id': base_source_id,
                    'status': EvidenceStatus.CONFIRMED.value,
                    'value': value,
                    'detail': detail,
                }],
            })
            if detail:
                detail_notes[control_name] = detail
            continue

        # split_control or multiple
        if status == 'split_control':
            material = [r for r in rows if r.get('overlap', {}).get('relation') != 'boundary_touch']
            touches = [r for r in rows if r.get('overlap', {}).get('relation') == 'boundary_touch']
        else:
            material = list(rows)
            touches = []

        material.sort(
            key=lambda r: (
                layer == 'heritage' and _is_conservation_area(r),
                -(r.get('overlap', {}).get('coverage_ratio') or 0.0),
                _extract_layer_value(layer, r),
            )
        )
        # Heritage overlays (e.g. Conservation Area + individually listed Item) are
        # cumulative protections rather than contradictory numeric limits.
        if layer == 'heritage':
            unique_values = list(dict.fromkeys(_extract_layer_value(layer, r) for r in material))
            combined_value = ' + '.join(unique_values)
            sources_list.append(_make_source_entry(layer, base_source_id, default_clause, as_of, material[0]))
            coverage_parts = []
            for r in material:
                ratio = r.get('overlap', {}).get('coverage_ratio')
                if isinstance(ratio, (int, float)):
                    coverage_parts.append(f'{_extract_layer_value(layer, r)} {ratio * 100:.1f}%')
            parts = [f'cumulative heritage overlays ({len(unique_values)}): ' + '; '.join(coverage_parts)] if coverage_parts else [f'cumulative heritage overlays ({len(unique_values)})']
            if touches:
                parts.append(f'boundary_touch (<1%) preserved: {_format_touches(layer, touches)}')
            detail = '; '.join(parts)
            controls_list.append({
                'name': control_name,
                'critical': critical,
                'findings': [{
                    'source_id': base_source_id,
                    'status': EvidenceStatus.CONFIRMED.value,
                    'value': combined_value,
                    'detail': detail,
                }],
            })
            detail_notes[control_name] = detail
            continue

        findings = []
        coverage_parts = []
        for idx, row in enumerate(material, start=1):
            source_id = f'{base_source_id}-{idx}'
            value = _extract_layer_value(layer, row)
            sources_list.append(_make_source_entry(layer, source_id, default_clause, as_of, row))
            ratio = row.get('overlap', {}).get('coverage_ratio')
            row_detail = f'coverage {ratio * 100:.1f}%' if isinstance(ratio, (int, float)) else 'overlap unmeasured'
            if isinstance(ratio, (int, float)):
                coverage_parts.append(f'{value} {ratio * 100:.1f}%')
            findings.append({
                'source_id': source_id,
                'status': EvidenceStatus.CONFIRMED.value,
                'value': value,
                'detail': row_detail,
            })
        controls_list.append({
            'name': control_name,
            'critical': critical,
            'findings': findings,
        })
        note_parts = []
        if coverage_parts:
            note_parts.append('split coverage: ' + ', '.join(coverage_parts))
        elif status == 'multiple':
            note_parts.append('multiple intersecting features without geometry')
        if touches:
            note_parts.append(f'boundary_touch (<1%) preserved: {_format_touches(layer, touches)}')
        if note_parts:
            detail_notes[control_name] = '; '.join(note_parts)

    additional = layer_results['height'].get('additional')
    if additional:
        control = next(c for c in controls_list if c['name'] == 'height')
        source, note = _apply_additional_height(
            additional, control, as_of, detail_notes.get('height', ''))
        if source:
            sources_list.append(source)
            detail_notes['height'] = note

    register = layer_results['heritage'].get('state_register')
    if register:
        control = next(c for c in controls_list if c['name'] == 'heritage')
        source, note = _apply_state_heritage(
            register, layer_results['heritage'].get('features') or [], control, as_of,
            detail_notes.get('heritage', ''))
        sources_list.append(source)
        detail_notes['heritage'] = note

    return sources_list, controls_list, detail_notes


def _disclose_flood_gap(jurisdiction: str, controls: list[dict], sources: list[dict],
                        as_of: str) -> frozenset[str]:
    """A flood map gap is disclosed in the report; a failed query still blocks delivery."""
    flood = next(c for c in controls if c['name'] == 'flood')
    if any(f['status'] != EvidenceStatus.UNKNOWN.value for f in flood['findings']):
        return frozenset()
    for source_id, title, effective, url in FLOOD_REFERENCES.get(jurisdiction, ()):
        sources.append({
            'source_id': source_id, 'title': title, 'clause': 'Reference only; not read',
            'effective_date': effective, 'retrieved_at': as_of, 'url': url,
        })
        flood['findings'].append({
            'source_id': source_id, 'status': EvidenceStatus.UNKNOWN.value,
            'value': '', 'detail': 'Reference only; not read by this screen',
        })
    return frozenset({'flood'})


def _zone_table(tables: LandUseTables, zone_result: dict, as_of: str) -> ZoneTable | None:
    """The table for the parcel's single zone; split or unattributed zoning gets none."""
    if zone_result.get('status') == 'boundary_touch_only':
        return None
    zones = {
        (_clean_text(row.get('EPI_NAME')), _clean_text(row.get('LABEL')))
        for row in zone_result.get('features') or []
        if row.get('overlap', {}).get('relation') != 'boundary_touch'
    }
    if len(zones) != 1:
        return None
    instrument, zone = zones.pop()
    return tables.zone_table(instrument, zone, as_of)


def _land_use_screen(table: ZoneTable, as_of: str) -> tuple[list[dict], list[dict], list[dict]]:
    """Sources, controls and one option per residential use for a known zone table."""
    label = f'Zone {table.zone}, {table.instrument}'
    verdicts = {use: land_use(table, use) for use in RESIDENTIAL_USES}
    permitted = [use for use in RESIDENTIAL_USES if verdicts[use] is LandUse.PERMITTED]
    prohibited = [use for use in RESIDENTIAL_USES if verdicts[use] is LandUse.PROHIBITED]
    sources = [{
        'source_id': LAND_USE_ID, 'title': table.instrument,
        'clause': f'cl 2.3 Land Use Table, Zone {table.zone}',
        'effective_date': table.version_date, 'retrieved_at': table.retrieved_on,
        'url': table.url,
    }]
    controls = [{
        'name': 'permissibility', 'critical': False,
        'findings': [{
            'source_id': LAND_USE_ID, 'status': EvidenceStatus.CONFIRMED.value,
            'value': f'{label}; permitted: {", ".join(permitted) or "none"}', 'detail': '',
        }],
    }]
    requires = [LAYER_SPEC[layer][0] for layer in SCREENING_LAYERS] + ['permissibility']
    options = [{
        'name': f'{use.capitalize()} (LEP permitted, Zone {table.zone})',
        'requires': requires,
        'basis': f'Permitted by the {label} Land Use Table. Lot size and local clauses not checked',
        'exclusion': '',
    } for use in permitted]
    if prohibited:
        sources.append({
            'source_id': SEPP_ID, 'title': 'SEPP and LEP Schedule 1 pathways (not checked)',
            'clause': 'LEP cl 2.5; State Environmental Planning Policy (Housing) 2021',
            'effective_date': as_of, 'retrieved_at': as_of,
            'url': 'https://legislation.nsw.gov.au',
        })
        controls.append({
            'name': 'sepp_pathways', 'critical': False,
            'findings': [{
                'source_id': SEPP_ID, 'status': EvidenceStatus.UNKNOWN.value, 'value': '',
                'detail': 'SEPP and Schedule 1 pathways not checked',
            }],
        })
        options += [{
            'name': f'{use.capitalize()} (LEP prohibited, Zone {table.zone})',
            'requires': ['zoning', 'permissibility', 'sepp_pathways'],
            'basis': (f'Prohibited by the {label} Land Use Table. A SEPP or Schedule 1 '
                      'may still allow it, so it is not excluded'),
            'exclusion': '',
        } for use in prohibited]
    return sources, controls, options


def _enrich_screening_result(
    base_result: ScreeningResult,
    detail_notes: dict[str, str],
) -> ScreeningResult:
    enriched_controls = []
    for ctrl in base_result.controls:
        note = detail_notes.get(ctrl.name)
        detail = f'{ctrl.detail} ({note})' if note else ctrl.detail
        enriched_controls.append(
            ControlAssessment(ctrl.name, ctrl.status, ctrl.critical, detail, ctrl.sources)
        )
    return ScreeningResult(
        jurisdiction=base_result.jurisdiction,
        purpose=base_result.purpose,
        parcel_ids=base_result.parcel_ids,
        as_of=base_result.as_of,
        controls=tuple(enriched_controls),
        options=base_result.options,
        delivery_blocked=base_result.delivery_blocked,
        block_reasons=base_result.block_reasons,
    )


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def screen_address(
    client: PublicData,
    query: str,
    *,
    as_of: str,
    purpose: str = 'Housing',
    out_dir: Path | None = None,
    land_use_tables: LandUseTables = PenrithLandUseTables(),
) -> dict:
    """Run G0 address resolution, cadastre lookup, 5-layer GIS overlap, and G1 screening."""
    cleaned_query = validate_address_query(query)
    as_of = _validate_iso_date(as_of)
    purpose_clean = _clean_text(purpose)
    if not purpose_clean:
        raise ValueError('Purpose must be a non-empty string')

    out_path = Path(out_dir) if out_dir is not None else None
    event_start = len(client.events)

    def _finish_early(status: str, reason: str, *, candidates: list[dict] | None = None,
                      matched_address: dict | None = None) -> dict:
        events = list(client.events[event_start:])
        observations = {
            'query': query,
            'cleaned_query': cleaned_query,
            'as_of': as_of,
            'purpose': purpose_clean,
            'status': status,
            'address_match': matched_address,
            'candidates': candidates if candidates is not None else [],
            'requests': events,
            'sources': {k: asdict(v) for k, v in SOURCES.items()},
        }
        payload = {
            'version': 'g1.v1',
            'synthetic': False,
            'status': status,
            'query': query,
            'purpose': purpose_clean,
            'as_of': as_of,
            'address': matched_address['address'] if matched_address else None,
            'candidates': candidates if candidates is not None else [],
            'parcel_ids': [],
            'strata': False,
            'strata_parcels': [],
            'delivery_blocked': True,
            'block_reasons': [reason],
            'provenance': _provenance(),
            'observations': observations,
            'report': None,
        }
        if out_path is not None:
            out_path.mkdir(parents=True, exist_ok=True)
            _write_json(out_path / 'observations.json', observations)
        return payload

    # Step 1 (G0): Geocode NSW address candidates
    try:
        raw_addresses = client.address_candidates(cleaned_query)
    except (OSError, ValueError) as exc:
        return _finish_early('source_unavailable', f'Address geocoder unavailable: {type(exc).__name__}')

    match_status, matched, candidates = _select_address_candidate(raw_addresses, cleaned_query)
    if match_status == 'not_found':
        return _finish_early('not_found', 'Address not found in NSW Geocoded Addressing Theme', candidates=[])
    if match_status == 'confirmation_required':
        return _finish_early(
            'confirmation_required',
            f'Multiple distinct NSW addresses matched ({len(candidates)}); explicit selection required',
            candidates=candidates,
        )

    assert matched is not None
    canonical_address = matched['address']

    # Step 2 (Cadastre): Resolve lot(s) at point and flag strata/stratum
    try:
        lot_features = client.lots_at_point(matched['lon'], matched['lat'])
    except (OSError, ValueError) as exc:
        return _finish_early(
            'source_unavailable',
            f'Cadastre lookup unavailable: {type(exc).__name__}',
            candidates=candidates,
            matched_address=matched,
        )

    if not lot_features:
        return _finish_early(
            'not_found',
            'No cadastral parcel found at geocoded point',
            candidates=candidates,
            matched_address=matched,
        )

    parcel_ids = sorted({
        _clean_text((f.get('attributes') or {}).get('lotidstring'))
        for f in lot_features
        if _clean_text((f.get('attributes') or {}).get('lotidstring'))
    })
    if not parcel_ids:
        return _finish_early(
            'not_found',
            'Cadastral features lacked lotidstring identifiers',
            candidates=candidates,
            matched_address=matched,
        )

    strata_parcels = sorted({
        _clean_text((f.get('attributes') or {}).get('lotidstring'))
        for f in lot_features
        if _is_strata_lot(f.get('attributes') or {}) and _clean_text((f.get('attributes') or {}).get('lotidstring'))
    })
    strata = bool(strata_parcels) or any(_is_strata_lot(f.get('attributes') or {}) for f in lot_features)

    primary_rings = _select_primary_rings(lot_features)
    if not primary_rings:
        return _finish_early(
            'not_found',
            'Cadastral parcel returned no polygon geometry',
            candidates=candidates,
            matched_address=matched,
        )

    # Step 3 (Layers + GIS overlap)
    layer_results: dict[str, dict] = {}
    for layer in SCREENING_LAYERS:
        try:
            raw_features = client.intersect(layer, primary_rings, include_geometry=True)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            layer_results[layer] = {
                'status': 'unavailable',
                'error': type(exc).__name__,
                'features': None,
            }
            continue
        overlap_status, annotated = classify_layer_overlaps(primary_rings, raw_features)
        layer_results[layer] = {
            'status': overlap_status,
            'features': annotated,
        }
    layer_results['height']['additional'] = _supplementary_layer(
        client, 'height_additional', primary_rings)
    layer_results['heritage']['state_register'] = _supplementary_layer(
        client, 'state_heritage', primary_rings)
    if layer_results['flood']['status'] == 'no_result':
        layer_results['flood']['coverage'] = _flood_coverage(
            client, primary_rings, layer_results['zone'])

    # Step 4 (Honest G1 screening via CasePack + NswAtlas + aiyo_all_countries_shared.evidence.engine)
    jurisdiction_code, jurisdiction_reason = _jurisdiction_code(layer_results)
    sources_list, controls_list, detail_notes = _build_layer_controls(layer_results, as_of)
    provenance = _provenance(strata=strata)

    options_list = [{
        'name': f'{purpose_clean} development pathway (initial EPI screen)',
        'requires': [LAYER_SPEC[layer][0] for layer in SCREENING_LAYERS],
        'basis': (
            'Initial NSW EPI public layer screen; subject to LEP permissibility, '
            's10.7 certificate verification and detailed planning assessment'
        ),
        'exclusion': '',
    }]

    table = _zone_table(land_use_tables, layer_results['zone'], as_of)
    if table and purpose_clean.casefold() == 'housing':
        lep_sources, lep_controls, options_list = _land_use_screen(table, as_of)
        sources_list += lep_sources
        controls_list += lep_controls

    disclosed = _disclose_flood_gap(jurisdiction_code, controls_list, sources_list, as_of)

    casepack_dict = {
        'version': VERSION,
        'jurisdiction': {
            'code': jurisdiction_code,
            'supported': True,
            'reason': jurisdiction_reason,
        },
        'as_of': as_of,
        'address': {
            'canonical': canonical_address,
            'source': 'nsw-geocoded-addressing',
            'parcels': parcel_ids,
        },
        'provenance': provenance,
        'sources': sources_list,
        'controls': controls_list,
        'options': options_list,
    }
    pack = casepack_from_dict(casepack_dict)
    atlas = NswAtlas([pack])
    base_result = screen(atlas, pack.jurisdiction.code, tuple(parcel_ids), purpose_clean, as_of,
                         disclosed=disclosed)
    final_result = _enrich_screening_result(base_result, detail_notes)

    g1_result = {
        'version': 'g1.v1',
        'synthetic': False,
        'status': 'screened',
        'jurisdiction': final_result.jurisdiction,
        'purpose': final_result.purpose,
        'as_of': final_result.as_of,
        'parcel_ids': list(final_result.parcel_ids),
        'revision': final_result.revision,
        'delivery_blocked': final_result.delivery_blocked,
        'block_reasons': list(final_result.block_reasons),
        'controls': [
            {
                'name': c.name,
                'status': str(c.status),
                'critical': c.critical,
                'detail': c.detail,
                'sources': list(c.sources),
            }
            for c in final_result.controls
        ],
        'options': [
            {
                'name': o.name,
                'status': str(o.status),
                'basis': o.basis,
                'evidence': list(o.evidence),
                'missing': list(o.missing),
                'holding': list(o.holding),
            }
            for o in final_result.options
        ],
        'summary': summarise(final_result.options),
        'provenance': provenance,
    }

    events = list(client.events[event_start:])
    observations = {
        'query': query,
        'cleaned_query': cleaned_query,
        'as_of': as_of,
        'purpose': purpose_clean,
        'status': 'screened',
        'address_match': matched,
        'cadastre': {
            'parcel_ids': parcel_ids,
            'strata': strata,
            'strata_parcels': strata_parcels,
            'lots': [dict(f.get('attributes') or {}) for f in lot_features],
        },
        'layers': layer_results,
        'requests': events,
        'sources': {k: asdict(v) for k, v in SOURCES.items()},
    }

    # Step 5 (Optional Stage 1 Report bundle)
    report_manifest = None
    written_files: list[str] = []
    if out_path is not None:
        out_path.mkdir(parents=True, exist_ok=True)
        _write_json(out_path / 'screening.json', g1_result)
        _write_json(out_path / 'casepack.json', casepack_dict)
        _write_json(out_path / 'observations.json', observations)
        written_files.extend(['screening.json', 'casepack.json', 'observations.json'])

        if not g1_result['delivery_blocked']:
            bundle = assemble(g1_result, canonical_address, pack.sources)
            validate(bundle, g1_result)
            report_files = []
            for name, content in bundle.files.items():
                (out_path / name).write_bytes(content)
                written_files.append(name)
                report_files.append({
                    'name': name,
                    'bytes': len(content),
                    'sha256': sha256(content).hexdigest(),
                })
            report_manifest = {
                'version': 'g1.report.v1',
                'report_id': bundle.report_id,
                'revision': bundle.revision,
                'files': report_files,
            }

    return {
        **g1_result,
        'query': query,
        'address': canonical_address,
        'location': {'lon': matched['lon'], 'lat': matched['lat'], 'gurasid': matched['gurasid']},
        'strata': strata,
        'strata_parcels': strata_parcels,
        'layers': layer_results,
        'screening': g1_result,
        'casepack': casepack_dict,
        'observations': observations,
        'report': report_manifest,
        'files': written_files,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog='aiyo_au_nsw_feasibility_report.workflows.screen',
        description='Run NSW G0-G1 live public data screening for an address.',
    )
    parser.add_argument('address', help='NSW street address to resolve and screen')
    parser.add_argument('--out', required=True, type=Path, help='output directory')
    parser.add_argument('--as-of', default=date.today().isoformat(), help='ISO date YYYY-MM-DD')
    parser.add_argument('--cache', type=Path, default=None, help='HTTP cache directory')
    parser.add_argument('--purpose', default='Housing', help='screening purpose label')
    args = parser.parse_args(argv)

    cache_dir = args.cache if args.cache is not None else (args.out / 'cache')
    try:
        client = PublicData(cache_dir)
        result = screen_address(
            client,
            args.address,
            as_of=args.as_of,
            purpose=args.purpose,
            out_dir=args.out,
        )
    except ValueError as exc:
        print(f'Invalid screening request: {exc}', file=sys.stderr)
        return 2

    summary = {
        'status': result['status'],
        'synthetic': result['synthetic'],
        'as_of': result['as_of'],
        'address': result.get('address'),
        'jurisdiction': result.get('jurisdiction'),
        'parcel_ids': result.get('parcel_ids', []),
        'strata': result.get('strata', False),
        'delivery_blocked': result['delivery_blocked'],
        'block_reasons': result['block_reasons'],
        'report': result.get('report'),
        'files': result.get('files', []),
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
