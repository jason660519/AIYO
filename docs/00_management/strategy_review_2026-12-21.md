---
doc_type: strategy_review
id: STRAT-REV-001
title: AIYO Three-Repository Strategy Review and Recommendations
status: Draft for owner decision
version: "1.0"
created_at: "2026-12-21"
author: "CEO/CTO review for the owner (Yifan Yu)"
related: "product_requirements.md, vision.md, adr_002_data_storage_paywall_open_core.md, system_architecture.md, documentation_map.md"
audience: "Owner only. Internal management memo."
---

# STRAT-REV-001 · AIYO Three-Repository Strategy Review and Recommendations

> **How to read this document.** Part 1 is English (the source-of-truth copy for the repository). Part 2 is the same content in Traditional Chinese for the owner's reading. Both parts carry identical meaning; if they ever disagree, Part 1 wins.

---

# Part 1 · English

## 1. Executive summary

**Verdict.** AIYO has unusually strong internal strategy documents and a real, tested engine, but it is not yet a product that a customer can understand or buy. The weakness is not the engine. It is the **front door** (the marketing site), the **narrative** (what "AIYO" means), and the **delivery surface** (how a buyer actually receives the work). All three are solvable, and two of them are cheap.

The highest-leverage move is to stop polishing the engine and ship one clearly-priced, clearly-described offer to one clearly-named buyer, with a real way to pay.

**Direct answers to the three questions you raised**

1. **The website does not say what AIYO sells.** It describes what a single study *contains* (six output cards), not what the company *offers*. There are no product names, no packages, no prices, no turnaround, no "how to buy" — the only call to action is an email address.
2. **The positioning is defined but not enforced.** A sharp wedge exists in `vision.md` ("screening, not certainty"; the address is the wedge, not the output), but it is `status: Draft`, it is contradicted by the site's own "AIYO is a platform…" line, and all three repositories describe AIYO differently. There is no single boilerplate paragraph reused everywhere.
3. **The delivery surface is web-first, not mobile — but today there is no surface at all.** The CAD, 3D and point-cloud steps run only on your Mac (Chrome headless, Blender, and a local Open PDF Studio MCP service on `127.0.0.1:9223`). So the honest answer is: the current product is a **manual, done-for-you commissioned study**, and a self-serve web app does not exist yet.

**The six moves I recommend, in order**

1. Fix the narrative (one sentence, one name architecture, one boilerplate) and reuse it in all three repositories.
2. Rebuild `aiyo-site` as a product site: named offers, price band, turnaround, a buy path, About and Legal pages, and remove the "platform" contradiction.
3. Decide and document the delivery ladder: **done-for-you → assisted web portal → self-serve web app → API**. Explicitly record "no native mobile app".
4. Complete the commercial wrapper for the first paid order: legal entity, terms, privacy, refund, GST, and an order form.
5. Promote positioning and the first offer (G1 screening) from Draft to Accepted, so engineering stops re-litigating the wedge.
6. Start a design-partner pilot **now**, in parallel with the blind test, so you learn from real buyers while the verification gate runs.

---

## 2. What I reviewed

| Repository | Visibility | What it is | Key files read |
|---|---|---|---|
| `jason660519/aiyo-site` | Public | The marketing / product website (static HTML + CSS, Vercel) | `README.md`, `index.html`, `styles.css` |
| `jason660519/AIYO` | Public | Product docs, requirements, ADRs, schemas, terminology, case studies | `README.md`, `docs/01_requirements/vision.md`, `docs/01_requirements/product_requirements.md`, `docs/03_architecture/system_architecture.md`, `docs/03_architecture/adr_002_…`, `docs/00_management/documentation_map.md`, `docs/00_management/decision_log.md` |
| `jason660519/aiyo-engine` | Private | The engine: services, packages, CAD drawing service, 3D viewer, cost data | `README.md`, `services/` and `apps/sheet_catalog/` layout, `AGENTS.md` |

---

## 3. Answers to your three questions

### 3.1 Q1 — "The website does not say what products and services the company provides"

**What the site actually says.** The page is a single scroll with six sections: hero, "the first question about a site should not take weeks", **What you get** (six cards: site screening, existing site model, building options, CAD drawing set, interactive 3D model, financial feasibility), **How it works** (four steps), a case study, **Who it is for** (investors, landowners, agents, development partners), **Why trust it**, and a contact box.

**Why a reader still cannot tell what AIYO sells.** The six cards describe the *contents of one deliverable*. They never answer the questions a buyer actually asks:

