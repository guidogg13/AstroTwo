# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Guido Ratti
"""Test del modulo 12 (``mdfiles/12-core-hips.md`` §12).

I file ``properties`` e i tile di prova si scrivono nel test secondo il testo dello standard IVOA HiPS 1.0, mai
copiati da altri programmi (regola d'oro n. 8); i valori attesi si ricalcolano con ``astropy-healpix``,
``astropy`` e ``numpy``.
"""

import json

import pytest

from astrotwo.core.hips import (
    HIPS_STANDARD_VERSION,
    HiPSError,
    HiPSList,
    add_hips,
    parse_properties,
    read_service,
)

# =============================================================================
# P1 — Metadati e add_hips (T7, T8)


def properties_text(**overrides) -> str:
    """File properties con le 9 chiavi obbligatorie dello standard HiPS 1.0 (§4.4.1); ``None`` toglie una chiave."""
    props = {
        "creator_did": "ivo://TEST/P/prova/r",
        "obs_title": "Survey di prova",
        "dataproduct_type": "image",
        "hips_version": HIPS_STANDARD_VERSION,
        "hips_release_date": "2026-10-01T12:00Z",
        "hips_status": "public master clonableOnce",
        "hips_tile_format": "fits png",
        "hips_order": "3",
        "hips_frame": "equatorial",
        "hips_tile_width": "64",
        "obs_regime": "Optical",
        "em_min": "6e-7",
        "em_max": "7e-7",
        "hips_pixel_scale": "0.0143",
        "obs_description": "Dati sintetici scritti nel test",
    }
    props.update(overrides)
    lines = ["# commento: ignorato", ""]
    lines += [f"{key:20} = {value}" for key, value in props.items() if value is not None]
    return "\n".join(lines) + "\n"


def serve_properties(service, path="/hips", text=None):
    body = properties_text() if text is None else text
    service.routes[path + "/properties"] = lambda request: (200, "text/plain", body)
    return service.url + path


def test_parse_properties():
    props = parse_properties("# c\n\nkey_a = 1\n  key_b=due parole  \nkey_a = 2\nvuota =\n")
    assert props == {"key_a": ("1", "2"), "key_b": ("due parole",), "vuota": ("",)}
    for bad in ("<html><body>pagina</body></html>", "chiave con spazi = 1", "", "# solo commento\n"):
        with pytest.raises(HiPSError) as err:
            parse_properties(bad)
        assert err.value.code == "HIPS_NOT_A_SERVICE"


def test_t7_add_hips_from_url(service, cache):
    url = serve_properties(service)
    hips = HiPSList()
    added = hips.add_hips(url + "/", cache=cache)
    assert added.hips_id == "TEST/P/prova/r" and added.base_url == url and "TEST/P/prova/r" in hips
    assert (added.title, added.dataproduct_type, added.order, added.tile_width) == ("Survey di prova", "image", 3, 64)
    assert added.tile_formats == ("fits", "png") and added.frame == "equatorial" and added.body == "celestial"
    assert added.version == "1.4" and added.release_date.isoformat() == "2026-10-01T12:00:00+00:00"
    assert added.em_range[0].value == pytest.approx(6e-7) and str(added.em_range.unit) == "m"
    assert added.pixel_scale.to_value("deg") == pytest.approx(0.0143)
    assert added.origin == url + "/properties" and added.request.url == url + "/properties"
    assert added.warnings == () and hips.get("TEST/P/prova/r") is added
    assert "Survey di prova" in added.describe() and "corpo celestial" in added.describe()
    # Seconda lettura dalla cache, con la provenienza.
    again = read_service(url, cache=cache)
    assert again.from_cache and "FROM_CACHE" in dict(again.warnings) and service.hits("/hips/properties") == 1
    listed = hips.add_hips(url, cache=cache)
    assert "HIPS_ALREADY_LISTED" in dict(listed.warnings) and len(hips) == 1


def test_t8_not_a_service(service, cache):
    hips = HiPSList()
    service.routes["/pagina/properties"] = lambda request: (200, "text/html", "<html><body>Benvenuti</body></html>")
    service.routes["/json/properties"] = lambda request: (200, "application/json", json.dumps({"a": 1}))
    service.routes["/altro/properties"] = lambda request: (200, "text/plain", "colore = rosso\n")
    for path in ("/pagina", "/json", "/altro", "/assente"):
        with pytest.raises(HiPSError) as err:
            hips.add_hips(service.url + path, cache=cache)
        assert err.value.code == "HIPS_NOT_A_SERVICE", path
    assert len(hips) == 0


@pytest.mark.parametrize(("change", "field"), [
    ({"obs_title": None}, "obs_title"),
    ({"hips_order": "tre"}, "hips_order"),
    ({"hips_order": "30"}, "hips_order"),
    ({"hips_tile_format": "gif"}, "hips_tile_format"),
    ({"hips_tile_format": "tsv"}, "hips_tile_format"),
    ({"dataproduct_type": "spectral-cube"}, "dataproduct_type"),
    ({"dataproduct_type": "cube"}, "hips_cube_depth"),
    ({"hips_release_date": "1 ottobre 2026"}, "hips_release_date"),
    ({"hips_tile_width": "100"}, "hips_tile_width"),
    ({"em_min": "rosso"}, "em_min"),
])
def test_metadata_invalid(service, cache, change, field):
    url = serve_properties(service, text=properties_text(**change))
    hips = HiPSList()
    with pytest.raises(HiPSError) as err:
        hips.add_hips(url, cache=cache)
    assert err.value.code == "HIPS_METADATA_INVALID" and err.value.details["field"] == field
    assert len(hips) == 0
    with pytest.raises(HiPSError):  # una risposta non valida non va in cache
        read_service(url, cache=cache)
    assert service.hits("/hips/properties") == 2


def test_catalog_and_defaults(service, cache):
    url = serve_properties(service, text=properties_text(dataproduct_type="catalog", hips_tile_format="tsv",
                                                         hips_tile_width=None, hips_version="1.5"))
    cat = read_service(url, cache=cache)
    assert cat.tile_width is None and cat.tile_formats == ("tsv",) and "HIPS_VERSION_UNKNOWN" in dict(cat.warnings)
    url2 = serve_properties(service, "/img", properties_text(hips_tile_width=None))
    img = read_service(url2, cache=cache)
    assert img.tile_width == 512 and "HIPS_DEFAULT_TILE_WIDTH" in dict(img.warnings)


@pytest.mark.parametrize(("frame", "body", "expected", "code"), [
    ("galactic", None, "celestial", None),
    ("ecliptic", None, "celestial", None),
    ("mars", "mars", "Mars", "HIPS_BODY_DRAFT"),  # nome canonico della tabella del 19 (D12-6)
    ("moon", "moon", "Moon", "BODY_NORMALIZED"),
    ("mars-stimson", "mars-stimson", None, "BODY_UNSUPPORTED"),  # non è un corpo: nessun codice NAIF
    ("mars", None, None, "BODY_UNKNOWN"),
    ("mars", "moon", None, "BODY_UNKNOWN"),
])
def test_body_from_frame(service, cache, frame, body, expected, code):
    url = serve_properties(service, text=properties_text(hips_frame=frame, hips_body=body))
    hips = HiPSList()
    found = hips.add_hips(url, cache=cache)
    assert found.body == expected and found.hips_id in hips  # anche con corpo ignoto il dato si apre (da solo)
    assert (code in dict(found.warnings)) if code else found.warnings == ()


