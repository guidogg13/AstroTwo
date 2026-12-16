# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Guido Ratti
"""Chiavi API nell'archivio **vero** del sistema sui runner (``mdfiles/65-windows-linux.md`` §3.12, sprint W3; D65-1).

Girano solo nei workflow, dove la variabile ``ASTROTWO_KEY_STORE_EXPECT`` dice che cosa ci si aspetta:

- ``available``: Windows (Gestione credenziali del runner) e Linux con GNOME Keyring avviato in una sessione D-Bus
  (passo dedicato del workflow ``tests``): la chiave finta va e torna dall'archivio del sistema, con il backend
  forzato del 31, e nessun file della home finta la contiene;
- ``unavailable``: Linux senza Secret Service (passo normale dei test su ``ubuntu-latest``): ``KEYCHAIN_UNAVAILABLE``,
  la chiave non si salva da nessuna parte e l'utente lo vede nelle impostazioni dell'assistente.

Senza la variabile (Mac di sviluppo, PC di chi prova i test) si saltano: non si tocca mai l'archivio vero di una
persona. Su macOS il Portachiavi vero si prova a mano (marcatore ``keychain``, 31 §12).
"""

from __future__ import annotations

import importlib.util
import json
import os
import platform
import uuid
from pathlib import Path

import pytest
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QPushButton

from astrotwo.ai.keychain_keys import SYSTEM_STORES, KeychainError, KeychainStore
from astrotwo.ai.provider_adapter import ProviderProfile
from astrotwo.ui import main_window as mw
from tests.ui.test_ai_panel import MODEL, REMOTE, entry_for
from tests.ui.test_main_window import make_window, settings_path  # noqa: F401 - fixture

#: La funzione vera del 40, presa all'import: ``tests/conftest.py`` (``_no_real_keychain``) la sostituisce nei test.
REAL_DEFAULT_KEYCHAIN = mw.default_keychain
EXPECT = os.environ.get("ASTROTWO_KEY_STORE_EXPECT", "")
pytestmark = pytest.mark.skipif(
    EXPECT not in ("available", "unavailable") or platform.system() not in SYSTEM_STORES,
    reason="solo nei workflow su Windows e Linux (ASTROTWO_KEY_STORE_EXPECT), mai sull'archivio di una persona")

def fake_key() -> str:
    """Chiave finta, diversa a ogni prova (si riconosce se finisce in un file)."""
    return f"sk-finta-ci-{uuid.uuid4().hex}"


def files_containing(text: str, *roots: Path) -> list[str]:
    """File sotto le cartelle date che contengono il testo (in UTF-8 o UTF-16, come scrive Windows)."""
    needles = (text.encode("utf-8"), text.encode("utf-16-le"))
    found = []
    for root in roots:
        if not root.exists():
            continue
        for path in root.rglob("*"):
            try:
                data = path.read_bytes() if path.is_file() else b""
            except OSError:
                continue
            if any(n in data for n in needles):
                found.append(str(path))
    return found


def user_folders() -> list[Path]:
    """Home finta del conftest con le cartelle dei dati di Windows e Linux (D65-2) e la configurazione di keyring."""
    home = Path.home()
    return [home] + [Path(os.environ[v]) for v in ("LOCALAPPDATA", "APPDATA", "XDG_DATA_HOME", "XDG_CONFIG_HOME")
                     if os.environ.get(v)]


def test_no_file_backend_installed():
    """Nessun backend su file nell'ambiente (``keyrings.alt``, in chiaro): non c'è niente su cui ripiegare."""
    assert importlib.util.find_spec("keyrings") is None or importlib.util.find_spec("keyrings.alt") is None