- What are the **products**? (There is only one implicit offer, and it has no name.)
- What are the **packages or tiers**, and what does each cost?
- How **long** does it take, and what do I get on what date?
- How do I **buy** it? (Only `mailto:` and LinkedIn.)
- What is **free versus paid**?
- Which parts are **AI** and which are a **human specialist**, and who is accountable?
- What is the **company** behind this — entity, ABN, terms, privacy, refunds?

**Secondary defects on the same page**

- The line "AIYO is a platform where AI and human specialists take on commissioned work together. Property feasibility is the first product." buries what should be the headline, and it is the only place that hints AIYO sells more than feasibility.
- `vision.md` lists six business models (per report, subscription, API per call, white-label/OEM, introduction fee, data product). **None** of them appear on the site.
- No legal surface at all: no terms, no privacy statement, no refund policy, no business entity. For anything you charge money for, this blocks conversion and creates compliance risk.
- The case-study call to action links to `jason-resume-brown.vercel.app` — a **resume** domain. That weakens the brand every time a buyer clicks it.

**Recommendation — give the site an explicit "Products & services" section** with named, priced offers. A structure that fits your existing gate model:

| Offer | Buyer's question it answers | Gate | Shape |
|---|---|---|---|
| **Site Screening Report** | Is this site worth a closer look at all? | G1 | One page of decision + evidence pack (PDF + sources CSV) |
| **Feasibility Study** | How much can be built, and does the money work? | G2–G4 | Massing options, yield, cash flow, decision memo |
| **Concept Design Package** | What does it actually look like? | G5 | CAD sheet set + interactive 3D model |
| **DA Readiness Pack** | What is missing before I lodge? | DA | Document inventory, gap analysis, holds |
| **Portfolio / subscription** | Screen many sites on one data date | — | N addresses per month |
| **API / white-label** | Embed screening in my product | — | Per call / OEM licence |

Name the first one, put a price band and a turnaround on it, and give it a "Buy / Request" button. That single change answers Q1.

### 3.2 Q2 — "The positioning is unclear"

**What is already good.** `vision.md` §1 is genuinely sharp:

- The wedge is the **input** ("an address is the one thing every buyer already holds"), not the output.
- What is sold is **screening, not certainty**.
- The moat is **multi-jurisdiction coverage, traceable evidence, and the CAD / 3D output** — not automated valuation.

That is a real positioning. The problem is that nothing enforces it.

**What makes it feel unclear**

1. **The word "AIYO" means four different things.** It is the company, the product ("AIYO Property"), the platform ("a platform where AI and human specialists…"), and the engine ("AIYO Engine"). A reader cannot tell which one a given sentence is about.
2. **The site contradicts the wedge.** Hero: "AIYO turns one address into a feasibility study." Footer: "AIYO is a platform where AI and human specialists take on commissioned work together. Property feasibility is the first product." These are two different companies.
3. **Three repositories, three descriptions.** `aiyo-site` says "early-stage development feasibility from a single street address"; `AIYO` README says "Address is all you need"; `aiyo-engine` says "turns one street address into a concept-stage development feasibility study". Close, but not identical — and none is declared canonical.
4. **The positioning is Draft.** `product_requirements.md` and `vision.md` are both `status: Draft`, with ten open questions still unresolved (`product_requirements.md` §10). Until they are Accepted, every new conversation re-opens the wedge.
5. **The audience is too wide for a beachhead.** `vision.md` §2 lists ten segments, including councils, lenders and insurers. `product_requirements.md` names four core buyers. The site names four more. The "first move" narrows to the small developer / land investor — but that narrowing does not appear in any public material.
6. **Scope drift weakens the beachhead.** "NSW first, Taipei in development", plus US placeholders and an "international buyer" segment, tells a buyer you are not yet deep anywhere.

**Recommendation**

- Adopt a **name architecture** and use it everywhere: **AIYO** (company) › **AIYO Property** (the product) › **AIYO Engine** (the private technology). Delete or demote the "platform" line so it cannot be read as the positioning.
- Write **one** positioning statement and **one** boilerplate paragraph, put them in a single canonical file, and link that file from all three repo READMEs. Draft to copy:

  > **Positioning.** For small developers, land investors and landowners in New South Wales, AIYO turns one street address into a concept-stage feasibility screening — planning controls, a site model, tested options and a decision you can check — showing its sources and naming its unknowns. Unlike a valuation tool or a consultant's black box, AIYO answers the first question fast and hands a professional the evidence to go further.

- **Pick one beachhead and say so publicly:** NSW small developer / land investor. Move Taipei and the US back to "roadmap, not for sale".
- Add a short **"Who it is not for"** paragraph — it sharpens the wedge as much as the "who it is for" list.

### 3.3 Q3 — "After splitting out the engine, how will users use it? Is the deliverable a mobile app or a web app?"