def test_add_hips_by_id(service, cache, monkeypatch):
    from astrotwo.core import vo_protocols as vo

    url = serve_properties(service)
    records = {"TEST/P/prova/r": {"ID": "TEST/P/prova/r", "hips_service_url": url, "dataproduct_type": "image"},
               "TEST/C/solo-catalogo": {"ID": "TEST/C/solo-catalogo", "dataproduct_type": "catalog"},
               "TEST/P/altro": {"ID": "TEST/P/altro", "hips_service_url": url}}

    def mocserver(request):
        found = [records[request["params"]["ID"]]] if request["params"]["ID"] in records else []
        return 200, "application/json", json.dumps(found)

    service.routes["/MocServer/query"] = mocserver
    monkeypatch.setattr(vo, "MOCSERVER_URL", service.url + "/MocServer/query")
    got = add_hips("ivo://TEST/P/prova/r", cache=cache)
    assert got.hips_id == "TEST/P/prova/r" and got.base_url == url
    sent = [r for r in service.requests if r["path"] == "/MocServer/query"][0]["params"]
    assert sent["ID"] == "TEST/P/prova/r" and sent["get"] == "record" and sent["fmt"] == "json"
    for hips_id, code in (("TEST/P/sconosciuto", "HIPS_UNKNOWN"), ("TEST/C/solo-catalogo", "HIPS_NOT_A_SERVICE")):
        with pytest.raises(HiPSError) as err:
            add_hips(hips_id, cache=cache)
        assert err.value.code == code
    other = add_hips("TEST/P/altro", cache=cache)
    assert "HIPS_ID_MISMATCH" in dict(other.warnings) and other.hips_id == "TEST/P/prova/r"
    with pytest.raises(HiPSError) as err:
        HiPSList().get("TEST/P/nessuno")
    assert err.value.code == "HIPS_UNKNOWN"


def test_network_errors(cache, monkeypatch):
    from astrotwo.core import vo_protocols as vo
    from astrotwo.core.cache import NetworkTimeouts

    fast = NetworkTimeouts(connect=0.5, read=0.5)
    with pytest.raises(HiPSError) as err:
        add_hips("http://127.0.0.1:9/hips", cache=cache, timeouts=fast)
    assert err.value.code == "NET_TIMEOUT"
    monkeypatch.setattr(vo, "MOCSERVER_URL", "http://127.0.0.1:9/MocServer/query")
    with pytest.raises(HiPSError) as err:
        add_hips("TEST/P/prova/r", cache=cache, timeouts=fast)
    assert err.value.code == "MOCSERVER_UNAVAILABLE"


# =============================================================================
# P2 — Tile (T2–T6, T12)

import io  # noqa: E402

import astropy.units as u  # noqa: E402
import numpy as np  # noqa: E402
from astropy.coordinates import SkyCoord  # noqa: E402
from astropy.io import fits  # noqa: E402
from astropy_healpix import HEALPix  # noqa: E402
from PIL import Image  # noqa: E402

from astrotwo.core.cache import NetworkTimeouts, SharedCache  # noqa: E402
from astrotwo.core.hips import (  # noqa: E402
    TileMemory,
    fetch_tile,
    order_for_resolution,
    pixel_values,
    service_coverage,
    tile_path,
    tile_pixel_values,
    tiles_for_fov,
)
from astrotwo.core.moc import CircleRegion, moc_from_region, write_moc  # noqa: E402

WIDTH = 64


def fits_tile(seed: int, width: int = WIDTH) -> bytes:
    data = np.random.default_rng(seed).normal(size=(width, width)).astype(np.float32)
    buffer = io.BytesIO()
    fits.PrimaryHDU(data, header=fits.Header({"BUNIT": "mJy"})).writeto(buffer)
    return buffer.getvalue()


def image_tile(fmt: str, width: int = WIDTH) -> tuple[bytes, np.ndarray]:
    rows = np.arange(width, dtype=np.uint8)[:, None] * np.ones((1, width), dtype=np.uint8)
    array = np.stack([rows, rows, rows], axis=-1)  # riga 0 del file = alto del tile (standard §4.2.1.3)
    buffer = io.BytesIO()
    Image.fromarray(array).save(buffer, format="PNG" if fmt == "png" else "JPEG", quality=100)
    return buffer.getvalue(), array


def tile_service(service, cache, *, formats="fits png jpeg", order=3, frame="equatorial", path="/hips"):
    url = serve_properties(service, path, properties_text(hips_tile_format=formats, hips_order=str(order),
                                                          hips_frame=frame, hips_tile_width=str(WIDTH)))
    return read_service(url, cache=cache)


def route_tile(service, path, order, index, payload, ext="fits", ctype="application/fits"):
    service.routes[f"{path}/{tile_path(order, index, ext)}"] = lambda request: (200, ctype, payload)


def boundary_cells(order, lon, lat, radius):
    """Celle toccate dal cerchio ricalcolate nel test: centro o contorno campionato (astropy-healpix) entro il
    raggio, più la cella del centro."""
    hp = HEALPix(nside=2 ** order, order="nested")
    cells = np.arange(hp.npix)
    blon, blat = hp.boundaries_lonlat(cells, step=50)
    center = SkyCoord(lon, lat)
    near = SkyCoord(blon, blat).separation(center).min(axis=1) <= radius
    clon, clat = hp.healpix_to_lonlat(cells)
    near |= SkyCoord(clon, clat).separation(center) <= radius
    return set(cells[near]) | {int(hp.lonlat_to_healpix(lon, lat))}


def test_tile_path():
    assert tile_path(6, 10302, "fits") == "Norder6/Dir10000/Npix10302.fits"  # esempio dello standard §4.1
    assert tile_path(3, 5, "jpg") == "Norder3/Dir0/Npix5.jpg" and tile_path(3, 5, "png", plane=2) == \
        "Norder3/Dir0/Npix5_2.png"


@pytest.mark.parametrize("order", [3, 6])
def test_t2_tiles_for_fov(order):
    center = SkyCoord(0 * u.deg, 0 * u.deg, frame="icrs")
    sel = tiles_for_fov(center, 1 * u.deg, order)
    assert set(sel.indices) == boundary_cells(order, 0 * u.deg, 0 * u.deg, 1 * u.deg)
    assert sel.order == order and "cone_search_lonlat" in sel.description
    # Centro galattico: convertito nel frame del HiPS con il modulo 10; in un HiPS galattico è il punto (0°, 0°).
    gal = SkyCoord(0 * u.deg, 0 * u.deg, frame="galactic")
    in_gal = tiles_for_fov(gal, 1 * u.deg, order, frame="galactic")
    assert set(in_gal.indices) == set(sel.indices)
    icrs = gal.icrs
    assert set(tiles_for_fov(gal, 1 * u.deg, order).indices) == boundary_cells(order, icrs.ra, icrs.dec, 1 * u.deg)
    for bad in (0 * u.deg, 181 * u.deg, 1.0):
        with pytest.raises(HiPSError) as err:
            tiles_for_fov(center, bad, order)
        assert err.value.code == "REGION_INVALID"
    with pytest.raises(HiPSError) as err:
        tiles_for_fov(center, 1 * u.deg, 30)
    assert err.value.code == "HEALPIX_ORDER_INVALID"
    for frame in ("ecliptic", "mars"):
        with pytest.raises(HiPSError) as err:
            tiles_for_fov(center, 1 * u.deg, order, frame=frame)
        assert err.value.code == "HIPS_FRAME_UNSUPPORTED"


