"""Read-only NSW public sources. Return observations, never verified controls."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from http.client import HTTPException
import json
import math
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from time import perf_counter, sleep
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class Source:
    endpoint: str
    publisher: str
    fields: str = ''
    ttl_seconds: int = 3600


PORTAL = 'NSW Planning Portal'
MAP = 'https://api.apps1.nsw.gov.au/planning/arcgis/V1/rest/services/ePlanning/Planning_Portal_Principal_Planning/MapServer'
HAZARD = 'https://api.apps1.nsw.gov.au/planning/arcgis/V1/rest/services/ePlanning/Planning_Portal_Hazard/MapServer'
CADASTRE = 'https://portal.spatial.nsw.gov.au/server/rest/services/NSW_Land_Parcel_Property_Theme/MapServer/8'
ADDRESS = 'https://portal.spatial.nsw.gov.au/server/rest/services/NSW_Geocoded_Addressing_Theme/MapServer/1'
DA = 'https://api.apps1.nsw.gov.au/eplanning/data/v0/OnlineDA'
SOURCES = {
    'applications': Source(DA, PORTAL),
    'address_point': Source(ADDRESS + '/query', 'NSW Spatial Services', 'address,housenumber,gurasid,lastupdate'),
    'lots': Source(CADASTRE + '/query', 'NSW Spatial Services', 'lotidstring,lastupdate'),
    'zone': Source(MAP + '/19/query', PORTAL, 'LABEL,PURPOSE'),
    'height': Source(MAP + '/14/query', PORTAL, 'MAX_B_H,UNITS,MAX_B_H_M,MAX_B_H_RL'),
    'fsr': Source(MAP + '/11/query', PORTAL, 'FSR,LABEL'),
    'heritage': Source(MAP + '/16/query', PORTAL, 'LAY_CLASS,H_ID,H_NAME,SIG,LEGIS_REF_CLAUSE'),
    'flood': Source(HAZARD + '/230/query', PORTAL, 'LAY_CLASS,COMMENT'),
    'height_additional': Source(MAP + '/13/query', PORTAL,
                                'LABEL,LEGIS_REF_CLAUSE,LEGIS_REF_VALUE,MAX_B_H_M,MAX_B_H_RL'),
    'state_heritage': Source(MAP + '/221/query', PORTAL, 'ITEMNAME,LISTING,LISTINGNO'),
    'flood_coverage': Source(HAZARD + '/230/query', PORTAL, 'EPI_NAME'),
}
LAYERS = ('zone', 'height', 'fsr')
SCREENING_LAYERS = ('zone', 'height', 'fsr', 'heritage', 'flood')
# Some LEPs publish flood maps for distant localities only, so a miss counts as
# evidence only when the same LEP has mapped flood land this close to the parcel.
FLOOD_COVERAGE_METRES = 2000
FETCH_ATTEMPTS = 5
LOT_POINT_FIELDS = 'lotidstring,planlabel,planlotarea,hasstratum,classsubtype,lastupdate'
LOT = re.compile(r'[A-Z0-9]+/[A-Z0-9]*/DP[0-9]+')
REFERENCE = re.compile(r'DA[0-9]{2}/[0-9]{4}')
ADDRESS_QUERY = re.compile(r'[A-Z0-9][A-Z0-9 /,-]*')


def validate_address_query(query: str) -> str:
    if not isinstance(query, str):
        raise ValueError('Address query must be a string')
    cleaned = ' '.join(query.strip().upper().split())
    if not cleaned or len(cleaned) > 200 or '--' in cleaned or not ADDRESS_QUERY.fullmatch(cleaned):
        raise ValueError('Invalid address query')
    return cleaned


def digest(data):
    return sha256(data).hexdigest()


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def fetch(request):
    for attempt in range(1, FETCH_ATTEMPTS + 1):
        try:
            with urlopen(request, timeout=20) as stream:
                data = stream.read(4_000_001)
            break
        except HTTPError:
            raise
        except (OSError, HTTPException):
            if attempt == FETCH_ATTEMPTS:
                raise
            sleep(0.5 * attempt)
    if len(data) > 4_000_000:
        raise ValueError('Response exceeds pilot limit')
    return data


class PublicData:
    def __init__(self, cache: Path, transport=fetch):
        self.cache = cache
        cache.mkdir(parents=True, exist_ok=True)
        self.transport = transport
        self.events = []

    def _read(self, name, params=None, headers=None):
        source = SOURCES[name]
        url = source.endpoint + ('?' + urlencode(params) if params else '')
        key = digest(encode([url, headers]))
        file = self.cache / (key + '.json')
        now = datetime.now(timezone.utc)
        started = perf_counter()
        event = dict(source=name, key=key, cached=False, bytes=0, requested_at=now.isoformat())
        self.events.append(event)
        try:
            previous = None
            if file.is_file():
                try:
                    record = json.loads(file.read_bytes())
                    age = (now - datetime.fromisoformat(record['at'])).total_seconds()
                    if record['key'] == key and digest(encode(record['data'])) == record['hash']:
                        previous = record['hash']
                    if previous and 0 <= age < source.ttl_seconds:
                        event.update(cached=True, retrieved_at=record['at'], sha256=record['hash'])
                        return record['data']
                except (ValueError, KeyError, TypeError):
                    pass
            try:
                raw = self.transport(Request(url, headers=headers or {}))
            except HTTPException as error:
                # IncompleteRead is not an OSError, so callers would miss it.
                raise ConnectionError(f'Connection dropped: {type(error).__name__}') from error
            event['bytes'] = len(raw)
            data = json.loads(raw)
            if not isinstance(data, dict) or 'error' in data or data.get('exceededTransferLimit'):
                raise ValueError('Failed or truncated public response')
            if name == 'applications':
                rows = data.get('Application')
                if not isinstance(rows, list) or data.get('TotalCount') != len(rows):
                    raise ValueError('Incomplete application batch')
                for row in rows:
                    if (not isinstance(row, dict) or not isinstance(row.get('Council'), dict)
                            or not isinstance(row.get('CouncilApplicationNumber'), str)):
                        raise ValueError('Invalid application')
                    for loc in row.get('Location') or []:
                        if not isinstance(loc, dict) or not all(
                                isinstance(lot, dict) for lot in loc.get('Lot') or []):
                            raise ValueError('Invalid application location')
            elif not isinstance(data.get('features'), list):
                raise ValueError('Missing features')
            elif any(not isinstance(f, dict) or not isinstance(f.get('attributes'), dict)
                     for f in data['features']):
                raise ValueError('Invalid map feature')
            fingerprint = digest(encode(data))
            event.update(retrieved_at=now.isoformat(), sha256=fingerprint,
                         changed=None if not previous else fingerprint != previous)
            record = dict(key=key, at=event['retrieved_at'], hash=fingerprint, data=data)
            with NamedTemporaryFile(dir=self.cache, delete=False) as tmp:
                tmp.write(encode(record))
            Path(tmp.name).replace(file)
            return data
        except (OSError, ValueError) as error:
            event['error'] = type(error).__name__
            raise
        finally:
            event['elapsed_ms'] = round((perf_counter() - started) * 1000)

    def applications(self, council, references):
        refs = sorted(set(references))
        if not refs or len(refs) > 30 or not all(REFERENCE.fullmatch(r) for r in refs):
            raise ValueError('Invalid council reference batch')
        filters = {'CouncilName': [council], 'CouncilApplicationNumber': refs}
        data = self._read('applications', headers={
            'PageSize': '100', 'PageNumber': '1', 'filters': encode({'filters': filters}).decode()
        })
        return [r for r in data['Application'] if r.get('CouncilApplicationNumber') in refs
                and (r.get('Council') or {}).get('CouncilName', '').casefold() == council.casefold()]

    def address_candidates(self, query: str):
        cleaned = validate_address_query(query)
        where = f"address LIKE '{cleaned}%'"
        data = self._read('address_point', dict(
            where=where,
            outFields=SOURCES['address_point'].fields,
            outSR=4326,
            returnGeometry='true',
            f='json',
        ))
        return list(data['features'])

    def lots_at_point(self, lon: float, lat: float):
        if (isinstance(lon, bool) or isinstance(lat, bool)
                or not isinstance(lon, (int, float)) or not isinstance(lat, (int, float))
                or not (math.isfinite(lon) and math.isfinite(lat))
                or not (-180.0 <= lon <= 180.0 and -90.0 <= lat <= 90.0)):
            raise ValueError('Expected finite WGS84 longitude and latitude')
        geometry = encode(dict(x=float(lon), y=float(lat), spatialReference={'wkid': 4326})).decode()
        data = self._read('lots', dict(
            geometry=geometry,
            geometryType='esriGeometryPoint',
            inSR=4326,
            spatialRel='esriSpatialRelIntersects',
            outFields=LOT_POINT_FIELDS,
            outSR=4326,
            returnGeometry='true',
            f='json',
        ))
        return list(data['features'])

    def lots(self, ids):
        ids = sorted(set(ids))
        if not ids or len(ids) > 50 or not all(LOT.fullmatch(pid) for pid in ids):
            raise ValueError('Expected a batch of public lot identifiers')
        where = 'lotidstring IN (' + ','.join(repr(pid) for pid in ids) + ')'
        data = self._read('lots', dict(where=where, outFields=SOURCES['lots'].fields,
                                      outSR=4326, returnGeometry='true', f='json'))
        return [f for f in data['features'] if f['attributes']['lotidstring'] in ids]

    def intersect(self, layer, rings, *, include_geometry=False):
        if layer not in (*SCREENING_LAYERS, 'height_additional', 'state_heritage') or not rings:
            raise ValueError('Expected map layer and polygon')
        geometry = encode(dict(rings=rings, spatialReference={'wkid': 4326})).decode()
        fields = SOURCES[layer].fields
        if layer != 'state_heritage':  # the register layer has no planning instrument fields
            fields = 'EPI_NAME,LGA_NAME,CURRENCY_DATE,COMMENCED_DATE,' + fields
        params = dict(geometry=geometry, geometryType='esriGeometryPolygon',
                      inSR=4326, spatialRel='esriSpatialRelIntersects',
                      outFields=fields, returnGeometry='true' if include_geometry else 'false',
                      f='json')
        if include_geometry:
            params['outSR'] = 4326
        data = self._read(layer, params)
        if include_geometry:
            return list(data['features'])
        return [f['attributes'] for f in data['features']]

    def flood_mapping_nearby(self, rings):
        """Names of the planning instruments with mapped flood land near the parcel."""
        if not rings:
            raise ValueError('Expected polygon')
        geometry = encode(dict(rings=rings, spatialReference={'wkid': 4326})).decode()
        # The service rejects returnDistinctValues combined with distance.
        data = self._read('flood_coverage', dict(
            geometry=geometry,
            geometryType='esriGeometryPolygon',
            inSR=4326,
            spatialRel='esriSpatialRelIntersects',
            distance=FLOOD_COVERAGE_METRES,
            units='esriSRUnit_Meter',
            outFields=SOURCES['flood_coverage'].fields,
            returnGeometry='false',
            f='json',
        ))
        return sorted({f['attributes']['EPI_NAME'] for f in data['features']
                       if f['attributes'].get('EPI_NAME')})