**What is actually true today.** From `system_architecture.md` §2 and ADR-002:

| Step | Where it runs today | Cloud-ready? |
|---|---|---|
| Site screening, planning controls, feasibility maths | Cloud LLM + cloud HTTP adapters | Yes |
| Point cloud / drone survey analysis | **Your local workstation** (`local_pointcloud`) | Hard |
| 3D massing (Sculta CLI, Blender) | **Your local workstation / GPU** (`local_3d`) | Hard |
| CAD sheets, print PDF, preflight | **Your local workstation** — Chrome headless + a desktop app MCP bound to `127.0.0.1:9223` (`local_cad`) | Hard |
| Accounts, storage, orders, entitlements | **Designed but "not built yet"** (Supabase Sydney + Stripe, ADR-002) | Not built |
| Web UI | `apps/` — "Future 5-Tab Web UI Blueprint", currently empty | Not built |
| Mobile | `product_requirements.md` §8 — explicitly **out of scope** | — |

So the honest position: **there is no user surface yet.** The product in production is *you* running a pipeline and emailing deliverables. That is a legitimate business — but it must be *named* as one, because it is currently invisible.

**Answer: web-first, and not a native mobile app.** Reasons:

- The deliverable is **documents and a 3D model** (PDF, DXF, SVG, a browser viewer). None of that is better on a phone.
- The buyer is at a **desk** — an investor underwriting, an agent pitching a listing, a planner reviewing. The input is an address plus uploaded files; the output is a report set.
- **The 3D viewer is already web** (three.js in `apps/sheet_catalog/`). A web-first portal reuses it directly.
- Billing, entitlement checks and signed downloads (ADR-002) are **web-native**; wrapping this in a mobile app adds a store-review dependency for zero user benefit.

**Recommendation — define and publish a delivery ladder, then build it in order**

| Stage | What the buyer does | What you build | Effort | Ship |
|---|---|---|---|---|
| **0 · Done-for-you (today)** | Emails an address | Nothing new — formalise it: order form, quote, SOW, disclaimer, invoice | Lowest | Now |
| **1 · Assisted web portal** | Enters an address, uploads files, pays, receives the report + a viewer link | Supabase (Sydney) + Stripe webhook → entitlements (ADR-002); a thin responsive front end; engine still runs on your workstation or one worker box | Medium | Next |
| **2 · Self-serve web app** | Full 5-tab UI (`system_architecture.md` §6): uploads → G1 → options → drawings → DA holds | Containerise the *deterministic* steps (screening, feasibility, SVG drawings); keep point cloud / Blender / CAD print as a **worker pool**, not on your laptop | High | After Stage 1 proves demand |
| **3 · API / white-label** | Lenders, insurers, portals call the screening endpoint | The `vision.md` §3 business models | High | Later |

**One architectural warning.** Stage 1 is cheap only because screening is mostly deterministic Python. The moment you need the **point-cloud, Blender and print-PDF** steps in the cloud, you need real worker infrastructure (repository `apps/` has nothing today, and the `documentation_map.md` backlog item 6, "Deployment and Operations", is unwritten). Separate those two cost profiles early so the cheap path can scale without them.

---

## 4. Additional findings (ranked)