def test_t3_cache_and_provenance(service, cache):
    hips = tile_service(service, cache)
    payload = fits_tile(1)
    route_tile(service, "/hips", 3, 100, payload)
    first = fetch_tile(hips, 3, 100, cache=cache)
    second = fetch_tile(hips, 3, 100, cache=cache)
    assert not first.from_cache and second.from_cache and "FROM_CACHE" in dict(second.warnings)
    assert first.url == second.url == service.url + "/hips/Norder3/Dir0/Npix100.fits"
    assert first.retrieved_at == second.retrieved_at and service.hits("/hips/Norder3/Dir0/Npix100.fits") == 1
    assert np.array_equal(second.data, fits.getdata(io.BytesIO(payload))) and second.data.dtype == np.dtype(">f4")  # tipo nativo del FITS (DC6)
    assert first.body == "celestial" and first.url in first.provenance()
    memory = TileMemory()
    held = fetch_tile(hips, 3, 100, cache=cache, memory=memory)
    assert fetch_tile(hips, 3, 100, cache=cache, memory=memory) is held and len(memory) == 1
    fresh = fetch_tile(hips, 3, 100, cache=cache, refresh=True)
    assert not fresh.from_cache and service.hits("/hips/Norder3/Dir0/Npix100.fits") == 2


def test_t4_cache_limit(service, tmp_path):
    size = len(fits_tile(0))
    small = SharedCache(tmp_path / "piccola", limit_bytes=3 * size)
    hips = tile_service(service, small)
    for index in range(6):
        route_tile(service, "/hips", 3, index, fits_tile(index))
        fetch_tile(hips, 3, index, cache=small)
        assert small.usage().total_bytes <= 3 * size
    kept = [i for i in range(6) if small.get("12", f"tile:{hips.hips_id}/{tile_path(3, i, 'fits')}") is not None]
    assert kept == [3, 4, 5]  # tolti i tile usati meno di recente
    small.close()


def test_tile_memory_limit():
    def tile(i):
        from datetime import UTC, datetime

        from astrotwo.core.hips import HiPSTile

        return HiPSTile("x", 3, i, "fits", np.zeros((WIDTH, WIDTH)), None, f"u{i}", datetime.now(UTC), False,
                        "celestial")

    nbytes = WIDTH * WIDTH * 8
    memory = TileMemory(limit_bytes=2 * nbytes)
    for i in range(4):
        memory.put(tile(i))
    assert len(memory) == 2 and memory.total_bytes <= 2 * nbytes and memory.evicted == 2
    assert memory.get("u0") is None and memory.get("u3") is not None
    from astrotwo.core.hips import DEFAULT_TILE_MEMORY_BYTES

    assert TileMemory().limit_bytes == DEFAULT_TILE_MEMORY_BYTES == 512_000_000


def test_t5_out_of_coverage(service, cache):
    hips = tile_service(service, cache, order=3)
    coverage_moc = moc_from_region(CircleRegion(SkyCoord(10 * u.deg, 0 * u.deg), 5 * u.deg), 6)
    path = write_moc(coverage_moc, cache.root.parent / "moc.fits").path
    service.routes["/hips/Moc.fits"] = lambda request: (200, "application/fits", path.read_bytes())
    coverage, notes = service_coverage(hips, cache=cache)
    assert coverage == coverage_moc and notes == ()
    pole = SkyCoord(0 * u.deg, 89.5 * u.deg)
    with pytest.raises(HiPSError) as err:
        tiles_for_fov(pole, 1 * u.deg, 3, coverage=coverage)
    assert err.value.code == "HIPS_OUT_OF_COVERAGE"
    hp = HEALPix(nside=2 ** 3, order="nested")
    polar_tile = int(hp.lonlat_to_healpix(0 * u.deg, 89.5 * u.deg))
    with pytest.raises(HiPSError) as err:
        fetch_tile(hips, 3, polar_tile, coverage=coverage, cache=cache)
    assert err.value.code == "HIPS_OUT_OF_COVERAGE"
    assert not any("Npix" in r["path"] for r in service.requests)  # nessuna richiesta di tile
    # Campo a cavallo del bordo: restano solo i tile che toccano il MOC (ricalcolo con mocpy nel test).
    edge = tiles_for_fov(SkyCoord(16 * u.deg, 0 * u.deg), 3 * u.deg, 3, coverage=coverage)
    full = tiles_for_fov(SkyCoord(16 * u.deg, 0 * u.deg), 3 * u.deg, 3)
    from mocpy import MOC

    expected = [i for i in full.indices if not MOC.from_healpix_cells(np.array([i]), np.array([3]), 3)
                .intersection(coverage.moc).empty()]
    assert list(edge.indices) == expected and edge.outside_coverage == len(full.indices) - len(expected)
    other = tile_service(service, cache, path="/vuoto")
    none, notes = service_coverage(other, cache=cache)
    assert none is None and "HIPS_COVERAGE_UNKNOWN" in dict(notes)
    gal = tiles_for_fov(pole, 1 * u.deg, 3, frame="galactic", coverage=coverage)
    assert "HIPS_COVERAGE_NOT_CHECKED" in dict(gal.warnings)


def test_t6_network_error(service, tmp_path):
    cache = SharedCache(tmp_path / "c")
    hips = tile_service(service, cache)
    service.close()
    fast = NetworkTimeouts(connect=0.5, read=0.5)
    with pytest.raises(HiPSError) as err:
        fetch_tile(hips, 3, 7, cache=cache, timeouts=fast)
    assert err.value.code == "NET_TIMEOUT" and cache.get("12", f"tile:{hips.hips_id}/{tile_path(3, 7, 'fits')}") is None
    cache.close()


def test_bad_and_missing_tiles(service, cache):
    hips = tile_service(service, cache)
    calls = {"n": 0}

    def flaky(request):
        calls["n"] += 1
        return 200, "application/fits", b"SIMPLE  = rovinato" if calls["n"] == 1 else fits_tile(2)

    service.routes["/hips/" + tile_path(3, 9, "fits")] = flaky
    tile = fetch_tile(hips, 3, 9, cache=cache)
    assert calls["n"] == 2 and "HIPS_TILE_DISCARDED" in dict(tile.warnings)
    route_tile(service, "/hips", 3, 10, b"non un FITS")
    with pytest.raises(HiPSError) as err:
        fetch_tile(hips, 3, 10, cache=cache)
    assert err.value.code == "HIPS_BAD_TILE" and service.hits("/hips/" + tile_path(3, 10, "fits")) == 2
    route_tile(service, "/hips", 3, 11, fits_tile(3, width=32))  # dimensione inattesa
    with pytest.raises(HiPSError) as err:
        fetch_tile(hips, 3, 11, cache=cache)
    assert err.value.code == "HIPS_BAD_TILE"
    with pytest.raises(HiPSError) as err:
        fetch_tile(hips, 3, 12, cache=cache)
    assert err.value.code == "HIPS_TILE_MISSING"
    # Copia in cache corrotta: scartata, una nuova richiesta.
    key = f"tile:{hips.hips_id}/{tile_path(3, 13, 'fits')}"
    from datetime import UTC, datetime

    cache.put("12", key, b"rovinato", origin="prova", retrieved_at=datetime.now(UTC))
    route_tile(service, "/hips", 3, 13, fits_tile(4))
    healed = fetch_tile(hips, 3, 13, cache=cache)
    assert not healed.from_cache and "HIPS_TILE_DISCARDED" in dict(healed.warnings)
    for args, code in (((4, 0), "HEALPIX_ORDER_INVALID"), ((3, 768), "HEALPIX_INDEX_INVALID")):
        with pytest.raises(HiPSError) as err:
            fetch_tile(hips, *args, cache=cache)
        assert err.value.code == code
    jpeg_only = tile_service(service, cache, formats="jpeg", path="/jpg")
    with pytest.raises(HiPSError) as err:
        fetch_tile(jpeg_only, 3, 0, format="fits", cache=cache)
    assert err.value.code == "HIPS_FORMAT_UNAVAILABLE"


