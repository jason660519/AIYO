# Australia, New South Wales — Existing Site Model Service

Builds the georeferenced existing site before any design geometry: lot frame on the map (M2), then point-cloud landmarks (ground, neighbour roofs, trees, power poles), an orthophoto basemap tile and a QA overlay. Output is one JSON contract, `02_Site_Intelligence/existing_site_model/existing_site_model.json`, validated by `aiyo_all_countries_shared.georeference`. The CAD Drawing Service reads that file; the two services never import each other.

```sh
uv run --package aiyo-au-nsw-existing-site-model --extra pointcloud --extra ortho \
  aiyo-site-model build "$STUDY"
```

Input: `$STUDY/02_Site_Intelligence/existing_site_model/site_control_points.json` (lot polygon, orthophoto corner picks, WebODM and LAZ paths, neighbour probes, holds). `--no-pointcloud` reuses `pointcloud_landmarks.json`; `--no-ortho` keeps the existing tile.

See [docs/02_design/3d_interactive_site_handbook.md](../../../docs/02_design/3d_interactive_site_handbook.md) for the generic 3D pipeline, tools, repos and compute split. Case-specific values live in each case's build report under `02_Site_Intelligence/existing_site_model/`. The live version is served at `/3d/pipeline`.
