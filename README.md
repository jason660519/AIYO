# AIYO

> **Address is all you need.**

AIYO is said *āi-yō*, the Mandarin interjection 哎呦 — Jay Chou's trademark 哎呦！（厲害喔）— the small, pleased surprise at how far one address can take you.

AIYO is a toolchain for early-stage property development feasibility. Starting from a street address, it builds a georeferenced model of the existing site, tests development options on it, and presents the result as CAD drawing sets and an interactive 3D viewer. The first jurisdiction is New South Wales, Australia; Taipei is in progress.

It sells **screening, not certainty**: from one address a client learns whether a site warrants further study and what to verify next, with every unknown named rather than hidden. Everything here is concept-stage design support. It is not legal, planning, tax or financial advice, and it is not for construction; survey, planning and engineering holds are listed alongside every output.

The product vision, market segments and business models are in [docs/01_requirements/vision.md](docs/01_requirements/vision.md). What the product is, who it serves and what it may never claim is in [PRD-001](docs/01_requirements/product_requirements.md), sections 2 and 4.3.

| Ground level: straight-in driveway to the car lift | Basement B1: lift to assigned bay |
|---|---|
| ![Section through the 3D viewer: an EV drives straight in from the street to the car lift, with the basement visible below](docs/images/aiyo-ev-lift-ground.jpg) | ![3D viewer top view of the B1 deck: the EV leaves the lift and follows its route to an assigned bay](docs/images/aiyo-ev-lift-b1.jpg) |

Stills from the 3D viewer's presentation films (`/3d/film`), rendered by `tools/repository/showcase/render_ev_films.mjs`.

## What it does

- **Existing site model.** It fits the lot to a drone orthophoto, applying grid convergence for true north. It then extracts poles, trees and neighbour roofs from the WebODM point cloud and checks each lot against the NSW cadastre. The result is a single JSON contract with a JSON Schema.
- **Neighbours by lot.** Each neighbouring lot has its own file, with its cadastral lot ID, boundary and measured massing. Development options choose which lots to show and which to amalgamate.
- **Development options.** Apartments, shop-top housing, boarding houses, childcare and joint ventures each declare their geometry and financial files in an `option.json`.
- **Parking and access.** A driverless-EV car-lift deck has a straight-in approach and no ramps. Bay layouts are checked for clashes, and driveway conflicts with poles and street trees are reported as FAIL.
- **Landscape.** A country-neutral deep-soil and planting layout is checked against state rules; for NSW that is ADG 3E-1.
- **Outputs.** A 79-sheet CAD register rendered to SVG, and a three.js viewer. The viewer covers sun studies, a section cut, layer and neighbour toggles, and the EV parking animation.

## Repository layout

| Path | Contents |
|---|---|
| `packages/All_Countries_Shared` | Georeferencing, cadastre client, landscape layout, drawing and massing helpers |
| `packages/Australia_New_South_Wales_Shared` | NSW planning data and controls |
| `services/AU/Australia_New_South_Wales_Existing_Site_Model_Service` | Point cloud and orthophoto to `existing_site_model.json` |
| `services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service` | Drawing sheets, 3D payload, parking, local web server |
| `services/AU/..._Feasibility_Report_Service`, `..._Development_Application_Service` | Feasibility and DA document services |
| `apps/sheet_catalog` | Browser front end: sheet catalogue and 3D viewer |
| `docs/` | Architecture, design handbook, quality and pitfalls register |

Services never import each other. Shared code lives in `packages/`, and services exchange data through JSON contracts.

## Quick start

Python is managed with [uv](https://github.com/astral-sh/uv); Node is only used for front-end assets.

```sh
uv sync
uv run --all-packages python -m pytest packages/*/tests services/AU/*/tests

# Serve the drawing catalogue and 3D viewer for the bundled sample fixture
uv run --all-packages aiyo-draw serve --port 8765
# then open http://127.0.0.1:8765/3d
```

Case data such as drone surveys, point clouds and client folders lives in the git-ignored `local_workspace/` folder.

## Documentation

- [Product vision and business models](docs/01_requirements/vision.md): the slogan, the market segments and how each is sold
- [Product requirements](docs/01_requirements/product_requirements.md): what the product is, the gate model and the platform rules
- [3D interactive site handbook](docs/02_design/3d_interactive_site_handbook.md): stages, coordinate systems, data sources and conflict checks
- [3D pitfalls register](docs/04_quality/3d_pitfalls_register.md): past mistakes, each tied to an automated guard
- [System architecture](docs/03_architecture/system_architecture.md)
- [Contributing](CONTRIBUTING.md)
- [Rules for AI assistants](AGENTS.md)
