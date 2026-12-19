"""aiyo-site-model: build the georeferenced existing-site model for one study workspace."""

from __future__ import annotations

import argparse
from pathlib import Path

from . import OUTPUT_DIR
from .build import build_model


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="aiyo-site-model")
    sub = parser.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="Fit the lot frame, extract point-cloud landmarks, crop the orthophoto")
    b.add_argument("study", type=Path)
    b.add_argument("--no-pointcloud", action="store_true", help="Reuse pointcloud_landmarks.json")
    b.add_argument("--no-ortho", action="store_true", help="Keep the existing orthophoto tile")
    b.add_argument("--no-cadastre", action="store_true", help="Reuse cadastre_lots.json instead of querying NSW Spatial Services")
    args = parser.parse_args(argv)

    m = build_model(args.study, pointcloud=not args.no_pointcloud, ortho=not args.no_ortho, cadastre=not args.no_cadastre)
    f = m["frame"]
    print(f"Site {m['site_id']}  EPSG:{m['crs']['epsg']}")
    print(
        f"Frame  grid rot {f['rotation_grid_deg']:+.3f}°  convergence {f['grid_convergence_deg']:+.3f}°  "
        f"true bearing {f['site_bearing_true_deg']:+.3f}°  RMS {f['rms_m']:.3f} m (max {f['max_residual_m']:.3f} m)"
    )
    for cp in m["control_points"]:
        print(f"  {cp['id']:<5} local {cp['local']}  utm {cp['utm']}  residual {cp['residual_m']:.3f} m")
    if m["independent_check"]:
        c = m["independent_check"]
        print(f"Check  shift {c['shift_to_primary_m']} m  ground dz {c['ground_dz_m']} m")
    if m["orthophoto_tile"]:
        try:
            from .qa import draw_overlay

            print(f"QA overlay  {draw_overlay(m, args.study.resolve() / OUTPUT_DIR)}")
        except ImportError:
            print("QA overlay skipped (needs the 'ortho' extra)")
    lm = m["landmarks"]
    print(
        f"Landmarks  {len(lm['poles'])} poles · {len(lm['wires'])} inferred spans · "
        f"{len(lm['trees'])} trees · {len(lm['buildings'])} buildings"
    )
    for p in lm["poles"]:
        print(f"  {p['id']} local {p['local']} top {p['top_m']} m  ({p['source']})")
    if m.get("cadastre"):
        c = m["cadastre"]
        print(
            f"Cadastre  {c['lot_id']}  area {c['area_m2']} m² (DP polygon {c['dp_area_m2']} m²)  "
            f"gap {c['raw_gap_m']} m → shape gap {c['shape_gap_after_fit_m']} m after shift {c['position_shift_m']} m / {c['position_rotation_deg']:+.2f}°"
        )
    for f in m.get("neighbour_files", []):
        print(f"  neighbour file {f}")
    for b in lm["buildings"]:
        if b["side"] != "CONTEXT":
            print(f"  {b['id']} {b.get('lot_id') or '?'} {b['address']} roof box {b['footprint_local'][0]}→{b['footprint_local'][2]} ridge {b['ridge_m']} m")


if __name__ == "__main__":
    main()
