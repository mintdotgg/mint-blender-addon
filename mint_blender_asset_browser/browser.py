"""State container for the Mint asset browser UI."""

from __future__ import annotations

from dataclasses import dataclass, field
import threading
from typing import Any, Callable, Dict, List, Optional


AssetRecord = Dict[str, Any]


def _page_data(response: Dict[str, Any]) -> List[AssetRecord]:
    data = response.get("data", [])
    if not isinstance(data, list):
        return []
    return [item for item in data if isinstance(item, dict)]


def _matches_search(asset: AssetRecord, query: str) -> bool:
    if not query:
        return True
    haystack = " ".join(
        str(asset.get(key, ""))
        for key in ["id", "name", "prompt", "status"]
    ).lower()
    return query.lower() in haystack


@dataclass
class AssetBrowserState:
    access_token: Optional[str] = None
    active_tab: str = "models"
    search: str = ""
    show_account_section: bool = True
    show_assets_section: bool = True
    status: str = "Disconnected"
    models: List[AssetRecord] = field(default_factory=list)
    worlds: List[AssetRecord] = field(default_factory=list)
    packs: List[AssetRecord] = field(default_factory=list)
    selected_pack_id: Optional[str] = None
    owner: Optional[AssetRecord] = None
    _connection_generation: int = field(default=0, init=False, repr=False, compare=False)
    _connection_lock: Any = field(default_factory=threading.RLock, init=False, repr=False, compare=False)

    @property
    def connected(self) -> bool:
        return bool(self.access_token)

    def set_connected(self, access_token: str) -> None:
        with self._connection_lock:
            self._connection_generation += 1
            self._clear_connection()
            self.access_token = access_token
            self.status = "Connected"

    def _clear_connection(self) -> None:
        self.access_token = None
        self.models = []
        self.worlds = []
        self.packs = []
        self.selected_pack_id = None
        self.owner = None
        self.status = "Disconnected"

    def begin_connection_attempt(self) -> int:
        with self._connection_lock:
            self._connection_generation += 1
            return self._connection_generation

    def connection_generation(self) -> int:
        with self._connection_lock:
            return self._connection_generation

    def is_current_connection(self, generation: int) -> bool:
        with self._connection_lock:
            return generation == self._connection_generation

    def set_status_if_current(self, generation: int, status: str) -> None:
        with self._connection_lock:
            if generation == self._connection_generation:
                self.status = status

    def commit_connection(
        self,
        generation: int,
        access_token: str,
        save_credentials: Optional[Callable[[], None]] = None,
    ) -> Optional[int]:
        # Serialize credential persistence and publication with logout. Network
        # work stays outside this lock, and stale responses never save credentials.
        with self._connection_lock:
            if generation != self._connection_generation:
                return None
            if save_credentials:
                save_credentials()
            self.set_connected(access_token)
            return self._connection_generation

    def disconnect(self, clear_credentials: Optional[Callable[[], None]] = None) -> None:
        with self._connection_lock:
            self._connection_generation += 1
            self._clear_connection()
            if clear_credentials:
                clear_credentials()

    def refresh(self, client: Any, limit: int = 50) -> bool:
        with self._connection_lock:
            token = self.access_token
            generation = self._connection_generation
            if not token:
                self.status = "Connect to Mint first"
                return False

        try:
            owner = client.me(token)
            models = _page_data(client.list_models(token, limit=limit))
            worlds = _page_data(client.list_worlds(token, limit=limit))
            packs = _page_data(client.list_packs(token, limit=limit))
        except Exception:
            if not self.is_current_connection(generation):
                return False
            raise
        with self._connection_lock:
            if generation != self._connection_generation:
                return False
            self.owner, self.models, self.worlds, self.packs = owner, models, worlds, packs
            if self.selected_pack_id and not self.selected_pack():
                self.selected_pack_id = None
            if not models and not worlds and not packs:
                self.status = (
                    "No Mint assets yet. Sign in and add Credits "
                    "(Packs from $5 at mint.gg/packs or plans at mint.gg/pricing), "
                    "then click Refresh"
                )
            else:
                self.status = "Loaded %d models, %d worlds, and %d packs" % (
                    len(models),
                    len(worlds),
                    len(packs),
                )
            return True

    def filtered_models(self) -> List[AssetRecord]:
        return [asset for asset in self.models if _matches_search(asset, self.search)]

    def filtered_worlds(self) -> List[AssetRecord]:
        return [asset for asset in self.worlds if _matches_search(asset, self.search)]

    def filtered_packs(self) -> List[AssetRecord]:
        return [asset for asset in self.packs if _matches_search(asset, self.search)]

    def selected_pack(self) -> Optional[AssetRecord]:
        if not self.selected_pack_id:
            return None
        for pack in self.packs:
            if pack.get("id") == self.selected_pack_id:
                return pack
        return None

    def pack_models(self, pack: Optional[AssetRecord] = None) -> List[AssetRecord]:
        source = pack if pack is not None else self.selected_pack()
        items = source.get("items") if isinstance(source, dict) else None
        if not isinstance(items, list):
            return []

        models: List[AssetRecord] = []
        for item in items:
            if not isinstance(item, dict):
                continue
            model = item.get("model")
            if isinstance(model, dict):
                models.append(model)
        return models

    def find_model(self, asset_id: str) -> Optional[AssetRecord]:
        for model in self.models:
            if model.get("id") == asset_id:
                return model
        for pack in self.packs:
            for model in self.pack_models(pack):
                if model.get("id") == asset_id:
                    return model
        return None

    def find_world(self, asset_id: str) -> Optional[AssetRecord]:
        for world in self.worlds:
            if world.get("id") == asset_id:
                return world
        return None
