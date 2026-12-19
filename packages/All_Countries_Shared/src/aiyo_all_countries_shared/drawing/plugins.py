"""Cross-country plugin registry for one-sheet-per-file CAD/SVG generators."""

from __future__ import annotations

import importlib
import pkgutil
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from . import DrawingError


@dataclass(frozen=True)
class SheetMeta:
    sheet_id: str
    discipline: str
    jurisdiction: str
    scale: int | None
    title_en: str
    title_zh: str
    regulations: tuple[str, ...] = ()
    author: str = "AIYO"


@dataclass(frozen=True)
class SheetContext:
    model: Any
    revision: str
    ev: dict[str, Any]
    facade_dir: Path | None = None


@dataclass(frozen=True)
class SheetPlugin:
    meta: SheetMeta
    render: Callable[[SheetContext], Any]


class SheetRegistry:
    """In-memory registry for auto-discovered sheet plugin modules."""

    def __init__(self) -> None:
        self._plugins: dict[str, SheetPlugin] = {}

    def register(
        self,
        sheet_id: str,
        *,
        discipline: str,
        jurisdiction: str,
        scale: int | None,
        title_en: str,
        title_zh: str,
        regulations: tuple[str, ...] = (),
        author: str = "AIYO",
    ) -> Callable[[Callable[[SheetContext], Any]], Callable[[SheetContext], Any]]:
        """Decorator that registers a sheet renderer under ``sheet_id``."""

        def decorator(fn: Callable[[SheetContext], Any]) -> Callable[[SheetContext], Any]:
            existing = self._plugins.get(sheet_id)
            if existing is not None:
                if existing.render is fn:
                    return fn
                raise DrawingError(f"Duplicate sheet plugin registration for {sheet_id}")
            meta = SheetMeta(
                sheet_id=sheet_id,
                discipline=discipline,
                jurisdiction=jurisdiction,
                scale=scale,
                title_en=title_en,
                title_zh=title_zh,
                regulations=tuple(regulations),
                author=author,
            )
            self._plugins[sheet_id] = SheetPlugin(meta=meta, render=fn)
            return fn

        return decorator

    def get(self, sheet_id: str) -> SheetPlugin:
        """Return the registered plugin for ``sheet_id`` or raise DrawingError."""
        plugin = self._plugins.get(sheet_id)
        if plugin is None:
            raise DrawingError(f"Sheet plugin not registered: {sheet_id}")
        return plugin

    def has(self, sheet_id: str) -> bool:
        """Return True if ``sheet_id`` is registered."""
        return sheet_id in self._plugins

    def list_plugins(
        self,
        *,
        discipline: str | None = None,
        jurisdiction: str | None = None,
    ) -> list[SheetPlugin]:
        """Return registered plugins sorted by ``sheet_id``, optionally filtered."""
        items = list(self._plugins.values())
        if discipline is not None:
            items = [p for p in items if p.meta.discipline == discipline]
        if jurisdiction is not None:
            items = [p for p in items if p.meta.jurisdiction == jurisdiction]
        items.sort(key=lambda p: p.meta.sheet_id)
        return items

    def discover(self, package_name: str) -> int:
        """Import ``package_name`` and all nested submodules to populate the registry."""
        pkg = importlib.import_module(package_name)
        pkg_path = getattr(pkg, "__path__", None)
        if pkg_path is not None:
            for mod_info in pkgutil.walk_packages(pkg_path, prefix=f"{package_name}."):
                importlib.import_module(mod_info.name)
        return len(self._plugins)


REGISTRY = SheetRegistry()
register_sheet = REGISTRY.register
