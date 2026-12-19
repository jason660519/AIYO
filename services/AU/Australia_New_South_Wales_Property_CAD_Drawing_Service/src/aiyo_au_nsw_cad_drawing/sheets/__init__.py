"""Auto-discovered one-sheet-per-file CAD/SVG sheet plugins (by discipline).

Re-exports ``build`` from ``legacy15`` for backward compatibility with the
original 15-sheet scaffold API (``from aiyo_au_nsw_cad_drawing.sheets import build``).
"""

from .legacy15 import build

__all__ = ["build"]
