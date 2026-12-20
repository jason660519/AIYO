---
doc_type: terminology_registry
id: TERM-AU-CAD-DRAWING
title: AU CAD Drawing Technical Terms (EN / 繁中)
status: Draft
version: "1.1"
updated_at: "2026-12-19"
scope: AU drawing pipeline
related: "./README.md"
---

# TERM-AU-CAD-DRAWING · AU CAD Drawing Technical Terms (EN / 繁中)

Drawing and model exchange vocabulary for the CAD pipeline: sheets, views, formats, the parameter file and the coordinate convention.

**Anchor policy.** Every term carries two explicit anchors: the canonical `#<id>` and the legacy `#<id>-zh`. Links written before 2026-12-18 use the legacy form and keep working; new links should use the canonical form. Anchors are explicit `<a id>` tags, so rewording a heading never breaks a link.

**Currency.** Planning instruments and standards change. Every entry records its source and carries a status. An entry leaves Draft only after its source instrument has been checked and dated. Verify against the instrument in force before relying on a definition; nothing here is legal or planning advice.

## Index

| Anchor | Abbreviation | English | 繁體中文 | Status |
|---|---|---|---|---|
| [`#bim`](#bim) | BIM | Building Information Modeling | 建築資訊模型 | Draft |
| [`#sheet`](#sheet) | — | Drawing sheet | 圖紙 | Draft |
| [`#north-up`](#north-up) | — | North-up view | 北向朝上視圖 | Draft |
| [`#revision-stamp`](#revision-stamp) | — | Revision stamp | 版次戳記 | Draft |
| [`#print-scale`](#print-scale) | — | Print scale | 出圖比例 | Draft |
| [`#glb`](#glb) | GLB | GLB model | GLB 模型 | Draft |
| [`#dxf`](#dxf) | DXF | DXF exchange file | DXF 交換檔 | Draft |
| [`#svg`](#svg) | SVG | SVG vector source | SVG 向量原始檔 | Draft |
| [`#envelope-preview`](#envelope-preview) | — | Envelope preview | 外框預覽 | Draft |
| [`#design-parameters`](#design-parameters) | — | design_parameters.json | 設計參數檔 | Draft |
| [`#coordinate-convention`](#coordinate-convention) | — | Coordinate convention | 座標慣例 | Draft |
| [`#cad-rl`](#cad-rl) | RL | Reduced level | 基準標高 | Draft |
| [`#cad-ffl`](#cad-ffl) | FFL | Finished floor level | 完成地坪標高 | Draft |
| [`#cad-fcl`](#cad-fcl) | FCL | Finished ceiling level | 完成天花標高 | Draft |
| [`#cad-rc`](#cad-rc) | RC | Reinforced concrete | 鋼筋混凝土 | Draft |
| [`#cad-pc`](#cad-pc) | PC | Precast concrete | 預鑄混凝土 | Draft |
| [`#cad-dpc`](#cad-dpc) | DPC | Damp-proof course | 防潮層 | Draft |
| [`#cad-dpm`](#cad-dpm) | DPM | Damp-proof membrane | 防潮膜 | Draft |
| [`#cad-bwk`](#cad-bwk) | BWK | Brickwork | 磚砌體 | Draft |
| [`#cad-dg`](#cad-dg) | DG | Double glazing | 雙層玻璃 | Draft |
| [`#cad-fw`](#cad-fw) | FW | Floor waste | 地排 | Draft |
| [`#cad-w`](#cad-w) | W | Window | 窗 | Draft |
| [`#cad-d`](#cad-d) | D | Door | 門 | Draft |

## Terms

<a id="bim"></a><a id="bim-zh"></a>
### BIM · Building Information Modeling ｜ 建築資訊模型

- **English** — Building Information Modeling
- **Abbreviation** — BIM
- **Meaning** — A model-based exchange of building information. The engineering workflow adds BIM exchange or extensions only when the deliverable requires them.
- **意義** — 以模型為基礎的建築資訊交換；工程流程只在交付需要時才加入 BIM 交換或擴充套件。
- **Source** — [AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_Feasibility_Report_Service/AI_ARCHITECTURE_ENGINEERING_WORKFLOW.md) step 04
- **Scope / Status** — Project · Draft

<a id="sheet"></a><a id="sheet-zh"></a>
### Drawing sheet ｜ 圖紙

- **English** — Drawing sheet
- **Abbreviation** — none
- **Meaning** — One printable page of a drawing set. Sheets are extracted from the vector source and reviewed in a browser at print scale before issue.
- **意義** — 圖說中可列印的單頁；由向量原始檔抽出，發行前於瀏覽器以出圖比例審閱。
- **Source** — [drawing_workflow.md](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/docs/drawing_workflow.md) stage 6
- **Scope / Status** — Project · Draft

<a id="north-up"></a><a id="north-up-zh"></a>
### North-up view ｜ 北向朝上視圖

- **English** — North-up view
- **Abbreviation** — none
- **Meaning** — A view oriented with north at the top. The massing preview contract requires a north-up view alongside a street view and an isometric view.
- **意義** — 以北向朝上的視圖；量體預覽契約要求產出北向朝上、街景與等角三種視圖。
- **Source** — [drawing_workflow.md](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/docs/drawing_workflow.md) stage 3
- **Scope / Status** — Project · Draft

<a id="revision-stamp"></a><a id="revision-stamp-zh"></a>
### Revision stamp ｜ 版次戳記

- **English** — Revision stamp
- **Abbreviation** — none
- **Meaning** — The revision mark on a sheet. The review gate checks scale, north orientation and the revision stamp before a sheet is issued.
- **意義** — 圖紙上的版次標記；審閱關卡在發行前檢查比例、指北與版次戳記。
- **Source** — [drawing_workflow.md](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/docs/drawing_workflow.md) stage 6
- **Scope / Status** — Project · Draft

<a id="print-scale"></a><a id="print-scale-zh"></a>
### Print scale ｜ 出圖比例

- **English** — Print scale
- **Abbreviation** — none
- **Meaning** — The scale at which a sheet is printed and reviewed. Sheets are inspected at print scale against known dimensions.
- **意義** — 圖紙列印與審閱時採用的比例；審閱時以出圖比例對照已知尺寸。
- **Source** — [drawing_workflow.md](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/docs/drawing_workflow.md) stage 6
- **Scope / Status** — Project · Draft

<a id="glb"></a><a id="glb-zh"></a>
### GLB · GLB model ｜ GLB 模型

- **English** — GLB model
- **Abbreviation** — GLB
- **Meaning** — The binary glTF model format used for the shared preview model and for local 3D viewing.
- **意義** — 用於共用預覽模型與本機 3D 檢視的 glTF 二進位模型格式。
- **Source** — [drawing_workflow.md](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/docs/drawing_workflow.md) stages 3 and 6
- **Scope / Status** — Project · Draft

<a id="dxf"></a><a id="dxf-zh"></a>
### DXF · DXF exchange file ｜ DXF 交換檔

- **English** — DXF exchange file
- **Abbreviation** — DXF
- **Meaning** — The CAD exchange format used when drawings leave the pipeline for other CAD software.
- **意義** — 圖紙離開本流程、進入其他 CAD 軟體時使用的交換格式。
- **Source** — [drawing_workflow.md](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/docs/drawing_workflow.md) stage 6
- **Scope / Status** — Project · Draft

<a id="svg"></a><a id="svg-zh"></a>
### SVG · SVG vector source ｜ SVG 向量原始檔

- **English** — SVG vector source
- **Abbreviation** — SVG
- **Meaning** — The canonical vector source of the drawing pipeline. Printable sheets are generated from it.
- **意義** — 圖紙流程的正規向量原始檔；可列印圖紙由它產生。
- **Source** — [drawing_workflow.md](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/docs/drawing_workflow.md) stage 6
- **Scope / Status** — Project · Draft

<a id="envelope-preview"></a><a id="envelope-preview-zh"></a>
### Envelope preview ｜ 外框預覽

- **English** — Envelope preview
- **Abbreviation** — none
- **Meaning** — A massing preview of the building envelope. It is never certified GFA, statutory compliance or a construction drawing.
- **意義** — 建築外框的量體預覽；絕不等同已認證的 GFA、法定合規或施工圖說。
- **Source** — [drawing_workflow.md](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/docs/drawing_workflow.md) stage 3
- **Scope / Status** — Project · Draft

<a id="design-parameters"></a><a id="design-parameters-zh"></a>
### design_parameters.json ｜ 設計參數檔

- **English** — design_parameters.json
- **Abbreviation** — none
- **Meaning** — The single source-of-truth parameter file holding site dimensions, setbacks, storey heights, basement levels, parking targets and dwelling mix.
- **意義** — 記載基地尺寸、退縮、層高、地下室層數、停車目標與戶型配比的唯一參數來源檔。
- **Source** — [drawing_workflow.md](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/docs/drawing_workflow.md) stage 2
- **Scope / Status** — Project · Draft

<a id="coordinate-convention"></a><a id="coordinate-convention-zh"></a>
### Coordinate convention ｜ 座標慣例

- **English** — Coordinate convention
- **Abbreviation** — none
- **Meaning** — The local metre convention of the drawing pipeline: x east, y north, z up, with ground at elevation 0.0 m, upper storeys positive and basements negative.
- **意義** — 圖紙流程的本機公尺慣例：x 向東、y 向北、z 向上，地面高程 0.0 m，地面以上為正、地下室為負。
- **Source** — [drawing_workflow.md](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/docs/drawing_workflow.md) stage 2
- **Scope / Status** — Project · Draft

<a id="cad-rl"></a><a id="cad-rl-zh"></a>
### RL · Reduced level ｜ 基準標高

- **English** — Reduced level
- **Abbreviation** — RL
- **意義** — 基準標高
- **Source** — AS 1100.301—2008 §2.8, Tables 2.4–2.5 · 2026-12-19
- **Scope / Status** — AU · Draft

<a id="cad-ffl"></a><a id="cad-ffl-zh"></a>
### FFL · Finished floor level ｜ 完成地坪標高

- **English** — Finished floor level
- **Abbreviation** — FFL
- **意義** — 完成地坪標高
- **Source** — AS 1100.301—2008 §2.8, Tables 2.4–2.5 · 2026-12-19
- **Scope / Status** — AU · Draft

<a id="cad-fcl"></a><a id="cad-fcl-zh"></a>
### FCL · Finished ceiling level ｜ 完成天花標高

- **English** — Finished ceiling level
- **Abbreviation** — FCL
- **意義** — 完成天花標高
- **Source** — AS 1100.301—2008 §2.8, Tables 2.4–2.5 · 2026-12-19
- **Scope / Status** — AU · Draft

<a id="cad-rc"></a><a id="cad-rc-zh"></a>
### RC · Reinforced concrete ｜ 鋼筋混凝土

- **English** — Reinforced concrete
- **Abbreviation** — RC
- **意義** — 鋼筋混凝土
- **Source** — AS 1100.301—2008 §2.8, Tables 2.4–2.5 · 2026-12-19
- **Scope / Status** — AU · Draft

<a id="cad-pc"></a><a id="cad-pc-zh"></a>
### PC · Precast concrete ｜ 預鑄混凝土

- **English** — Precast concrete
- **Abbreviation** — PC
- **意義** — 預鑄混凝土
- **Source** — AS 1100.301—2008 §2.8, Tables 2.4–2.5 · 2026-12-19
- **Scope / Status** — AU · Draft

<a id="cad-dpc"></a><a id="cad-dpc-zh"></a>
### DPC · Damp-proof course ｜ 防潮層

- **English** — Damp-proof course
- **Abbreviation** — DPC
- **意義** — 防潮層
- **Source** — AS 1100.301—2008 §2.8, Tables 2.4–2.5 · 2026-12-19
- **Scope / Status** — AU · Draft

<a id="cad-dpm"></a><a id="cad-dpm-zh"></a>
### DPM · Damp-proof membrane ｜ 防潮膜

- **English** — Damp-proof membrane
- **Abbreviation** — DPM
- **意義** — 防潮膜
- **Source** — AS 1100.301—2008 §2.8, Tables 2.4–2.5 · 2026-12-19
- **Scope / Status** — AU · Draft

<a id="cad-bwk"></a><a id="cad-bwk-zh"></a>
### BWK · Brickwork ｜ 磚砌體

- **English** — Brickwork
- **Abbreviation** — BWK
- **意義** — 磚砌體
- **Source** — AS 1100.301—2008 §2.8, Tables 2.4–2.5 · 2026-12-19
- **Scope / Status** — AU · Draft

<a id="cad-dg"></a><a id="cad-dg-zh"></a>
### DG · Double glazing ｜ 雙層玻璃

- **English** — Double glazing
- **Abbreviation** — DG
- **意義** — 雙層玻璃
- **Source** — AS 1100.301—2008 §2.8, Tables 2.4–2.5 · 2026-12-19
- **Scope / Status** — AU · Draft

<a id="cad-fw"></a><a id="cad-fw-zh"></a>
### FW · Floor waste ｜ 地排

- **English** — Floor waste
- **Abbreviation** — FW
- **意義** — 地排
- **Source** — AS 1100.301—2008 §2.8, Tables 2.4–2.5 · 2026-12-19
- **Scope / Status** — AU · Draft

<a id="cad-w"></a><a id="cad-w-zh"></a>
### W · Window ｜ 窗

- **English** — Window
- **Abbreviation** — W
- **意義** — 窗
- **Source** — AS 1100.301—2008 §2.8, Tables 2.4–2.5 · 2026-12-19
- **Scope / Status** — AU · Draft

<a id="cad-d"></a><a id="cad-d-zh"></a>
### D · Door ｜ 門

- **English** — Door
- **Abbreviation** — D
- **意義** — 門
- **Source** — AS 1100.301—2008 §2.8, Tables 2.4–2.5 · 2026-12-19
- **Scope / Status** — AU · Draft