@pytest.mark.parametrize("fmt", ["png", "jpeg"])
def test_image_tiles(service, cache, fmt):
    hips = tile_service(service, cache)
    payload, array = image_tile(fmt)
    ext = "png" if fmt == "png" else "jpg"
    route_tile(service, "/hips", 3, 20, payload, ext=ext, ctype=f"image/{fmt}")
    tile = fetch_tile(hips, 3, 20, format=fmt, cache=cache)
    assert tile.data.shape == (WIDTH, WIDTH, 3) and tile.header is None
    # Riga 0 nell'orientamento FITS = ultima riga del file (standard §4.2.1.3).
    assert np.array_equal(tile.data[:, :, 0], array[::-1, :, 0]) if fmt == "png" else \
        np.abs(tile.data[:, :, 0].astype(int) - array[::-1, :, 0]).max() <= 2
    with pytest.raises(HiPSError) as err:
        tile_pixel_values(tile, SkyCoord(0 * u.deg, 0 * u.deg))
    assert err.value.code == "HIPS_PIXEL_UNAVAILABLE"
    route_tile(service, "/hips", 3, 21, fits_tile(5), ext=ext, ctype=f"image/{fmt}")  # FITS al posto di un'immagine
    with pytest.raises(HiPSError) as err:
        fetch_tile(hips, 3, 21, format=fmt, cache=cache)
    assert err.value.code == "HIPS_BAD_TILE"


def test_t12_pixel_value(service, cache):
    """Valore sotto il cursore uguale a quello del tile FITS letto con astropy.io.fits; pixel atteso dal WCS HPX
    del tile calcolato da reproject (verifica indipendente della disposizione dei pixel)."""
    import warnings

    from astropy.coordinates import ICRS
    from astropy.wcs import WCS

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        from reproject.hips._utils import tile_header

    order, shift = 3, 6
    hips = tile_service(service, cache, order=order)
    rng = np.random.default_rng(7)
    hp = HEALPix(nside=2 ** (order + shift), order="nested")
    for index in (100, 333):
        payload = fits_tile(index)
        route_tile(service, "/hips", order, index, payload)
        cells = (index << (2 * shift)) + rng.integers(0, 4 ** shift, 25)
        lon, lat = hp.healpix_to_lonlat(cells)
        coords = SkyCoord(lon, lat, frame="icrs")
        got = pixel_values(hips, coords, cache=cache)
        px, py = WCS(tile_header(level=order, index=index, frame=ICRS(), tile_dims=WIDTH)).world_to_pixel(coords)
        data = fits.getdata(io.BytesIO(payload))
        assert np.array_equal(got.x, np.round(px).astype(int)) and np.array_equal(got.y, np.round(py).astype(int))
        assert np.array_equal(got.values, data[np.round(py).astype(int), np.round(px).astype(int)])
        assert got.unit == "mJy" and got.order == order and set(got.tile_index) == {index}
        tile = fetch_tile(hips, order, index, cache=cache)
        assert np.array_equal(tile_pixel_values(tile, coords).values, got.values)
    with pytest.raises(HiPSError) as err:
        tile_pixel_values(tile, SkyCoord(180 * u.deg, -60 * u.deg))
    assert err.value.code == "HIPS_OUT_OF_TILE"
    jpeg_only = tile_service(service, cache, formats="jpeg", path="/jpg")
    with pytest.raises(HiPSError) as err:
        pixel_values(jpeg_only, coords, cache=cache)
    assert err.value.code == "HIPS_PIXEL_UNAVAILABLE"


def test_order_for_resolution(service, cache):
    from astropy_healpix import nside_to_pixel_resolution

    hips = tile_service(service, cache, order=8)
    order, notes = order_for_resolution(hips, 1 * u.arcmin)
    assert nside_to_pixel_resolution(2 ** (order + 6)) <= 1 * u.arcmin < nside_to_pixel_resolution(2 ** (order + 5))
    deepest, notes = order_for_resolution(hips, 0.001 * u.arcsec)
    assert deepest == 8 and "HIPS_RESOLUTION_LIMIT" in dict(notes)


# =============================================================================
# P3 — Collezioni, survey attivo, copertura (T1, T10, T11)

from astrotwo.core.hips import (  # noqa: E402
    DEFAULT_SURVEY,
    INDEX_FIELDS,
    CollectionIndex,
    set_survey,
    survey_coverage,
)


def mocserver_records(url):
    return [
        {"ID": "CDS/P/DSS2/color", "obs_title": "DSS colored", "dataproduct_type": "image",
         "dataproduct_subtype": "color", "hips_service_url": url, "hips_frame": "equatorial", "hips_order": "9",
         "hips_tile_format": "jpeg", "obs_regime": "Optical", "client_category": "Image/Optical/DSS"},
        {"ID": "TEST/P/IR/K", "obs_title": "Survey K (2.2 µm)", "dataproduct_type": "image", "hips_service_url": url,
         "hips_frame": "galactic", "obs_regime": "Infrared", "client_category": "Image/Infrared"},
        {"ID": "TEST/P/Mars/carta", "obs_title": "Carta di Marte", "dataproduct_type": "image",
         "hips_service_url": url, "hips_frame": "mars", "hips_body": "mars", "client_category": "Solar system/Mars"},
    ]


@pytest.fixture
def mocserver(service, monkeypatch):
    from astrotwo.core import vo_protocols as vo

    state = {"up": True}

    def route(request):
        params = request["params"]
        records = mocserver_records(service.url + "/hips")
        if "ID" in params:
            records = [r for r in records if r["ID"] == params["ID"]]
        # Il MocServer risponde in ISO-8859-1 (verificato il 2026-10-12).
        return 200, "application/json;charset=ISO-8859-1", json.dumps(records, ensure_ascii=False).encode("latin-1")

    service.routes["/MocServer/query"] = lambda request: route(request) if state["up"] else (500, "text/plain", "x")
    monkeypatch.setattr(vo, "MOCSERVER_URL", service.url + "/MocServer/query")
    return state


def test_t10_collection_index(service, cache, mocserver):
    index = CollectionIndex(cache=cache).sync()
    assert len(index.records) == 3 and index.origin.endswith("/MocServer/query") and not index.from_cache
    assert index.synced_at is not None and index.request.rows == 3 and "3 collezioni HiPS" in index.describe()
    sent = [r for r in service.requests if r["path"] == "/MocServer/query"][0]["params"]
    assert sent["expr"] == "hips_service_url=*" and sent["fields"] == ",".join(INDEX_FIELDS)
    assert [r["ID"] for r in index.filter("µm")] == ["TEST/P/IR/K"]  # testo ISO-8859-1 letto correttamente
    assert [r["ID"] for r in index.filter("dss colored")] == ["CDS/P/DSS2/color"]
    assert [r["ID"] for r in index.filter(hips_frame="mars")] == ["TEST/P/Mars/carta"]
    assert [r["ID"] for r in index.filter(client_category="image/*")] == ["CDS/P/DSS2/color", "TEST/P/IR/K"]
    assert index.filter("carta", obs_regime="*") == ()  # tutte le regole: obs_regime assente
    assert len(index.filter()) == 3


