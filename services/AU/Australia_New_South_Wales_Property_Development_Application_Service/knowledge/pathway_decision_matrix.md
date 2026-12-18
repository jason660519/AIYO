# Approval Pathway Decision Matrix — State (SSD) vs Local Council DA

## Part 1 — English instructions for AI agents

**Cost correction · 2026-12-16.** This takes precedence over generic historical cost references below. Under [PS 25-004](https://www.planning.nsw.gov.au/sites/default/files/2025-10/planning-circular-ps-25-004-changes-to-how-development-costs-are-calculated-for-planning-purposes.pdf), use the original portal submission date for modifications. Before 4 March 2024 use [capital investment value](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#civ) for legacy value tests. From that date use [estimated development cost](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#edc-zh) excluding tax on goods and services. Missing dates in the transition year block monetary checks. Schedule 1 clause 26A uses the residential component and requires independent applicability and permissibility evidence. Check the instrument in force. Do not substitute total or non-residential cost.

- **Version**: v1.0 ｜ **As-at**: 2026-12-15
- **Purpose**: Decide whether any given development should take the **State ([State significant development (SSD)](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#ssd-zh))** or **Local Council (Local DA)** pathway, and fully compare the two on document set, format, process and timeframes; also make a **dual-track (year of lodgement + current 2026)** pathway determination for each template case under `output/templates/`.

> The criteria rest on **EP&A Act 1979 s4.36** and **[State Environmental Planning Policy (SEPP)](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#sepp-zh) (Planning Systems) 2021 Schedule 1/2/6**. Monetary criteria rely on **CIV / [Estimated development cost (EDC)](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#edc-zh)** (to be issued by a QS).

---

## 1. Decision Tree

```
Development proposal
  ├─ Falls within a category in SEPP (Planning Systems) 2021 Schedule 1/2 and meets that category's CIV threshold?
  │     └─ Yes → SSD (state significant; Minister / IPC decides)
  ├─ Designated by the Minister under s4.36(3) Ministerial Order (including HDA)?
  │     └─ Yes → SSD
  ├─ Falls within Schedule 6 (RSD): general development CIV > $30M / specified categories > $5M / $10M–$30M referred by the applicant after 120 days?
  │     └─ Yes → RSD (regionally significant; still a Local DA, decided by the LPP / former Panel)
  └─ None of the above → Local DA (Council / LPP decides)
```

**Must remember**: `RSD ≠ SSD`. [Regionally significant development (RSD)](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#rsd-zh) is a Local DA with a "different determiner" and is still assessed under **s4.15**.

---

## 2. Thresholds

| Criterion | SSD (state significant) | RSD (regionally significant) | Local DA |
|---|---|---|---|
| Primary basis | SEPP PS 2021 Sch 1/2; s4.36 | SEPP PS 2021 Sch 6 | Below thresholds |
| Residential (in-fill affordable) | CIV **> $75M** (GS) / **> $30M** (regional), and ≥15% affordable | — | — |
| Residential (seniors / public AHO·LAHC) | **> $30M** or LAHC **> 75 dwellings** | — | — |
| Build-to-rent | **> $50M** (GS) / **> $30M** (elsewhere) | — | — |
| General development (residential / commercial / retail) | **Not** established by dollar value alone | CIV **> $30M** | < $30M |
| Hotel / Commercial (cultural recreation tourist) | **> $100M** (remote sensitive > $10M) | — | — |
| Specified categories | — | **> $5M** (council-related, Crown, private infra, eco-tourism, etc.) | — |
| Other triggers | Minister / HDA designation; TOD accelerated precincts | designated development; coastal protection works; $10M–$30M referred after 120 days | — |
| Exceptions | — | City of Sydney excluded | — |
| Determiner | Minister / [Independent Planning Commission (IPC)](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#ipc-zh) | LPP (from 2026-01-16 mostly decided by the LPP on behalf of the panel) | Council / LPP |

---

## 3. Document Set: Common vs Differentiated

| Aspect | SSD | Local DA |
|---|---|---|
| **Main document** | **[Environmental impact statement (EIS)](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#eis-zh)** + **Scoping Report** + **[Secretary's environmental assessment requirements (SEARs)](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#sears-zh)** (preliminary) | **[Statement of environmental effects (SEE)](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#see-zh)** (Statement of Environmental Effects) |
| **Preliminary procedure** | **Mandatory**: Scoping → SEARs → EIS | Optional: pre-DA, DIP, pre-lodgement |
| **Compliance-table focus** | SEARs Compliance Table; Statutory Compliance Table; [Development Control Plan (DCP)](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#dcp-zh) Compliance Table (**not mandatory**) | [Local Environmental Plan (LEP)](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#lep-zh) / DCP compliance table (`Control｜Requirement｜Proposed｜Complies`) |
| **Appendix numbering** | **Appendix A–ZZ** (double-letter method) | `Appendix N` / `Attachment N` / `NN.` prefix |
| **Jurisdiction** | NSW + local + **Commonwealth (EPBC Act)** | NSW + local (LEP / DCP) |
| **Exhibition and response** | Public exhibition (≥28 days, 14 days for residential) + **[Response to submissions (RtS)](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#rts-zh) Report** | Council Community Participation Plan |
| **[Building Sustainability Index (BASIX)](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#basix-zh) / [Design verification statement (DVS)](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#dvs-zh)** | Per SEARs; apartments still require a DVS | Residential requires BASIX; apartments require a DVS / [Apartment Design Guide (ADG)](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#adg-zh) cross-reference |
| **Closing documents** | Assessment Report, Instrument of Consent, Consolidated Consent, Notice of Determination | Council Assessment Report, Determination & SOR, Record of Briefing, Panel Declarations |
| **Modification** | **Modification (s4.55)**: Mod Report, Consolidated Consent, Stamped Plans | Mostly a new DA |
| **Common items** | Architectural drawings (A1), Site Analysis, landscape, civil/stormwater, transport, noise, geotechnical, waste, accessibility, SEPP 65 / ADG evidence; all centre on s4.15 | Same as left |

---

## 4. Process and Timeframes

| Item | SSD | Local DA |
|---|---|---|
| Lodgement entry | NSW Planning Portal — **Major Projects** | NSW Planning Portal → Council |
| Rejection of incomplete submissions | May be returned **within 14 days** of receipt | Reject incomplete submissions or raise a processing fee within 14 days |
| Public exhibition | **≥28 days** (**14 days for related residential**) | Per Council Community Participation Plan |
| Statutory assessment period (Reg 91) | **90 days** | General **40 days**; designated/integrated/concurrence **60 days** |
| Clock stop | Clock stops if additional information is requested within 25 days after lodgement | Same as left |
| Preliminary document lapse | EIS lapses if not lodged **within 2 years** after SEARs (**9 months** for HDA residential) | — |
| Determiner | Minister / IPC | Council / LPP |
| Fees | fee schedule Part 5/6 (by CIV/dwellings) | Sch 4 (by EDC; > $3M requires a detailed cost report) |

---

## 5. Format

| Item | SSD | Local DA (Penrith) |
|---|---|---|
| Copies | Mainly electronic lodgement | **At least 6 complete sets**; CD/PDF |
| Archival binding | — | Archival recording bound as a single volume, **A4 ×2** + electronic media |
| Drawing sizes | A1 (template observation) | A1 (template observation); Archival recommends A4 |
| Scales | 1:100 / 1:200 / 1:400 / 1:500 | Landscape only 1:100/1:200; ESCP 1:500+ |
| Naming | `Appendix <AA> - <DocType>.pdf` | `Appendix N - <DocType> for DAyy nnnn - PPSSWC-nn.pdf`, etc. |
| Penrith special rules | — | Plans must be merged, CAD prohibited, version naming (Lodgement Guidelines) |

---

## 6. Case-by-case pathway determination for `templates/` (dual-track)

> File counts are the top-level items in each folder (Atlassian additionally contains 38 subfolder files). Case numbers are taken from file names / document content. The **"current 2026"** column is a determination under the current regime; `*` indicates a presumption based on available data, to be verified against the QS cost.

| # | Folder | Pathway in year of lodgement | Case number | File count | SEE / EIS | Compliance table | Current (2026) determination |
|---|---|---|---|---|---|---|---|
| 1 | 五層公寓-14 Phillip Street St Marys…2020 | Local DA (Panel) | DA20-0041 / PPSSWC-54 | 15 | No SEE seen | No standalone (Cl 4.6 in Appx 5) | Local DA → LPP* |
| 2 | 四層公寓-23 Lethbridge Street St Marys-2020 | Local DA (Panel) | DA19-0499 / PPSSWC-13 | 14 | No SEE seen | None (only Assessment Report) | Local DA → LPP* |
| 3 | 六層-96-98 Lethbridge & 42-46 Evan St Penrith-2022 | Local DA (Panel) | DA20-0824 / PPSSWC-121 | 37 | Yes (Appx 4) | Yes (DCP table) | Local DA → LPP* |
| 4 | 八層-Shop Top Housing 41-43 Forbes St Liverpool | Local DA (design review) | 2018SSW022 | 19 | Yes (09.) | Yes (3 tables) | Local DA* |
| 5 | 八層公寓-180 GWH Kingswood…2022 | Local DA (Panel) | DA21-0945 / PPSSWC-214 | 23 | Yes (Att 4) | Yes (various columns) | Local DA → LPP* |
| 6 | 十層公寓-172 Lord Sheffield Circuit Penrith…2022 | Local DA (Panel) | DA22-1086 / PPSSWC-298 | 44 | Yes (Att 3) | Yes (ADG table) | Local DA → LPP* |
| 7 | 31層公寓-184 Lord Sheffield Circuit Penrith…2022 | Local DA (Panel) | DA22-0214 / PPSSWC-236 & 237 | 40 | Yes (Att 1) | Yes (LEP/DCP/ADG tables) | Local DA (high rise); if CIV > $30M it is RSD → LPP* |
| 8 | 48層公寓-614-632 High Street, Penrith | **SSD** | **SSD-99780457** | 71 | EIS | SEARs/Statutory/DCP tables | **SSD** |
| 9 | Atlassian - Office and Hotel Development | **SSD** | **SSD-10405** | 117 | EIS | SEARs/WGDG tables | **SSD** |
| 10 | 37層公寓-被否決 TOGA-634-638 High Street | Local DA (refused) | DA20-0148 / PPSSWC-65 | 38 | Yes (Appx A1) | Yes (Council LEP table) | Local DA → LPP* |
| 11 | 45層公寓-被否決 UPG-614-632 High Street…2021 | Local DA (refused) | DA20-0167 / PPSSWC-69 | 35 | Yes (Appx A) | Yes (Council LEP table) | Local DA → LPP* |
| — | (top level) Lumina Apartments, Penrith – Case study.pdf | Design case study | — | 1 | N/A | N/A | N/A (not a lodgement pack) |

### 6.1 Determination notes
- **Only #8 and #9 are SSD**; the rest are all Local DAs (mostly RSD decided by a Panel) or rejected Local DAs.
- Cases decided by **SWCPP (PPSSWC)** during 2020–2022, under the **current regime**, are **mostly decided by the Penrith LPP on behalf of the panel from 2026-01-16** (where an LPP applies); from 2026-12-31 the Sydney District Panels' functions transfer.
- **Do not misclassify a PPSSWC case as SSD.** `PPSSWC-nn` is a Panel case number, not SSD.
- #7 (184 Lord Sheffield, 31 storeys), if CIV > $30M, is **RSD** (determiner LPP) under the current regime, not SSD.

---

## 7. Sources

| Item | Source |
|---|---|
| SSD thresholds / categories | EP&A Act s4.36; SEPP (Planning Systems) 2021 Sch 1/2; State Significant Development Guidelines |
| RSD thresholds / jurisdiction | SEPP (Planning Systems) 2021 **Sch 6**; NSW Planning "Regionally significant development" |
| Planning panel reform | NSW Planning "Sydney district and regional planning panels"; Planning System Reforms Act 2025 first commencement explanation |
| In-fill affordable / BTR / seniors / HDA | Housing SEPP; Practice Note; HDA EOI / SSD criteria |
| Time limit / exhibition / fees | EP&A Regulation 2021 Reg 91, Sch 4; Planning fee schedule; Community Participation Plan |
| Penrith-specific | Penrith Council "Local Planning Panel" "Lodge DAs online" "Application Lodgement Guidelines" |
| Template evidence | `CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/` case file names, SEE, compliance tables, Panel determinations |

> This table is current as at the **2026-12-15** enquiry. Monetary determinations (`*`) must be verified against a QS-issued CIV.

## Part 2 — 審批管道判定對照總表｜Approval Pathway Decision Matrix — State (SSD) vs Local Council DA / Bilingual guide for engineers

**成本更正 · 2026-12-16。** 本段優先於下方歷史成本通稱。依 [PS 25-004](https://www.planning.nsw.gov.au/sites/default/files/2025-10/planning-circular-ps-25-004-changes-to-how-development-costs-are-calculated-for-planning-purposes.pdf)，修改案回看原申請的平台提交日。2024 年 3 月 4 日前舊制門檻採[資本投資價值](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#civ)，當日起採未稅[預估開發成本](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#edc-zh)。跨制年度缺確切日期時暫停金額判定。附表一第 26A 條採住宅部分，另核實適用性與允許性。須查當時法規，不用整案或非住宅金額替代。

**Cost correction · 2026-12-16.** This takes precedence over generic historical cost references below. Under [PS 25-004](https://www.planning.nsw.gov.au/sites/default/files/2025-10/planning-circular-ps-25-004-changes-to-how-development-costs-are-calculated-for-planning-purposes.pdf), use the original portal submission date for modifications. Before 4 March 2024 use [capital investment value](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#civ) for legacy value tests. From that date use [estimated development cost](../../../../terminology/AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md#edc-zh) excluding tax on goods and services. Missing dates in the transition year block monetary checks. Schedule 1 clause 26A uses the residential component and requires independent applicability and permissibility evidence. Check the instrument in force. Do not substitute total or non-residential cost.

- **文件版本 / Version**: v1.0｜**查詢基準日 / As-at**: 2026-12-15
- **用途 / Purpose**: 判定任一開發案應走 **州政府（SSD）** 或 **地方政府（Local DA）** 管道，並完整對照兩者之文件清單、格式、流程與時限差異；同時對 `output/templates/` 各範本案例做**雙軌（送審當年 + 現行 2026）** 管道判定。

- **Version**: v1.0 ｜ **As-at**: 2026-12-15
- **Purpose**: Decide whether any given development should take the **State (SSD)** or **Local Council (Local DA)** pathway, and fully compare the two on document set, format, process and timeframes; also make a **dual-track (year of lodgement + current 2026)** pathway determination for each template case under `output/templates/`.

> 判準以 **EP&A Act 1979 s4.36**、**SEPP (Planning Systems) 2021 Schedule 1/2/6** 為核心。金額類判準依 **CIV / EDC**（須由 QS 出具）。

> The criteria rest on **EP&A Act 1979 s4.36** and **SEPP (Planning Systems) 2021 Schedule 1/2/6**. Monetary criteria rely on **CIV / EDC** (to be issued by a QS).

---

## 1. Decision Tree / 判定決策樹

```
開發提案
  ├─ 落入 SEPP (Planning Systems) 2021 Schedule 1/2 之類別且達該類CIV門檻？
  │     └─ 是 → SSD（州重大；Minister / IPC 決定）
  ├─ 由 Minister 以 s4.36(3) Ministerial Order 指定（含 HDA）？
  │     └─ 是 → SSD
  ├─ 落入 Schedule 6（RSD）：一般開發 CIV > $30M／特定類別 > $5M／$10M–$30M 申請人120天後轉介？
  │     └─ 是 → RSD（區域重大；仍屬地方 DA，決定者為 LPP / 原 Panel）
  └─ 以上皆非 → Local DA（Council / LPP 決定）
```

```
Development proposal
  ├─ Falls within a category in SEPP (Planning Systems) 2021 Schedule 1/2 and meets that category's CIV threshold?
  │     └─ Yes → SSD (state significant; Minister / IPC decides)
  ├─ Designated by the Minister under s4.36(3) Ministerial Order (including HDA)?
  │     └─ Yes → SSD
  ├─ Falls within Schedule 6 (RSD): general development CIV > $30M / specified categories > $5M / $10M–$30M referred by the applicant after 120 days?
  │     └─ Yes → RSD (regionally significant; still a Local DA, decided by the LPP / former Panel)
  └─ None of the above → Local DA (Council / LPP decides)
```

**必記**：`RSD ≠ SSD`。RSD 是「決定者不同」的地方 DA，仍依 **s4.15** 評估。

**Must remember**: `RSD ≠ SSD`. RSD is a Local DA with a "different determiner" and is still assessed under **s4.15**.

---

## 2. Thresholds / 門檻對照

| 判準 | SSD（州重大） | RSD（區域重大） | Local DA |
|---|---|---|---|
| 主要依據 | SEPP PS 2021 Sch 1/2；s4.36 | SEPP PS 2021 Sch 6 | 門檻以下 |
| 住宅（in-fill affordable） | CIV **> $75M**（GS）／**> $30M**（regional），且 ≥15% affordable | — | — |
| 住宅（seniors / 公營 AHO·LAHC） | **> $30M** 或 LAHC **> 75 dwellings** | — | — |
| Build-to-rent | **> $50M**（GS）／**> $30M**（其他） | — | — |
| 一般開發（住宅／商業／零售） | **非** 單靠金額成立 | CIV **> $30M** | < $30M |
| Hotel / Commercial（文化康樂旅遊） | **> $100M**（偏遠敏感 > $10M） | — | — |
| 特定類別 | — | **> $5M**（council-related、Crown、private infra、eco-tourism 等） | — |
| 其他觸發 | 部長 / HDA 指定；TOD 加速區 | designated development；coastal protection works；$10M–$30M 120天轉介 | — |
| 例外 | — | City of Sydney 不適用 | — |
| 決定者 | Minister / IPC | LPP（2026-01-16 起多由 LPP 代 panel） | Council / LPP |

| Criterion | SSD (state significant) | RSD (regionally significant) | Local DA |
|---|---|---|---|
| Primary basis | SEPP PS 2021 Sch 1/2; s4.36 | SEPP PS 2021 Sch 6 | Below thresholds |
| Residential (in-fill affordable) | CIV **> $75M** (GS) / **> $30M** (regional), and ≥15% affordable | — | — |
| Residential (seniors / public AHO·LAHC) | **> $30M** or LAHC **> 75 dwellings** | — | — |
| Build-to-rent | **> $50M** (GS) / **> $30M** (elsewhere) | — | — |
| General development (residential / commercial / retail) | **Not** established by dollar value alone | CIV **> $30M** | < $30M |
| Hotel / Commercial (cultural recreation tourist) | **> $100M** (remote sensitive > $10M) | — | — |
| Specified categories | — | **> $5M** (council-related, Crown, private infra, eco-tourism, etc.) | — |
| Other triggers | Minister / HDA designation; TOD accelerated precincts | designated development; coastal protection works; $10M–$30M referred after 120 days | — |
| Exceptions | — | City of Sydney excluded | — |
| Determiner | Minister / IPC | LPP (from 2026-01-16 mostly decided by the LPP on behalf of the panel) | Council / LPP |

---

## 3. Document Set: Common vs Differentiated / 文件清單對照

| 面向 | SSD | Local DA |
|---|---|---|
| **主文件** | **EIS** + **Scoping Report** + **SEARs**（前置） | **SEE**（Statement of Environmental Effects） |
| **前置程序** | **必要**：Scoping → SEARs → EIS | 可選：pre-DA、DIP、pre-lodgement |
| **合規表重心** | SEARs Compliance Table；Statutory Compliance Table；DCP Compliance Table（**非強制**） | LEP / DCP 合規表（`Control｜Requirement｜Proposed｜Complies`） |
| **附錄編號** | **Appendix A–ZZ**（雙字母法） | `Appendix N` / `Attachment N` / `NN.` 前綴 |
| **法域** | NSW + 地方 + **Commonwealth（EPBC Act）** | NSW + 地方（LEP / DCP） |
| **展覽與回應** | 公開展覽（≥28 天，住宅 14 天）+ **RtS Report** | Council Community Participation Plan |
| **BASIX / DVS** | 依 SEARs；公寓仍須 DVS | 住宅須 BASIX；公寓須 DVS / ADG 對照 |
| **收尾文件** | Assessment Report、Instrument of Consent、Consolidated Consent、Notice of Determination | Council Assessment Report、Determination & SOR、Record of Briefing、Panel Declarations |
| **修改** | **Modification (s4.55)**：Mod Report、Consolidated Consent、Stamped Plans | 多以新 DA |
| **共同項** | 建築圖（A1）、Site Analysis、景觀、土木/雨水、交通、噪音、地質、廢物、無障礙、SEPP 65 / ADG 佐證；皆以 s4.15 為核心 | 同左 |

| Aspect | SSD | Local DA |
|---|---|---|
| **Main document** | **EIS** + **Scoping Report** + **SEARs** (preliminary) | **SEE** (Statement of Environmental Effects) |
| **Preliminary procedure** | **Mandatory**: Scoping → SEARs → EIS | Optional: pre-DA, DIP, pre-lodgement |
| **Compliance-table focus** | SEARs Compliance Table; Statutory Compliance Table; DCP Compliance Table (**not mandatory**) | LEP / DCP compliance table (`Control｜Requirement｜Proposed｜Complies`) |
| **Appendix numbering** | **Appendix A–ZZ** (double-letter method) | `Appendix N` / `Attachment N` / `NN.` prefix |
| **Jurisdiction** | NSW + local + **Commonwealth (EPBC Act)** | NSW + local (LEP / DCP) |
| **Exhibition and response** | Public exhibition (≥28 days, 14 days for residential) + **RtS Report** | Council Community Participation Plan |
| **BASIX / DVS** | Per SEARs; apartments still require a DVS | Residential requires BASIX; apartments require a DVS / ADG cross-reference |
| **Closing documents** | Assessment Report, Instrument of Consent, Consolidated Consent, Notice of Determination | Council Assessment Report, Determination & SOR, Record of Briefing, Panel Declarations |
| **Modification** | **Modification (s4.55)**: Mod Report, Consolidated Consent, Stamped Plans | Mostly a new DA |
| **Common items** | Architectural drawings (A1), Site Analysis, landscape, civil/stormwater, transport, noise, geotechnical, waste, accessibility, SEPP 65 / ADG evidence; all centre on s4.15 | Same as left |

---

## 4. Process and Timeframes / 流程與時限對照

| 項目 | SSD | Local DA |
|---|---|---|
| 送件入口 | NSW Planning Portal — **Major Projects** | NSW Planning Portal → Council |
| 不完整件退件 | 收件後 **14 天內** 可退回 | 14 天內拒絕不完整件或開立 processing fee |
| 公開展覽 | **≥28 天**（**相關住宅 14 天**） | 依 Council Community Participation Plan |
| 法定評估期（Reg 91） | **90 天** | 一般 **40 天**；designated/integrated/concurrence **60 天** |
| 停錶 | 遞交後 25 天內要求補件則停錶 | 同左 |
| 前置文件失效 | SEARs 後 **2 年**（HDA 住宅 **9 個月**)未遞 EIS 即失效 | — |
| 決定者 | Minister / IPC | Council / LPP |
| 費用 | fee schedule Part 5/6（依 CIV/戶數） | Sch 4（依 EDC；> $3M 需 detailed cost report） |

| Item | SSD | Local DA |
|---|---|---|
| Lodgement entry | NSW Planning Portal — **Major Projects** | NSW Planning Portal → Council |
| Rejection of incomplete submissions | May be returned **within 14 days** of receipt | Reject incomplete submissions or raise a processing fee within 14 days |
| Public exhibition | **≥28 days** (**14 days for related residential**) | Per Council Community Participation Plan |
| Statutory assessment period (Reg 91) | **90 days** | General **40 days**; designated/integrated/concurrence **60 days** |
| Clock stop | Clock stops if additional information is requested within 25 days after lodgement | Same as left |
| Preliminary document lapse | EIS lapses if not lodged **within 2 years** after SEARs (**9 months** for HDA residential) | — |
| Determiner | Minister / IPC | Council / LPP |
| Fees | fee schedule Part 5/6 (by CIV/dwellings) | Sch 4 (by EDC; > $3M requires a detailed cost report) |

---

## 5. Format / 格式對照

| 項目 | SSD | Local DA（Penrith） |
|---|---|---|
| 份數 | 電子送件為主 | **最少 6 份完整套**；CD/PDF |
| 存檔裝訂 | — | Archival recording 單一裝訂、**A4 ×2** + 電子媒介 |
| 圖紙尺寸 | A1（範本實測） | A1（範本實測）；Archival 建議 A4 |
| 比例尺 | 1:100 / 1:200 / 1:400 / 1:500 | Landscape 僅 1:100/1:200；ESCP 1:500+ |
| 命名 | `Appendix <AA> - <DocType>.pdf` | `Appendix N - <DocType> for DAyy nnnn - PPSSWC-nn.pdf` 等 |
| Penrith 特別規範 | — | 計畫檔須合併、禁 CAD、版本命名（Lodgement Guidelines） |

| Item | SSD | Local DA (Penrith) |
|---|---|---|
| Copies | Mainly electronic lodgement | **At least 6 complete sets**; CD/PDF |
| Archival binding | — | Archival recording bound as a single volume, **A4 ×2** + electronic media |
| Drawing sizes | A1 (template observation) | A1 (template observation); Archival recommends A4 |
| Scales | 1:100 / 1:200 / 1:400 / 1:500 | Landscape only 1:100/1:200; ESCP 1:500+ |
| Naming | `Appendix <AA> - <DocType>.pdf` | `Appendix N - <DocType> for DAyy nnnn - PPSSWC-nn.pdf`, etc. |
| Penrith special rules | — | Plans must be merged, CAD prohibited, version naming (Lodgement Guidelines) |

---

## 6. Case-by-case pathway determination for `templates/` (dual-track) / `templates/` 逐案例管道判定（雙軌）

> 檔案數為各資料夾頂層項目（Atlassian 另含 38 個子夾檔）。案號取自檔名／文件內容。**「現行 2026」** 欄為依現行制度之判定；`*` 表依可得資料推定，需以 QS 造價覆核。

> File counts are the top-level items in each folder (Atlassian additionally contains 38 subfolder files). Case numbers are taken from file names / document content. The **"current 2026"** column is a determination under the current regime; `*` indicates a presumption based on available data, to be verified against the QS cost.

| # | 資料夾 | 送審當年管道 | 案號 | 檔案數 | SEE / EIS | 合規表 | 現行(2026) 判定 |
|---|---|---|---|---|---|---|---|
| 1 | 五層公寓-14 Phillip Street St Marys…2020 | 地方 DA（Panel） | DA20-0041 / PPSSWC-54 | 15 | 未見 SEE | 未見獨立（Cl 4.6 於 Appx 5） | Local DA → LPP* |
| 2 | 四層公寓-23 Lethbridge Street St Marys-2020 | 地方 DA（Panel） | DA19-0499 / PPSSWC-13 | 14 | 未見 SEE | 未見（僅 Assessment Report） | Local DA → LPP* |
| 3 | 六層-96-98 Lethbridge & 42-46 Evan St Penrith-2022 | 地方 DA（Panel） | DA20-0824 / PPSSWC-121 | 37 | 有（Appx 4） | 有（DCP 表） | Local DA → LPP* |
| 4 | 八層-Shop Top Housing 41-43 Forbes St Liverpool | 地方 DA（設計評審） | 2018SSW022 | 19 | 有（09.） | 有（3 張表） | Local DA* |
| 5 | 八層公寓-180 GWH Kingswood…2022 | 地方 DA（Panel） | DA21-0945 / PPSSWC-214 | 23 | 有（Att 4） | 有（多種欄位） | Local DA → LPP* |
| 6 | 十層公寓-172 Lord Sheffield Circuit Penrith…2022 | 地方 DA（Panel） | DA22-1086 / PPSSWC-298 | 44 | 有（Att 3） | 有（ADG 表） | Local DA → LPP* |
| 7 | 31層公寓-184 Lord Sheffield Circuit Penrith…2022 | 地方 DA（Panel） | DA22-0214 / PPSSWC-236 & 237 | 40 | 有（Att 1） | 有（LEP/DCP/ADG 表） | Local DA（高層）；CIV 若 > $30M 屬 RSD → LPP* |
| 8 | 48層公寓-614-632 High Street, Penrith | **SSD** | **SSD-99780457** | 71 | EIS | SEARs/Statutory/DCP 表 | **SSD** |
| 9 | Atlassian - Office and Hotel Development | **SSD** | **SSD-10405** | 117 | EIS | SEARs/WGDG 表 | **SSD** |
| 10 | 37層公寓-被否決 TOGA-634-638 High Street | 地方 DA（被否決） | DA20-0148 / PPSSWC-65 | 38 | 有（Appx A1） | 有（Council LEP 表） | Local DA → LPP* |
| 11 | 45層公寓-被否決 UPG-614-632 High Street…2021 | 地方 DA（被否決） | DA20-0167 / PPSSWC-69 | 35 | 有（Appx A） | 有（Council LEP 表） | Local DA → LPP* |
| — | （頂層）Lumina Apartments, Penrith – Case study.pdf | 設計案例研究 | — | 1 | N/A | N/A | N/A（非送審包） |

| # | Folder | Pathway in year of lodgement | Case number | File count | SEE / EIS | Compliance table | Current (2026) determination |
|---|---|---|---|---|---|---|---|
| 1 | 五層公寓-14 Phillip Street St Marys…2020 | Local DA (Panel) | DA20-0041 / PPSSWC-54 | 15 | No SEE seen | No standalone (Cl 4.6 in Appx 5) | Local DA → LPP* |
| 2 | 四層公寓-23 Lethbridge Street St Marys-2020 | Local DA (Panel) | DA19-0499 / PPSSWC-13 | 14 | No SEE seen | None (only Assessment Report) | Local DA → LPP* |
| 3 | 六層-96-98 Lethbridge & 42-46 Evan St Penrith-2022 | Local DA (Panel) | DA20-0824 / PPSSWC-121 | 37 | Yes (Appx 4) | Yes (DCP table) | Local DA → LPP* |
| 4 | 八層-Shop Top Housing 41-43 Forbes St Liverpool | Local DA (design review) | 2018SSW022 | 19 | Yes (09.) | Yes (3 tables) | Local DA* |
| 5 | 八層公寓-180 GWH Kingswood…2022 | Local DA (Panel) | DA21-0945 / PPSSWC-214 | 23 | Yes (Att 4) | Yes (various columns) | Local DA → LPP* |
| 6 | 十層公寓-172 Lord Sheffield Circuit Penrith…2022 | Local DA (Panel) | DA22-1086 / PPSSWC-298 | 44 | Yes (Att 3) | Yes (ADG table) | Local DA → LPP* |
| 7 | 31層公寓-184 Lord Sheffield Circuit Penrith…2022 | Local DA (Panel) | DA22-0214 / PPSSWC-236 & 237 | 40 | Yes (Att 1) | Yes (LEP/DCP/ADG tables) | Local DA (high rise); if CIV > $30M it is RSD → LPP* |
| 8 | 48層公寓-614-632 High Street, Penrith | **SSD** | **SSD-99780457** | 71 | EIS | SEARs/Statutory/DCP tables | **SSD** |
| 9 | Atlassian - Office and Hotel Development | **SSD** | **SSD-10405** | 117 | EIS | SEARs/WGDG tables | **SSD** |
| 10 | 37層公寓-被否決 TOGA-634-638 High Street | Local DA (refused) | DA20-0148 / PPSSWC-65 | 38 | Yes (Appx A1) | Yes (Council LEP table) | Local DA → LPP* |
| 11 | 45層公寓-被否決 UPG-614-632 High Street…2021 | Local DA (refused) | DA20-0167 / PPSSWC-69 | 35 | Yes (Appx A) | Yes (Council LEP table) | Local DA → LPP* |
| — | (top level) Lumina Apartments, Penrith – Case study.pdf | Design case study | — | 1 | N/A | N/A | N/A (not a lodgement pack) |

### 6.1 Determination notes / 判定要點
- **只有 #8、#9 為 SSD**；其餘皆屬地方 DA（多為 RSD 由 Panel 決定）或被否決之地方 DA。
- 2020–2022 年間由 **SWCPP（PPSSWC）** 決定者，在**現行制度**下，**2026-01-16 起多改由 Penrith LPP 代決**（有 LPP 者）；2026-12-31 起 Sydney District Panels 功能移轉。
- **勿把 PPSSWC 案誤判為 SSD**。`PPSSWC-nn` 為 Panel 案號，非 SSD。
- #7（184 Lord Sheffield，31 層）若 CIV > $30M，於現行制度屬 **RSD**（決定者 LPP），而非 SSD。

- **Only #8 and #9 are SSD**; the rest are all Local DAs (mostly RSD decided by a Panel) or rejected Local DAs.
- Cases decided by **SWCPP (PPSSWC)** during 2020–2022, under the **current regime**, are **mostly decided by the Penrith LPP on behalf of the panel from 2026-01-16** (where an LPP applies); from 2026-12-31 the Sydney District Panels' functions transfer.
- **Do not misclassify a PPSSWC case as SSD.** `PPSSWC-nn` is a Panel case number, not SSD.
- #7 (184 Lord Sheffield, 31 storeys), if CIV > $30M, is **RSD** (determiner LPP) under the current regime, not SSD.

---

## 7. Sources / 資料來源

| 項目 | 來源 |
|---|---|
| SSD 門檻 / 類別 | EP&A Act s4.36；SEPP (Planning Systems) 2021 Sch 1/2；State Significant Development Guidelines |
| RSD 門檻 / 管轄 | SEPP (Planning Systems) 2021 **Sch 6**；NSW Planning「Regionally significant development」 |
| 規劃小組改制 | NSW Planning「Sydney district and regional planning panels」；Planning System Reforms Act 2025 第一次生效說明 |
| In-fill affordable / BTR / seniors / HDA | Housing SEPP；Practice Note；HDA EOI / SSD criteria |
| 時限 / 展覽 / 費用 | EP&A Regulation 2021 Reg 91、Sch 4；Planning fee schedule；Community Participation Plan |
| Penrith 專屬 | Penrith Council「Local Planning Panel」「Lodge DAs online」「Application Lodgement Guidelines」 |
| 範本證據 | `CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/` 各案例檔名、SEE、合規表、Panel 決定書 |

| Item | Source |
|---|---|
| SSD thresholds / categories | EP&A Act s4.36; SEPP (Planning Systems) 2021 Sch 1/2; State Significant Development Guidelines |
| RSD thresholds / jurisdiction | SEPP (Planning Systems) 2021 **Sch 6**; NSW Planning "Regionally significant development" |
| Planning panel reform | NSW Planning "Sydney district and regional planning panels"; Planning System Reforms Act 2025 first commencement explanation |
| In-fill affordable / BTR / seniors / HDA | Housing SEPP; Practice Note; HDA EOI / SSD criteria |
| Time limit / exhibition / fees | EP&A Regulation 2021 Reg 91, Sch 4; Planning fee schedule; Community Participation Plan |
| Penrith-specific | Penrith Council "Local Planning Panel" "Lodge DAs online" "Application Lodgement Guidelines" |
| Template evidence | `CASES_LOCAL_ONLY/Australia_New_South_Wales/templates/` case file names, SEE, compliance tables, Panel determinations |

> 本表以 **2026-12-15** 查詢為準。金額類判定（`*`）須以 QS 出具之 CIV 覆核。

> This table is current as at the **2026-12-15** enquiry. Monetary determinations (`*`) must be verified against a QS-issued CIV.
