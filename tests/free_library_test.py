import json
import os
import tempfile
import unittest
from pathlib import Path

from mint_blender_asset_browser.config import MintBlenderConfig
from mint_blender_asset_browser.free_library import (
    FREE_CATALOG_URL,
    FreeCatalogStore,
    FreeLibraryState,
    format_size,
    parse_catalog,
    search_models,
    to_import_model,
)
from mint_blender_asset_browser.ui import _draw_free_library_section, draw_asset_browser
from mint_blender_asset_browser.browser import AssetBrowserState

from ui_test import FakeLayout


def entry(slug, name, category="cars", description="", **extra):
    base = {
        "slug": slug,
        "name": name,
        "category": category,
        "categoryName": category.title(),
        "style": "realistic",
        "glbUrl": "https://cdn.mint.gg/owned-artifacts/%s" % slug,
        "glbBytes": "1500000",
        "triangles": "19286",
        "description": description,
        "url": "https://mint.gg/free-3d-models/%s" % slug,
        "imageUrl": "https://mint.gg/free-3d-models/%s.webp" % slug,
    }
    base.update(extra)
    return base


CATALOG = [
    entry("red-sports-car", "Red Sports Car", description="A low two-door coupe"),
    entry("police-car", "Police Car"),
    entry("oak-tree", "Oak Tree", category="trees", description="Broad realistic tree"),
    entry("car-tire", "Car Tire", category="car-parts"),
]


class FakeResponse:
    def __init__(self, data):
        self.data = data

    def read(self):
        return self.data