def test_t11_mocserver_unavailable(service, cache, mocserver, tmp_path):
    from astrotwo.core import vo_protocols as vo
    from astrotwo.core.hips import HiPSError

    first = CollectionIndex(cache=cache).sync()
    service.close()  # rete assente: copia locale con la sua data
    fast = NetworkTimeouts(connect=0.5, read=0.5)
    local = CollectionIndex(cache=cache, timeouts=fast).sync()
    assert local.from_cache and local.records == first.records and local.synced_at == first.synced_at
    note = dict(local.warnings)["MOCSERVER_UNAVAILABLE"]
    assert first.synced_at.isoformat() in note
    empty = SharedCache(tmp_path / "vuota")
    with pytest.raises(HiPSError) as err:
        CollectionIndex(cache=empty, timeouts=fast).sync()
    assert err.value.code == "MOCSERVER_UNAVAILABLE"
    empty.close()
    assert vo.MOCSERVER_URL.endswith("/MocServer/query")


def test_t1_list_and_default_survey(service, cache, mocserver):
    """Elenco con il survey predefinito (DSS2 a colori) e metadati completi; set_survey di default."""
    index = CollectionIndex(cache=cache).sync()
    dss = [r for r in index.records if r["ID"] == DEFAULT_SURVEY]
    assert dss and all(dss[0].get(k) for k in ("obs_title", "dataproduct_type", "hips_service_url", "hips_frame"))
    serve_properties(service, "/hips", properties_text(creator_did="ivo://CDS/P/DSS2/color", hips_tile_format="jpeg",
                                                       dataproduct_subtype="color"))
    coverage_moc = moc_from_region(CircleRegion(SkyCoord(10 * u.deg, 0 * u.deg), 5 * u.deg), 5)
    payload = write_moc(coverage_moc, cache.root.parent / "c.fits").path.read_bytes()
    service.routes["/hips/Moc.fits"] = lambda request: (200, "application/fits", payload)
    hips = HiPSList()
    active = set_survey(hips_list=hips, cache=cache)
    assert active.service.hips_id == DEFAULT_SURVEY and DEFAULT_SURVEY in hips
    assert active.coverage == coverage_moc and "HIPS_DEFAULT_SURVEY" in dict(active.warnings)
    again = set_survey(DEFAULT_SURVEY, hips_list=hips, cache=cache)
    assert again.service is active.service


def test_survey_coverage_fallback(service, cache, mocserver):
    from astrotwo.core import vo_protocols as vo
    from astrotwo.core.hips import HiPSError

    hips = tile_service(service, cache, path="/senza-moc")
    whole = moc_from_region(CircleRegion(SkyCoord(0 * u.deg, 0 * u.deg), 180 * u.deg), 3)
    payload = write_moc(whole, cache.root.parent / "w.fits").path.read_bytes()

    def route(request):
        if request["params"].get("get") == "moc":
            assert request["params"] == {"ID": hips.hips_id, "get": "moc", "fmt": "fits"}
            return 200, "application/fits", payload
        return 404, "text/plain", "x"

    service.routes["/MocServer/query"] = route
    moc, notes = survey_coverage(hips, cache=cache)
    assert moc == whole and "HIPS_COVERAGE_FROM_MOCSERVER" in dict(notes) and "HIPS_COVERAGE_UNKNOWN" in dict(notes)
    mars = read_service(serve_properties(service, "/marte", properties_text(hips_frame="mars", hips_body="mars")),
                        cache=cache)
    with pytest.raises(HiPSError) as err:
        survey_coverage(mars, cache=cache)
    assert err.value.code == "HIPS_FRAME_UNSUPPORTED"
    active = set_survey(mars.base_url, cache=cache)
    assert active.coverage is None and "HIPS_COVERAGE_UNKNOWN" in dict(active.warnings)
    assert vo.MOCSERVER_URL.startswith(service.url)


# =============================================================================
# P4 — Cubi (T9) e cataloghi progressivi (test nuovo)

from astrotwo.core.hips import catalog_tiles, cube_planes  # noqa: E402


def test_t9_cube(service, cache):
    text = properties_text(dataproduct_type="cube", hips_cube_depth="3", hips_cube_firstframe="1",
                           data_cube_crpix3="1", data_cube_crval3="1.4204e9", data_cube_cdelt3="-1e5",
                           data_cube_bunit3="Hz")
    cube = read_service(serve_properties(service, "/cubo", text), cache=cache)
    planes = cube_planes(cube)
    # Asse ricalcolato nel test con astropy.wcs (WCS lineare a 1 asse, pixel da 0).
    from astropy.wcs import WCS

    w = WCS(naxis=1)
    w.wcs.crpix, w.wcs.crval, w.wcs.cdelt, w.wcs.cunit, w.wcs.ctype = [1], [1.4204e9], [-1e5], ["Hz"], ["FREQ"]
    expected = w.pixel_to_world_values(np.arange(3))
    assert planes.depth == 3 and planes.first_frame == 1 and planes.axis.unit == u.Hz
    assert np.allclose(planes.axis.value, expected, rtol=0, atol=1e-3)
    for plane in (0, 2):
        route = "/cubo/" + tile_path(3, 50, "fits", plane=plane)
        service.routes[route] = lambda request, p=plane: (200, "application/fits", fits_tile(100 + p))
    tile = fetch_tile(cube, 3, 50, plane=2, cache=cache)
    assert tile.plane == 2 and tile.url.endswith("Npix50_2.fits")
    assert np.array_equal(tile.data, fits.getdata(io.BytesIO(fits_tile(102))))
    assert fetch_tile(cube, 3, 50, cache=cache).url.endswith("Npix50.fits")  # piano 0 = senza suffisso
    for plane in (5, -1, 3):
        with pytest.raises(HiPSError) as err:
            fetch_tile(cube, 3, 50, plane=plane, cache=cache)
        assert err.value.code == "HIPS_CUBE_PLANE_INVALID" and err.value.details["depth"] == 3
    hp = HEALPix(nside=2 ** (3 + 6), order="nested")
    lon, lat = hp.healpix_to_lonlat([(50 << 12) + 7])
    got = pixel_values(cube, SkyCoord(lon, lat), plane=2, cache=cache)
    assert "piano 2" in got.description
    image = read_service(serve_properties(service), cache=cache)
    with pytest.raises(HiPSError) as err:
        fetch_tile(image, 3, 50, plane=1, cache=cache)
    assert err.value.code == "HIPS_CUBE_PLANE_INVALID"
    with pytest.raises(HiPSError) as err:
        cube_planes(image)
    assert err.value.code == "HIPS_TYPE_MISMATCH"
    bare = read_service(serve_properties(service, "/cubo2", properties_text(dataproduct_type="cube",
                                                                            hips_cube_depth="4")), cache=cache)
    plain = cube_planes(bare)
    assert plain.axis is None and plain.first_frame == 0 and plain.warnings == ()


