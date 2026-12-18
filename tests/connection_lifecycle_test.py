import threading
import unittest
from unittest.mock import patch

from mint_blender_asset_browser.auth import TokenResponse
from mint_blender_asset_browser.browser import AssetBrowserState
from mint_blender_asset_browser.config import MintBlenderConfig
from mint_blender_asset_browser import ui


class Store:
    def __init__(self):
        self.saved = []

    def save(self, value):
        self.saved.append(value)

    def clear(self):
        self.saved.clear()


class Callback:
    def __init__(self):
        self.closed = False

    def wait_for_callback(self, _state):
        return "dummy-code"

    def close(self):
        self.closed = True


class Controller:
    class Session:
        state = "dummy-state"
        verifier = "dummy-verifier"
        redirect_uri = "http://127.0.0.1:1/callback"

    pending_session = Session()


class ConnectionLifecycleTest(unittest.TestCase):
    def test_delayed_exchange_cannot_persist_or_publish_after_logout_or_replacement(self):
        for replace in [False, True]:
            with self.subTest(replace=replace):
                state, store, callback = AssetBrowserState(), Store(), Callback()
                entered, release = threading.Event(), threading.Event()
                generation = state.begin_connection_attempt()

                def exchange(*_args, **_kwargs):
                    entered.set()
                    if not release.wait(2):
                        raise TimeoutError("Fixture barrier")
                    return TokenResponse(access_token="old-access", refresh_token="old-refresh", expires_in=3600, token_type="Bearer")

                with patch.object(ui, "RUNTIME_STATE", state), patch.object(ui, "exchange_authorization_code", exchange), patch.object(ui, "MintBlenderClient") as client:
                    thread = threading.Thread(target=ui._complete_oauth, args=(MintBlenderConfig(), store, callback, Controller(), generation))
                    thread.start()
                    try:
                        self.assertTrue(entered.wait(2))
                        ui.disconnect_mint(MintBlenderConfig(), state=state, token_store=store)
                        if replace:
                            newer = state.begin_connection_attempt()
                            state.commit_connection(newer, "new-access", lambda: store.save("new-refresh"))
                            state.owner = {"id": "new-owner"}
                        release.set()
                        thread.join(2)
                        self.assertFalse(thread.is_alive())
                        self.assertEqual(state.access_token, "new-access" if replace else None)
                        self.assertEqual(store.saved, ["new-refresh"] if replace else [])
                        self.assertEqual(state.owner, {"id": "new-owner"} if replace else None)
                        client.assert_not_called()
                        self.assertTrue(callback.closed)
                    finally:
                        release.set()
                        thread.join(2)

    def test_asset_refresh_cannot_repopulate_a_disconnected_or_replaced_connection(self):
        for replace in [False, True]:
            with self.subTest(replace=replace):
                state = AssetBrowserState()
                state.set_connected("old-access")
                entered, release = threading.Event(), threading.Event()

                class Client:
                    def me(self, token):
                        entered.set()
                        if not release.wait(2):
                            raise TimeoutError("Fixture barrier")
                        return {"id": token}

                    def list_models(self, _token, limit=50):
                        return {"data": [{"id": "old-model"}]}

                    list_worlds = list_models
                    list_packs = list_models

                thread = threading.Thread(target=state.refresh, args=(Client(),))
                thread.start()
                try:
                    self.assertTrue(entered.wait(2))
                    state.disconnect()
                    if replace:
                        state.set_connected("new-access")
                    release.set()
                    thread.join(2)
                    self.assertFalse(thread.is_alive())
                    self.assertIsNone(state.owner)
                    self.assertEqual(state.models, [])
                    self.assertEqual(state.worlds, [])
                    self.assertEqual(state.packs, [])
                    self.assertEqual(state.status, "Connected" if replace else "Disconnected")
                finally:
                    release.set()
                    thread.join(2)


if __name__ == "__main__":
    unittest.main()
