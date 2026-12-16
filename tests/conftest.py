# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Guido Ratti
"""Configurazione comune dei test.

Servizio HTTP simulato locale (``service``) e cache temporanea (``cache``) per i moduli di rete.

Ogni test gira con una cartella home temporanea: così nessun test può
scrivere nella vera cache ``~/Library/Caches/AstroTwo/`` (04-cache.md §12).
"""

import os
import re
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from astrotwo.core.cache import SharedCache

# Test dell'interfaccia con pytest-qt sulla piattaforma Qt ``offscreen`` (senza schermo, 40 §12). Qui e non in
# ``tests/ui/conftest.py``: un secondo modulo ``conftest`` nasconderebbe questo a ``tests/test_network_retries.py``.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
# Stile Fusion nei test su ogni sistema (65 P31, sprint W3): con ``offscreen`` è già quello di macOS e Linux; su Windows
# Qt sceglierebbe lo stile nativo (margini e misure minime più grandi: pannelli più larghi, cielo di 320 pixel invece
# di 587). L'aspetto nativo di Windows si guarda a mano nel megatest (62 §3.16).
os.environ.setdefault("QT_STYLE_OVERRIDE", "Fusion")
# Su Windows la piattaforma ``offscreen`` cerca i font solo in QT_QPA_FONTDIR (vuota nella ruota di PySide6): senza,
# nessun font (famiglia vuota) e testi misurati con metriche di ripiego, pannelli più larghi (65 P31, sprint W3). I
# font di sistema di Windows li danno come sul Mac e su Linux; l'app vera usa la piattaforma ``windows``.
if os.name == "nt":
    os.environ.setdefault("QT_QPA_FONTDIR", os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"))

#: Limite per test di rete (secondi): comprende le ripetizioni (``_with_network_retries``); gli altri test hanno
#: ``timeout`` di ``pyproject.toml`` (pytest-timeout, metodo ``thread``).
NETWORK_TEST_TIMEOUT = 600

pytest_plugins = ["pytester"]  # per il test della regola di ripetizione dei test di rete


@pytest.fixture(autouse=True, scope="session")
def _samp_local_only():
    """Hub e client SAMP creati dai test (anche quelli che simulano un programma esterno) solo su ``127.0.0.1``: senza
    questa opzione ``pyvo.samp`` prova ``http://google.com`` a ogni avvio (come ``_samp_local_only`` del 14)."""
    from pyvo.samp import conf

    conf.use_internet = False
    yield


@pytest.fixture(autouse=True)
def _no_real_network(request, monkeypatch):
    """Nessun test del commit usa la rete vera (sprint C8b del 25): fuori dai test ``network`` ogni connessione
    verso un indirizzo non locale è rifiutata **e** il test fallisce, anche se il codice ha gestito l'errore (ripiego
    sulla cache o su un mirror) e altrimenti passerebbe senza che nessuno se ne accorga."""
    if request.node.get_closest_marker("network") is not None:
        yield
        return
    import ipaddress
    import socket

    attempts: list = []
    real_connect, real_connect_ex = socket.socket.connect, socket.socket.connect_ex

    def remote(sock, address) -> bool:
        if sock.family not in (socket.AF_INET, socket.AF_INET6) or not isinstance(address, tuple):
            return False
        host = str(address[0]).split("%")[0]
        try:
            return not ipaddress.ip_address(host).is_loopback
        except ValueError:
            return host != "localhost"

    def connect(sock, address):
        if remote(sock, address):
            attempts.append(address)
            raise ConnectionRefusedError(f"rete vera vietata nei test del commit: {address}")
        return real_connect(sock, address)

    def connect_ex(sock, address):
        if remote(sock, address):
            attempts.append(address)
            return 111  # ECONNREFUSED
        return real_connect_ex(sock, address)

    monkeypatch.setattr(socket.socket, "connect", connect)
    monkeypatch.setattr(socket.socket, "connect_ex", connect_ex)
    yield
    assert not attempts, f"il test ha provato la rete vera (non è marcato network): {attempts}"


@pytest.fixture(autouse=True)
def _memory_sky_renderer(request, monkeypatch):
    """Sulla piattaforma ``offscreen`` non c'è GPU: il visualizzatore del 41 disegna in memoria (tranne ``gl``)."""
    import sys

    if "astrotwo.ui.sky_viewer" in sys.modules and request.node.get_closest_marker("gl") is None:
        from tests.ui.fake_renderer import MemoryRenderer

        monkeypatch.setattr(sys.modules["astrotwo.ui.sky_viewer"], "DEFAULT_RENDERER", MemoryRenderer)


@pytest.fixture(autouse=True)
def _no_real_keychain(monkeypatch):
    """La finestra del 40 non usa mai il Portachiavi vero nei test (44 §12: Portachiavi simulato del 31)."""
    import sys

    if "astrotwo.ui.main_window" in sys.modules:
        from tests.ai.fake_providers import FakeKeychain

        monkeypatch.setattr(sys.modules["astrotwo.ui.main_window"], "default_keychain", FakeKeychain)


@pytest.fixture(autouse=True)
def _interface_language_english(monkeypatch):
    """La lingua ``system`` vale inglese nei test, qualunque sia la lingua del Mac (i test non dipendono dal sistema).

    Il codice dell'app resta quello vero (``system`` segue ``QLocale.system()``); i test che verificano l'italiano
    lo impostano esplicitamente (``language = it``).
    """
    import sys

    if "astrotwo.ui.main_window" in sys.modules:
        mw = sys.modules["astrotwo.ui.main_window"]
        real = mw.load_translations
        monkeypatch.setattr(mw, "load_translations",
                            lambda language, app=None: real("en" if language == "system" else language, app))


#: Errori dei moduli già in codice + ``params`` (D40-3): ogni istanza creata in un test viene controllata contro il
#: catalogo dei messaggi (voce, ``reason``, nomi e tipi dei parametri, JSON, testi senza segnaposto rimasti).
CONVERTED_ERROR_CLASSES = (
    ("astrotwo.core.coordinates_wcs", "CoordinatesWcsError"),
    ("astrotwo.core.images_fits", "ImagesFitsError"),
    ("astrotwo.core.hips", "HiPSError"),
    ("astrotwo.core.catalogs", "CatalogsError"),
    ("astrotwo.core.vo_protocols", "VoProtocolsError"),
    ("astrotwo.core.moc", "MocError"),
    ("astrotwo.core.planetary_data", "PlanetaryDataError"),
    ("astrotwo.core.crossmatch", "CrossmatchError"),
    ("astrotwo.core.measures", "MeasuresError"),
    ("astrotwo.core.calculators", "CalculatorError"),
    ("astrotwo.core.commands", "CommandError"),
    ("astrotwo.core.cache", "CacheError"),
    ("astrotwo.ai.keychain_keys", "KeychainError"),
    ("astrotwo.ai.provider_adapter", "ProviderAdapterError"),
    ("astrotwo.ai.provider_adapter", "ProfileError"),
    ("astrotwo.ai.tool_registry", "ToolRegistryError"),
    ("astrotwo.ai.chat_assistant", "AssistantError"),
    ("astrotwo.analysis.object_profile", "ObjectProfileError"),
    ("astrotwo.analysis.profile_export", "ProfileExportError"),
)


@pytest.fixture(autouse=True, scope="session")
def _module_messages_match_catalog():
    import importlib

    try:
        from tests.message_helpers import check_error, check_message
    except ImportError:  # copia di questo conftest in un progetto di prova (pytester): niente controllo
        yield
        return

    restore = []
    for module_name, class_name in CONVERTED_ERROR_CLASSES:
        cls = getattr(importlib.import_module(module_name), class_name)
        original = cls.__init__

        def checked(self, *args, __original=original, __name=class_name, **kwargs):
            __original(self, *args, **kwargs)
            from astrotwo.messages_catalog import has_message

            # I codici dei moduli dell'interfaccia (UI_*, EXPORT_*, PREFERENCE_*) li controlla il test di T18 sul codice.
            if has_message(self.code) or __name != "CommandError":
                check_error(self)

        cls.__init__ = checked
        restore.append((cls, "__init__", original))
    warning_cls = importlib.import_module("astrotwo.core.coordinates_wcs").ModuleWarning
    original_new = warning_cls.__new__

    def checked_new(cls, code, text, params=None):
        self = original_new(cls, code, text, params)
        from astrotwo.messages_catalog import has_message

        if has_message(code):  # i codici di moduli non ancora convertiti (es. CACHE_FULL) non hanno voce
            check_message(code, self.params, text)
        return self

    warning_cls.__new__ = checked_new
    restore.append((warning_cls, "__new__", original_new))
    # Avvisi ed errori del 05 (``ResultMessage``): con ``params`` (o senza, se la voce non ne chiede) si controllano
    # contro il catalogo; i codici dei moduli non ancora convertiti non hanno voce.
    result_cls = importlib.import_module("astrotwo.core.commands").ResultMessage
    original_init = result_cls.__init__

    def checked_init(self, code, text, params=None):
        original_init(self, code, text, {} if params is None else params)
        from astrotwo.messages_catalog import has_message, uses_catalog

        if has_message(code) and (self.params or uses_catalog(code, self.params)):
            check_message(code, self.params, text)

    result_cls.__init__ = checked_init
    restore.append((result_cls, "__init__", original_init))
    # Errori e avvisi dell'adattatore del 30: ``ProviderError`` (codice, testo, attesa, params) e ``ProviderNotice``.
    adapter_module = importlib.import_module("astrotwo.ai.provider_adapter")
    verification = importlib.import_module("astrotwo.ai.result_verification")
    assistant = importlib.import_module("astrotwo.ai.chat_assistant")
    for cls, text_name in ((adapter_module.ProviderError, "message"), (adapter_module.ProviderNotice, "text"),
                           (verification.VerificationIssue, "text"), (assistant.Note, "text"),
                           (importlib.import_module("astrotwo.core.cache").CacheWarning, "message")):
        original_cls_init = cls.__init__

        def checked_cls_init(self, *args, __original=original_cls_init, __text=text_name, **kwargs):
            __original(self, *args, **kwargs)
            from astrotwo.messages_catalog import has_message, uses_catalog

            if has_message(self.code) and (self.params or uses_catalog(self.code, self.params)):
                check_message(self.code, self.params, getattr(self, __text))

        cls.__init__ = checked_cls_init
        restore.append((cls, "__init__", original_cls_init))
    yield
    for cls, name, original in restore:
        setattr(cls, name, original)


@pytest.fixture(autouse=True)
def _temporary_home(tmp_path_factory, monkeypatch):
    home = tmp_path_factory.mktemp("home")
    monkeypatch.setenv("HOME", str(home))
    # Windows: Path.home() legge USERPROFILE; cartelle di Windows e di Linux (D65-2) anche loro nella home finta
    monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.setenv("LOCALAPPDATA", str(home / "AppData" / "Local"))
    for variable in ("XDG_CACHE_HOME", "XDG_DATA_HOME"):
        monkeypatch.delenv(variable, raising=False)
    return home


@pytest.fixture(autouse=True)
def _no_real_mirrors(request, monkeypatch):
    """Fuori dai test di rete la tabella dei mirror verificati del 12 (``MIRROR_FALLBACKS``, URL reali) è vuota: un
    test con un servizio finto che non risponde non deve mai raggiungere ESASky o IRSA (sprint 10b). I test del
    ripiego scrivono la loro tabella con i server finti."""
    import dataclasses

    from astrotwo.core import catalogs, vo_protocols

    vo_protocols.reset_mirror_state()  # stato dei mirror di sessione del 14 (sprint B4): ogni test parte dal principale
    from astrotwo.core import hips as _hips

    _hips.reset_cds_state()  # D25-18: nessuna prova di CDS giù ereditata da un altro test
    if request.node.get_closest_marker("network") is None:
        from astrotwo.core import hips

        monkeypatch.setattr(hips, "MIRROR_FALLBACKS", {})
        # Sprint B4: nessun mirror reale del 14 (Harvard) né archivio originale reale del 13 (ESA, IRSA) nei test con
        # servizi finti; i test del ripiego scrivono i loro server finti.
        monkeypatch.setattr(vo_protocols, "SERVICE_MIRRORS", {})
        monkeypatch.setattr(catalogs, "FIXED_COLLECTIONS", tuple(
            dataclasses.replace(c, archive=None) for c in catalogs.FIXED_COLLECTIONS))
    yield
    vo_protocols.reset_mirror_state()


class FakeService:
    """Server HTTP locale: ``routes[path] = funzione(richiesta) -> (stato, content-type, corpo)``."""

    def __init__(self):
        self.routes = {}
        self.prefix_routes = {}  # prefisso del percorso → funzione (es. tile HiPS)
        self.requests = []
        service = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def _serve(self, method):
                parsed = urllib.parse.urlsplit(self.path)
                length = int(self.headers.get("Content-Length") or 0)
                body = self.rfile.read(length) if length else b""
                params = dict(urllib.parse.parse_qsl(parsed.query))
                if method == "POST" and self.headers.get("Content-Type", "").startswith("application/x-www-form"):
                    params.update(urllib.parse.parse_qsl(body.decode()))
                request = {"method": method, "path": parsed.path, "params": params, "body": body,
                           "headers": dict(self.headers)}
                service.requests.append(request)
                route = service.routes.get(parsed.path) or next(
                    (r for prefix, r in service.prefix_routes.items() if parsed.path.startswith(prefix)), None)
                if route is None:
                    status, ctype, payload, extra = 404, "text/plain", b"not found", []
                else:
                    status, ctype, payload, *extra = route(request)
                    payload = payload.encode() if isinstance(payload, str) else payload
                self.send_response(status)
                for name, value in (extra[0] if extra else {}).items():
                    self.send_header(name, value)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def do_GET(self):
                self._serve("GET")

            def do_POST(self):
                self._serve("POST")

            def do_DELETE(self):
                self._serve("DELETE")

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()

    def hits(self, path):
        return sum(1 for r in self.requests if r["path"] == path)


@pytest.fixture
def service():
    fake = FakeService()
    yield fake
    fake.close()


@pytest.fixture
def cache(tmp_path):
    """Cache comune in una cartella temporanea (04-cache.md)."""
    with SharedCache(tmp_path / "cache") as shared:
        yield shared


# --- Test di rete: ripetizione solo per errori di connessione o timeout -----------------------
# Decisione del proprietario del 2026-10-11: al massimo 2 ripetizioni, solo per i test con il
# marcatore ``network`` e solo se l'errore è di connessione o di timeout, mai per un risultato
# sbagliato (un AssertionError non si ripete); ogni ripetizione è scritta nel risultato del test.
# Dal 2026-10-16 (decisione del proprietario) contano come la connessione anche le risposte HTTP
# 429, 502, 503 e 504 dei servizi esterni (servizio temporaneamente non disponibile).

NETWORK_RETRIES = 2
# Testi fissi con cui pyvo segnala connessione fallita o timeout (DALServiceError senza causa concatenata).
_PYVO_NETWORK_TEXTS = ("Connection failed", "Request timed out")
# Decisione del proprietario del 2026-10-16: servizio esterno temporaneamente non disponibile, trattato
# come la connessione (stesse ripetizioni, commit dichiarato). Gli altri 4xx restano risultati sbagliati.
TRANSIENT_HTTP_STATUSES = (429, 502, 503, 504)
_TRANSIENT_HTTP_TEXT = re.compile(
    r"\bHTTP (?P<a>429|502|503|504)\b|\b(?P<b>429|502|503|504) (?:Client|Server) Error\b"
    # testo dell'archivio Gaia (astroquery, sprint D8): "Error 503: Server overloaded: …"
    r"|\bError (?P<c>429|502|503|504):")


def _transient_http_status(exc: BaseException) -> int | None:
    """Stato HTTP 429/502/503/504 dichiarato dall'eccezione (attributi o testo fisso), altrimenti ``None``."""
    response = getattr(exc, "response", None)
    details = getattr(exc, "details", None)
    for status in (getattr(exc, "status", None), getattr(response, "status_code", None),
                   details.get("status") if isinstance(details, dict) else None):
        if isinstance(status, int) and status in TRANSIENT_HTTP_STATUSES:
            return status
    match = _TRANSIENT_HTTP_TEXT.search(str(exc))
    return int(match.group("a") or match.group("b") or match.group("c")) if match else None


def network_reason(exc: BaseException) -> str | None:
    """Motivo "di rete" (connessione, timeout, HTTP 429/502/503/504) lungo la catena delle cause, altrimenti ``None``."""
    import socket

    import requests

    seen = set()
    while exc is not None and id(exc) not in seen:
        seen.add(id(exc))
        if isinstance(exc, AssertionError):
            return None
        if isinstance(exc, (requests.exceptions.ConnectionError, requests.exceptions.Timeout, ConnectionError,
                            TimeoutError, socket.timeout)):
            return f"connessione: {type(exc).__name__}"
        if getattr(exc, "code", None) == "NET_TIMEOUT":  # errori dei moduli di AstroTwo per la rete
            return f"connessione: {type(exc).__name__}"
        if type(exc).__name__ == "DALServiceError" and any(t in str(exc) for t in _PYVO_NETWORK_TEXTS):
            return f"connessione: {type(exc).__name__}"
        status = _transient_http_status(exc)
        if status is not None:
            return f"servizio temporaneamente non disponibile: HTTP {status} ({type(exc).__name__})"
        exc = exc.__cause__ or exc.__context__
    return None


# --- 404 del CDS = servizio giù (decisione del proprietario del 2026-11-11, come D14-16 del 14) ---------------
# Durante il guasto del CDS osservato dal 2026-11-10 i suoi servizi rispondono HTTP 404 (pagina HTML). Un test di
# rete che riceve un 404 da un host del CDS si **salta** con il motivo «servizio giù: HTTP 404 (<host>)», ma solo se
# una **sonda** indipendente su un indirizzo del servizio noto e valido fallisce anche lei (404, 429, 5xx,
# connessione o timeout). Se la sonda risponde, il 404 viene da un indirizzo sbagliato nostro e il test **fallisce**
# come prima. Host del CDS senza sonda: non si può distinguere, il test fallisce (02-convenzioni.md §8, punto 8).

CDS_HOST_SUFFIXES = (".cds.unistra.fr", ".u-strasbg.fr")
#: Sonda di ogni servizio del CDS: un indirizzo valido che risponde 200 quando il servizio funziona.
CDS_PROBES = {
    "simbad.cds.unistra.fr": "https://simbad.cds.unistra.fr/simbad/sim-tap/sync?REQUEST=doQuery&LANG=ADQL"
                             "&FORMAT=votable&QUERY=SELECT%20TOP%201%20main_id%20FROM%20basic",
    "tapvizier.cds.unistra.fr": "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync?REQUEST=doQuery&LANG=ADQL"
                                "&FORMAT=votable&QUERY=SELECT%20TOP%201%20*%20FROM%20%22II/246/out%22",
    "vizier.cds.unistra.fr": "https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=II/246",
    "alasky.cds.unistra.fr": "https://alasky.cds.unistra.fr/MocServer/query?ID=CDS/P/DSS2/color&get=record",
}
_URL = re.compile(r"https?://([A-Za-z0-9.-]+)")
_NOT_FOUND_TEXT = re.compile(r"\bHTTP 404\b|\b404 (?:Client Error|Not Found)\b|\bError 404\b")


def _status_404(exc: BaseException) -> bool:
    response = getattr(exc, "response", None)
    details = getattr(exc, "details", None)
    params = getattr(exc, "params", None)
    for status in (getattr(exc, "status", None), getattr(response, "status_code", None),
                   details.get("status") if isinstance(details, dict) else None,
                   params.get("status") if isinstance(params, dict) else None):
        if status == 404 and not isinstance(status, bool):
            return True
    return bool(_NOT_FOUND_TEXT.search(str(exc)))


def cds_not_found_host(exc: BaseException) -> str | None:
    """Host del CDS che ha risposto HTTP 404 lungo la catena delle cause, altrimenti ``None``."""
    seen = set()
    while exc is not None and id(exc) not in seen:
        seen.add(id(exc))
        if isinstance(exc, AssertionError):
            return None
        if _status_404(exc):
            response = getattr(exc, "response", None)
            hosts = _URL.findall(f"{getattr(response, 'url', '') or ''} {exc}")
            for host in hosts:
                if host.lower().endswith(CDS_HOST_SUFFIXES):
                    return host.lower()
        exc = exc.__cause__ or exc.__context__
    return None


def probe_service(host: str) -> str | None:
    """Esito della sonda di ``host``: testo del guasto se il servizio è giù, ``None`` se risponde (o senza sonda)."""
    import requests

    url = CDS_PROBES.get(host)
    if url is None:
        return None
    try:
        status = requests.get(url, timeout=(10, 30)).status_code
    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as exc:
        return f"sonda {url}: {type(exc).__name__}"
    if status == 404 or status == 429 or status >= 500:
        return f"sonda {url}: HTTP {status}"
    return None


def cds_down_reason(exc: BaseException, probe=None) -> str | None:
    """Motivo «servizio giù: HTTP 404 (<host>)» se il 404 viene dal CDS e la sonda conferma il guasto."""
    host = cds_not_found_host(exc)
    if host is None:
        return None
    failed = (probe or probe_service)(host)
    return f"servizio giù: HTTP 404 ({host}); {failed}" if failed else None


def network_failure(exc: BaseException) -> bool:
    """Vero solo per connessione, timeout o servizio temporaneamente non disponibile (02-convenzioni.md §8)."""
    return network_reason(exc) is not None


def _with_network_retries(item):
    original = item.runtest

    def runtest():
        for attempt in range(NETWORK_RETRIES + 1):
            try:
                return original()
            except BaseException as exc:
                reason = network_reason(exc)
                if reason is None:
                    down = cds_down_reason(exc)  # 404 del CDS confermato dalla sonda: saltato, mai nascosto
                    if down is not None:
                        item.user_properties.append(("network_skipped", down))
                        pytest.skip(down)
                if attempt == NETWORK_RETRIES or reason is None:
                    if reason is not None:
                        # Fallito ancora per la rete dopo le ripetizioni (02-convenzioni.md §8, punto 8).
                        item.user_properties.append(("network_final", reason))
                    raise
                item.user_properties.append(
                    ("network_retry", f"tentativo {attempt + 1} fallito per la rete "
                                      f"({type(exc).__name__}: {str(exc)[:200]}); ripetuto"))
    return runtest


def pytest_collection_modifyitems(config, items):
    for item in items:
        if item.get_closest_marker("network") is not None:
            item.runtest = _with_network_retries(item)
            if item.get_closest_marker("timeout") is None:
                # limite più alto (3 tentativi con i timeout di rete del 04), 600 s invece dei 120 s di default
                item.add_marker(pytest.mark.timeout(NETWORK_TEST_TIMEOUT))


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    retries = [text for name, text in item.user_properties if name == "network_retry"]
    if report.when == "call" and retries:
        report.sections.append(("ripetizioni di rete", "\n".join(retries)))


def pytest_terminal_summary(terminalreporter):
    lines = []
    for reports in terminalreporter.stats.values():
        for report in reports:
            if getattr(report, "when", None) != "call":
                continue
            retries = [text for name, text in getattr(report, "user_properties", []) if name == "network_retry"]
            if retries:
                lines.append(f"{report.nodeid} [{report.outcome}] dopo {len(retries)} ripetizioni: "
                             + " | ".join(retries))
    if lines:
        terminalreporter.write_sep("-", "test di rete ripetuti per errori di connessione o timeout")
        for line in lines:
            terminalreporter.write_line(line)