@pytest.mark.skipif(EXPECT != "available", reason="archivio del sistema non disponibile su questo runner")
def test_key_round_trip_in_the_system_store(monkeypatch):
    """La chiave va solo nell'archivio del sistema, con il backend forzato del 31 (mai la scelta di ``keyring``)."""
    import keyring

    monkeypatch.setattr(keyring, "get_keyring", lambda: pytest.fail("scelta automatica di keyring usata"))
    module_name, class_name, _ = SYSTEM_STORES[platform.system()]
    store = KeychainStore(service=f"dev.pages.astrotwo.ai.ci-{uuid.uuid4().hex[:12]}")
    backend = type(store._backend)
    assert (backend.__module__, backend.__name__) == (f"keyring.backends.{module_name}", class_name)
    key = fake_key()
    try:
        store.store_key("ci-profile", key)
        assert store.has_key("ci-profile") and store.get_key("ci-profile").reveal() == key
        assert files_containing(key, *user_folders()) == []
    finally:
        assert store.delete_key("ci-profile") == "deleted"
    assert not store.has_key("ci-profile")
    assert files_containing(key, *user_folders()) == []


@pytest.mark.skipif(EXPECT != "unavailable", reason="archivio del sistema disponibile su questo runner")
def test_store_unavailable_nothing_saved():
    """Senza Secret Service: ``KEYCHAIN_UNAVAILABLE`` (``store_unavailable``), nessun ripiego su file."""
    with pytest.raises(KeychainError) as caught:
        KeychainStore()
    assert caught.value.code == "KEYCHAIN_UNAVAILABLE"
    assert caught.value.params["reason"] in ("store_unavailable", "store_not_loadable")
    missing = REAL_DEFAULT_KEYCHAIN()
    with pytest.raises(KeychainError):
        missing.store_key("ci-profile", fake_key())


def _settings_dialog(qtbot, settings_path, cache):  # noqa: F811
    profile = ProviderProfile("openai_compatible", REMOTE, MODEL)
    settings = QSettings(settings_path, QSettings.Format.IniFormat)
    settings.setValue("assistant/profiles", json.dumps({profile.id: entry_for(REMOTE)}))
    settings.setValue("assistant/active", profile.id)
    settings.sync()
    win = make_window(qtbot, settings_path, cache, keychain=REAL_DEFAULT_KEYCHAIN())
    return win, win.ai_panel.open_settings(), profile.id


@pytest.mark.skipif(EXPECT != "unavailable", reason="archivio del sistema disponibile su questo runner")
def test_user_sees_that_the_key_was_not_saved(qtbot, settings_path, cache):  # noqa: F811
    win, dialog, _ = _settings_dialog(qtbot, settings_path, cache)
    try:
        key = fake_key()
        dialog.key.setText(key)
        dialog.findChild(QPushButton, "saveKey").click()
        assert dialog.key.text() == ""
        assert dialog.key_state.text().startswith("KEYCHAIN_UNAVAILABLE"), dialog.key_state.text()
        assert key not in dialog.key_state.text()
        assert files_containing(key, *user_folders(), Path(settings_path).parent) == []
        dialog.reject()
    finally:
        win.confirm = lambda *a: True
        win.close()


@pytest.mark.skipif(EXPECT != "available", reason="archivio del sistema non disponibile su questo runner")
def test_user_saves_and_deletes_the_key(qtbot, settings_path, cache):  # noqa: F811
    win, dialog, profile_id = _settings_dialog(qtbot, settings_path, cache)
    try:
        key = fake_key()
        dialog.key.setText(key)
        dialog.findChild(QPushButton, "saveKey").click()
        assert dialog.key_state.text() == f"A key for {profile_id} is in the Keychain."
        assert files_containing(key, *user_folders(), Path(settings_path).parent) == []
        dialog.findChild(QPushButton, "deleteKey").click()
        assert dialog.key_state.text() == f"No key for {profile_id} in the Keychain."
        dialog.reject()
    finally:
        KeychainStore().delete_key(profile_id)  # pulizia anche se una verifica è fallita
        win.confirm = lambda *a: True
        win.close()
