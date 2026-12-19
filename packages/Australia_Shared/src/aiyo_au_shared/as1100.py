"""AU drawing profile. Reviewed subsets only. Paper dimensions and module in mm."""

PAPER = {
    "A0": (1189, 841),
    "A1": (841, 594),
    "A2": (594, 420),
    "A3": (420, 297),
    "A4": (297, 210),
}
MODULE = 100
SCALES = {
    "site": (500, 200),
    "plan": (200, 100, 50),
    "detail": (20, 10, 5, 2, 1),
    "area": (50, 20),
    "block": (2000, 1000, 500),
    "range": (100, 50, 20),
}
PHASES = (
    "retain",
    "remove",
    "new",
    "infill",
    "new_opening",
    "make_good",
    "surface_change",
)
LINES = {
    "cut": 0.7,
    "outline": 0.35,
    "reference": 0.18,
    "axis": "7 2 1 2",
    "special": "10 2 1 2",
}
MATERIALS = {
    "concrete": "aggregate",
    "steel": "solid",
    "insulation": "loop",
    "brick": "running bond",
    "glass": "paired lines",
    "timber": "grain",
    "earth": "staggered",
}
TERMS = {
    "RL": ("Reduced level", "基準標高"),
    "FFL": ("Finished floor level", "完成地坪標高"),
    "FCL": ("Finished ceiling level", "完成天花標高"),
    "RC": ("Reinforced concrete", "鋼筋混凝土"),
    "PC": ("Precast concrete", "預鑄混凝土"),
    "DPC": ("Damp-proof course", "防潮層"),
    "DPM": ("Damp-proof membrane", "防潮膜"),
    "BWK": ("Brickwork", "磚砌體"),
    "DG": ("Double glazing", "雙層玻璃"),
    "FW": ("Floor waste", "地排"),
    "W": ("Window", "窗"),
    "D": ("Door", "門"),
}
ENCODE = {english.casefold(): key for key, (english, _) in TERMS.items()}


def plan_level(value):
    return f"{round(value * 200) / 200:+.3f}"