METADATA_XML = """<?xml version="1.0" encoding="UTF-8"?>
<VOTABLE version="1.3" xmlns="http://www.ivoa.net/xml/VOTable/v1.3">
  <RESOURCE>
    <COOSYS ID="sys" system="ICRS" epoch="J2000"/>
    <TABLE name="prova">
      <FIELD name="ident" datatype="char" arraysize="*" ucd="meta.id;meta.main"/>
      <FIELD name="RA" datatype="double" unit="deg" ucd="pos.eq.ra;meta.main" ref="sys"/>
      <FIELD name="DE" datatype="double" unit="deg" ucd="pos.eq.dec;meta.main" ref="sys"/>
      <FIELD name="mag" datatype="float" unit="mag" ucd="phot.mag;em.opt.V"/>
    </TABLE>
  </RESOURCE>
</VOTABLE>
"""


def tsv(rows, header="ident\tRA\tDE\tmag"):
    return "# Completezza: commento ignorato\n" + header + "\n" + "".join("\t".join(r) + "\n" for r in rows)


def test_progressive_catalog(service, cache):
    text = properties_text(dataproduct_type="catalog", hips_tile_format="tsv", hips_order="3", hips_tile_width=None)
    cat = read_service(serve_properties(service, "/cat", text), cache=cache)
    service.routes["/cat/metadata.xml"] = lambda request: (200, "text/xml", METADATA_XML)
    center = SkyCoord(45 * u.deg, 20 * u.deg)
    radius = 2 * u.deg
    # Albero sintetico: a ogni ordine una sorgente per tile che tocca il campo, fino all'ordine 1 (ordine 2 assente).
    expected = []
    for level in (0, 1):
        for index in HEALPix(nside=2 ** level, order="nested").cone_search_lonlat(45 * u.deg, 20 * u.deg, radius):
            lon, lat = HEALPix(nside=2 ** level, order="nested").healpix_to_lonlat([index])
            row = [f"S{level}_{index}", f"{lon[0].deg:.6f}", f"{lat[0].deg:.6f}", "" if level else "12.5"]
            expected.append(row[0])
            service.routes[f"/cat/{tile_path(level, int(index), 'tsv')}"] = \
                lambda request, r=row: (200, "text/tab-separated-values", tsv([r]))
    result = catalog_tiles(cat, center, radius, 3, cache=cache)
    table = result.table
    assert sorted(table.table["ident"]) == sorted(expected) and len(result.tiles) == len(expected)
    assert table.positions.lon == "RA" and table.positions.frame == "icrs" and table.body == "celestial"
    assert str(table.table["mag"].unit) == "mag" and table.table["mag"].mask.sum() == len(expected) - 1
    assert [t[0] for t in result.tiles] == sorted(t[0] for t in result.tiles)  # dall'ordine più basso
    # Ordine 2: richiesti solo i figli dei tile presenti all'ordine 1; nessuno presente → ordine 3 non richiesto.
    hp1 = set(HEALPix(nside=2, order="nested").cone_search_lonlat(45 * u.deg, 20 * u.deg, radius))
    asked2 = {int(r["path"].split("Npix")[1].split(".")[0]) for r in service.requests
              if r["path"].startswith("/cat/Norder2/")}
    assert asked2 and all((i >> 2) in hp1 for i in asked2)
    assert not any(r["path"].startswith("/cat/Norder3/") for r in service.requests)
    assert result.complete and "non ritagliate" in result.description
    again = catalog_tiles(cat, center, radius, 1, cache=cache)
    assert all(t[4] for t in again.tiles) and len(again.table.table) == len(expected)
    # Tile con colonne diverse da metadata.xml: una nuova richiesta, poi HIPS_BAD_TILE.
    bad_index = int(HEALPix(nside=1, order="nested").lonlat_to_healpix(45 * u.deg, 20 * u.deg))
    path = f"/cat/{tile_path(0, bad_index, 'tsv')}"
    service.routes[path] = lambda request: (200, "text/plain", tsv([["x", "1", "2", "3"]], header="a\tb\tc\td"))
    before = service.hits(path)
    with pytest.raises(HiPSError) as err:
        catalog_tiles(cat, center, radius, 1, cache=cache, refresh=True)
    assert err.value.code == "HIPS_BAD_TILE" and service.hits(path) - before == 2
    image = read_service(serve_properties(service), cache=cache)
    with pytest.raises(HiPSError) as err:
        catalog_tiles(image, center, radius, 1, cache=cache)
    assert err.value.code == "HIPS_TYPE_MISMATCH"
    nometa = read_service(serve_properties(service, "/cat2", text), cache=cache)
    with pytest.raises(HiPSError) as err:
        catalog_tiles(nometa, center, radius, 1, cache=cache)
    assert err.value.code == "HIPS_METADATA_INVALID"


# =============================================================================
# P5 — build_hips (test nuovi T14–T16)

from dataclasses import replace as dc_replace  # noqa: E402

from astropy.wcs import WCS  # noqa: E402
from scipy.ndimage import map_coordinates  # noqa: E402

from astrotwo.core.hips import build_hips  # noqa: E402
from astrotwo.core.images_fits import LargeImageLimits, load_image  # noqa: E402
from astrotwo.core.moc import moc_from_image, read_moc  # noqa: E402


def tan_image(tmp_path, name, center=(45.0, 20.0), shape=(160, 180), offset=0.0, bunit="mJy"):
    """Immagine TAN sintetica scritta nel test (0.01°/pixel) e letta con il modulo 11."""
    w = WCS(naxis=2)
    w.wcs.ctype = ["RA---TAN", "DEC--TAN"]
    w.wcs.crval = list(center)
    w.wcs.crpix = [shape[1] / 2 + 0.5, shape[0] / 2 + 0.5]
    w.wcs.cdelt = [-0.01, 0.01]
    w.wcs.radesys = "ICRS"
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    data = (np.sin(xx / 17.0) + np.cos(yy / 23.0) + offset).astype(np.float32)
    header = w.to_header()
    header["BUNIT"] = bunit
    path = tmp_path / name
    fits.PrimaryHDU(data, header=header).writeto(path)
    return load_image(path), data, w


def serve_directory(service, root, prefix="/gen"):
    """Serve i file di una cartella HiPS dal servizio simulato (come un server HTTP qualsiasi)."""
    for path in root.rglob("*"):
        if path.is_file():
            payload = path.read_bytes()
            service.routes[f"{prefix}/{path.relative_to(root).as_posix()}"] = \
                lambda request, p=payload: (200, "application/octet-stream", p)
    return service.url + prefix