1. **Promise-versus-reality gap (credibility and compliance risk).** The site promises a full 79-sheet CAD set, financial feasibility and a 3D model, while `product_requirements.md` §6.2 states that **no jurisdiction is commercially verified** and nothing is stored or billed. This is a genuine exposure for a product touching planning and finance. Keep the capability showcase, but add claim discipline: label every public example "concept stage, not for construction", and never publish a yield, margin or cost.
2. **No way to pay, and no legal wrapper.** There is no order form, no terms, no privacy policy, no refund rule, no business entity, and no GST position (ADR-002 §8 open question 4 is still open). The first paid order is blocked on paperwork, not on code.
3. **The engine cannot scale past one machine, and it has a bus factor of one.** CAD, 3D and point-cloud work is bound to your Mac. If you are unavailable, the factory stops. This is the single biggest risk to the business as it exists.
4. **Repository naming and links are inconsistent.** The public docs repository is `jason660519/AIYO` (uppercase), but ADR-002, `README.md`, `CONTRIBUTING.md` and the engine README all link to `jason660519/aiyo` (lowercase). GitHub redirects today, but every link is one rename away from breaking. Normalise the name and the links.
5. **One repository carries too many jobs.** `AIYO` is simultaneously "the public face", the requirements home, the ADR home, the schema source, the terminology registry and the case-study archive. Add a short **"start here"** index at the top of its README so a first-time reader knows where to look.
6. **Positioning and requirements are still Draft.** Only the ADRs are Accepted. As CEO, promote the wedge and the first offer to Accepted so the team executes instead of re-debating.
7. **The release gate is a scale bar, not a first-revenue bar.** The blind test (≥10 addresses, ≥95% planner agreement, zero critical defects, confirmed commercial data licence — `product_requirements.md` §6.1) is the right bar before *selling a verified jurisdiction*. It is too high a bar before *learning from a pilot*. Run a design-partner pilot under an explicit caveat while the blind test proceeds.
8. **No cost model, therefore no price.** Decision `D-2026-12-20-12` tracks tokens and time "so the fee schedule can be priced from measured cost", but there is no COGS model and no published price. You cannot price a per-report product without knowing cost-per-study, and the heavy geometry steps are the expensive part.
9. **Data-licensing risk on the moat itself.** The moat is traceable evidence derived from public planning data. Deriving and reselling it needs a confirmed licence, which `product_requirements.md` §6.1 lists as a release gate but does not yet have.
10. **Language and target-market ambiguity.** Internal decision: "all deliverables in English". `vision.md` §2 nonetheless includes an "international buyer" segment and Taipei is "in development". Decide whether bilingual/Chinese-market output is in or out — you cannot have both silence and intent.
11. **The brand-name story is doing too much work.** The 哎呦 explanation appears in the site footer and the README "About the name". It is charming, but it is not a positioning; do not let it stand in for one.
12. **Two-repository contract drift.** ADR-002 §7 notes that `data_format_contracts` and database schemas are pinned in two places. It is acknowledged but not automated; expect silent drift.

---

## 5. Recommended roadmap

### P0 — Now (cheap, unblocks understanding and the first sale)

- [ ] Freeze the narrative: one name architecture, one positioning statement, one boilerplate paragraph; link it from all three repo READMEs.
- [ ] Rebuild `aiyo-site`: add **Products & services**, **About**, **Legal** (terms, privacy, disclaimer) and a **Buy / Request** path; remove the "platform" line; move the case study off the resume domain.
- [ ] Publish the **delivery ladder** (§3.3) and record "no native mobile app" as a decision.
- [ ] Complete the commercial wrapper: entity, terms, privacy, refund, GST, order form.
- [ ] Promote positioning + first offer (G1 screening) from Draft to Accepted in `AIYO`.
- [ ] Normalise the repository name (`AIYO` vs `aiyo`) and fix every link; add the "start here" index.

### P1 — Next (turn capability into a transaction)

- [ ] Ship **Stage 1 assisted web portal** (Supabase + Stripe per ADR-002) with a thin responsive front end.
- [ ] Run a **design-partner pilot** under a written caveat; instrument the primary metric (decision completion rate).
- [ ] Build the **cost/COGS model** and publish a price for the Site Screening Report.
- [ ] Confirm the **commercial data licence**.
- [ ] Separate the cheap deterministic path from the heavy geometry path so each can scale independently.

### P2 — Later

- [ ] Stage 2 self-serve 5-tab web app; containerise heavy workers into a pool.
- [ ] Stage 3 API / white-label.
- [ ] Taipei package (only after NSW is commercially verified).

---

## 6. Decisions I need from you

| # | Decision | Why it is blocking | Reference |
|---|---|---|---|
| 1 | Confirm "AIYO (company) › AIYO Property (product) › AIYO Engine (tech)" as the name architecture | Every public page and doc depends on it | §3.2 |
| 2 | Approve the single positioning statement and boilerplate | Unblocks the site rewrite and all repo READMEs | §3.2 |
| 3 | Approve web-first and retire the mobile-app question | Removes ambiguity from the roadmap | §3.3 |
| 4 | Approve the delivery ladder and pick the Stage 1 target date | Unblocks the cloud build | §3.3 |
| 5 | Choose the legal entity and GST treatment for digital deliverables | Blocks the first paid order | ADR-002 §8 Q4 |
| 6 | Approve the design-partner pilot (with its caveat) in parallel with the blind test | Otherwise you wait for perfect verification before any feedback | §4.7 |
| 7 | Decide whether Chinese-language / Taipei output is in scope now | Currently contradictory | §4.10 |
| 8 | Resolve the remaining open questions in `product_requirements.md` §10 and promote it to Accepted | Stops repeated re-debate | PRD §10 |

---

# Part 2 · 繁體中文

## 1. 執行摘要

**結論。** AIYO 的內部策略文件品質很高，引擎也真實可用、有測試護欄；但它**還不是一個顧客看得懂、也買得到的產品**。弱點不在引擎，而在三個地方：**門面**（行銷網站）、**敘事**（「AIYO」到底是什麼），以及**交付面**（買家實際上怎麼拿到成果）。三個都解得了，其中兩個很便宜。

