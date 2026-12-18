"""Mint's free CC0 model library, searchable without a Mint account.

The catalog is read from the public GitHub repository (not mint.gg), cached on
disk for a day, and searched locally. Model files download from cdn.mint.gg.
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable, Optional

from .config import MintBlenderConfig
from .http import urlopen_with_config

UrlOpen = Callable[..., Any]

FREE_CATALOG_URL = "https://raw.githubusercontent.com/mintdotgg/free-3d-models/main/catalog.json"
FREE_CATALOG_MAX_AGE_SECONDS = 24 * 60 * 60
FREE_LIBRARY_RESULT_LIMIT = 12
FREE_LIBRARY_ID_PREFIX = "free-"
FREE_LIBRARY_UTM = "utm_source=blender_addon&utm_medium=free_library"
ALLOWED_GLB_HOSTS = {"cdn.mint.gg"}
ALLOWED_PAGE_HOSTS = {"mint.gg"}
_TOKEN = re.compile(r"[a-z0-9]+")


def _tokens(text: str) -> list[str]:
    return _TOKEN.findall(text.lower())


def _https_host(url: Any, allowed: set[str]) -> Optional[str]:
    if not isinstance(url, str):
        return None
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or (parsed.hostname or "").lower() not in allowed:
        return None
    return url


def _with_utm(url: str) -> str:
    separator = "&" if "?" in url else "?"
    return "%s%s%s" % (url, separator, FREE_LIBRARY_UTM)


def _int(value: Any) -> Optional[int]:
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def to_import_model(entry: dict) -> Optional[dict]:
    """Map one public catalog entry to the shape the GLB importer and UI use."""
    slug = entry.get("slug")
    name = entry.get("name")
    glb_url = _https_host(entry.get("glbUrl"), ALLOWED_GLB_HOSTS)
    if not isinstance(slug, str) or not slug or not isinstance(name, str) or not glb_url:
        return None

    page_url = _https_host(entry.get("url"), ALLOWED_PAGE_HOSTS)
    image_url = _https_host(entry.get("imageUrl"), ALLOWED_PAGE_HOSTS)
    return {
        "id": FREE_LIBRARY_ID_PREFIX + slug,
        "slug": slug,
        "name": name,
        "category": str(entry.get("categoryName") or entry.get("category") or ""),
        "style": str(entry.get("style") or ""),
        "triangles": _int(entry.get("triangles")),
        "glbBytes": _int(entry.get("glbBytes")),
        "license": "CC0 1.0",
        "importSupported": True,
        "importUrl": glb_url,
        "mintUrl": _with_utm(page_url) if page_url else None,
        "assets": {"thumbnailUrl": image_url} if image_url else {},
        "_search": " ".join(
            str(entry.get(key) or "")
            for key in ("name", "category", "categoryName", "style", "description")
        ).lower(),
        "_name": name.lower(),
        "_facets": " ".join(
            str(entry.get(key) or "") for key in ("category", "categoryName", "style")
        ).lower(),
    }


def parse_catalog(data: Any) -> list[dict]:
    entries = data.get("models") if isinstance(data, dict) else data
    if not isinstance(entries, list):
        raise ValueError("Free model catalog is not a list")
    models = []
    for entry in entries:
        if isinstance(entry, dict):
            model = to_import_model(entry)
            if model:
                models.append(model)
    return models


def _same_word(a: str, b: str) -> bool:
    return a == b or a + "s" == b or b + "s" == a or a + "es" == b or b + "es" == a


def search_models(models: Iterable[dict], query: str, limit: int = FREE_LIBRARY_RESULT_LIMIT) -> list[dict]:
    """Every query word must appear; name matches rank above description matches."""
    words = _tokens(query)
    if not words:
        return []

    scored = []
    for order, model in enumerate(models):
        haystack = model.get("_search", "")
        if not all(word in haystack for word in words):
            continue
        name_tokens = _tokens(model.get("_name", ""))
        facet_tokens = set(_tokens(model.get("_facets", "")))
        head = name_tokens[-1] if name_tokens else ""
        score = 0
        for word in words:
            if any(_same_word(word, token) for token in name_tokens):
                score += 3
            if any(_same_word(word, token) for token in facet_tokens):
                score += 2
            if _same_word(word, head):
                score += 4
        if model.get("_name") == " ".join(words):
            score += 10
        extra_words = len([token for token in name_tokens if token not in words])
        not_realistic = 0 if "realistic" in facet_tokens else 1
        scored.append((-score, not_realistic, extra_words, order, model))
    scored.sort(key=lambda item: item[:4])
    return [item[4] for item in scored[:limit]]


def format_size(model: dict) -> str:
    parts = []
    triangles = model.get("triangles")
    if isinstance(triangles, int):
        parts.append("{:,} tris".format(triangles))
    size = model.get("glbBytes")
    if isinstance(size, int) and size > 0:
        parts.append("%.1f MB" % (size / 1_000_000))
    parts.append(str(model.get("license") or "CC0 1.0"))
    return " · ".join(parts)


class FreeCatalogStore:
    """Fetches the public catalog, keeps a one-day disk copy, falls back to a stale copy offline."""

    def __init__(
        self,
        cache_path: Path,
        url: str = FREE_CATALOG_URL,
        max_age_seconds: int = FREE_CATALOG_MAX_AGE_SECONDS,
        now: Callable[[], float] = time.time,
    ):
        self.cache_path = cache_path
        self.url = url
        self.max_age_seconds = max_age_seconds
        self.now = now

    def _fresh(self) -> bool:
        try:
            return self.now() - self.cache_path.stat().st_mtime < self.max_age_seconds
        except OSError:
            return False

    def _download(self, config: MintBlenderConfig, urlopen: Optional[UrlOpen]) -> bytes:
        request = urllib.request.Request(
            self.url,
            headers={"Accept": "application/json", "User-Agent": "MintBlenderAssetBrowser/0.2.0"},
            method="GET",
        )
        response = urlopen_with_config(request, config, urlopen, timeout=60)
        return response.read()

    def _write(self, data: bytes) -> None:
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.cache_path.with_name(".%s.%d.tmp" % (self.cache_path.name, os.getpid()))
        tmp.write_bytes(data)
        os.replace(tmp, self.cache_path)

    def load(self, config: MintBlenderConfig, urlopen: Optional[UrlOpen] = None) -> list[dict]:
        if not self._fresh():
            try:
                data = self._download(config, urlopen)
                models = parse_catalog(json.loads(data.decode("utf-8")))
                self._write(data)
                return models
            except Exception:
                if not self.cache_path.exists():
                    raise
        return parse_catalog(json.loads(self.cache_path.read_text(encoding="utf-8")))


@dataclass
class FreeLibraryState:
    query: str = ""
    status: str = "Search 8,500+ free CC0 models. No account needed."
    models: list = field(default_factory=list)
    results: list = field(default_factory=list)
    loading: bool = False
    show_section: bool = True
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    @property
    def loaded(self) -> bool:
        return bool(self.models)

    def run_search(self, query: str) -> None:
        self.query = query
        self.results = search_models(self.models, query)
        if not _tokens(query):
            self.status = "Type what you need, for example: realistic car"
        elif self.results:
            self.status = "%d free CC0 models for \"%s\"" % (len(self.results), query.strip())
        else:
            self.status = "No free models match \"%s\". Try a simpler word." % query.strip()

    def find(self, asset_id: str) -> Optional[dict]:
        for model in self.results:
            if model.get("id") == asset_id:
                return model
        return None

    def start_load(
        self,
        store: FreeCatalogStore,
        config: MintBlenderConfig,
        on_done: Optional[Callable[[], None]] = None,
        urlopen: Optional[UrlOpen] = None,
        background: bool = True,
    ) -> bool:
        with self._lock:
            if self.loading or self.loaded:
                return False
            self.loading = True
            self.status = "Loading the free CC0 catalog…"

        def work() -> None:
            try:
                models = store.load(config, urlopen)
                self.models = models
                self.run_search(self.query)
            except Exception as error:
                self.status = "Could not load the free catalog: %s" % error
            finally:
                self.loading = False
                if on_done:
                    on_done()

        if background:
            threading.Thread(target=work, daemon=True).start()
        else:
            work()
        return True
