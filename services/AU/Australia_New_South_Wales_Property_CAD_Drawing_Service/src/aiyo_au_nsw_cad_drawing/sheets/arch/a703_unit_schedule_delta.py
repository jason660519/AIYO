"""A-703: Unit Schedule, FSR Reconciliation & Revision Delta (NTS) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...register79 import R, Sheet79, T


@register_sheet(
    sheet_id="A-703",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=None,
    title_en="Unit Schedule, FSR Reconciliation & R04→R07 Delta",
    title_zh="戶型統計、容積率對帳與版本演進表",
    regulations=("Penrith LEP 2010 Cl 4.4",),
)
def render(ctx: SheetContext) -> Sheet79:
    m = ctx.model
    p = Sheet79("A-703", ctx.revision, m.profile)
    p.banner("UNIT SCHEDULE (18 UNITS), REVISION RESOLUTION DELTA & ACTIVE PLANNING / ENGINEERING HOLDS")
    p.table(
        24,
        74,
        [("ISSUE / ITEM", 120), ("R04 STATUS", 145), ("R05–R07 RESOLUTION / UPGRADE", 195), ("REMAINING HOLD", 140)],
        [
            ["B1 EV Parking (A-151)", "18 bays tight (145 mm; -150 clash)", "15 / 18 bays with perimeter supports (concept)", "Transfer, vehicle and setback checks"],
            ["L5–L8 3BR Bed 3 (A-404)", "2.30 m net width conflict", "RESOLVED: Re-planned to 3,050 × 3,300 mm (10.07 m²)", "Acoustic/wet stack CC check"],
            ["L9 Penthouse (A-103/403)", "Tight front dining; no rear POS", "RESOLVED: L-kitchen (>=1.35 m pass) + new rear 11.0 m² POS", "Strata/balcony waterproofing"],
            ["Core 42.02 m² (A-100/301)", "Unverified blank X-box", "Detailed dual fire stairs ST-1/2 + stretcher lift + 1200 transfer", "Fire eng (>25 m) & structural"],
            ["Point Cloud Separation", "Generic neighbour boxes", "WebODM 01_Block_94 measured: 60=9.45m, 66=6.35m (bal 4.80m)", "Registered DP survey pegs"],
            ["Plugin Architecture (Ph 2)", "Monolithic 3 files", "79 standalone one-sheet-per-file plugins + semantic filenames", "RGB/ICC concept mode noted"],
        ],
        row_h=14.0,
        font_size=3.2,
    )
    p.txt(24, 198, f"{m.unit_count}-UNIT MIX SUMMARY", 4.2, T, b=True)
    p.table(
        24,
        205,
        [("UNIT TYPE", 95), ("LEVELS", 95), ("COUNT", 60), ("TARGET INT AREA", 110), ("BALCONY / POS", 120), ("SHARE", 60)],
        [
            ["1BR", "L1–L4 (Rear)", str(m.mix.get("1BR", 0)), "55 m²", "8.0 m²", f"{m.mix.get('1BR', 0) / max(m.unit_count, 1) * 100:.1f}%"],
            ["2BR (Front & L9)", "L1–L9", str(m.mix.get("2BR", 0)), "75 m² (L8/L9 stepped)", "10.0–29.1 m²", f"{m.mix.get('2BR', 0) / max(m.unit_count, 1) * 100:.1f}%"],
            ["3BR (R05 Revised)", "L5–L8 (Rear)", str(m.mix.get("3BR", 0)), "95 m² (Bed 3 = 3.05 m)", "9.6 m²", f"{m.mix.get('3BR', 0) / max(m.unit_count, 1) * 100:.1f}%"],
            ["TOTAL", f"{len(m.res_levels)} Res Floors", str(m.unit_count), "2,136.17 m² Screen GFA", "100% POS Provided", "100%"],
        ],
        row_h=10.5,
    )
    p.note("SIGN-OFF GATE", "Status remains CONCEPT REVIEW / NOT FOR DA OR CONSTRUCTION until G4 owner go, registered survey AHD/true north & named reviewer sign-off are obtained.", R)
    p.key_plan()
    return p