class FreeLibraryTest(unittest.TestCase):
    def test_catalog_url_is_github_not_mint_gg(self):
        self.assertTrue(FREE_CATALOG_URL.startswith("https://raw.githubusercontent.com/mintdotgg/"))

    def test_maps_entry_to_importable_cc0_model_with_utm_link(self):
        model = to_import_model(CATALOG[0])
        self.assertEqual(model["id"], "free-red-sports-car")
        self.assertTrue(model["importSupported"])
        self.assertEqual(model["importUrl"], "https://cdn.mint.gg/owned-artifacts/red-sports-car")
        self.assertEqual(model["license"], "CC0 1.0")
        self.assertIn("utm_source=blender_addon", model["mintUrl"])
        self.assertEqual(model["assets"]["thumbnailUrl"], CATALOG[0]["imageUrl"])

    def test_rejects_entries_with_untrusted_or_missing_glb_url(self):
        self.assertIsNone(to_import_model(entry("x", "X", glbUrl="http://cdn.mint.gg/x")))
        self.assertIsNone(to_import_model(entry("y", "Y", glbUrl="https://evil.example/y.glb")))
        self.assertIsNone(to_import_model({"slug": "z", "name": "Z"}))
        bad_page = to_import_model(entry("w", "W", url="https://evil.example/w", imageUrl="https://evil.example/w.webp"))
        self.assertIsNone(bad_page["mintUrl"])
        self.assertEqual(bad_page["assets"], {})

    def test_parse_catalog_accepts_list_or_models_object(self):
        self.assertEqual(len(parse_catalog(CATALOG)), 4)
        self.assertEqual(len(parse_catalog({"models": CATALOG})), 4)
        with self.assertRaises(ValueError):
            parse_catalog({"nope": 1})

    def test_search_requires_every_word_and_ranks_name_matches_first(self):
        models = parse_catalog(CATALOG)
        names = [m["name"] for m in search_models(models, "car")]
        self.assertEqual(names, ["Police Car", "Red Sports Car", "Car Tire"])
        self.assertEqual([m["name"] for m in search_models(models, "Police car")], ["Police Car"])
        self.assertEqual([m["name"] for m in search_models(models, "realistic tree")], ["Oak Tree"])
        self.assertEqual(search_models(models, "   "), [])
        self.assertEqual(len(search_models(models, "realistic", limit=2)), 2)

    def test_exact_name_match_ranks_first(self):
        models = parse_catalog(CATALOG)
        self.assertEqual(search_models(models, "car tire")[0]["name"], "Car Tire")

    def test_head_noun_and_plural_rank_objects_over_parts(self):
        models = parse_catalog(CATALOG + [entry("car-porch", "Car Porch", category="buildings")])
        names = [m["name"] for m in search_models(models, "car")]
        self.assertEqual(names[-2:], ["Car Tire", "Car Porch"])

    def test_realistic_breaks_ties(self):
        models = parse_catalog([
            entry("low-chair", "Office Chair", category="furniture", style="low-poly"),
            entry("real-chair", "Office Chair", category="furniture"),
        ])
        self.assertEqual(search_models(models, "office chair")[0]["slug"], "real-chair")

    def test_format_size(self):
        self.assertEqual(format_size(to_import_model(CATALOG[0])), "19,286 tris · 1.5 MB · CC0 1.0")

    def test_store_downloads_caches_and_reuses_fresh_copy(self):
        calls = []

        def urlopen(request, **kwargs):
            calls.append(request.full_url)
            return FakeResponse(json.dumps(CATALOG).encode("utf-8"))

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "catalog.json"
            store = FreeCatalogStore(path, now=lambda: path.stat().st_mtime + 10 if path.exists() else 0)
            config = MintBlenderConfig()
            self.assertEqual(len(store.load(config, urlopen)), 4)
            self.assertTrue(path.exists())
            self.assertEqual(len(store.load(config, urlopen)), 4)
            self.assertEqual(calls, [FREE_CATALOG_URL])

    def test_store_falls_back_to_stale_copy_when_offline(self):
        def offline(request, **kwargs):
            raise OSError("offline")

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "catalog.json"
            path.write_text(json.dumps(CATALOG), encoding="utf-8")
            os.utime(path, (0, 0))
            store = FreeCatalogStore(path)
            self.assertEqual(len(store.load(MintBlenderConfig(), offline)), 4)

    def test_store_raises_when_offline_without_cache(self):
        def offline(request, **kwargs):
            raise OSError("offline")

        with tempfile.TemporaryDirectory() as tmp:
            store = FreeCatalogStore(Path(tmp) / "catalog.json")
            with self.assertRaises(OSError):
                store.load(MintBlenderConfig(), offline)

    def test_state_loads_once_then_searches(self):
        def urlopen(request, **kwargs):
            return FakeResponse(json.dumps(CATALOG).encode("utf-8"))

        with tempfile.TemporaryDirectory() as tmp:
            state = FreeLibraryState(query="police")
            store = FreeCatalogStore(Path(tmp) / "catalog.json")
            self.assertTrue(state.start_load(store, MintBlenderConfig(), urlopen=urlopen, background=False))
            self.assertFalse(state.loading)
            self.assertEqual([m["name"] for m in state.results], ["Police Car"])
            self.assertIn("1 free CC0 models", state.status)
            self.assertFalse(state.start_load(store, MintBlenderConfig(), urlopen=urlopen, background=False))
            self.assertEqual(state.find("free-police-car")["name"], "Police Car")
            state.run_search("zzz")
            self.assertIn("No free models match", state.status)

    def test_state_reports_load_failure(self):
        def offline(request, **kwargs):
            raise OSError("offline")

        with tempfile.TemporaryDirectory() as tmp:
            state = FreeLibraryState()
            state.start_load(FreeCatalogStore(Path(tmp) / "c.json"), MintBlenderConfig(), urlopen=offline, background=False)
            self.assertIn("Could not load the free catalog", state.status)
            self.assertFalse(state.loading)

    def test_draw_free_library_section_lists_results_with_import(self):
        state = FreeLibraryState()
        state.models = parse_catalog(CATALOG)
        state.run_search("car")
        layout = FakeLayout()
        _draw_free_library_section(layout, state)
        texts = [call.text for call in layout.operators]
        self.assertIn("Free CC0 Library", texts)
        self.assertIn("Search", texts)
        imports = [call for call in layout.operators if call.operator_id == "mint_asset_browser.import_free_model"]
        self.assertEqual(len(imports), 3)
        self.assertEqual(imports[0].asset_id, "free-police-car")
        self.assertIn("Browse all free models on mint.gg", texts)
        self.assertIn("Red Sports Car", layout.labels)

    def test_draw_free_library_section_collapsed(self):
        state = FreeLibraryState(show_section=False)
        layout = FakeLayout()
        _draw_free_library_section(layout, state)
        self.assertEqual([call.text for call in layout.operators], ["Free CC0 Library"])

    def test_free_library_sits_between_account_and_active_splat(self):
        layout = FakeLayout()
        draw_asset_browser(layout, AssetBrowserState(status="Signed out"))
        events = layout.events
        self.assertLess(events.index(("operator", "My Account")), events.index(("operator", "Free CC0 Library")))
        self.assertLess(events.index(("operator", "Free CC0 Library")), events.index(("operator", "Active Splat")))


if __name__ == "__main__":
    unittest.main()
