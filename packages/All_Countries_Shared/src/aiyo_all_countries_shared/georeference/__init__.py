"""Country-agnostic georeferencing primitives (standard library only).

Every jurisdiction service that places a parametric site frame on a map uses
these helpers, so the lot frame, drone mesh, orthophoto and solar vectors share
one definition of north.
"""

from __future__ import annotations

import cmath
import json
import math
import struct
from dataclasses import dataclass
from pathlib import Path

from jsonschema import Draft202012Validator

SCHEMAS = Path(__file__).resolve().parent / "schemas"

_WGS84_A = 6378137.0
_WGS84_F = 1 / 298.257223563
_K0 = 0.9996


def utm_to_wgs84(easting: float, northing: float, zone: int, south: bool) -> tuple[float, float]:
    """Inverse transverse Mercator (Krüger series, sub-millimetre in zone)."""
    n = _WGS84_F / (2 - _WGS84_F)
    big_a = _WGS84_A / (1 + n) * (1 + n**2 / 4 + n**4 / 64)
    beta = (n / 2 - 2 * n**2 / 3 + 37 * n**3 / 96, n**2 / 48 + n**3 / 15, 17 * n**3 / 480)
    delta = (2 * n - 2 * n**2 / 3 - 2 * n**3, 7 * n**2 / 3 - 8 * n**3 / 5, 56 * n**3 / 15)
    xi = (northing - (10_000_000.0 if south else 0.0)) / (_K0 * big_a)
    eta = (easting - 500_000.0) / (_K0 * big_a)
    xi_p = xi - sum(b * math.sin(2 * j * xi) * math.cosh(2 * j * eta) for j, b in enumerate(beta, 1))
    eta_p = eta - sum(b * math.cos(2 * j * xi) * math.sinh(2 * j * eta) for j, b in enumerate(beta, 1))
    chi = math.asin(math.sin(xi_p) / math.cosh(eta_p))
    lat = chi + sum(d * math.sin(2 * j * chi) for j, d in enumerate(delta, 1))
    lon0 = math.radians(zone * 6 - 183)
    lon = lon0 + math.atan2(math.sinh(eta_p), math.cos(xi_p))
    return math.degrees(lat), math.degrees(lon)


def grid_convergence_deg(lat_deg: float, lon_deg: float, zone: int) -> float:
    """Angle from true north to grid north, positive when grid north lies east of true north.

    True azimuth = grid azimuth + convergence.
    """
    dlon = math.radians(lon_deg - (zone * 6 - 183))
    return math.degrees(math.atan(math.tan(dlon) * math.sin(math.radians(lat_deg))))


@dataclass(frozen=True)
class RigidFit:
    """world = translation + rotate(local, rotation_deg) with no scale."""

    rotation_deg: float
    translation: tuple[float, float]
    residuals_m: tuple[float, ...]

    @property
    def rms_m(self) -> float:
        return math.sqrt(sum(r * r for r in self.residuals_m) / len(self.residuals_m))

    def apply(self, x: float, y: float) -> tuple[float, float]:
        w = complex(*self.translation) + complex(x, y) * cmath.exp(1j * math.radians(self.rotation_deg))
        return w.real, w.imag

    def invert(self, x: float, y: float) -> tuple[float, float]:
        p = (complex(x, y) - complex(*self.translation)) * cmath.exp(-1j * math.radians(self.rotation_deg))
        return p.real, p.imag


def fit_rigid_2d(local: list[tuple[float, float]], world: list[tuple[float, float]]) -> RigidFit:
    """Least-squares rotation + translation (2D Procrustes without scale).

    Both frames must share handedness; a mirrored local frame has to be flipped
    by the caller first, otherwise the residuals expose it.
    """
    if len(local) != len(world) or len(local) < 2:
        raise ValueError("Need at least two matching control points")
    p = [complex(*v) for v in local]
    q = [complex(*v) for v in world]
    pc, qc = sum(p) / len(p), sum(q) / len(q)
    angle = cmath.phase(sum((b - qc) * (a - pc).conjugate() for a, b in zip(p, q)))
    rot = cmath.exp(1j * angle)
    t = qc - pc * rot
    residuals = tuple(round(abs(t + a * rot - b), 4) for a, b in zip(p, q))
    return RigidFit(math.degrees(angle), (t.real, t.imag), residuals)


