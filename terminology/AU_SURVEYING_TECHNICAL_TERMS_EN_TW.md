---
doc_type: terminology_registry
id: TERM-AU-SURVEYING
title: AU Surveying Technical Terms (EN / 繁中)
status: Draft
version: "1.0"
updated_at: "2026-12-18"
scope: AU
related: "./README.md"
---

# TERM-AU-SURVEYING · AU Surveying Technical Terms (EN / 繁中)

Surveying and elevation vocabulary: surface and terrain models, the Australian height datum, and aerial survey accuracy indicators.

**Anchor policy.** Every term carries two explicit anchors: the canonical `#<id>` and the legacy `#<id>-zh`. Links written before 2026-12-18 use the legacy form and keep working; new links should use the canonical form. Anchors are explicit `<a id>` tags, so rewording a heading never breaks a link.

**Currency.** Planning instruments and standards change. Every entry records its source and carries a status. An entry leaves Draft only after its source instrument has been checked and dated. Verify against the instrument in force before relying on a definition; nothing here is legal or planning advice.

## Index

| Anchor | Abbreviation | English | 繁體中文 | Status |
|---|---|---|---|---|
| [`#dsm`](#dsm) | DSM | Digital Surface Model | 數值地表模型 | Draft |
| [`#dtm`](#dtm) | DTM | Digital Terrain Model | 數值地形模型 | Draft |
| [`#dem`](#dem) | DEM | Digital Elevation Model | 數值高程模型 | Draft |
| [`#ahd`](#ahd) | AHD | Australian Height Datum | 澳洲高程基準 | Draft |
| [`#rl`](#rl) | RL | Reduced Level | 相對高程 | Draft |
| [`#ngl`](#ngl) | NGL | Natural Ground Level | 自然地表高程 | Draft |
| [`#ffl`](#ffl) | FFL | Finished Floor Level | 完成面樓板高程 | Draft |
| [`#gsd`](#gsd) | GSD | Ground Sample Distance | 地面取樣距離 | Draft |
| [`#gcp`](#gcp) | GCP | Ground Control Point | 地面控制點 | Draft |
| [`#rtk`](#rtk) | RTK | Real-Time Kinematic | 即時動態差分定位 | Draft |

## Terms

<a id="dsm"></a><a id="dsm-zh"></a>
### DSM · Digital Surface Model ｜ 數值地表模型

- **English** — Digital Surface Model
- **Abbreviation** — DSM
- **Meaning** — A model of the topmost surface, including roofs, tree canopy, vehicles and poles. It must not be used as natural ground level.
- **意義** — 記錄地表最頂層表面的高程模型，包含屋頂、樹冠、車輛與電線桿等地上物；不可直接當作自然地表使用。
- **Source** — [surveying_and_elevation_terms.md](AU/NSW_Construction_and_DA_Terminology/surveying_and_elevation_terms.md) section 1
- **Scope / Status** — AU · Draft

<a id="dtm"></a><a id="dtm-zh"></a>
### DTM · Digital Terrain Model ｜ 數值地形模型

- **English** — Digital Terrain Model
- **Abbreviation** — DTM
- **Meaning** — A bare-earth surface model with buildings, trees and vehicles removed.
- **意義** — 濾除建築物、樹木與車輛後，只保留裸地表面的高程模型。
- **Source** — [surveying_and_elevation_terms.md](AU/NSW_Construction_and_DA_Terminology/surveying_and_elevation_terms.md) section 1
- **Scope / Status** — AU · Draft

<a id="dem"></a><a id="dem-zh"></a>
### DEM · Digital Elevation Model ｜ 數值高程模型

- **English** — Digital Elevation Model
- **Abbreviation** — DEM
- **Meaning** — A generic term for a raster elevation model. Products labelled DEM in Australian government data usually mean a bare-earth DTM; check the surface_type metadata before use.
- **意義** — 高程柵格模型的統稱；澳洲政府圖資中標示為 DEM 的產品通常指裸地 DTM，使用前須核對中繼資料的 surface_type。
- **Source** — [surveying_and_elevation_terms.md](AU/NSW_Construction_and_DA_Terminology/surveying_and_elevation_terms.md) section 1
- **Scope / Status** — AU · Draft

<a id="ahd"></a><a id="ahd-zh"></a>
### AHD · Australian Height Datum ｜ 澳洲高程基準

- **English** — Australian Height Datum
- **Abbreviation** — AHD
- **Meaning** — The national height datum. 0.000 m AHD is the mean sea level of 30 tide gauges observed 1966 to 1968. NSW drawings, flood planning levels and surveys are expressed as RL in metres AHD.
- **意義** — 澳洲全國統一的高程基準面；0.000 m AHD 為 1966 至 1968 年 30 個驗潮站的平均海平面。NSW 送件圖說、淹水規劃高程與測量圖都標示為 AHD 高程。
- **Source** — [surveying_and_elevation_terms.md](AU/NSW_Construction_and_DA_Terminology/surveying_and_elevation_terms.md) section 2
- **Scope / Status** — AU · Draft

<a id="rl"></a><a id="rl-zh"></a>
### RL · Reduced Level ｜ 相對高程

- **English** — Reduced Level
- **Abbreviation** — RL
- **Meaning** — A vertical height relative to a stated datum, usually AHD, written for example as RL 28.45.
- **意義** — 相對於指定基準面（通常為 AHD）的垂直高度標註，例如 RL 28.45。
- **Source** — [surveying_and_elevation_terms.md](AU/NSW_Construction_and_DA_Terminology/surveying_and_elevation_terms.md) section 2
- **Scope / Status** — AU · Draft

<a id="ngl"></a><a id="ngl-zh"></a>
### NGL · Natural Ground Level ｜ 自然地表高程

- **English** — Natural Ground Level
- **Abbreviation** — NGL
- **Meaning** — The existing natural ground level before development. NSW height controls are measured vertically from existing ground level to the highest point of the building.
- **意義** — 基地開發前的既有自然地表高度；NSW 建築高度限制由現況地表垂直量測至建築最高點。
- **Source** — [surveying_and_elevation_terms.md](AU/NSW_Construction_and_DA_Terminology/surveying_and_elevation_terms.md) section 2
- **Scope / Status** — AU-NSW · Draft

<a id="ffl"></a><a id="ffl-zh"></a>
### FFL · Finished Floor Level ｜ 完成面樓板高程

- **English** — Finished Floor Level
- **Abbreviation** — FFL
- **Meaning** — The finished indoor floor level of a storey, used to check flood planning levels and accessible thresholds.
- **意義** — 各樓層鋪面完成後的室內地板高程，用於檢核防洪最低地板高程與無障礙銜接。
- **Source** — [surveying_and_elevation_terms.md](AU/NSW_Construction_and_DA_Terminology/surveying_and_elevation_terms.md) section 2
- **Scope / Status** — AU · Draft

<a id="gsd"></a><a id="gsd-zh"></a>
### GSD · Ground Sample Distance ｜ 地面取樣距離

- **English** — Ground Sample Distance
- **Abbreviation** — GSD
- **Meaning** — The ground width represented by one pixel in an orthophoto. It measures resolution, not absolute positional accuracy.
- **意義** — 空拍正射影像中單一像素對應的真實地面寬度；代表解析度，不等於絕對定位精度。
- **Source** — [surveying_and_elevation_terms.md](AU/NSW_Construction_and_DA_Terminology/surveying_and_elevation_terms.md) section 3
- **Scope / Status** — AU · Draft

<a id="gcp"></a><a id="gcp-zh"></a>
### GCP · Ground Control Point ｜ 地面控制點

- **English** — Ground Control Point
- **Abbreviation** — GCP
- **Meaning** — A surveyed, identifiable ground marker used to register an aerial point cloud to true coordinates and AHD heights.
- **意義** — 地面上預先量測精準座標的可辨識標記點，用來將空拍點雲校正到真實座標與 AHD 高程。
- **Source** — [surveying_and_elevation_terms.md](AU/NSW_Construction_and_DA_Terminology/surveying_and_elevation_terms.md) section 3
- **Scope / Status** — AU · Draft

<a id="rtk"></a><a id="rtk-zh"></a>
### RTK · Real-Time Kinematic ｜ 即時動態差分定位

- **English** — Real-Time Kinematic
- **Abbreviation** — RTK
- **Meaning** — Real-time differential correction from a base station, reducing aerial positioning error from metres to centimetres.
- **意義** — 透過基地台即時修正衛星誤差的技術，可將空拍定位誤差由公尺級縮小至公分級。
- **Source** — [surveying_and_elevation_terms.md](AU/NSW_Construction_and_DA_Terminology/surveying_and_elevation_terms.md) section 3
- **Scope / Status** — AU · Draft
