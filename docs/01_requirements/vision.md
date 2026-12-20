---
doc_type: product_vision
id: VISION-001
title: AIYO Property Product Vision and Business Models
status: Draft
version: "1.1"
updated_at: "2026-12-21"
related: "product_requirements.md"
---

# VISION-001 · AIYO Property Product Vision and Business Models

This document answers one question: starting from the slogan **“Address is all you need”**, which businesses can AIYO Property be sold as, and to whom?

It states the positioning and the market segments, and the business model each segment supports. It does not restate the product definition, the gate model or the platform rules — those are [PRD-001](product_requirements.md) — and every statement here is subordinate to the guardrails in its section 2.2.

## 1. Positioning

**Address is all you need.** One address is the whole input. AIYO turns it into the evidence a person needs to decide whether a site warrants further study, and hands a professional the material to take the next step.

The wedge is the input, not the output. An address is the one thing every buyer already holds, and Google-style simplicity at the front hides a georeferenced model, checked controls and a provenance trail at the back.

What is sold is **screening, not certainty**: whether the use is permitted and whether the lot qualifies first, candidate options second, and every unknown named rather than hidden. The moat is multi-jurisdiction coverage, traceable evidence and the CAD / 3D output — not an automated valuation on its own.

The brand name carries the same idea. AIYO is said *āi-yō*, the Mandarin 哎呦 — Jay Chou's 哎呦！（厲害喔）— the pleased surprise at how far a single address can take you.

## 2. Who it serves

[PRD-001](product_requirements.md) section 2.1 names the four buyers the product must satisfy and what each must be given: the small developer or land investor, the landowner or joint-development initiator, the prospective buyer, and the reviewing professional. Those four are the core.

The same engine reaches the adjacent segments below. Names in brackets are the owner's own labels for them.

| Segment | The decision it settles | What AIYO sells | Model |
|---|---|---|---|
| Estate agent, buyer's agent (仲介) | Price and pitch a listing with confidence | Listing feasibility snapshot: can this be redeveloped, subdivided or amalgamated? One page plus a 3D view | Per listing, or agency subscription |
| Landowner, homeowner (屋主) | What the land can do, and what it is worth in a joint venture | Owner report, plus joint-venture matching against amalgamation-ready neighbours | Per report, plus introduction fee |
| Investor, small developer (投資人) | Which of many sites to pursue first | Batch screening that ranks a portfolio on one data date | Subscription, N addresses per month |
| Conveyancer, land registration agent (代書) | Clear boundary, title and restriction checks before transfer | A pre-settlement check bolted onto the workflow they already run | White-label, per check |
| Prospective buyer (潛在買房) | Is this worth a deposit? | Pre-offer check: restrictions, risk and future development next door | Low-price self-serve |
| International buyer (國際買家) | Understand an unfamiliar market and legal system remotely | Multilingual, multi-jurisdiction due diligence that names the risks they cannot see | Premium advisory report |
| Lender, valuer | Is the security and the scheme sound? | Collateral and feasibility screening on the same data date | B2B API, per call |
| Builder, architect, planning consultant | Produce a first-pass screening without spending staff hours | The engine, white-labelled | OEM licence |
| Council, utility | Where is infill, charging or solar capacity viable? | Catchment and site screening | Public-sector licence |
| Insurer, property platform | Price or explain risk at the point of listing | Address-to-risk and feasibility API or widget | Embedded API, per call |

## 3. Business models

- **Per report.** The G1 screening report is the first sellable unit ([PRD-001](product_requirements.md) section 4.3): one address in, one page of decision out, with the evidence attached.
- **Subscription.** A fixed number of addresses a month, aimed at investors, developers and agencies.
- **API, per call.** The same screening embedded in a lender, insurer or marketplace product.
- **White-label / OEM.** The engine under an agency, conveyancer or consultancy brand.
- **Introduction fee.** Joint-venture and amalgamation matching. This is a match, not advice, and stays clear of the acts PRD-001 section 2.2 forbids.
- **Data product.** An anonymised, address-level feasibility index, once volume and coverage allow. It must never expose private evidence (PRD-001 section 5.4).

## 4. The first move

1. Ship the G1 screening report as the minimum sellable unit: one address in, one page of decision out.
2. Lead with the small developer and land investor, PRD-001's first buyer — the clearest question and the highest willingness to pay.
3. Then widen to the volume, low-price segments — agents, conveyancers and international buyers — through self-serve and white-label.

## 5. Guardrails that bind every model above

No business model may state or imply an approval, a confirmed dwelling count or design, an exact cost or return, a sealed design, or private landowner details; none may negotiate, sign or lodge on the client's behalf. The screen is screening, and a reasoned stop is a result. [PRD-001](product_requirements.md) section 2.2 governs here.

## 6. Continuity across revisions

**Address is all you need.** The address starts the enquiry. A confirmed parcel set and a study identifier then keep different options and revisions apart. [AI Building Lifecycle Platform](building_lifecycle.md) is the AIYO service proposed to carry that evidence forward. The first sellable unit remains the G1 screen. A customer may stop there.
