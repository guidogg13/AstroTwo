# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Guido Ratti
"""Servizi simulati del profilo (sprint C2–C3) con le **risposte vere registrate il 2026-11-07**.

Le risposte sono in ``tests/analysis/data/profile/`` (``index.json``: servizio e interrogazione ADQL inviata → file,
server che ha risposto, data). Le hanno date il mirror SIMBAD di Harvard (CDS irraggiungibile quel giorno), l'archivio
Gaia dell'ESA, il NASA Exoplanet Archive e (sprint C3) l'IRSA a richieste fatte dal codice del 25 stesso, per 51 Peg,
Vega, eta Tau (Alcyone) e TRAPPIST-1, più bersagli per coordinate e un nome sconosciuto. Il servizio SED di VizieR
(CDS) era giù quel giorno: senza una risposta in ``overrides`` risponde HTTP 503 (CDS giù, come il 2026-11-07).

Sprint C4: le miniature HiPS (``properties`` e tile di ESASky, ``hips|<host>/<percorso>`` nell'indice, registrati il
2026-11-07 con il CDS giù) sotto ``/hips/<host>/<percorso>``; il MocServer (``/mocserver``) risponde HTTP 503 (CDS giù,
come il 2026-11-07), quindi i survey si aprono dai mirror di ``MIRROR_FALLBACKS``, diretti qui al server locale.

Sprint C8 (D25-21 (1), 25 §3.17): 2MASS e AllWISE con il Cone Search di IRSA (``/irsa/SCS``); risposte vere
registrate il 2026-11-09 per gli stessi centri e raggi delle risposte TAP del 2026-11-07 (``irsa-scs|<parametri>``
nell'indice, parametri ordinati come ``DEC=…&RA=…&SR=…&table=…``); nelle richieste raccolte il servizio è ``irsa``
e il testo è quella stringa di parametri.

Un server HTTP locale (``FakeService``) risponde a ``/simbad/sync``, ``/gaia/sync``, ``/exoplanet/sync``, ``/irsa/sync``,
``/irsa/SCS`` e ``/vizier/sed`` cercando
la ``QUERY`` nell'indice; ``overrides`` sostituisce una risposta (servizio giù, risposta sintetica per un caso che i
dati veri non hanno). Una interrogazione non registrata fa fallire il test con il testo della query.
"""

from __future__ import annotations

import dataclasses
import json
from pathlib import Path

import pytest

import astrotwo.analysis.object_profile as op
import astrotwo.core.hips as hips
import astrotwo.core.vo_protocols as vo
from tests.conftest import FakeService

DATA = Path(__file__).resolve().parent / "data" / "profile"
INDEX = json.loads((DATA / "index.json").read_text(encoding="utf-8"))
SERVICES = {"cds-simbad-tap": "simbad", "esa-gaia-tap": "gaia", "nasa-exoplanet-tap": "exoplanet",
            "nasa-irsa-tap": "irsa"}

EMPTY = """<?xml version="1.0" encoding="UTF-8"?>
<VOTABLE version="1.4" xmlns="http://www.ivoa.net/xml/VOTable/v1.3">
<RESOURCE type="results"><INFO name="QUERY_STATUS" value="OK"/>
<TABLE>{fields}<DATA><TABLEDATA>{rows}</TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>"""


def votable(fields: list[tuple[str, str, str | None]], rows: list[list[object]]) -> str:
    """VOTable sintetico: ``fields`` = (nome, tipo VOTable, unità)."""
    head = "".join(
        f'<FIELD name="{n}" datatype="{t}"' + (' arraysize="*"' if t == "char" else "")
        + (f' unit="{unit}"' if unit else "") + "/>" for n, t, unit in fields)
    body = "".join("<TR>" + "".join(f"<TD>{'' if v is None else v}</TD>" for v in row) + "</TR>" for row in rows)
    return EMPTY.format(fields=head, rows=body)


def recorded(service: str, query: str) -> bytes:
    return (DATA / INDEX[f"{service}|{query}"]["file"]).read_bytes()


def scs_params(url: str) -> str:
    """Parametri di una richiesta del Cone Search (URL della provenienza) come nell'indice: ``DEC=…&RA=…&SR=…&table=…``."""
    import urllib.parse

    return "&".join(f"{k}={v}" for k, v in sorted(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query)))


def irsa_empty(catalog: str) -> str:
    """Risposta vuota del Cone Search di IRSA con le colonne lette dal profilo (``_IRSA_COLUMNS``)."""
    return votable([(c.strip(), "char", None) for c in op._IRSA_COLUMNS[catalog].split(",")], [])


#: Cono di 2″ attorno alla designazione 2MASS di 51 Peg (``22572795+2046077``) nel Cone Search di IRSA.
SCS_51PEG_2MASS = "RA=344.3664583333333&SR=0.0005555555555555556&table=fp_psc"


def recorded_query(service: str, contains: str) -> str:
    """L'unica interrogazione registrata del servizio che contiene il testo dato."""
    found = [k.split("|", 1)[1] for k in INDEX if k.startswith(service + "|") and contains in k]
    assert len(found) == 1, (service, contains, found)
    return found[0]


#: Tolleranza sulle coordinate del Cone Search registrato (gradi, ≈ 4 µas): RA e Dec propagate sono calcolate con le
#: funzioni matematiche del sistema e possono differire nell'ultima cifra tra macOS, Linux e Windows (1 ulp, visto
#: su ubuntu-latest il 2026-12-16 per eta Tau: Dec ``…385726`` contro ``…385722`` registrata su macOS; 65 §3.11).
SCS_COORD_TOLERANCE_DEG = 1e-9


