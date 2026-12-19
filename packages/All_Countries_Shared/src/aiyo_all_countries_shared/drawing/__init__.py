from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


class DrawingError(Exception):
    pass


@dataclass(frozen=True)
class Viewport:
    sheet: str
    title: str
    scale: int | None


@dataclass(frozen=True)
class Publication:
    pages: int
    provenance: str
    warnings: tuple[str, ...]


class DrawingRenderer(Protocol):
    def render(self, sources: list[Path], output: Path) -> None: ...


class PDFPublisher(Protocol):
    def publish(self, source: Path, output: Path) -> Publication: ...


class DrawingReviewer(Protocol):
    def inspect(self, source: Path) -> tuple[str, ...]: ...


class DrawingValidator(Protocol):
    def validate(self, source: Path, views: list[Viewport]) -> None: ...


from .plugins import (  # noqa: E402
    REGISTRY,
    SheetContext,
    SheetMeta,
    SheetPlugin,
    SheetRegistry,
    register_sheet,
)

__all__ = [
    "DrawingError",
    "DrawingRenderer",
    "DrawingReviewer",
    "DrawingValidator",
    "PDFPublisher",
    "Publication",
    "REGISTRY",
    "SheetContext",
    "SheetMeta",
    "SheetPlugin",
    "SheetRegistry",
    "Viewport",
    "register_sheet",
]
