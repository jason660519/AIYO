# `aiyo-draw` Web Sheet Catalog & 3D Building Showcase

Interactive offline-ready browser for all registered `aiyo-draw` `SheetPlugin` drawings (`/`) **and** a live parametric Three.js 3D building showcase (`/3d`) driven by the same `BuildingModel` parameter source.

## Local Three.js Setup (first time)

`three` (`0.187.0`) is served locally from `/vendor/three/` with zero external CDN requests:

```bash
cd apps/sheet_catalog && npm install
```

## Run

From the repository root:

```bash
uv run aiyo-draw serve --port 8765
```

Pass `--study` to enable live point-cloud overrides and optional WebODM real drone mesh GLB overlay:

```bash
uv run aiyo-draw serve --port 8765 --study "local_workspace/AU_NSW_2750_64_Union_Rd_Penrith"
```

Open:
- `http://127.0.0.1:8765/` — 2D CAD Sheet Catalog (79 sheets)
- `http://127.0.0.1:8765/3d` — Interactive 3D Building Showcase (system isolation, real-time section cuts, June 21 Penrith solar shadows, B1 15/18-bay toggle, bidirectional 2D sheet jump links, GLB export, and optional WebODM drone mesh overlay)

With `--study`, every `option.json` under `03_Development_Options/` is listed by its address, code and description. The G+9 scheme is `study` and the others are `option:<option_id>`.

- `/?fixture=option:STH_G8_NB` lists only that option's latest generated drawings. An option with none shows "No drawings generated for this option yet".
- `/3d?fixture=option:STH_G8_NB` works for options whose `design_parameters.json` has `design.ground_parking` (a ground-level EV court, no basement).
- The 79 sheets are drawn for the G+9 scheme and are never shown for another option.

Generate an option's six A3 concept sheets, register and PDF (the PDF needs Chrome):

```bash
uv run aiyo-draw option-sheets --study "local_workspace/AU_NSW_2750_64_Union_Rd_Penrith" --option STH_G8_NB --revision R02
```

Or via the standalone launcher:

```bash
uv run --all-packages python apps/sheet_catalog/run.py --port 8765
```

Optional flags:
- `--host 127.0.0.1`
- `--port 8765`
- `--revision R00`
- `--study "<path-to-case-study-folder>"`

## Presentation films

`/3d/film?film=arrival` and `/3d/film?film=basement` play the two EV lift parking films. They use the same deck geometry as `/3d` but load no orthophoto, point cloud, neighbours or address. Render them to MP4 and poster JPG with:

```bash
node tools/repository/showcase/render_ev_films.mjs --out <output folder>
```

## API Endpoints

- `GET /api/health` — liveness check, discovered sheet count, and `has_3d` flag
- `GET /api/sheets?fixture=<id>` — fixtures, and the sheets of the chosen one
- `GET /api/sheets/<sheet_id>.svg?fixture=sample_g9|generic_g5|study` — live SVG render
- `GET /api/export/bundle?sheets=A-040,A-151&fixture=sample_g9` — ZIP bundle of selected semantic-named SVGs plus `sheet_register.json`
- `GET /api/model3d?fixture=sample_g9|generic_g5|study` — parametric 3D scene JSON (levels, setbacks, dual-stair core, B1 parking options, point-cloud neighbours, governance metrics, and optional GLB asset URLs)
- `GET /api/assets/webodm.glb` / `GET /api/assets/sculta.glb` — optional local GLB streaming when `--study` provides those files
- `GET /vendor/three/<path>` — local Three.js ES modules

Zero external CDN scripts or fonts are required.
