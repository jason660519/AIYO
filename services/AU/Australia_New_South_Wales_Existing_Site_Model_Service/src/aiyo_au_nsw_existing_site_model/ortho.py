"""Crop the WebODM orthophoto around the lot into a browser-sized JPEG (optional extra: ortho)."""

from __future__ import annotations

from pathlib import Path

from aiyo_all_countries_shared.georeference import GeoTransform


def build_ortho_tile(
    tif: Path,
    gt: GeoTransform,
    centre_utm: tuple[float, float],
    out: Path,
    half_size_m: float = 60.0,
    gsd_m: float = 0.1,
) -> dict:
    try:
        import numpy as np
        import tifffile
        from PIL import Image
    except ImportError as exc:  # pragma: no cover - depends on the optional extra
        raise RuntimeError("Orthophoto tiling needs the 'ortho' extra (tifffile, imagecodecs, pillow).") from exc
    e, n = centre_utm
    c0, r0 = (int(v) for v in gt.map_to_pixel(e - half_size_m, n + half_size_m))
    c1, r1 = (int(v) for v in gt.map_to_pixel(e + half_size_m, n - half_size_m))
    c0, r0 = max(c0, 0), max(r0, 0)
    c1, r1 = min(c1, gt.width), min(r1, gt.height)
    raster = tifffile.imread(tif)[r0:r1, c0:c1]
    rgb = raster[..., :3].astype(np.uint8)
    if raster.shape[-1] == 4:
        rgb[raster[..., 3] == 0] = (196, 201, 204)
    size = (round((c1 - c0) * gt.pixel_w / gsd_m), round((r1 - r0) * gt.pixel_h / gsd_m))
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgb).resize(size, Image.LANCZOS).save(out, quality=82, optimize=True)
    e_min, n_max = gt.pixel_to_map(c0, r0)
    e_max, n_min = gt.pixel_to_map(c1, r1)
    return {
        "file": out.name,
        "bounds_utm": [round(e_min, 3), round(n_min, 3), round(e_max, 3), round(n_max, 3)],
        "pixels": list(size),
        "gsd_m": gsd_m,
    }
