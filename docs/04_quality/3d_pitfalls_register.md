# 3D Site Modelling Pitfalls Register

Every pitfall that cost a redo on a 3D site model or interactive viewer is recorded here with the automated guard that stops it recurring.

Rules:

- A pitfall is `CLOSED` only when the `Guard` column names at least one test as `path::test_name`. `test_pitfalls_register_guards_exist` fails if a named test does not exist, or if a `CLOSED` row has no guard.
- `OPEN` rows say which planned step will add the guard.
- Add a row the same day a pitfall is found. Record the symptom you saw, not only the fix.

Paths are relative to the repo root. `CAD` = `services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/tests`, `ESM` = `services/AU/Australia_New_South_Wales_Existing_Site_Model_Service/tests`, `GEO` = `packages/All_Countries_Shared/tests`.

| ID | Found | Symptom | Root cause | Guard | Status |
|---|---|---|---|---|---|
| P01 | 2026-12 | 60 and 66 Union drawn on the wrong sides | `drawing_workflow.md` said `x-east, y-north`; the lot frame actually has x toward 66 (west) and y toward the rear (south) | `CAD/test_catalog_and_ci.py::test_model3d_geo_orientation_and_neighbours`, `ESM/test_existing_site_model.py::test_lot_axes_point_west_and_south`, `CAD/test_docs_guardrails.py::test_no_default_east_north_axis_in_docs` | CLOSED |
| P02 | 2026-12 | WebODM mesh about 16.8 m off the lot, ghosting against the ortho | Mesh centred on its bounding box instead of the georeference offset | `GEO/test_georeference.py::test_webodm_offset` | CLOSED |
| P03 | 2026-12 | North arrow, shadows and 3D disagree by about 1.3° | Grid convergence ignored; north was a guessed −18° | `GEO/test_georeference.py::test_convergence_sign_south_west_of_central_meridian`, `ESM/test_existing_site_model.py::test_frame_fit_true_bearing_and_round_trip`, `CAD/test_site_model_link.py::test_fitted_bearing_drives_site_rotation` | CLOSED |
| P04 | 2026-12 | False "lot differs by 9.66 m" hold | 4-vertex and 5-vertex lot polygons mixed between files | `CAD/test_site_model_link.py::test_lot_polygon_drift_is_reported` | OPEN: becomes a hard error in the options-registry step |
| P05 | 2026-12 | Sheet said "15 bays SAFE" while bays overlapped columns and the car lift | Bay count checked without geometry clash test | `CAD/test_site_parking.py::test_column_and_lift_clashes_fail_closed` | CLOSED |
| P06 | 2026-12 | Driveway path bent sideways into the lift | Entry path not forced straight | `CAD/test_site_parking.py::test_ground_side_shift_rejected` | CLOSED |
| P07 | 2026-12 | Power pole 0.26 m from the driveway centreline went unnoticed | Clash was found but only listed as a HOLD, not shown in 3D or the status | `CAD/test_site_model_link.py::test_pole_in_front_of_driveway_fails`, `CAD/test_site_model_link.py::test_east_driveway_clears_the_measured_poles_and_flags_street_trees` (conflicts set payload status CONFLICT and render red in 3D) | CLOSED |
| P08 | 2026-12 | Roads detected as buildings; hundreds of false poles; frontage pole missed | Unclassified LAZ with low outliers; poles thinner than 3 cm GSD cells | `ESM/test_existing_site_model.py::test_rationalise_keeps_verge_poles_and_infers_wires` | CLOSED |
| P09 | 2026-12 | Neighbour eave drawn at balcony height (7.2 m instead of 9.9 m) | Eave taken from all high points, not the main body edge ring | `ESM/test_existing_site_model.py::test_roof_analysis_recovers_hip_and_balcony_band`, `ESM/test_existing_site_model.py::test_roof_analysis_gable_has_no_hips` | CLOSED |
| P10 | 2026-12 | Heights and coordinates mixed between WebODM and cadastre | WebODM is WGS84 UTM 56S (EPSG:32756), ellipsoidal heights; NSW cadastre is GDA MGA56 | `ESM/test_existing_site_model.py::test_build_writes_valid_contract_without_extras` (schema requires `crs` and per-landmark `source`) | CLOSED |
| P11 | 2026-12 | Landmarks traced by eye from the ortho | Skipped the point-cloud landmark stage | `ESM/test_existing_site_model.py::test_build_writes_valid_contract_without_extras` (every landmark carries `source` and `confidence`) | CLOSED |
| P12 | 2026-12 | WebODM GLB blank in the browser | Draco decoder missing; server lacked the `.wasm` MIME type | `CAD/test_catalog_and_ci.py::test_static_frontend_assets_exist` | CLOSED |
| P13 | 2026-12 | Camera faced the wrong way or sat inside trees and buildings | `localToWorld` applied twice; presets not checked against geometry | none | OPEN: Chrome patrol script (CI step) |
| P14 | 2026-12 | Option fixtures still showed old box neighbours | Point-cloud site layer wired only to the `study` fixture | none | OPEN: per-option pages with the shared site layer |
| P15 | 2026-12 | Two study folders for the same site (`AU_NSW_2750_64_Union_Rd_Penrith` and `AU_NSW_2750_64 Union Road Penrith `) | Legacy folder with spaces never retired | none | OPEN: confirm the canonical folder, then retire the other |
| P16 | 2026-12-20 | AI asked the user for neighbour lot IDs | Lot IDs sat only in prose tables (`Neighbour_Lots_and_Blender_Plan_1.md`) and free-text `address` strings; no cadastre step in the pipeline; no rule to look up public facts | `ESM/test_existing_site_model.py::test_build_writes_valid_contract_without_extras` (missing lot IDs become a hold that names the lookup, never a question), `ESM/test_existing_site_model.py::test_build_resolves_lots_and_writes_one_file_per_neighbour`, `GEO/test_georeference.py::test_lot_at_parses_arcgis_and_passes_out_crs` | CLOSED |
| P17 | 2026-12-20 | One "building" spanning two rear houses (1+3 Vista, 3+5 Worth) | Point-cloud roof components merge across fences | `ESM/test_existing_site_model.py::test_merged_roof_component_is_split_per_cadastral_lot` | CLOSED |
| P18 | 2026-12-20 | Corner lot (5 Worth) got no building | Vertex-average probe dragged off the house by the densely sampled kerb arc | `ESM/test_existing_site_model.py::test_corner_lot_probe_uses_area_centroid` | CLOSED |
| P19 | 2026-12-20 | 3 Worth ridge reported 14.5 m | Overhanging tree canopy inside the lot raster; no vegetation mask on clipped cells | `ESM/test_existing_site_model.py::test_overhanging_canopy_is_not_a_roof` (clipping reads only the roof component mask; 3 Worth now 7.0 m) | CLOSED |
| P20 | 2026-12-20 | `landscape.schema.json` existed locally but was never committed | Root `.gitignore` is an allowlist; JSON is only versioned under `schemas/` | `CAD/test_docs_guardrails.py::test_package_data_files_are_not_gitignored` | CLOSED |
| P21 | 2026-12-20 | In the ground view recording the EV vanished as soon as the lift went down | The orthophoto is one opaque sheet at ground level with no opening over the lift | `CAD/test_catalog_and_ci.py::test_parking_views_hide_the_orthophoto` | CLOSED |
| P22 | 2026-12-20 | EV jogged 0.55 m sideways right after leaving the lift | The 15-bay spine followed the last rear bay (x 14.25), not the lift centreline (x 13.70); the route check only rejected diagonals | `CAD/test_site_parking.py::test_presented_layout_has_no_jog_after_the_lift` (the 18-bay option still needs a 1.10 m shift; do not present it as straight) | CLOSED |
| P23 | 2026-12-20 | Portfolio video looked cluttered: aerial photo, conflict overlays and neighbours in shot | A working view was screen-recorded as a presentation | `CAD/test_catalog_and_ci.py::test_presentation_film_is_clean_and_anonymous` (films come from `/3d/film`, rendered by `tools/repository/showcase/render_ev_films.mjs`) | CLOSED |