def _nearest_scs_key(query: str) -> str | None:
    """Chiave ``irsa-scs|…`` registrata con la stessa tabella e lo stesso raggio, RA e Dec entro la tolleranza."""
    import urllib.parse

    asked = dict(urllib.parse.parse_qsl(query))
    found = []
    for key in INDEX:
        if not key.startswith("irsa-scs|"):
            continue
        rec = dict(urllib.parse.parse_qsl(key.split("|", 1)[1]))
        if rec.keys() != asked.keys() or rec["table"] != asked["table"] or rec["SR"] != asked["SR"]:
            continue
        if all(abs(float(rec[c]) - float(asked[c])) <= SCS_COORD_TOLERANCE_DEG for c in ("RA", "DEC")):
            found.append(key)
    return found[0] if len(found) == 1 else None


class RecordedServices:
    """Server locale con le risposte registrate; ``overrides[(servizio, testo)] = funzione(query) -> risposta``."""

    def __init__(self) -> None:
        self.fake = FakeService()
        self.overrides: dict[tuple[str, str], object] = {}
        self.queries: list[tuple[str, str]] = []
        self.missing: list[tuple[str, str]] = []
        for service in SERVICES.values():
            self.fake.routes[f"/{service}/sync"] = self._route(service)
        self.fake.routes["/vizier/sed"] = self._route("vizier")
        self.fake.routes["/irsa/SCS"] = self._route("irsa", "irsa-scs")
        self.fake.routes["/mocserver"] = self._mocserver
        self.fake.prefix_routes = {"/hips/": self._hips}

    def _mocserver(self, request):
        self.queries.append(("mocserver", request["params"].get("ID", "")))
        return 503, "text/plain", "MocServer del CDS non raggiungibile (come il 2026-11-07)"

    def _hips(self, request):
        path = request["path"].removeprefix("/hips/")
        self.queries.append(("hips", path))
        for (name, text), make in self.overrides.items():
            if name == "hips" and text in path:
                out = make(path)
                return out if isinstance(out, tuple) else (200, "application/octet-stream", out)
        key = f"hips|{path}"
        if key not in INDEX:
            self.missing.append(("hips", path))
            return 404, "text/plain", f"tile non registrato: {path}"
        ctype = "text/plain" if path.endswith("properties") else "image/jpeg"
        return 200, ctype, (DATA / INDEX[key]["file"]).read_bytes()

    def _route(self, service: str, kind: str | None = None):
        kind = kind or service

        def answer(request):
            params = request["params"]
            query = (params.get("QUERY", "") if kind not in ("vizier", "irsa-scs")
                     else "&".join(f"{k}={v}" for k, v in sorted(params.items())))
            self.queries.append((service, query))
            for (name, text), make in self.overrides.items():
                if name == service and text in query:
                    out = make(query)
                    return out if isinstance(out, tuple) else (200, "application/x-votable+xml", out)
            key = f"{kind}|{query}"
            if kind == "irsa-scs" and key not in INDEX:
                key = _nearest_scs_key(query) or key
            if service == "vizier" and key not in INDEX:
                return 503, "text/plain", "CDS non raggiungibile (come il 2026-11-07)"
            if key not in INDEX:
                self.missing.append((service, query))
                return 400, "text/plain", f"query non registrata: {query}"
            return 200, "application/x-votable+xml", recorded(kind, query)
        return answer

    def url(self, service: str) -> str:
        return f"{self.fake.url}/{service}"

    def count(self, service: str | None = None) -> int:
        return sum(1 for s, _ in self.queries if service is None or s == service)

    def close(self) -> None:
        self.fake.close()


@pytest.fixture
def services(monkeypatch):
    """Voci ``cds-simbad-tap``, ``esa-gaia-tap``, ``nasa-exoplanet-tap``, ``nasa-irsa-tap`` e servizio SED di VizieR
    diretti al server locale (nessun mirror)."""
    fake = RecordedServices()
    entries = tuple(dataclasses.replace(e, url=fake.url(SERVICES[e.id])) if e.id in SERVICES else e
                    for e in vo.BUILTIN_SERVERS)
    monkeypatch.setattr(vo, "BUILTIN_SERVERS", entries)
    monkeypatch.setattr(vo, "VIZIER_PHOTOMETRY_URL", f"{fake.url('vizier')}/sed")
    monkeypatch.setattr(op, "_IRSA_SCS", f"{fake.url('irsa')}/SCS")
    monkeypatch.setattr(vo, "MOCSERVER_URL", "http://127.0.0.1:9/mocserver")  # connessione rifiutata: CDS giù
    monkeypatch.setattr(hips, "MIRROR_FALLBACKS", {
        "CDS/P/DSS2/color": (f"{fake.fake.url}/hips/skies.esac.esa.int/DSSColor",),
        "CDS/P/2MASS/color": (f"{fake.fake.url}/hips/skies.esac.esa.int/2MASSColor",),
        "CDS/P/allWISE/color": (f"{fake.fake.url}/hips/skies.esac.esa.int/AllWISEColor",)})
    yield fake
    fake.close()
    assert not fake.missing, f"interrogazioni non registrate: {fake.missing}"