def test_t14_build_hips_round_trip(tmp_path, service, cache):
    image, data, w = tan_image(tmp_path, "a.fits")
    order, width = 4, 64
    result = build_hips([image], tmp_path / "hips", order=order, hips_id="TEST/P/generato", title="HiPS generato",
                        method="bilinear", tile_width=width)
    assert result.order == order and result.tile_width == width and result.formats == ("fits",)
    assert set(result.tiles_per_order) == set(range(order + 1)) and "HIPS_ALLSKY_NOT_WRITTEN" in dict(result.warnings)
    # Il HiPS generato si rilegge con le funzioni del 12 (standard HiPS 1.0) da un server HTTP.
    hips = read_service(serve_directory(service, result.path), cache=cache)
    assert (hips.hips_id, hips.order, hips.tile_width, hips.tile_formats, hips.body) == \
        ("TEST/P/generato", order, width, ("fits",), "celestial")
    assert hips.warnings == () and hips.properties["hips_pixel_bitpix"] == ("-64",)
    # Valori ai centri delle celle (ordine K+S) uguali all'interpolazione bilineare indipendente (scipy) dell'immagine.
    hp = HEALPix(nside=2 ** (order + 6), order="nested")
    cells = np.unique(hp.lonlat_to_healpix(*w.pixel_to_world_values(*np.meshgrid(np.arange(20, 160, 7),
                                                                                  np.arange(20, 140, 7)))
                                           * u.deg))
    lon, lat = hp.healpix_to_lonlat(cells)
    got = pixel_values(hips, SkyCoord(lon, lat), cache=cache)
    px, py = w.world_to_pixel_values(lon.deg, lat.deg)
    expected = map_coordinates(data.astype(np.float64), [py, px], order=1, mode="nearest")
    assert got.values.dtype == np.dtype(">f8") and got.unit == "mJy"
    assert np.allclose(got.values, expected, rtol=0, atol=1e-9)
    # Ordine inferiore: ogni pixel = media dei 4 pixel dell'ordine sotto (ricalcolo con numpy), per ogni figlio
    # presente di un tile dell'ordine order − 1, nel suo quadrante.
    import warnings

    deepest = sorted(int(p.stem[4:]) for p in (result.path / f"Norder{order}").rglob("Npix*.fits"))
    parent = deepest[0] >> 2
    upper = fits.getdata(result.path / tile_path(order - 1, parent, "fits"))
    half = width // 2
    quadrants = {0: (slice(half, None), slice(None, half)), 1: (slice(None, half), slice(None, half)),
                 2: (slice(half, None), slice(half, None)), 3: (slice(None, half), slice(half, None))}
    checked = 0
    for q, (rows, cols) in quadrants.items():
        child_path = result.path / tile_path(order, 4 * parent + q, "fits")
        if not child_path.exists():
            assert np.all(np.isnan(upper[rows, cols]))
            continue
        blocks = fits.getdata(child_path).reshape(half, 2, half, 2)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            mean = np.nanmean(blocks, axis=(1, 3))
        assert np.allclose(upper[rows, cols], mean, equal_nan=True)
        checked += 1
    assert checked >= 1
    # Moc.fits = MOC dei pixel validi dell'immagine all'ordine del HiPS (modulo 16).
    assert read_moc(result.path / "Moc.fits") == moc_from_image(image, order)
    assert float(hips.properties["moc_sky_fraction"][0]) == pytest.approx(result.coverage.sky_fraction)


def test_t15_build_hips_two_images_and_png(tmp_path):
    a, data_a, wa = tan_image(tmp_path, "a.fits")
    b, data_b, wb = tan_image(tmp_path, "b.fits", center=(45.5, 20.0), offset=10.0)
    result = build_hips([a, b], tmp_path / "hips", order=4, hips_id="TEST/P/due", title="Due immagini",
                        method="nearest", tile_width=64, formats=("png", "jpeg"), display=(-2.0, 12.0, "linear"))
    assert result.formats == ("fits", "png", "jpeg")
    props = parse_properties((result.path / "properties").read_text(encoding="utf-8"))
    assert props["hips_tile_format"] == ("fits png jpeg",) and props["hips_pixel_cut"] == ("-2.0 12.0",)
    # Pixel nella sovrapposizione: media delle due immagini (copertura piena) ricalcolata con nearest.
    hp = HEALPix(nside=2 ** (4 + 6), order="nested")
    lon, lat = 45.25, 20.0
    cell = int(hp.lonlat_to_healpix(lon * u.deg, lat * u.deg))
    clon, clat = hp.healpix_to_lonlat([cell])
    tile_index = cell >> 12
    from astrotwo.core.hips import _tile_pixels

    _, x, y = _tile_pixels(clon.deg, clat.deg, 4, 64)
    tile = fits.getdata(result.path / tile_path(4, tile_index, "fits"))
    values = []
    for data, w in ((data_a, wa), (data_b, wb)):
        px, py = w.world_to_pixel_values(clon.deg, clat.deg)
        values.append(float(data[int(np.round(py[0])), int(np.round(px[0]))]))
    assert tile[y[0], x[0]] == pytest.approx(np.mean(values), abs=1e-6)
    # PNG: valore normalizzato (v − vmin) / (vmax − vmin) tagliato in [0, 1] con la palette "gray" di matplotlib a
    # 8 bit, righe dall'alto (standard §4.2.1.3).
    import matplotlib

    with Image.open(result.path / tile_path(4, tile_index, "png")) as opened:
        png = np.array(opened)
    finite = np.isfinite(tile)
    normalized = np.clip((tile.astype(np.float32) - np.float32(-2.0)) / np.float32(14.0), 0, 1)
    level = matplotlib.colormaps["gray"](np.where(finite, normalized, 0), bytes=True)[:, :, 0]
    assert np.array_equal(png[::-1][:, :, 0][finite], level[finite])
    assert np.all(png[::-1][:, :, 3][~finite] == 0) and np.all(png[::-1][:, :, 3][finite] == 255)
    with Image.open(result.path / tile_path(4, tile_index, "jpg")) as opened:
        assert opened.format == "JPEG"


def test_t16_build_hips_errors(tmp_path):
    image, _, _ = tan_image(tmp_path, "a.fits")
    out = tmp_path / "out"
    with pytest.raises(TypeError):
        build_hips([image], out, hips_id="TEST/P/x", title="x", method="bilinear")  # ordine obbligatorio
    cases = [
        (dict(method="flux"), "OPERATION_UNSUPPORTED"),
        (dict(formats=("png",)), "HIPS_DISPLAY_REQUIRED"),
        (dict(formats=("png",), display=(0.0, 1.0, "histeq")), "HIPS_DISPLAY_INVALID"),
        (dict(formats=("png",), display=(1.0, 0.0, "linear")), "HIPS_DISPLAY_INVALID"),
        (dict(order=24), "HEALPIX_ORDER_INVALID"),
    ]
    for change, code in cases:
        args = dict(order=3, hips_id="TEST/P/x", title="x", method="bilinear", tile_width=64) | change
        with pytest.raises(HiPSError) as err:
            build_hips([image], out, **args)
        assert err.value.code == code, change
    tight = dc_replace(image, limits=LargeImageLimits(operation_bytes=10_000))
    with pytest.raises(HiPSError) as err:
        build_hips([tight], out, order=3, hips_id="TEST/P/x", title="x", method="bilinear", tile_width=64)
    assert err.value.code == "MEMORY_LIMIT_EXCEEDED"
    with pytest.raises(HiPSError) as err:
        build_hips([dc_replace(image, wcs=None)], out, order=3, hips_id="TEST/P/x", title="x", method="bilinear")
    assert err.value.code == "WCS_MISSING"
    out.mkdir()
    (out / "altro.txt").write_text("già qui", encoding="utf-8")
    with pytest.raises(FileExistsError):
        build_hips([image], out, order=3, hips_id="TEST/P/x", title="x", method="bilinear", tile_width=64)
    assert (out / "altro.txt").read_text(encoding="utf-8") == "già qui"
    for bad in ({"tile_width": 100}, {"hips_id": "ivo://TEST/P/x"}, {"title": ""}, {"formats": ("gif",)}):
        args = dict(order=3, hips_id="TEST/P/x", title="x", method="bilinear", tile_width=64) | bad
        with pytest.raises(ValueError):
            build_hips([image], tmp_path / "nuova", **args)


