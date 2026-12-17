# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Guido Ratti
"""VOTable binari con una colonna ``long`` e ``null="-9223372036854775808"`` (``65`` P24, D65-15).

Con Astropy 8.0.1 su Windows questi VOTable (``oid`` di ogni risposta di SIMBAD) davano ``OverflowError``; nello sprint
W3 una correzione solo Windows (``astropy_windows.py``) li faceva leggere. Dalla 1.1.0 (sprint W4a, decisione del
proprietario del 2026-12-17) AstroTwo usa Astropy 8.0.3, corretto upstream (8.0.2, commit ``5e39dece70``), e la
correzione è stata tolta: questi test provano su **ogni sistema** (anche sul runner Windows) che Astropy stesso legge
la risposta vera di SIMBAD registrata e un flusso ``BINARY2`` sintetico con i valori estremi.
"""

from __future__ import annotations

import base64
import io
from pathlib import Path

import astropy
import numpy as np
from astropy.io.votable import parse_single_table
from packaging.version import Version

SIMBAD = Path(__file__).resolve().parents[1] / "analysis" / "data" / "profile" / "simbad-6ec034117cc9.xml"
NULL_LONG = b"""<?xml version="1.0" encoding="UTF-8"?>
<VOTABLE version="1.4" xmlns="http://www.ivoa.net/xml/VOTable/v1.3"><RESOURCE><TABLE>
<FIELD name="oid" datatype="long"><VALUES null="-9223372036854775808"/></FIELD>
<DATA><BINARY2><STREAM encoding="base64">%s</STREAM></BINARY2></DATA></TABLE></RESOURCE></VOTABLE>"""


def _table(data: bytes):
    return parse_single_table(io.BytesIO(data)).to_table()


def test_astropy_has_the_upstream_fix():
    assert Version(astropy.__version__) >= Version("8.0.2")


def test_long_null_binary2_on_every_system():
    rows = b"".join(b"\x00" + v.to_bytes(8, "big", signed=True)  # BINARY2: byte dei null, poi il valore
                    for v in (1472090, -9223372036854775808, 9223372036854775807, -5))
    oid = _table(NULL_LONG % base64.b64encode(rows))["oid"]
    assert list(np.ma.getmaskarray(oid)) == [False, True, False, False]
    assert int(oid[0]) == 1472090 and int(oid[2]) == 9223372036854775807 and int(oid[3]) == -5
    simbad = _table(SIMBAD.read_bytes())
    assert "oid" in simbad.colnames and simbad["oid"].dtype == np.int64 and len(simbad) >= 1