投報率最高的動作是：**停止繼續打磨引擎**，先把**一個**說清楚、定好價的服務，賣給**一個**說清楚的買家，並且給他一個真正能付款的管道。

**對你三個問題的直接回答**

1. **網站沒說 AIYO 賣什麼。** 它描述的是一份報告*內容物*（六張輸出卡片），不是公司*提供哪些服務*。沒有產品名稱、沒有方案分級、沒有價格、沒有交期、沒有購買路徑——唯一的行動呼籲是一個 email 地址。
2. **定位有寫，但沒有貫徹。** [vision.md](https://github.com/jason660519/AIYO/blob/main/docs/01_requirements/vision.md) 裡的切入點其實很銳利（「賣的是篩選，不是保證」；楔子是**輸入**而非輸出），但它標記為 `Draft`，又被網站自己的「AIYO is a platform…」那句話打臉，而且三個 repo 各說各話。沒有一段共用的標準簡介。
3. **交付面是 web 優先，不是 mobile——但現階段根本還沒有任何介面。** CAD、3D、點雲這幾步只跑在你的 Mac 上（Chrome headless、Blender，以及綁在 `127.0.0.1:9223` 的本機 Open PDF Studio MCP）。所以誠實的答案是：**現在真正的產品是一項「人工代辦的委託研究」**，自助式 web app 還不存在。

**建議的六個動作（依序）**

1. 修敘事：一句定位、一套命名架構、一段共用簡介，並在三個 repo 重複使用。
2. 把 `aiyo-site` 重做成產品網站：具名方案、價格區間、交期、購買路徑、About 與 Legal 頁，並移除「platform」那句矛盾。
3. 決定並寫下交付階梯：**人工代辦 → 輔助式 web 入口 → 自助式 web app → API**。並明確記錄「不做原生 mobile app」。
4. 補齊第一筆付費訂單所需的商業外殼：法人實體、條款、隱私、退款、GST、訂單表單。
5. 把定位與首個產品（G1 篩選報告）從 Draft 升為 Accepted，讓工程端不再重複爭論楔子。
6. **現在就**啟動設計夥伴試點，與 blind test 並行，讓你在驗證流程跑完前就先學到真實回饋。

---

## 2. 我檢視了什麼

| Repo | 可見性 | 內容 | 主要閱讀檔案 |
|---|---|---|---|
| `jason660519/aiyo-site` | 公開 | 行銷／產品網站（靜態 HTML + CSS，Vercel） | `README.md`、`index.html`、`styles.css` |
| `jason660519/AIYO` | 公開 | 產品文件、需求、ADR、schema、術語、案例 | `README.md`、`vision.md`、`product_requirements.md`、`system_architecture.md`、ADR-002、`documentation_map.md`、`decision_log.md` |
| `jason660519/aiyo-engine` | 私有 | 引擎：服務、套件、CAD 出圖服務、3D viewer、成本資料 | `README.md`、`services/` 與 `apps/sheet_catalog/` 結構、`AGENTS.md` |

---

## 3. 你三個問題的答覆

### 3.1 問題一 —— 網站沒說公司提供哪些產品與服務

**網站實際上寫了什麼。** 單頁式，共六段：hero、「第一個問題不該花上幾週」、**What you get**（六張卡：site screening、existing site model、building options、CAD drawing set、interactive 3D model、financial feasibility）、**How it works**（四步）、案例、**Who it is for**（投資人、地主、仲介、開發夥伴）、**Why trust it**、聯絡區塊。

**為什麼讀者看完還是不知道 AIYO 賣什麼。** 六張卡描述的是「一份報告包含什麼」，完全沒回答買家真正會問的問題：

- **產品**是什麼？（其實只有一個隱含服務，而且它沒有名字。）
- **方案／分級**有哪些？各自多少錢？
- 要**多久**？什麼日期拿到什麼？
- 我**怎麼買**？（只有 `mailto:` 與 LinkedIn。）
- 什麼**免費、什麼要錢**？
- 哪部分是 **AI**、哪部分是**人類專家**？出事誰負責？
- 背後的**公司**是誰——法人、ABN、條款、隱私、退款？

**同一頁的其他缺陷**

- 「AIYO is a platform where AI and human specialists take on commissioned work together. Property feasibility is the first product.」這句把該當標題的東西埋在 footer，而且它是全站唯一暗示 AIYO 不只做 feasibility 的地方。
- [vision.md](https://github.com/jason660519/AIYO/blob/main/docs/01_requirements/vision.md) 列了六種商業模式（單次報告、訂閱、API 計次、白標／OEM、介紹費、資料產品），**一個都沒出現在網站上**。
- 全站沒有任何法律面：沒有條款、沒有隱私聲明、沒有退款政策、沒有公司實體。只要開始收費，這就會擋住轉換並產生合規風險。
- 案例的 CTA 連到 `jason-resume-brown.vercel.app`——一個**履歷**網域。買家每點一次，品牌就被削弱一次。

**建議——在網站上明確加一個「Products & services」區塊**，用你現有的 gate 模型對應成具名、有價的方案：

| 方案 | 回答買家哪個問題 | Gate | 形式 |
|---|---|---|---|
| **Site Screening Report** | 這塊地到底值不值得細看？ | G1 | 一頁決策 + 證據包（PDF + 來源 CSV） |
| **Feasibility Study** | 能蓋多少？錢算得過嗎？ | G2–G4 | 量體方案、容量、現金流、決策備忘 |
| **Concept Design Package** | 到底長什麼樣？ | G5 | CAD 圖集 + 互動 3D 模型 |
| **DA Readiness Pack** | 送件前還缺什麼？ | DA | 文件清單、缺口分析、待解事項 |
| **Portfolio／訂閱** | 同一個資料日篩選大量地塊 | — | 每月 N 個地址 |
| **API／白標** | 嵌進我的產品裡 | — | 計次／OEM 授權 |

把**第一個**命名、標上價格區間與交期、給它一顆「Buy / Request」按鈕。這一個改動就回答了問題一。

### 3.2 問題二 —— 定位不清楚

**已經做得好的部分。** [vision.md](https://github.com/jason660519/AIYO/blob/main/docs/01_requirements/vision.md) §1 其實很銳利：

- 楔子是**輸入**（「地址是每個買家手上唯一的東西」），不是輸出。
- 賣的是**篩選，不是保證**。
- 護城河是**多法域覆蓋、可追溯證據、CAD／3D 輸出**——不是自動估價。

這是真定位。問題是**沒有任何機制在貫徹它**。

**為什麼仍讓人覺得不清楚**

1. **「AIYO」意指四種東西**：公司、「AIYO Property」產品、「platform」（AI＋人類專家）、以及引擎「AIYO Engine」。讀者分不清某一句在講哪一個。
2. **網站自己打臉楔子。** Hero 說 AIYO 把地址變成可行性研究；footer 說 AIYO 是一個平台。這是兩家不同的公司。
3. **三個 repo、三種描述。** `aiyo-site`、`AIYO` README、`aiyo-engine` README 各寫一套，意思接近但沒有一個被宣告為正本。
4. **定位還是 Draft。** `product_requirements.md`、`vision.md` 都是 `status: Draft`，PRD §10 還有十個未決問題。沒升為 Accepted 之前，每次對話都會重新吵一次楔子。
5. **客群太寬，沒有灘頭堡。** `vision.md` §2 列了十個客群（含議會、放款方、保險），PRD 又列四個核心買家，網站再列四個。「第一個動作」雖收斂到小型開發商／土地投資人，但這個收斂**沒有出現在任何對外素材**。
6. **範圍漂移削弱灘頭堡。** 「NSW first、Taipei in development」再加 US placeholder 與「國際買家」，等於告訴買家你哪裡都還不夠深。

**建議**

- 採用一套**命名架構**並到處使用：**AIYO（公司）› AIYO Property（產品）› AIYO Engine（技術）**。把「platform」那句刪掉或降級，別讓它被讀成定位。
- 只寫**一句**定位、**一段**標準簡介，放進單一正本檔案，並從三個 repo README 連過去。可直接用的草稿：

  > **定位。** 給新南威爾斯的小型開發商、土地投資人與地主：AIYO 把一個街道地址變成一份概念階段的可行性篩選——規劃管制、基地模型、已測試的開發方案，以及一個你能查核的決策——標示每個來源，並點名每個未知。有別於估價工具或顧問的黑箱，AIYO 快速回答第一個問題，並把可讓專業人士接手的證據交出來。

- **挑一個灘頭堡並公開講**：NSW 小型開發商／土地投資人。把 Taipei 與 US 降級為「roadmap，非販售中」。
- 加一段簡短的 **「Who it is not for」**——它和「Who it is for」一樣能磨利楔子。

### 3.3 問題三 —— 引擎拆出後，使用者怎麼用？交付是 mobile app 還是 web app？

**今天的事實。** 依 `system_architecture.md` §2 與 ADR-002：

| 步驟 | 現在跑在哪 | 能否上雲 |
|---|---|---|
| 基地篩選、規劃管制、財務試算 | 雲端 LLM ＋ 雲端 HTTP adapter | 可以 |
| 點雲／空拍分析 | **你的本機**（`local_pointcloud`） | 難 |
| 3D 量體（Sculta CLI、Blender） | **你的本機／GPU**（`local_3d`） | 難 |
| CAD 出圖、列印 PDF、preflight | **你的本機**——Chrome headless ＋ 綁 `127.0.0.1:9223` 的桌面 MCP（`local_cad`） | 難 |
| 帳號、儲存、訂單、授權 | **已設計但「尚未建置」**（Supabase Sydney ＋ Stripe，ADR-002） | 未建 |
| Web UI | `apps/`——「Future 5-Tab Web UI Blueprint」，目前是空的 | 未建 |
| Mobile | `product_requirements.md` §8——明確**排除** | — |

所以誠實的處境是：**目前沒有任何使用者介面。** 產線上的「產品」就是**你**跑流程、寄交付物。這是一門正當生意，但必須**被命名為一門生意**，因為它現在是不可見的。

**答案：web 優先，不做原生 mobile app。** 理由：

- 交付物是**文件與 3D 模型**（PDF、DXF、SVG、瀏覽器 viewer）。這些在手機上都不會更好。
- 買家坐在**書桌前**——正在算帳的投資人、正在提案的仲介、正在審圖的規劃師。輸入是地址加檔案，輸出是一套報告。
- **3D viewer 本來就是 web**（`apps/sheet_catalog/` 的 three.js）。web-first 入口可直接重用。
- 計費、授權查核、簽章下載（ADR-002）都是**web 原生**；包成 mobile app 只會多一個商店審核依賴，對使用者零好處。

**建議——定義並公開交付階梯，然後照順序建**

| 階段 | 買家做什麼 | 你要建什麼 | 工作量 | 上線 |
|---|---|---|---|---|
| **0 · 人工代辦（今天）** | 寄一個地址來 | 什麼都不用新建——只要**正式化**：訂單表、報價、SOW、免責、發票 | 最低 | 現在 |
| **1 · 輔助式 web 入口** | 輸地址、傳檔、付款、收到報告＋viewer 連結 | Supabase（Sydney）＋ Stripe webhook → entitlements（ADR-002）；一層精簡 RWD 前端；引擎仍跑在你的工作站或一台 worker | 中 | 下一步 |
| **2 · 自助式 web app** | 完整五頁 UI（`system_architecture.md` §6）：上傳 → G1 → 方案 → 出圖 → DA 待解 | 把**確定性**步驟（篩選、財務、SVG 出圖）容器化；點雲／Blender／列印 PDF 走 **worker pool**，不要留在你的筆電 | 高 | Stage 1 驗證需求後 |
| **3 · API／白標** | 放款方、保險、平台直接呼叫篩選 API | `vision.md` §3 的商業模式 | 高 | 更後期 |

**一個架構警告。** Stage 1 之所以便宜，是因為篩選大多是確定性的 Python。一旦你要把**點雲、Blender、列印 PDF** 搬上雲，就需要真正的 worker 基礎設施（`apps/` 目前什麼都沒有，而 `documentation_map.md` 待辦第 6 項「Deployment and Operations」也還沒寫）。**及早把這兩種成本結構分開**，便宜的那條路才能不被綁住地先規模化。

---

## 4. 我另外看到的問題（依重要性排序）

1. **承諾與現實的落差（可信度＋合規風險）。** 網站承諾完整 79 張 CAD 圖集、財務可行性與 3D 模型，但 `product_requirements.md` §6.2 明說**沒有任何法域通過商業驗證**、沒有儲存、沒有計費。對一個觸及規劃與財務的產品，這是實質曝險。能力展示可以留，但要加**宣稱紀律**：公開範例一律標「概念階段、非施工圖」，且永不公開 yield、margin 或成本。
2. **沒有付費管道，也沒有法律外殼。** 沒有訂單表、條款、隱私政策、退款規則、公司實體、GST 立場（ADR-002 §8 問題 4 仍未決）。**第一筆付費訂單卡在紙上作業，不在程式。**
3. **引擎無法跨出單機，且匯流排係數（bus factor）為 1。** CAD／3D／點雲綁在你的 Mac 上。你一不在，工廠就停。**這是現狀下最大的商業風險。**
4. **Repo 命名與連結不一致。** 公開文件庫是 `jason660519/AIYO`（大寫），但 ADR-002、`README.md`、`CONTRIBUTING.md`、引擎 README 都連到 `jason660519/aiyo`（小寫）。GitHub 目前會轉址，但每個連結都離一次改名而失效只差一步。統一命名與連結。
5. **單一 repo 承擔太多角色。** `AIYO` 同時是「公開門面」、需求的家、ADR 的家、schema 正本、術語庫與案例庫。在 README 開頭加一段**「start here」**索引，讓第一次來的人知道去哪找。
6. **定位與需求仍是 Draft。** 只有 ADR 是 Accepted。作為 CEO，把楔子與首個產品升為 Accepted，讓團隊去執行，而不是重複辯論。
7. **發布門檻是「規模門檻」，不是「首筆營收門檻」。** Blind test（≥10 個地址、≥95% 與獨立規劃師一致、零重大缺陷、已確認的商用資料授權——`product_requirements.md` §6.1）是**販售一個已驗證法域**的正確門檻，但對**學習**而言太高。用**明確加註警語的設計夥伴試點**與 blind test 並行。
8. **沒有成本模型，所以沒有價格。** 決策 `D-2026-12-20-12` 追蹤 token 與時間「以便日後用實測成本定價」，但沒有 COGS 模型、沒有公布價格。不知道每份研究的成本，就無法為計次產品定價，而貴的正是重的幾何步驟。
9. **護城河本身的資料授權風險。** 護城河是「可追溯的證據」，源自公開規劃資料。衍生並轉售需要已確認的授權——PRD §6.1 把它列為發布門檻，但尚未取得。
10. **語言與目標市場模糊。** 內部決策是「所有交付物用英文」，但 `vision.md` §2 仍含「國際買家」，Taipei 也「in development」。請決定雙語／中文市場輸出是 in 還是 out——你不能同時既沉默又有意圖。
11. **品牌故事承載過多。** 哎呦的解釋出現在網站 footer 與 README「About the name」。它很討喜，但它**不是定位**，別讓它代替定位。
12. **雙 repo 契約漂移。** ADR-002 §7 已指出 `data_format_contracts` 與 DB schema 兩地釘版。有紀錄但未自動化，預期會靜默漂移。

---

## 5. 建議路線圖

### P0 —— 現在（便宜，解決「看不懂」與第一筆成交）

- [ ] 凍結敘事：一套命名架構、一句定位、一段共用簡介；從三個 repo README 連過去。
- [ ] 重做 `aiyo-site`：新增 **Products & services**、**About**、**Legal**（條款、隱私、免責）與 **Buy / Request** 路徑；刪掉「platform」那句；把案例頁搬離履歷網域。
- [ ] 公開**交付階梯**（§3.3），並把「不做原生 mobile app」記為決策。
- [ ] 補齊商業外殼：實體、條款、隱私、退款、GST、訂單表。
- [ ] 把定位＋首個產品（G1 篩選）從 Draft 升為 Accepted。
- [ ] 統一 repo 命名（`AIYO` vs `aiyo`）並修正所有連結；加上「start here」索引。

### P1 —— 下一步（把能力變成交易）

- [ ] 上線 **Stage 1 輔助式 web 入口**（Supabase ＋ Stripe，依 ADR-002）＋精簡 RWD 前端。
- [ ] 以書面警語啟動**設計夥伴試點**；量測主指標（決策完成率）。
- [ ] 建立**成本／COGS 模型**，並公布 Site Screening Report 的價格。
- [ ] 確認**商用資料授權**。
- [ ] 把「便宜的確定性路徑」與「重的幾何路徑」分離，使其可獨立擴充。

### P2 —— 更後期

- [ ] Stage 2 自助式五頁 web app；把重的 worker 容器化成 pool。
- [ ] Stage 3 API／白標。
- [ ] Taipei 方案（**只在 NSW 通過商業驗證之後**）。

---

## 6. 需要你拍板的決策

| # | 決策 | 為何卡住 | 依據 |
|---|---|---|---|
| 1 | 確認命名架構為「AIYO（公司）› AIYO Property（產品）› AIYO Engine（技術）」 | 每個對外頁面與文件都依賴它 | §3.2 |
| 2 | 核准單一定位句與共用簡介 | 解鎖網站改版與所有 repo README | §3.2 |
| 3 | 核准 web-first，並結案 mobile app 這個問題 | 移除路線圖的模糊 | §3.3 |
| 4 | 核准交付階梯，並訂出 Stage 1 的目標日 | 解鎖雲端建置 | §3.3 |
| 5 | 決定法人實體與數位交付物的 GST 處理 | 卡住第一筆付費訂單 | ADR-002 §8 Q4 |
| 6 | 核准設計夥伴試點（含其警語）與 blind test 並行 | 否則你得等到完美驗證才拿得到任何回饋 | §4.7 |
| 7 | 決定中文／Taipei 輸出現在是否在範圍內 | 目前自相矛盾 | §4.10 |
| 8 | 解決 `product_requirements.md` §10 剩餘未決問題並升為 Accepted | 停止重複辯論 | PRD §10 |
