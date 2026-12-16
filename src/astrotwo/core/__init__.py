# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Guido Ratti
"""Livello 1 — nucleo (moduli 10-19)."""

import os as _os

if _os.name == "nt":  # 65 P24 (sprint W3): difetto di Astropy 8.0.1 solo su Windows; macOS e Linux invariati
    from astrotwo.core.astropy_windows import apply as _apply_astropy_windows

    _apply_astropy_windows()