# =============================================================================
# Test di rete (servizi reali, alla fine del modulo 12)


@pytest.mark.network
def test_t1_network_collections_and_default(cache):
    index = CollectionIndex(cache=cache).sync()
    dss = index.filter(ID=DEFAULT_SURVEY)
    assert len(dss) == 1 and dss[0]["dataproduct_type"] == "image" and dss[0]["hips_frame"] == "equatorial"
    assert len(index.records) > 1000 and index.filter(hips_frame="mars")
    active = set_survey(cache=cache)
    assert active.service.hips_id == DEFAULT_SURVEY and active.service.tile_formats[0] == "jpeg"
    assert active.coverage is not None and active.coverage.sky_fraction == pytest.approx(1.0)


@pytest.mark.network
def test_t12_network_pixel_value(cache):
    """2MASS K (tile FITS): valore al centro di Betelgeuse = massimo del suo intorno nel tile (verifica della
    disposizione dei pixel su un servizio reale)."""
    hips = add_hips("CDS/P/2MASS/K", cache=cache)
    star = SkyCoord(88.792939 * u.deg, 7.407064 * u.deg)
    got = pixel_values(hips, star, order=6, cache=cache)
    tile = fetch_tile(hips, 6, int(got.tile_index[0]), format="fits", cache=cache)
    x, y = int(got.x[0]), int(got.y[0])
    box = np.nan_to_num(tile.data[max(0, y - 6):y + 7, max(0, x - 6):x + 7].astype(float))
    peak = np.unravel_index(np.argmax(box), box.shape)
    assert abs(peak[0] - min(6, y)) <= 4 and abs(peak[1] - min(6, x)) <= 4
    assert float(got.values[0]) == float(tile.data[y, x])


@pytest.mark.network
def test_network_catalog_and_cube(cache):
    cat = add_hips("CDS/VI/145/attitude", cache=cache)
    result = catalog_tiles(cat, SkyCoord(45 * u.deg, 20 * u.deg), 1 * u.deg, 2, cache=cache)
    # Il metadata.xml reale dichiara il COOSYS in DEFINITIONS senza ref dai FIELD: il 13 non assume il sistema.
    assert len(result.table.table) > 0 and result.table.positions.lon == "RAJ2000"
    assert result.table.positions.frame is None and "FRAME_UNKNOWN" in dict(result.warnings)
    assert all(t[0] >= 1 for t in result.tiles)  # hips_order_min = 1: ordine 0 non chiesto
    cube = add_hips("CDS/C/HIPASS", cache=cache)
    planes = cube_planes(cube)
    assert planes.depth == 1024 and planes.first_frame == 512
    tile = fetch_tile(cube, 0, 0, format="fits", plane=512, cache=cache)
    assert tile.url.endswith("Npix0_512.fits") and tile.data.shape[-2:] == (cube.tile_width, cube.tile_width)


# =============================================================================
# P6 — Riproiezione dei tile sulla vista (T17, T18), 2026-10-16

from astrotwo.core.coordinates_wcs import SkyFrame, make_view_wcs  # noqa: E402
from astrotwo.core.hips import fill_view, view_sampling  # noqa: E402


def route_all_tiles(service, path, order, maker, ext="fits", ctype="application/fits"):
    for index in range(12 * 4 ** order):
        route_tile(service, path, order, index, maker(index), ext=ext, ctype=ctype)


def assemble(sampling, tiles, dtype, extra=()):
    out = np.zeros(sampling.shape + tuple(extra), dtype=dtype)
    filled = np.zeros(sampling.shape, dtype=bool)
    for tile in tiles:
        part = fill_view(sampling, tile)
        y0, y1, x0, x1 = part.box
        out[y0:y1, x0:x1][part.mask] = part.values[part.mask]
        assert not np.any(filled[y0:y1, x0:x1] & part.mask)  # ogni pixel in un solo tile
        filled[y0:y1, x0:x1] |= part.mask
    return out, filled


@pytest.mark.parametrize("projection, scale, order, center", [
    ("TAN", 20 * u.arcsec, None, (45.0, 20.0)),
    ("TAN", 3 * u.arcmin, None, (0.0, 41.8)),  # vicino a confini tra tile
    ("AIT", 5 * u.deg, 1, (0.0, 0.0)),  # tutto il cielo, bordo dell'AIT
])
def test_t17_view_sampling(service, cache, projection, scale, order, center):
    hips = tile_service(service, cache, formats="fits", order=3)
    route_all_tiles(service, "/hips", 3 if order is None else order, fits_tile)
    if order is None:
        route_all_tiles(service, "/hips", 3, fits_tile)
    view = make_view_wcs(SkyFrame.from_lonlat(center[0] * u.deg, center[1] * u.deg, "icrs"), scale, (40, 80),
                         projection=projection)
    sampling = view_sampling(hips, view, order=order)
    assert sampling.method == "nearest" and "nearest" in sampling.description
    tiles = [fetch_tile(hips, sampling.order, i, format="fits", cache=cache) for i in sampling.tiles]
    got, filled = assemble(sampling, tiles, np.float32)
    yy, xx = np.mgrid[0:40, 0:80]
    sky = view.window_to_sky(xx.ravel().astype(float), yy.ravel().astype(float))
    finite = np.isfinite(sky.spherical.lon.value)
    assert np.array_equal(filled.ravel(), finite)  # nessuna fascia vuota, "nessun dato" solo fuori dal cielo
    expected = pixel_values(hips, sky[finite], order=sampling.order, cache=cache)
    assert np.array_equal(got.ravel()[finite], expected.values)
    assert set(sampling.tiles) == set(int(i) for i in expected.tile_index)
    if projection == "AIT":
        assert not finite.all()


def test_t18_progressive_fill_and_colors(service, cache):
    hips = tile_service(service, cache, formats="fits", order=3)
    route_all_tiles(service, "/hips", 3, fits_tile)
    view = make_view_wcs(SkyFrame.from_lonlat(0.0 * u.deg, 41.8 * u.deg, "icrs"), 3 * u.arcmin, (40, 80),
                         projection="TAN")
    sampling = view_sampling(hips, view)
    tiles = [fetch_tile(hips, sampling.order, i, format="fits", cache=cache) for i in sampling.tiles]
    assert len(tiles) > 1
    a, _ = assemble(sampling, tiles, np.float32)
    b, _ = assemble(sampling, tiles[::-1], np.float32)
    assert np.array_equal(a, b)
    payload, array = image_tile("png")
    jpg = tile_service(service, cache, formats="png", order=3, path="/png")
    route_all_tiles(service, "/png", 3, lambda i: payload, ext="png", ctype="image/png")
    s2 = view_sampling(jpg, view)
    t2 = [fetch_tile(jpg, s2.order, i, format="png", cache=cache) for i in s2.tiles]
    colors, filled = assemble(s2, t2, np.uint8, extra=(3,))
    flipped = array[::-1]  # come fetch_tile: riga 0 = ultima riga del file
    assert np.array_equal(colors[filled], flipped[s2.tile_y[filled], s2.tile_x[filled]])
    with pytest.raises(HiPSError) as err:
        fill_view(sampling, fetch_tile(hips, 3, 0, format="fits", cache=cache) if 0 not in sampling.tiles else tiles[0])
    if 0 not in sampling.tiles:
        assert err.value.code == "HIPS_OUT_OF_TILE"
