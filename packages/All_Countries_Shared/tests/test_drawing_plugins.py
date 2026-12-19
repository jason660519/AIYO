"""Unit tests for the cross-country SheetRegistry plugin core."""

import unittest

from aiyo_all_countries_shared.drawing import (
    DrawingError,
    SheetContext,
    SheetRegistry,
)


class SheetRegistryTests(unittest.TestCase):
    def test_register_filter_and_get(self):
        reg = SheetRegistry()

        @reg.register(
            "A-040",
            discipline="arch",
            jurisdiction="au-nsw",
            scale=200,
            title_en="Site Plan",
            title_zh="基地配置圖",
            regulations=("Penrith DCP 2014",),
        )
        def render_a040(ctx: SheetContext):
            return ("A-040", ctx.revision)

        @reg.register(
            "S-101",
            discipline="struct",
            jurisdiction="au-nsw",
            scale=50,
            title_en="Transfer Beam",
            title_zh="轉移樑平面圖",
        )
        def render_s101(ctx: SheetContext):
            return ("S-101", ctx.revision)

        @reg.register(
            "A-101",
            discipline="arch",
            jurisdiction="tw-tpe",
            scale=100,
            title_en="Typical Plan",
            title_zh="標準層平面圖",
        )
        def render_tpe(ctx: SheetContext):
            return ("A-101", ctx.revision)

        self.assertTrue(reg.has("A-040"))
        self.assertFalse(reg.has("A-999"))
        self.assertEqual([p.meta.sheet_id for p in reg.list_plugins()], ["A-040", "A-101", "S-101"])
        self.assertEqual(
            [p.meta.sheet_id for p in reg.list_plugins(discipline="arch")],
            ["A-040", "A-101"],
        )
        self.assertEqual(
            [p.meta.sheet_id for p in reg.list_plugins(jurisdiction="au-nsw")],
            ["A-040", "S-101"],
        )
        self.assertEqual(
            [p.meta.sheet_id for p in reg.list_plugins(discipline="arch", jurisdiction="au-nsw")],
            ["A-040"],
        )

        plugin = reg.get("A-040")
        self.assertEqual(plugin.meta.regulations, ("Penrith DCP 2014",))
        self.assertEqual(plugin.render(SheetContext(model=None, revision="R01", ev={})), ("A-040", "R01"))

    def test_duplicate_different_callable_raises(self):
        reg = SheetRegistry()

        @reg.register(
            "A-040",
            discipline="arch",
            jurisdiction="au-nsw",
            scale=200,
            title_en="First",
            title_zh="第一版",
        )
        def first(ctx: SheetContext):
            return 1

        # Re-registering the exact same callable is idempotent
        reg.register(
            "A-040",
            discipline="arch",
            jurisdiction="au-nsw",
            scale=200,
            title_en="First",
            title_zh="第一版",
        )(first)

        with self.assertRaises(DrawingError):
            @reg.register(
                "A-040",
                discipline="arch",
                jurisdiction="au-nsw",
                scale=200,
                title_en="Second",
                title_zh="第二版",
            )
            def second(ctx: SheetContext):
                return 2

    def test_get_missing_raises(self):
        reg = SheetRegistry()
        with self.assertRaises(DrawingError):
            reg.get("M-001")
