---
name: site-3d-modelling
description: Mandatory steps before drawing or changing any 3D site model, neighbour massing, development-option geometry, parking/driveway layout or the /3d interactive viewer. Use whenever a task touches existing_site_model.json, design_parameters.json geometry, model3d.py, apps/sheet_catalog/public/*.js, or an Option_* 05_Web page.
---

# Site 3D Modelling

## Read first

1. `docs/04_quality/3d_pitfalls_register.md` — every row is a mistake an AI already made here.
2. `docs/02_design/3d_interactive_site_handbook.md` — stages S0–S8 and the data contracts.
3. The case's build report under `local_workspace/<case>/02_Site_Intelligence/existing_site_model/` and its `site_control_points.json`.

## Facts: search, then look up, then ask

1. Search the project first (`grep -r` the case folder, including `Design_Logs/`, `Option_*/` and `02_Site_Intelligence/`).
2. Public facts are looked up, never asked: lot/plan IDs (NSW Spatial Services cadastre, `aiyo_all_countries_shared.georeference.cadastre`; human UI https://www.planningportal.nsw.gov.au/spatialviewer/#/find-a-property/address), zoning, FSR, height, heritage, flood.
3. Ask the user only for decisions and private facts (budget, owner intent, which option to pursue).

## Mandatory order

1. Map and coordinates: confirm `existing_site_model.json` exists and its fit RMS is reported. Rebuild with `aiyo-site-model build <study>` if control points changed.
2. Lot identity: every neighbour carries a structured `lot_id` resolved from the cadastre (`aiyo-site-model build`). Buildings are clipped to their own lot.
3. Landmarks from the point cloud, never by eye from the orthophoto. Each landmark carries `source` and `confidence`.
4. Neighbours: one file per lot in `existing_site_model/neighbours/`. Do not redraw a neighbour inside an option.
5. Option geometry: each option folder has `option.json` (`context`, `amalgamate`). the option's lot polygon must equal the site model lot. Read axis directions from `compass.x0_side` / `site.origin`; never assume x points east.
6. Conflicts: run the S6 checks. A FAIL must show in the option status and in 3D, not only in HOLDs.
7. Verify: `uv run pytest` for touched services, then open the page in Chrome, cycle every camera preset, confirm 0 console errors and that the camera is not inside geometry.

## When you hit a new pitfall

Add a row to the pitfalls register the same day, with a guard test. A row without a guard stays `OPEN`.

## Do not

- Re-run WebODM when outputs already exist in the case folder.
- Mix EPSG:32756 (WebODM) and MGA56 (cadastre) without a datum transform.
- Quote heights as AHD; WebODM heights are ellipsoidal.
- Hard-code roads or neighbours in viewer code; they come from the site model.
