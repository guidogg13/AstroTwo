# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Guido Ratti
"""Correzione di un difetto di Astropy 8.0.1 che c'è **solo su Windows** (``mdfiles/65-windows-linux.md`` P24, sprint W3).

``astropy.io.votable.converters.Long.binparse`` chiama la funzione Cython ``fast_binparse_long`` passandole il valore
null della colonna dichiarato come ``long`` del C, che su Windows è a 32 bit. Una colonna ``long`` con
``null="-9223372036854775808"`` (per esempio ``oid`` di ogni risposta di SIMBAD) in un VOTable ``BINARY`` o
``BINARY2`` dà quindi ``OverflowError`` e il VOTable non si legge: su Windows niente SIMBAD, niente profilo di un
oggetto. Il difetto è corretto in Astropy 8.0.2 (commit ``5e39dece70`` del 2026-09-02, «fix: declare null_value as
fixed-width types»).

Qui, solo su Windows e solo con le versioni di Astropy in :data:`AFFECTED`, ``Long.binparse`` diventa la stessa lettura
in Python puro: 8 byte big-endian con segno (``struct``, come il formato binario dei VOTable) e null quando il valore è
uguale a quello dichiarato, stesso risultato ``(valore, è_null)`` della funzione Cython. Su macOS e Linux non si
importa nemmeno. Il modulo non calcola nulla di scientifico.
"""

from __future__ import annotations

import os
import struct

#: Versioni di Astropy con il difetto (con una versione corretta la funzione non cambia niente).
AFFECTED = ("8.0.1",)
_BIG_ENDIAN_INT64 = struct.Struct(">q")


def _binparse_long(self, read):
    """``Long.binparse`` senza la funzione Cython: valore a 64 bit e maschera del null dichiarato."""
    value = _BIG_ENDIAN_INT64.unpack(read(8))[0]
    return value, bool(self._fast_has_null and value == self._fast_null_param)


def apply(os_name: str | None = None) -> bool:
    """Sostituisce ``Long.binparse`` se il sistema è Windows (``os.name == "nt"``) e Astropy è in :data:`AFFECTED`;
    vero se la sostituzione è attiva. ``os_name`` solo per i test."""
    import astropy

    if (os.name if os_name is None else os_name) != "nt" or astropy.__version__ not in AFFECTED:
        return False
    from astropy.io.votable import converters

    converters.Long.binparse = _binparse_long
    return True
