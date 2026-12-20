"""A-012: Context Massing, Neighbour Windows & Streetscape (1:500) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.site import draw_site_context
from ...register79 import R, Sheet79


@register_sheet(
    sheet_id="A-012",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=500,
    title_en="Context Massing, Neighbour Windows & Streetscape",
    title_zh="周邊量體、鄰居開窗與街景關係",
    regulations=("ADG 3F-1", "{dcp}"),
)
def render(ctx: SheetContext) -> Sheet79:
    m = ctx.model
    p = Sheet79("A-012", ctx.revision, m.profile)
    p.banner("IMMEDIATE CONTEXT MASSING — {east_no} & {west_no} {STREET} NEIGHBOUR INTERFACES")
    p.north(595, 95)
    draw_site_context(p, m, 290, 410, 2.0, show_building=True)
    fw = m.frontage_m * 2.0
    p.line(290 - 6, 410 - 64, 290 - 6, 410 - 12, R, 1.2, "3 1.5")
    p.txt(290 - 10, 410 - 70, "{east_no} {street_name}: {east_outlook}", 3.1, R, "end", True)
    p.line(290 + fw + 6, 410 - 64, 290 + fw + 6, 410 - 12, R, 1.2, "3 1.5")
    p.txt(290 + fw + 10, 410 - 70, "{west_no} {street_name}: {west_outlook}", 3.1, R, b=True)
    p.table(
        40,
        455,
        [("PROPERTY", 80), ("BUILT FORM", 100), ("HEIGHT", 65), ("INTERFACE / PRIVACY RISK", 260)],
        [
            ["{east_no} {street_short} (East)", "{fact_east_built_form}", "{east_ridge_m} m (PC)", "{fact_east_interface}"],
            ["{site_no} {street_short} (Site)", f"Proposed G+{len(m.res_levels)} + B1 EV", f"{m.top:.2f} m", "Stepped upper levels; solid masonry side blades"],
            ["{west_no} {street_short} (West)", "{fact_west_built_form}", "{west_ridge_m} m (PC)", "{fact_west_interface}"],
        ],
        row_h=8.0,
    )
    p.note("CONTEXT CONTINUITY", "Matches red-brown brick datum of {west_no} {street_short} at lower levels while stepping back upper levels to ease scale transition toward {east_no} {street_short}.")
    p.key_plan()
    return p
