"""North-up QA overlay: lot frame, control points and landmarks drawn on the orthophoto tile."""

from __future__ import annotations

from pathlib import Path


def draw_overlay(model: dict, out_dir: Path, out_name: str = "qa_existing_site_overlay.png") -> Path:
    from PIL import Image, ImageDraw

    tile = model["orthophoto_tile"]
    e0, n0, e1, n1 = tile["bounds_utm"]
    img = Image.open(out_dir / tile["file"]).convert("RGB")
    sx, sy = img.width / (e1 - e0), img.height / (n1 - n0)
    d = ImageDraw.Draw(img)
    rot = model["frame"]

    def px(utm):
        return (utm[0] - e0) * sx, (n1 - utm[1]) * sy

    import cmath
    import math

    cl = complex(*rot["site_centre_local"])
    cu = complex(*rot["site_centre_utm"])
    turn = cmath.exp(1j * math.radians(rot["rotation_grid_deg"]))

    def loc(p):
        w = cu + (-(complex(*p) - cl)) * turn
        return px((w.real, w.imag))

    lot = [loc(p) for p in model["local_frame"]["lot_polygon"]]
    d.polygon(lot, outline=(255, 230, 0), width=3)
    for cp in model["control_points"]:
        x, y = px(cp["utm"])
        d.ellipse((x - 7, y - 7, x + 7, y + 7), outline=(255, 0, 0), width=2)
        d.text((x + 9, y - 6), f"{cp['id']} {cp['residual_m']:.2f}m", fill=(255, 255, 255))
    lm = model["landmarks"]
    for b in lm["buildings"]:
        colour = (255, 120, 60) if b["side"] != "CONTEXT" else (180, 180, 180)
        d.polygon([loc(p) for p in b["footprint_local"]], outline=colour, width=2)
        x, y = loc(b["local"])
        d.text((x - 12, y), b["id"], fill=colour)
    for t in lm["trees"]:
        x, y = px(t["utm"])
        r = t["crown_r_m"] * sx
        d.ellipse((x - r, y - r, x + r, y + r), outline=(80, 255, 120) if not t["on_subject_lot"] else (120, 120, 120), width=1)
    for p in lm["poles"]:
        x, y = px(p["utm"])
        d.rectangle((x - 5, y - 5, x + 5, y + 5), outline=(0, 220, 255), width=3)
        d.text((x + 7, y + 2), p["id"], fill=(0, 220, 255))
    out = out_dir / out_name
    img.save(out)
    return out
