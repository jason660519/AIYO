# Australia, New South Wales — Property CAD Drawing Service

Service workspace for NSW architectural and engineering CAD drawing generation (Sculta massing previews, Blender + Python 3D modelling, and SVG/PDF/DXF sheet extraction).

## Documentation

- [docs/drawing_workflow.md](./docs/drawing_workflow.md) — End-to-end drawing pipeline, Mermaid flowchart, stage gates (`G0–G5`), and data contracts.
- [docs/user_input_output_guide.md](./docs/user_input_output_guide.md) — Standard `input/` and `output/` workspace template, required user inputs, and future DB/Object Storage mapping.
- [templates/project_workspace/](./templates/project_workspace/) — Reusable starter folder template for local project runs.

> Implementation status: Scaffold — core 3D preview (`Sculta`) and PDF utilities currently live in [`packages/All_Countries_Shared`](../../../packages/All_Countries_Shared/).
