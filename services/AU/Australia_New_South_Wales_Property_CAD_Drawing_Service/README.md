# Australia, New South Wales — Property CAD Drawing Service

Service workspace for NSW architectural and engineering CAD drawing generation (Sculta massing previews, Blender + Python 3D modelling, and SVG/PDF/DXF sheet extraction).

## Documentation

- [docs/drawing_workflow.md](./docs/drawing_workflow.md) — End-to-end drawing pipeline, Mermaid flowchart, stage gates (`G0–G5`), and data contracts.
- [docs/contributing_sheets.md](./docs/contributing_sheets.md) — Contributor guide for adding one-sheet-per-file `aiyo-draw` plugins.
- [docs/user_input_output_guide.md](./docs/user_input_output_guide.md) — Standard `input/` and `output/` workspace template, required user inputs, and future DB/Object Storage mapping.
- [templates/project_workspace/](./templates/project_workspace/) — Reusable starter folder template for local project runs.

## Developer CLI (Offline Plugin Workflow)

```sh
uv run aiyo-draw list-sheets
uv run aiyo-draw preview A-151 --out .aiyo_preview
uv run aiyo-draw new-sheet --discipline struct --id S-101 --title "Core Transfer Beam Plan" --title-zh "核心筒轉移樑平面圖" --scale 50
```

## G+9 concept review

Install Chrome, Poppler and Open PDF Studio Desktop on macOS. Start Studio with local MCP enabled. Leave its active tab unchanged during printing. Run from the repository root.

```sh
uv sync --locked --all-packages
uv run --all-packages aiyo-draw "$STUDY" --revision R01
```

STUDY points to the private study folder containing CADs/Parameters/design_parameters.json and drawing_profile.json. Use the next unused Rnn. This first template is specific to the coordinated input shape of the G+9 study. It generates a concept review only. The original 3D preview is optional and recorded by digest. See the workflow for release gates.
