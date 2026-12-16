# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Guido Ratti
"""Correzione di Astropy 8.0.1 solo su Windows (``src/astrotwo/core/astropy_windows.py``, 65 P24, sprint W3).

Sul Mac si prova la lettura in Python puro contro quella di Astropy (stessi valori, stesse maschere) sulla risposta vera
di SIMBAD registrata, che ha la colonna ``oid`` ``long`` con ``null="-9223372036854775808"``; sul runner Windows la
stessa risposta si legge davvero (test del profilo).
"""

from __future__ import annotations

import io
from pathlib import Path

import numpy as np
from astropy.io.votable import converters, parse_single_table

from astrotwo.core import astropy_windows

SIMBAD = Path(__file__).resolve().parents[1] / "analysis" / "data" / "profile" / "simbad-6ec034117cc9.xml"
NULL_LONG = b"""<?xml version="1.0" encoding="UTF-8"?>
<VOTABLE version="1.4" xmlns="http://www.ivoa.net/xml/VOTable/v1.3"><RESOURCE><TABLE>
<FIELD name="oid" datatype="long"><VALUES null="-9223372036854775808"/></FIELD>
<DATA><BINARY2><STREAM encoding="base64">%s</STREAM></BINARY2></DATA></TABLE></RESOURCE></VOTABLE>"""


def _table(data: bytes):
    return parse_single_table(io.BytesIO(data)).to_table()


def _stream(*values: int) -> bytes:
    import base64

    rows = b"".join(b"\x00" + v.to_bytes(8, "big", signed=True) for v in values)  # BINARY2: byte dei null, poi il valore
    return NULL_LONG % base64.b64encode(rows)


def test_not_applied_outside_windows(monkeypatch):
    original = converters.Long.binparse
    assert astropy_windows.apply("posix") is False and converters.Long.binparse is original


def test_same_values_and_masks_as_astropy(monkeypatch):
    data = SIMBAD.read_bytes()
    expected = _table(data)
    synthetic = _stream(1472090, -9223372036854775808, 9223372036854775807, -5)
    expected_synthetic = _table(synthetic)
    monkeypatch.setattr(converters.Long, "binparse", converters.Long.binparse)  # ripristino a fine test
    import astropy

    if astropy.__version__ in astropy_windows.AFFECTED:
        assert astropy_windows.apply("nt") is True and converters.Long.binparse is astropy_windows._binparse_long
    else:  # con un Astropy corretto la funzione non cambia niente
        assert astropy_windows.apply("nt") is False
        converters.Long.binparse = astropy_windows._binparse_long
    for data, reference in ((data, expected), (synthetic, expected_synthetic)):
        table = _table(data)
        assert table.colnames == reference.colnames
        for name in table.colnames:
            assert np.array_equal(np.ma.getmaskarray(table[name]), np.ma.getmaskarray(reference[name])), name
            assert table[name].dtype == reference[name].dtype, name
            assert list(table[name].filled(0) if hasattr(table[name], "filled") else table[name]) == list(
                reference[name].filled(0) if hasattr(reference[name], "filled") else reference[name]), name
    oid = _table(synthetic)["oid"]
    assert list(np.ma.getmaskarray(oid)) == [False, True, False, False]
    assert int(oid[0]) == 1472090 and int(oid[2]) == 9223372036854775807 and int(oid[3]) == -5