@dataclass(frozen=True)
class GeoTransform:
    """North-up raster georeference: pixel (col, row) to map (E, N) at pixel corner."""

    origin_e: float
    origin_n: float
    pixel_w: float
    pixel_h: float
    width: int
    height: int

    def pixel_to_map(self, col: float, row: float) -> tuple[float, float]:
        return self.origin_e + col * self.pixel_w, self.origin_n - row * self.pixel_h

    def map_to_pixel(self, e: float, n: float) -> tuple[float, float]:
        return (e - self.origin_e) / self.pixel_w, (self.origin_n - n) / self.pixel_h


def read_geotiff_transform(path: Path) -> GeoTransform:
    """Read ModelPixelScale/ModelTiepoint from the first IFD without decoding pixels."""
    with path.open("rb") as fh:
        head = fh.read(16)
        order = {b"II": "<", b"MM": ">"}[head[:2]]
        magic = struct.unpack(order + "H", head[2:4])[0]
        big = magic == 43
        if big:
            fh.seek(struct.unpack(order + "Q", head[8:16])[0])
            count = struct.unpack(order + "Q", fh.read(8))[0]
            entry_fmt, entry_size, inline = "HHQ8s", 20, 8
        else:
            fh.seek(struct.unpack(order + "I", head[4:8])[0])
            count = struct.unpack(order + "H", fh.read(2))[0]
            entry_fmt, entry_size, inline = "HHI4s", 12, 4
        entries = [struct.unpack(order + entry_fmt, fh.read(entry_size)) for _ in range(count)]
        sizes = {3: ("H", 2), 4: ("I", 4), 12: ("d", 8), 16: ("Q", 8)}
        tags: dict[int, tuple] = {}
        for tag, typ, n, raw in entries:
            if typ not in sizes:
                continue
            code, size = sizes[typ]
            if n * size <= inline:
                data = raw[: n * size]
            else:
                fh.seek(struct.unpack(order + ("Q" if big else "I"), raw)[0])
                data = fh.read(n * size)
            tags[tag] = struct.unpack(order + code * n, data)
    scale, tie = tags[33550], tags[33922]
    return GeoTransform(
        origin_e=tie[3] - tie[0] * scale[0],
        origin_n=tie[4] + tie[1] * scale[1],
        pixel_w=scale[0],
        pixel_h=scale[1],
        width=int(tags[256][0]),
        height=int(tags[257][0]),
    )


@dataclass(frozen=True)
class WebOdmGeoref:
    """WebODM odm_georeferencing_model_geo.txt: CRS line and model offset."""

    crs: str
    utm_zone: int
    south: bool
    offset_e: float
    offset_n: float


def read_webodm_georef(path: Path) -> WebOdmGeoref:
    lines = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    crs = lines[0]
    parts = crs.upper().split()
    zone_token = next(tok for tok in parts if tok[:-1].isdigit() and tok[-1] in "NS")
    e, n = (float(v) for v in lines[1].split()[:2])
    return WebOdmGeoref(crs, int(zone_token[:-1]), zone_token[-1] == "S", e, n)


def validate_existing_site_model(payload: dict) -> None:
    """Raise jsonschema.ValidationError when the existing-site-model contract is broken."""
    schema = json.loads((SCHEMAS / "existing_site_model.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator(schema).validate(payload)


def validate_neighbour_lot(payload: dict) -> None:
    schema = json.loads((SCHEMAS / "neighbour_lot.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator(schema).validate(payload)


def validate_development_option(payload: dict) -> None:
    """Schema check plus the rule that a lot cannot be both drawn as context and amalgamated."""
    schema = json.loads((SCHEMAS / "development_option.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator(schema).validate(payload)
    both = set(payload["context"]) & set(payload["amalgamate"])
    if both:
        raise ValueError(f"{payload['option_id']}: {sorted(both)} listed in both context and amalgamate")
