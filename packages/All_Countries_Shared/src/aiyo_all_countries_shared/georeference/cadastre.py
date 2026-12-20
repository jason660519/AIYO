"""NSW Spatial Services cadastre lookup (public ArcGIS REST, no key)."""

from __future__ import annotations

import json
import re
import urllib.error
import shutil
import subprocess
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Callable

NSW_CADASTRE_QUERY = "https://maps.six.nsw.gov.au/arcgis/rest/services/public/NSW_Cadastre/MapServer/9/query"
NSW_PROPERTY_VIEWER = "https://www.planningportal.nsw.gov.au/spatialviewer/#/find-a-property/address"

Fetch = Callable[[str], dict]


@dataclass(frozen=True)
class CadastreLot:
    lot_id: str
    polygon: list[tuple[float, float]]
    epsg: int
    source: str = NSW_CADASTRE_QUERY

    @property
    def plan(self) -> str:
        return self.lot_id.split("/")[-1]


def normalise_lot_id(text: str) -> str:
    """'Lot 11 DP123456', '11/-/DP123456', 'CP/SP12345' -> '11//DP123456', '//SP12345'."""
    s = text.upper().replace(" ", "")
    plan = re.search(r"(DP|SP)(\d+)", s)
    if not plan:
        raise ValueError(f"no DP/SP plan number in {text!r}")
    plan_id = plan.group(1) + plan.group(2)
    head = s[: plan.start()]
    head = re.sub(r"^LOT", "", head).replace("-", "")
    parts = [p for p in head.split("/") if p != ""]
    lot = parts[0] if parts else ""
    section = parts[1] if len(parts) > 1 else ""
    if plan_id.startswith("SP") or lot == "CP":
        lot = ""  # strata common property is indexed as '//SPnnnn'
    return f"{lot}/{section}/{plan_id}"


def _fetch_json(url: str) -> dict:
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            return json.load(r)
    except urllib.error.URLError as exc:
        # Some networks put a self-signed proxy cert in the chain that Python's bundled CA store rejects; curl uses the OS store.
        if "CERTIFICATE_VERIFY_FAILED" not in str(exc) or not shutil.which("curl"):
            raise
        return json.loads(subprocess.check_output(["curl", "-sf", "-m", "20", url]))


def lot_at(lat: float, lon: float, *, out_epsg: int = 4326, fetch: Fetch | None = None) -> CadastreLot | None:
    """Lot containing the WGS84 point; polygon returned as (x, y) in out_epsg (lon/lat for 4326), reprojected server-side."""
    q = urllib.parse.urlencode(
        {
            "geometry": f"{lon},{lat}",
            "geometryType": "esriGeometryPoint",
            "inSR": 4326,
            "outSR": out_epsg,
            "spatialRel": "esriSpatialRelIntersects",
            "outFields": "lotidstring",
            "returnGeometry": "true",
            "f": "json",
        }
    )
    return _parse((fetch or _fetch_json)(f"{NSW_CADASTRE_QUERY}?{q}"), out_epsg)


def _parse(data: dict, out_epsg: int) -> CadastreLot | None:
    if data.get("error"):
        raise RuntimeError(f"cadastre query failed: {data['error']}")
    feats = data.get("features") or []
    if not feats:
        return None
    f = feats[0]
    ring = f.get("geometry", {}).get("rings", [[]])[0]
    return CadastreLot(f["attributes"]["lotidstring"], [(float(x), float(y)) for x, y in ring], out_epsg)


def lot_by_id(lot_id: str, *, out_epsg: int = 4326, fetch: Fetch | None = None) -> CadastreLot | None:
    """Lot polygon by its '<lot>/<section>/<plan>' id; no probe point needed."""
    key = normalise_lot_id(lot_id)
    q = urllib.parse.urlencode(
        {"where": f"lotidstring='{key}'", "outSR": out_epsg, "outFields": "lotidstring", "returnGeometry": "true", "f": "json"}
    )
    return _parse((fetch or _fetch_json)(f"{NSW_CADASTRE_QUERY}?{q}"), out_epsg)
