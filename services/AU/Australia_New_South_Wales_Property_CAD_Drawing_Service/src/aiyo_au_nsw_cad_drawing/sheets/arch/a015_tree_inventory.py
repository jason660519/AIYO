"""A-015: Tree Inventory, Protection Zones & Canopy Strategy (1:200) sheet plugin."""

from __future__ import annotations

from aiyo_all_countries_shared.drawing import SheetContext, register_sheet

from ...components.site import draw_site_context
from ...register79 import DEEP_SOIL, K, R, T, Sheet79


@register_sheet(
    sheet_id="A-015",
    discipline="arch",
    jurisdiction="au-nsw",
    scale=200,
    title_en="Tree Inventory, Protection Zones & Canopy Strategy",
    title_zh="喬木清單、樹保範圍 (TPZ/SRZ) 與樹冠策略",
    regulations=("AS 4970", "ADG 3E-1"),
)
def render(ctx: SheetContext) -> Sheet79:
    m = ctx.model
    p = Sheet79("A-015", ctx.revision, m.profile)
    p.banner("TREE INVENTORY, TPZ / SRZ CONFLICTS & DEEP SOIL CANOPY STRATEGY")
    p.north(595, 95)
    draw_site_context(p, m, 240, 445, 5.0, show_building=True)
    max_y = max(vy for _, vy in m.vertices)
    trees = [
        ("T1 (Street)", 240 + 20, 456, 3.0),
        ("T2 (Street)", 240 + 70, 456, 3.0),
        ("T3 (Rear Boundary)", 240 + 25, 445 - max_y * 4.7),
        ("T4 (Rear Boundary)", 240 + 62, 445 - max_y * 4.7),
    ]
    for item in trees:
        tid, tx, ty = item[0], item[1], item[2]
        rad_m = item[3] if len(item) == 4 else 4.2
        p.circ(tx, ty, rad_m * 5.0, DEEP_SOIL, T, 0.45)
        p.circ(tx, ty, 2.0, T, K, 0.3)
        p.txt(tx, ty - rad_m * 5.0 - 2.5, tid, 3.0, T, "middle", True)
    p.note("ARBORIST HOLD", "Arboricultural Impact Assessment (AS 4970) pending registered survey. B1 excavation restricts deep soil to front & rear strips (see A-702).", R)
    p.key_plan()
    return p
