# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Guido Ratti
"""Pacchetti di AstroTwo per Windows e Linux x86_64 (``mdfiles/65-windows-linux.md`` §3.9, sprint W2).

Gira **solo sui runner** del workflow manuale ``.github/workflows/build-windows-linux.yml`` (Windows x86_64 e Linux
x86_64 con glibc 2.35 di ``ubuntu-22.04``): niente pacchetti dal Mac, niente firma, niente release. Uso, dall'ambiente
di ``uv sync --locked`` (gruppo ``build`` compreso)::

    uv run --frozen python scripts/build_windows_linux.py [--skip-tests] [--appimagetool PERCORSO]

Passi: controlli (sistema, versione e build di ``pyproject.toml``, commit), test di default (se non ``--skip-tests``),
``THIRD_PARTY_LICENSES`` del pacchetto generato qui (D65-7), icona (``.ico`` su Windows, PNG su Linux) dall'SVG,
PyInstaller ``onedir`` (A2; stessa scelta dei moduli e delle esclusioni del ``.app``, plugin di Qt per sistema), poi
i pacchetti: Windows ``AstroTwo-<versione>-windows-x86_64.zip`` (D65-3); Linux ``…-linux-x86_64.tar.gz`` e
``…-linux-x86_64.AppImage`` (D65-4, runtime statico di ``appimagetool``), ognuno con il suo ``.sha256``. Controlli
**sui pacchetti** (estratti in una cartella nuova, come li riceve l'utente): W1 contenuto e licenze, W2 Mesa per
Windows (``opengl32sw.dll`` e ``libgallium_wgl.dll`` di mesa-dist-win, D65-8, D65-13), W3 autocontrollo
``--self-check``, W4 prova di fumo ``--smoke-profile`` con le risposte registrate (come V10 del ``.dmg``: Qt
``offscreen``, senza rete), W5 nessuna traccia del controllo con le mani (D65-12), W6 ogni libreria nativa
nell'inventario delle licenze (D65-7), W7 su Windows contesto OpenGL software almeno 4.1 core (``--gl-probe``,
D65-13). Su Windows serve ``--mesa-dir`` con le DLL di Mesa estratte dal workflow. Rapporto in
``dist/build-report-<sistema>.json``. I messaggi sono in italiano: strumento di sviluppo, fuori dal catalogo.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import zipfile
from collections.abc import Mapping
from dataclasses import asdict, dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
import build_app  # noqa: E402 - stesse scelte di moduli, dati ed esclusioni del .app (60 §3.4, §3.5)

from astrotwo.app_bundle import BUILD_INFO_NAME, LICENSE_NAMES, QT_PLUGINS_NEEDED, sources_text  # noqa: E402

DIST = ROOT / "dist"
BUILD = ROOT / "build" / "windows-linux"
APP_NAME = "AstroTwo"
ICON_SVG = ROOT / "assets" / "icon" / "AstroNew.svg"
SMOKE_DATA = ROOT / "tests" / "analysis" / "data" / "profile"
#: Sistemi ammessi: ``platform.system()`` → (nome nei file, macchina attesa). Solo x86_64 (D65-5).
SYSTEMS = {"Windows": ("windows", ("AMD64", "x86_64")), "Linux": ("linux", ("x86_64",))}

#: Plugin di Qt da tenere per sistema (P8 della 65): stesse famiglie del .app (qtbase e qtsvg), più i plugin della
#: piattaforma. ``offscreen`` serve alla prova di fumo W4 (come V10). Gli stili di Windows e Linux non servono:
#: senza plugin Qt usa Fusion o lo stile incluso in QtWidgets.
QT_PLUGINS_KEEP: dict[str, dict[str, frozenset[str]]] = {
    "Windows": {
        "platforms": frozenset({"qwindows.dll", "qoffscreen.dll"}),
        "styles": frozenset({"qmodernwindowsstyle.dll"}),
        "imageformats": frozenset({"qsvg.dll", "qjpeg.dll", "qgif.dll", "qico.dll"}),
        "iconengines": frozenset({"qsvgicon.dll"}),
    },
    "Linux": {
        "platforms": frozenset({"libqxcb.so", "libqoffscreen.so", "libqwayland.so", "libqwayland-egl.so",
                                "libqwayland-generic.so"}),
        # D65-14 (decisa dal proprietario il 2026-12-16): niente libqgtk3, che porta tutta la pila GTK3 (LGPL)
        "platformthemes": frozenset({"libqxdgdesktopportal.so"}),
        "xcbglintegrations": frozenset({"libqxcb-glx-integration.so", "libqxcb-egl-integration.so"}),
        "wayland-graphics-integration-client": frozenset({"libqt-plugin-wayland-egl.so"}),
        "wayland-shell-integration": frozenset({"libxdg-shell.so"}),
        "wayland-decoration-client": frozenset({"libbradient.so"}),
        "imageformats": frozenset({"libqsvg.so", "libqjpeg.so", "libqgif.so", "libqico.so"}),
        "iconengines": frozenset({"libqsvgicon.so"}),
    },
}

#: Librerie di Ubuntu mai nel pacchetto Linux (D65-14, decisa dal proprietario il 2026-12-16): il runtime di C++ e di
#: GCC si prende dal sistema, sempre uguale o più nuovo di quello di Ubuntu 22.04 (glibc ≥ 2.35 richiesta), così il
#: Mesa del sistema trova la sua libstdc++.
LINUX_EXCLUDED_LIBS = frozenset({"libstdc++.so.6", "libgcc_s.so.1"})

#: DLL della Universal CRT di Windows mai nel pacchetto (65 P32, sprint W3): sono parte di Windows 10 e 11 (requisito
#: minimo, ``docs/installation.md``), le carica il sistema; le altre DLL di Microsoft sono il runtime di Visual C++.
WINDOWS_SYSTEM_DLLS = ("ucrtbase.dll", "api-ms-win-")

#: Mesa per Windows (D65-13, decisione del proprietario del 2026-12-17): mesa-dist-win 26.3.1, pacchetto
#: ``mesa3d-26.3.1-release-msvc.7z`` (scaricato e controllato per SHA-256 dal workflow), cartella ``x64``. Al posto di
#: ``opengl32sw.dll`` della ruota di PySide6 (Mesa 11.2.2, LLVM 3.6.2: niente OpenGL 4.1 core). ``opengl32.dll`` di
#: Mesa diventa ``opengl32sw.dll`` (il nome che Qt carica con ``AA_UseSoftwareOpenGL``) e chiede ``libgallium_wgl.dll``
#: (llvmpipe, LLVM 23.1.6 statico). Nome di origine → (nome nel pacchetto, SHA-256 del file, letta il 2026-12-17).
MESA_VERSION = "26.3.1"
MESA_FILES = {
    "opengl32.dll": ("opengl32sw.dll", "2ae2472a335b400bbc0d16b99981feacb3a7653eb4add6f694ac0e6d6351bbb3"),
    "libgallium_wgl.dll": ("libgallium_wgl.dll", "8f6a0670aaf73604ea0ad8241af583a4ebc21d8a0c112102fafe2bf7695ef6c4"),
}
#: Testo dentro ``libgallium_wgl.dll`` che identifica la versione (controllo W2).
MESA_MARKER = b"Mesa 26.3.1 (git-f367ac0da2)"

#: Moduli di ``keyring`` e delle loro librerie da includere per sistema (31, D65-1): PyInstaller non li vede, perché
#: il 31 li importa per nome.
HIDDEN_IMPORTS = {
    "Windows": ["keyring.backends.Windows", "win32ctypes.pywin32.win32cred", "win32ctypes.pywin32.pywintypes"],
    "Linux": ["keyring.backends.SecretService", "secretstorage", "jeepney", "jeepney.io.blocking"],
}

#: Controllo con le mani (D65-12, decisione del proprietario del 2026-12-16): solo macOS, mai nei pacchetti di Windows
#: e Linux. Moduli esclusi da PyInstaller anche se installati (l'extra «hands» del branch gesti-mani) e nomi che il
#: controllo W5 cerca nei pacchetti: file e cartelle (minuscole) e moduli Python nell'archivio dell'eseguibile.
HANDS_EXCLUDES = ("mediapipe", "cv2", "astrotwo.ui.hand_control")
HANDS_FILE_MARKERS = ("mediapipe", "opencv", "cv2", "hand_control", "hand_landmarker")
HANDS_MODULE_PREFIXES = ("mediapipe", "cv2", "astrotwo.ui.hand_control")

#: Contenuto del file ``.desktop`` dell'AppImage (Freedesktop Desktop Entry 1.5).
DESKTOP_ENTRY = """[Desktop Entry]
Type=Application
Name=AstroTwo
Comment=Sky atlas and analysis for astrophysicists
Exec=AstroTwo %F
Icon=astrotwo
Categories=Science;Astronomy;Education;
Terminal=false
"""

#: Script ``AppRun`` dell'AppImage: avvia l'eseguibile della cartella onedir con gli argomenti dati.
APP_RUN = """#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
exec "$HERE/usr/lib/astrotwo/AstroTwo" "$@"
"""


class BuildError(Exception):
    def __init__(self, message: str) -> None:
        super().__init__(message)


@dataclass
class Check:
    name: str
    status: str  # ok, failed
    detail: object = None


@dataclass
class Report:
    status: str = "running"
    info: dict = field(default_factory=dict)
    steps: list[dict] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    packages: list[dict] = field(default_factory=list)


def run(command: list, *, cwd: Path = ROOT, env: Mapping[str, str] | None = None, timeout: float | None = None,
        check: bool = True) -> subprocess.CompletedProcess:
    result = subprocess.run([str(c) for c in command], cwd=cwd, env=None if env is None else dict(env),
                            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout,
                            stdin=subprocess.DEVNULL)
    if check and result.returncode != 0:
        raise BuildError(f"comando fallito ({result.returncode}): {' '.join(map(str, command))}\n"
                         f"{result.stdout[-3000:]}\n{result.stderr[-3000:]}")
    return result


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def write_sha256(path: Path) -> Path:
    """File ``<pacchetto>.sha256`` nel formato di ``sha256sum`` (impronta, due spazi, nome), con ``\\n``."""
    target = path.with_name(path.name + ".sha256")
    target.write_bytes(f"{sha256(path)}  {path.name}\n".encode("ascii"))
    return target


def current_system() -> tuple[str, str]:
    """(``Windows`` o ``Linux``, nome nei file); ``BuildError`` su ogni altro sistema o architettura (D65-5)."""
    system, machine = platform.system(), platform.machine()
    if system not in SYSTEMS or machine not in SYSTEMS[system][1]:
        raise BuildError(f"sistema {system} {machine}: i pacchetti si costruiscono solo su Windows o Linux x86_64 "
                         "(runner del workflow build-windows-linux.yml); per macOS c'è scripts/build_app.py")
    return system, SYSTEMS[system][0]


def keep_entry(dest: str, system: str) -> bool:
    """Come ``build_app.keep_entry`` ma con i plugin di Qt del sistema; traduzioni e QML come nel .app. Su Windows senza
    la Universal CRT (``ucrtbase.dll``, ``api-ms-win-*.dll``): fa parte di Windows 10 e 11, il minimo richiesto (P32)."""
    dest = dest.replace("\\", "/")
    if system == "Windows" and dest.rsplit("/", 1)[-1].lower().startswith(WINDOWS_SYSTEM_DLLS):
        return False
    if dest.startswith("PySide6/Qt/qml") or "/qml/" in dest:
        return False
    for prefix in ("PySide6/Qt/translations/", "PySide6/translations/"):
        if dest.startswith(prefix):
            return dest.rsplit("/", 1)[1] in build_app.QT_TRANSLATIONS_KEEP
    for prefix in ("PySide6/Qt/plugins/", "PySide6/plugins/"):
        if dest.startswith(prefix):
            folder, _, name = dest.removeprefix(prefix).partition("/")
            keep = QT_PLUGINS_KEEP[system]
            return folder in keep and name.split("/")[0] in keep[folder]
    return True


def elf_needed(path: str) -> list[str]:
    """Librerie ``NEEDED`` di un file ELF (``readelf -d``, binutils del runner)."""
    import re

    out = subprocess.run(["readelf", "-d", str(path)], capture_output=True, text=True, check=False).stdout
    return re.findall(r"\(NEEDED\)\s+Shared library: \[([^\]]+)\]", out)


def prune_linux_binaries(binaries, base_prefix: str | None = None, needed=elf_needed) -> list:
    """Binari del pacchetto Linux dopo il filtro dei plugin (D65-14): tolte ``LINUX_EXCLUDED_LIBS`` e le librerie di
    sistema (nella radice di ``_internal``, né del Python né di una ruota) che nessun file rimasto chiede più tra le sue
    ``NEEDED`` (es. la pila GTK3 di ``libqgtk3``, tolto). ``binaries``: voci ``(destinazione, sorgente, tipo)``."""
    base = Path(sys.base_prefix if base_prefix is None else base_prefix).resolve()

    def system_library(dest: str, src: str) -> bool:
        source = Path(src).resolve()
        return "/" not in dest.replace("\\", "/") and not source.is_relative_to(base) and "site-packages" not in source.parts

    entries = [e for e in binaries if Path(e[0]).name not in LINUX_EXCLUDED_LIBS]
    candidates = {Path(e[0]).name: e for e in entries if system_library(e[0], e[1])}
    queue = [e[1] for e in entries if not system_library(e[0], e[1])]
    keep, seen = set(), set()
    while queue:
        source = queue.pop()
        if source in seen:
            continue
        seen.add(source)
        for name in needed(source):
            if name in candidates and name not in keep:
                keep.add(name)
                queue.append(candidates[name][1])
    return [e for e in entries if not system_library(e[0], e[1]) or Path(e[0]).name in keep]


def package_name(version: str, tag: str, suffix: str) -> str:
    return f"{APP_NAME}-{version}-{tag}-x86_64{suffix}"


def build_info(system: str, skip_tests: bool) -> dict:
    import astrotwo

    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    commit = run(["git", "rev-parse", "HEAD"]).stdout.strip()
    dirty = bool(run(["git", "status", "--porcelain", "--untracked-files=no"]).stdout.strip())
    import PyInstaller
    import PySide6

    return {"version": astrotwo.__version__, "build": int(project["tool"]["astrotwo"]["bundle"]["build"]),
            "commit": commit, "dirty": dirty, "system": system, "machine": platform.machine(),
            "python": f"CPython {platform.python_version()} ({sys.executable})", "pyside6": PySide6.__version__,
            "pyinstaller": PyInstaller.__version__, "uv_lock_sha256": sha256(ROOT / "uv.lock"),
            "tests_run": not skip_tests,
            "built_at": dt.datetime.now(dt.UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")}


def stage_files(info: dict, system: str) -> Path:
    """``licenses/`` (LICENSE, NOTICE, THIRD_PARTY_LICENSES del pacchetto, SOURCES.txt) e ``BUILD_INFO.json``."""
    stage = BUILD / "stage"
    shutil.rmtree(stage, ignore_errors=True)
    (stage / "licenses").mkdir(parents=True)
    for name in LICENSE_NAMES[:2]:
        shutil.copy2(ROOT / name, stage / "licenses" / name)
    run([sys.executable, ROOT / "scripts" / "third_party_licenses.py", "--package",
         stage / "licenses" / "THIRD_PARTY_LICENSES"])
    (stage / "licenses" / "SOURCES.txt").write_bytes(sources_text(info, system).encode("utf-8"))
    (stage / BUILD_INFO_NAME).write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    return stage


def make_icon(system: str) -> Path | None:
    """``.ico`` (Windows: 16–256 pixel) o PNG 256 (Linux) disegnati dall'SVG con ``QSvgRenderer``."""
    if not ICON_SVG.is_file():
        return None
    folder = BUILD / "icon"
    shutil.rmtree(folder, ignore_errors=True)
    build_app.make_iconset(ICON_SVG, folder)
    big = folder / "icon_256x256.png"
    if system == "Linux":
        return big
    from PIL import Image

    target = folder / "AstroTwo.ico"
    Image.open(big).save(target, sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
    return target


def stage_mesa(mesa_dir: Path | None, system: str) -> list[tuple[str, str]]:
    """Su Windows le DLL di Mesa (D65-13) copiate in ``build/windows-linux/mesa`` con il nome del pacchetto, dopo il
    controllo delle impronte (:data:`MESA_FILES`); voci ``binaries`` di PyInstaller nella radice di ``_internal``,
    che è nel percorso di ricerca delle DLL dell'app (``SetDllDirectory`` e ``PATH`` di PyInstaller): lì Qt trova
    ``opengl32sw.dll`` e questa trova ``libgallium_wgl.dll``. Su Linux nessuna (Mesa del sistema)."""
    if system != "Windows":
        return []
    if mesa_dir is None:
        raise BuildError("su Windows serve --mesa-dir con le DLL di Mesa per Windows (D65-13)")
    target = BUILD / "mesa"
    shutil.rmtree(target, ignore_errors=True)
    target.mkdir(parents=True)
    entries = []
    for source_name, (name, digest) in MESA_FILES.items():
        source = Path(mesa_dir) / source_name
        if not source.is_file():
            raise BuildError(f"Mesa per Windows: manca {source}")
        if sha256(source) != digest:
            raise BuildError(f"Mesa per Windows: impronta di {source} diversa da quella fissata ({digest})")
        shutil.copy2(source, target / name)
        entries.append((str(target / name), "."))
    return entries


def without_wheel_opengl32sw(binaries) -> list:
    """Binari senza ``opengl32sw.dll`` della ruota di PySide6 (che l'hook di Qt di PyInstaller raccoglie da solo in
    ``PySide6/``): al suo posto c'è quella di Mesa (D65-13), nella radice di ``_internal``. Voci ``(destinazione,
    sorgente, tipo)``."""
    def wheel_copy(dest: str) -> bool:
        dest = dest.replace("\\", "/")
        return dest.rsplit("/", 1)[-1].lower() == "opengl32sw.dll" and "/" in dest

    return [e for e in binaries if not wheel_copy(e[0])]


def spec_text(*, entry: Path, stage: Path, icon: Path | None, system: str,
              mesa: list[tuple[str, str]] | None = None) -> str:
    """Specifica di PyInstaller ``onedir`` (A2), con i dati e le esclusioni del .app (60 §3.4, §3.5)."""
    datas = build_app.astrotwo_datas(ROOT) + [(str(stage / "licenses"), "licenses"),
                                              (str(stage / BUILD_INFO_NAME), ".")]
    metadata = sorted(build_app_distributions())
    return f'''# Generato da scripts/build_windows_linux.py (65 §3.9): non modificarlo a mano.
from PyInstaller.utils.hooks import collect_data_files, collect_submodules, copy_metadata

datas = {datas!r}
for package in {list(build_app.DATA_PACKAGES)!r}:
    datas += collect_data_files(package, excludes=["**/tests/**", "**/tests", "**/*.pyx", "**/*.c", "**/*.h"])
for name in {metadata!r}:
    datas += copy_metadata(name)

import importlib.util, sys
_spec = importlib.util.spec_from_file_location("build_windows_linux", {str(Path(__file__).resolve())!r})
bwl = importlib.util.module_from_spec(_spec)
sys.modules["build_windows_linux"] = bwl
_spec.loader.exec_module(bwl)

a = Analysis(
    [{str(entry)!r}],
    pathex=[{str(ROOT / "src")!r}],
    binaries={list(mesa or [])!r},
    datas=datas,
    hiddenimports=collect_submodules("astrotwo") + {HIDDEN_IMPORTS[system]!r},
    excludes={sorted(set(build_app.EXCLUDES) | set(HANDS_EXCLUDES))!r},
    noarchive=False,
)
a.binaries = [e for e in a.binaries if bwl.keep_entry(e[0], {system!r})]
if {system!r} == "Windows":
    a.binaries = bwl.without_wheel_opengl32sw(a.binaries)  # D65-13: solo opengl32sw.dll di Mesa
if {system!r} == "Linux":
    a.binaries = bwl.prune_linux_binaries(a.binaries)  # D65-14
a.datas = [e for e in a.datas if bwl.keep_entry(e[0], {system!r})]
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name={APP_NAME!r}, console=False,
          icon={None if icon is None or system != "Windows" else str(icon)!r}, strip=False, upx=False)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name={APP_NAME!r})
'''


def build_app_distributions() -> list[str]:
    """Pacchetti di esecuzione di questo sistema (stessa chiusura del file delle licenze)."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("third_party_licenses", ROOT / "scripts" / "third_party_licenses.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["third_party_licenses"] = module
    spec.loader.exec_module(module)
    return [d.metadata["Name"] for d in module.runtime_closure()]


def run_pyinstaller(spec: Path) -> Path:
    folder = DIST / APP_NAME
    shutil.rmtree(folder, ignore_errors=True)
    run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--log-level", "WARN",
         "--distpath", DIST, "--workpath", BUILD / "pyinstaller", spec], timeout=3600)
    executable = folder / (f"{APP_NAME}.exe" if os.name == "nt" else APP_NAME)
    if not executable.is_file():
        raise BuildError(f"PyInstaller non ha prodotto {executable}")
    return folder


# --------------------------------------------------------------------------
# Pacchetti
# --------------------------------------------------------------------------


def make_zip(folder: Path, target: Path) -> Path:
    """Zip della cartella ``AstroTwo/`` (D65-3): si scompatta e si avvia ``AstroTwo\\AstroTwo.exe``."""
    target.unlink(missing_ok=True)
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                archive.write(path, Path(APP_NAME) / path.relative_to(folder))
    return target


def make_tar(folder: Path, target: Path) -> Path:
    """``.tar.gz`` della cartella ``AstroTwo/`` (D65-4 (b)), permessi di esecuzione conservati."""
    target.unlink(missing_ok=True)
    with tarfile.open(target, "w:gz", compresslevel=9) as archive:
        archive.add(folder, arcname=APP_NAME)
    return target


def make_appdir(folder: Path, icon: Path | None) -> Path:
    """AppDir dell'AppImage: ``AppRun``, ``astrotwo.desktop``, icona e la cartella onedir in ``usr/lib/astrotwo``."""
    appdir = BUILD / "AstroTwo.AppDir"
    shutil.rmtree(appdir, ignore_errors=True)
    shutil.copytree(folder, appdir / "usr" / "lib" / "astrotwo", symlinks=True)
    (appdir / "AppRun").write_bytes(APP_RUN.encode("ascii"))
    (appdir / "AppRun").chmod(0o755)
    (appdir / "astrotwo.desktop").write_bytes(DESKTOP_ENTRY.encode("utf-8"))
    if icon is not None:
        shutil.copy2(icon, appdir / "astrotwo.png")
        shutil.copy2(icon, appdir / ".DirIcon")
    return appdir


def make_appimage(appdir: Path, target: Path, appimagetool: Path, runtime: Path | None = None) -> Path:
    """AppImage con il runtime statico (type2-runtime: non serve ``libfuse2``, D65-4); ``runtime`` = file del runtime
    fissato dal workflow (altrimenti ``appimagetool`` lo scaricherebbe da solo, versione non fissata)."""
    target.unlink(missing_ok=True)
    env = {**os.environ, "ARCH": "x86_64", "APPIMAGE_EXTRACT_AND_RUN": "1"}
    options = ["--no-appstream"] + ([] if runtime is None else ["--runtime-file", runtime])
    run([appimagetool, *options, appdir, target], env=env, timeout=1800)
    target.chmod(0o755)
    return target


# --------------------------------------------------------------------------
# Controlli sui pacchetti (W1–W4)
# --------------------------------------------------------------------------


def clean_environment(home: Path) -> dict:
    """Ambiente minimo per l'app: home temporanea (nessuna impostazione, cache o chiave dell'utente), ``PATH`` del
    sistema senza uv né ``.venv``; su Windows le variabili che Windows richiede e le cartelle sotto la home finta."""
    if os.name == "nt":
        system_root = os.environ.get("SYSTEMROOT", r"C:\Windows")
        return {"SYSTEMROOT": system_root, "WINDIR": system_root, "PATH": rf"{system_root}\System32;{system_root}",
                "USERPROFILE": str(home), "HOME": str(home), "LOCALAPPDATA": str(home / "AppData" / "Local"),
                "APPDATA": str(home / "AppData" / "Roaming"), "TEMP": str(home), "TMP": str(home)}
    return {"HOME": str(home), "PATH": "/usr/bin:/bin", "TMPDIR": os.environ.get("TMPDIR", "/tmp")}


def _json_payload(result: subprocess.CompletedProcess, report_file: Path) -> dict | None:
    """Rapporto JSON dal file di ``--report-file`` (sempre scritto, anche senza console) o dallo standard output."""
    text = report_file.read_text(encoding="utf-8") if report_file.is_file() else result.stdout
    try:
        return json.loads(text[text.index("{"):])
    except ValueError:
        return None


def check_contents(folder: Path, system: str) -> Check:
    """W1 — eseguibile, ``BUILD_INFO.json``, licenze (con il file delle licenze del sistema), plugin di Qt."""
    internal = folder / "_internal"
    executable = folder / (f"{APP_NAME}.exe" if system == "Windows" else APP_NAME)
    missing = [str(p.relative_to(folder)) for p in [executable, internal / BUILD_INFO_NAME]
               + [internal / "licenses" / n for n in LICENSE_NAMES] if not p.is_file()]
    plugins = internal / "PySide6" / ("plugins" if system == "Windows" else "Qt/plugins")
    key = "win32" if system == "Windows" else "linux"
    missing += [f"plugin {name}" for name in QT_PLUGINS_NEEDED[key] if not (plugins / name).is_file()]
    licenses = (internal / "licenses" / "THIRD_PARTY_LICENSES").read_text(encoding="utf-8") \
        if (internal / "licenses" / "THIRD_PARTY_LICENSES").is_file() else ""
    expected = "pywin32-ctypes" if system == "Windows" else "SecretStorage"
    if expected not in licenses or "Contents/MacOS" in licenses.split("Strumenti di sviluppo", 1)[0]:
        missing.append(f"THIRD_PARTY_LICENSES del pacchetto ({expected})")
    return Check("W1_contents", "failed" if missing else "ok", missing or "contenuto e licenze presenti")


def check_opengl32sw(folder: Path, system: str) -> Check:
    """W2 — su Windows Mesa per Windows (D65-8, D65-13): una sola ``opengl32sw.dll`` e ``libgallium_wgl.dll`` nella
    radice di ``_internal``, con le impronte fissate, e la versione di Mesa dentro ``libgallium_wgl.dll``."""
    if system != "Windows":
        return Check("W2_opengl32sw", "ok", "non applicabile: su Linux Mesa llvmpipe del sistema")
    problems = []
    for name, digest in MESA_FILES.values():
        found = sorted(p.relative_to(folder).as_posix() for p in folder.rglob(name))
        if found != [f"_internal/{name}"]:
            problems.append({name: found or "assente"})
        elif sha256(folder / "_internal" / name) != digest:
            problems.append({name: "impronta diversa da quella fissata"})
    gallium = folder / "_internal" / "libgallium_wgl.dll"
    if gallium.is_file() and MESA_MARKER not in gallium.read_bytes():
        problems.append({"libgallium_wgl.dll": f"versione diversa da Mesa {MESA_VERSION}"})
    return Check("W2_opengl32sw", "failed" if problems else "ok",
                 problems or f"Mesa {MESA_VERSION}: opengl32sw.dll e libgallium_wgl.dll in _internal")


def check_gl_probe(executable: Path, folder: Path, system: str) -> Check:
    """W7 — su Windows ``--gl-probe`` dentro il pacchetto (D65-13): con il disegno software di D65-8 il contesto
    OpenGL è almeno 4.1 core, il renderer è llvmpipe e le DLL di Mesa caricate sono quelle del pacchetto. Piattaforma
    ``windows`` di Qt (``offscreen`` non dà OpenGL su Windows). Su Linux non applicabile: Mesa del sistema, runner
    senza schermo."""
    if system != "Windows":
        return Check("W7_gl_probe", "ok", "non applicabile: su Linux Mesa llvmpipe del sistema")
    with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as out:
        report_file = Path(out) / "gl-probe.json"
        env = {**clean_environment(Path(home)), "QT_QPA_PLATFORM": "windows"}
        result = run([executable, "--gl-probe", "--report-file", report_file], cwd=executable.parent, env=env,
                     timeout=600, check=False)
        payload = _json_payload(result, report_file)
    return gl_probe_check(result.returncode, payload, folder,
                          {"exit": result.returncode, "stdout": result.stdout[-2000:], "stderr": result.stderr[-2000:]})


def gl_probe_check(returncode: int, payload: dict | None, folder: Path, failure: object = None) -> Check:
    """Esito di W7 dal rapporto di ``--gl-probe``: riuscito, almeno 4.1 core, software, DLL di Mesa dal pacchetto."""
    if payload is None:
        return Check("W7_gl_probe", "failed", failure)
    inside = folder.resolve()
    modules = payload.get("modules") or {}
    wrong = {name: modules.get(name) for name in ("opengl32sw.dll", "libgallium_wgl.dll")
             if not modules.get(name) or not Path(modules[name]).resolve().is_relative_to(inside)}
    ok = returncode == 0 and bool(payload.get("ok")) and not wrong
    return Check("W7_gl_probe", "ok" if ok else "failed",
                 payload if ok else {"report": payload, "DLL di Mesa mancanti o fuori dal pacchetto": wrong})


def check_self(executable: Path, extra_env: Mapping[str, str] | None = None) -> Check:
    """W3 — ``--self-check`` (60 §7) con la home finta: moduli, dati, Qt, certificati, IERS, NAIF, keyring."""
    with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as out:
        report_file = Path(out) / "self-check.json"
        env = {**clean_environment(Path(home)), "QT_QPA_PLATFORM": "offscreen", **(extra_env or {})}
        result = run([executable, "--self-check", "--report-file", report_file], cwd=executable.parent, env=env,
                     timeout=600, check=False)
        payload = _json_payload(result, report_file)
    if payload is None:
        return Check("W3_self_check", "failed", {"exit": result.returncode, "stdout": result.stdout[-2000:],
                                                 "stderr": result.stderr[-2000:]})
    bad = [c for c in payload["checks"] if c["status"] != "ok"]
    ok = result.returncode == 0 and payload.get("bundled") and not bad
    return Check("W3_self_check", "ok" if ok else "failed", bad or f"{len(payload['checks'])} voci ok")


def check_smoke_profile(executable: Path, extra_env: Mapping[str, str] | None = None) -> Check:
    """W4 — prova di fumo della finestra Profili dentro il pacchetto (come V10 del .dmg, D62-2): profilo di 51 Peg
    con le risposte registrate, Qt ``offscreen``, senza rete (proxy verso una porta chiusa)."""
    with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as out:
        report_file = Path(out) / "smoke.json"
        closed = "http://127.0.0.1:9"
        env = {**clean_environment(Path(home)), "QT_QPA_PLATFORM": "offscreen", "HTTP_PROXY": closed,
               "HTTPS_PROXY": closed, "http_proxy": closed, "https_proxy": closed,
               "NO_PROXY": "127.0.0.1,localhost", "no_proxy": "127.0.0.1,localhost", **(extra_env or {})}
        result = run([executable, "--smoke-profile", SMOKE_DATA, "--report-file", report_file],
                     cwd=executable.parent, env=env, timeout=900, check=False)
        payload = _json_payload(result, report_file)
    if payload is None:
        return Check("W4_smoke_profile", "failed", {"exit": result.returncode, "stdout": result.stdout[-2000:],
                                                    "stderr": result.stderr[-3000:]})
    failed = [c for c in payload.get("checks", []) if not c.get("ok")]
    ok = result.returncode == 0 and payload.get("ok") and not failed
    return Check("W4_smoke_profile", "ok" if ok else "failed",
                 f"{len(payload['checks'])} voci ok" if ok else {"failed": failed, "errors": payload.get("errors")})


def hands_files(folder: Path) -> list[str]:
    """File e cartelle del pacchetto con un nome del controllo con le mani (D65-12)."""
    return sorted(str(p.relative_to(folder)) for p in folder.rglob("*")
                  if any(marker in p.name.lower() for marker in HANDS_FILE_MARKERS))


def hands_modules(names) -> list[str]:
    """Moduli Python del controllo con le mani (``mediapipe``, ``cv2``, ``astrotwo.ui.hand_control``) tra ``names``."""
    return sorted(n for n in names if any(n == p or n.startswith(p + ".") for p in HANDS_MODULE_PREFIXES))


def archived_modules(executable: Path) -> list[str]:
    """Nomi dei moduli nell'archivio PYZ dell'eseguibile di PyInstaller (``onedir``: archivio in coda all'eseguibile)."""
    from PyInstaller.archive.readers import CArchiveReader

    carchive = CArchiveReader(str(executable))
    names = []
    for entry in carchive.toc:
        if entry.endswith(".pyz"):
            names += list(carchive.open_embedded_archive(entry).toc)
    if not names:
        raise BuildError(f"nessun archivio PYZ letto in {executable}")
    return names


def check_no_hands(folder: Path, executable: Path) -> Check:
    """W5 — nessuna traccia del controllo con le mani (D65-12): né file (``mediapipe``, OpenCV, ``hand_control``,
    ``hand_landmarker.task``) né moduli nell'archivio Python dell'eseguibile."""
    try:
        modules = hands_modules(archived_modules(executable))
    except Exception as exc:  # noqa: BLE001 - archivio illeggibile = controllo fallito, mai «ok» per difetto
        return Check("W5_no_hands", "failed", f"archivio dell'eseguibile non letto: {type(exc).__name__}: {exc}")
    found = hands_files(folder) + [f"modulo {m}" for m in modules]
    return Check("W5_no_hands", "failed" if found else "ok", found or "nessun file né modulo del controllo con le mani")


# --------------------------------------------------------------------------
# Inventario delle librerie native e loro licenze (D65-7 completata, sprint W3; controllo W6)
# --------------------------------------------------------------------------

#: Titolo della sezione aggiunta a THIRD_PARTY_LICENSES del pacchetto dopo PyInstaller: ogni libreria nativa del
#: pacchetto con la sua origine; W6 la confronta con i file veri del pacchetto scompattato.
NATIVE_SECTION = "Librerie native del pacchetto (inventario della costruzione)"
#: Cartelle delle librerie di sistema di Ubuntu (usrmerge: /lib → /usr/lib), nell'ordine di ricerca.
LINUX_LIBRARY_DIRS = ("/usr/lib/x86_64-linux-gnu", "/lib/x86_64-linux-gnu", "/usr/lib", "/lib")
#: DLL di Microsoft (runtime di Visual C++ e Universal CRT): componente «Runtime di Microsoft» del file delle licenze.
MICROSOFT_RUNTIME = ("vcruntime140", "msvcp140", "concrt140")


def is_native(path: Path, system: str) -> bool:
    name = path.name.lower()
    if system == "Windows":
        return name.endswith((".dll", ".pyd"))
    return name.endswith(".so") or ".so." in name


def native_files(folder: Path, system: str) -> list[str]:
    """Librerie native del pacchetto (file veri, non collegamenti simbolici), come percorsi POSIX relativi a ``folder``."""
    return sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*")
                  if p.is_file() and not p.is_symlink() and is_native(p, system))


def _wheel_files() -> tuple[dict[str, str], dict[str, set[str]]]:
    """(percorso nel site-packages → pacchetto, nome del file → pacchetti) per tutte le distribuzioni installate."""
    import importlib.metadata as md

    by_path, by_name = {}, {}
    for distribution in md.distributions():
        name = distribution.metadata["Name"]
        for file in distribution.files or []:
            text = str(file).replace("\\", "/")
            by_path[text] = name
            by_name.setdefault(text.rsplit("/", 1)[-1], set()).add(name)
    return by_path, by_name


def _python_files() -> set[str]:
    """Nomi dei file del Python di base (python-build-standalone): DLL, estensioni, ``libpython``."""
    base = Path(sys.base_prefix)
    return {p.name for p in base.rglob("*") if p.is_file() and not p.is_symlink()}


def _dpkg(path: str) -> dict | None:
    """Pacchetto di Ubuntu che contiene ``path``: nome, versione, sorgente e file ``copyright``; ``None`` se nessuno."""
    found = run(["dpkg", "-S", path], check=False)
    if found.returncode != 0:
        return None
    package = found.stdout.split(":", 1)[0].strip()
    query = run(["dpkg-query", "-W", "-f", "${Package}\t${Version}\t${source:Package}\t${source:Version}",
                 package], check=False)
    if query.returncode != 0:
        return None
    name, version, source, source_version = query.stdout.split("\t")
    copyright_file = Path("/usr/share/doc") / name.split(":")[0] / "copyright"
    if not copyright_file.is_file():
        return None
    return {"package": name, "version": version, "source": source, "source_version": source_version,
            "copyright": copyright_file.read_text(encoding="utf-8", errors="replace")}


def classify_native(relative: str, system: str, runtime: set[str], wheel_by_path: dict[str, str],
                    wheel_by_name: dict[str, set[str]], python_names: set[str], dpkg=_dpkg) -> dict:
    """Origine di una libreria del pacchetto: ``wheel`` (con il pacchetto Python), ``python``, ``microsoft``,
    ``mesa`` (Mesa per Windows, D65-13), ``system`` (Ubuntu, con il pacchetto e il ``copyright``) oppure ``unknown``
    (W6 fallisce)."""
    inner = relative.split("/", 1)[1] if relative.startswith("_internal/") else relative
    name = inner.rsplit("/", 1)[-1]
    if system == "Windows" and name.lower().startswith(MICROSOFT_RUNTIME):
        return {"file": relative, "origin": "microsoft"}
    if system == "Windows" and inner in {n for n, _ in MESA_FILES.values()}:
        return {"file": relative, "origin": "mesa"}
    owner = wheel_by_path.get(inner)
    owners = {owner} if owner else wheel_by_name.get(name, set())
    if len(owners) == 1:
        owner = next(iter(owners))
        from packaging.utils import canonicalize_name

        if canonicalize_name(owner) in runtime:
            return {"file": relative, "origin": "wheel", "package": owner}
        return {"file": relative, "origin": "unknown", "reason": f"pacchetto {owner} fuori dalle dipendenze"}
    if name in python_names:
        return {"file": relative, "origin": "python"}
    if system == "Linux":
        for folder in LINUX_LIBRARY_DIRS:
            if Path(folder, name).exists():
                info = dpkg(f"{folder}/{name}")
                if info is not None:
                    return {"file": relative, "origin": "system", **info}
    return {"file": relative, "origin": "unknown", "reason": "origine non trovata"}


def native_inventory(folder: Path, system: str) -> list[dict]:
    """Inventario delle librerie native del pacchetto costruito (cartella onedir di PyInstaller)."""
    from packaging.utils import canonicalize_name

    runtime = {canonicalize_name(n) for n in build_app_distributions()}
    by_path, by_name = _wheel_files()
    python_names = _python_files()
    return [classify_native(r, system, runtime, by_path, by_name, python_names) for r in native_files(folder, system)]


def native_section(inventory: list[dict]) -> str:
    """Sezione di THIRD_PARTY_LICENSES con l'inventario; per le librerie di Ubuntu il file ``copyright`` integrale."""
    origin_text = {"wheel": "ruota Python {package} (licenza nella voce del pacchetto, sopra)",
                   "python": "Python (voce «Python (CPython, python-build-standalone)», sopra)",
                   "microsoft": "runtime di Microsoft (voce «Runtime di Microsoft Visual C++», sopra)",
                   "mesa": "Mesa per Windows di mesa-dist-win (voce «Mesa llvmpipe per Windows», sopra)",
                   "system": "Ubuntu 22.04: pacchetto {package} {version} (sorgente {source} {source_version}, sotto)"}
    lines = ["", "", NATIVE_SECTION, "=" * len(NATIVE_SECTION), "",
             f"{len(inventory)} file. Ognuno con la sua origine; le librerie di sistema di Ubuntu sono incluse senza "
             "modifiche, come file separati sostituibili, con il file copyright del loro pacchetto e la versione "
             "esatta del sorgente (https://launchpad.net/ubuntu/+source/<sorgente>/<versione>).", ""]
    lines += [f"{item['file']}  {origin_text[item['origin']].format(**item)}" for item in inventory]
    packages: dict[str, dict] = {}
    for item in inventory:
        if item["origin"] == "system":
            packages.setdefault(item["package"], {**item, "files": []})["files"].append(item["file"])
    for name in sorted(packages):
        item = packages[name]
        lines += ["", "-" * 78, f"{name} {item['version']} (Ubuntu 22.04)", "-" * 78,
                  f"Sorgente: {item['source']} {item['source_version']}, "
                  f"https://launchpad.net/ubuntu/+source/{item['source']}/{item['source_version']}",
                  "File: " + ", ".join(item["files"]), "", item["copyright"].rstrip()]
    return "\n".join(lines) + "\n"


def add_native_licenses(folder: Path, system: str) -> list[dict]:
    """Aggiunge l'inventario a ``_internal/licenses/THIRD_PARTY_LICENSES``; ``BuildError`` se una libreria non ha
    un'origine nota (D65-7: il file delle licenze non può essere incompleto)."""
    inventory = native_inventory(folder, system)
    unknown = [item for item in inventory if item["origin"] == "unknown"]
    if unknown:
        raise BuildError("librerie native senza origine né licenza nota: " + json.dumps(unknown, ensure_ascii=False))
    target = folder / "_internal" / "licenses" / "THIRD_PARTY_LICENSES"
    text = target.read_text(encoding="utf-8")
    target.write_bytes((text.rstrip("\n") + "\n" + native_section(inventory)).encode("utf-8"))
    return inventory


def listed_natives(licenses_text: str) -> set[str]:
    """Percorsi dell'inventario scritto in THIRD_PARTY_LICENSES (righe ``<percorso>  <origine>`` della sezione)."""
    if NATIVE_SECTION not in licenses_text:
        return set()
    body = licenses_text.split(NATIVE_SECTION, 1)[1].split("\n" + "-" * 78, 1)[0]
    return {line.split("  ", 1)[0] for line in body.splitlines() if "  " in line and not line.startswith(" ")}


def check_native_licenses(folder: Path, system: str) -> Check:
    """W6 — ogni libreria nativa del pacchetto scompattato è nell'inventario di THIRD_PARTY_LICENSES, e viceversa."""
    path = folder / "_internal" / "licenses" / "THIRD_PARTY_LICENSES"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    actual, listed = set(native_files(folder, system)), listed_natives(text)
    missing, extra = sorted(actual - listed), sorted(listed - actual)
    ok = bool(actual) and not missing and not extra
    return Check("W6_native_licenses", "ok" if ok else "failed",
                 f"{len(actual)} librerie con licenza" if ok else {"senza voce": missing, "voce senza file": extra})


def extract_appimage(appimage: Path, into: Path) -> Path:
    """Contenuto dell'AppImage (``--appimage-extract``, senza FUSE): restituisce la cartella onedir dentro l'AppDir."""
    run([appimage, "--appimage-extract"], cwd=into, env={**os.environ, "APPIMAGE_EXTRACT_AND_RUN": "1"}, timeout=600)
    return into / "squashfs-root" / "usr" / "lib" / "astrotwo"


def extract(package: Path, into: Path) -> Path:
    """Scompatta ``.zip`` o ``.tar.gz`` come farebbe l'utente; restituisce la cartella ``AstroTwo``."""
    if package.suffix == ".zip":
        with zipfile.ZipFile(package) as archive:
            archive.extractall(into)
    else:
        with tarfile.open(package) as archive:
            archive.extractall(into, filter="tar")
    return into / APP_NAME


def check_package(package: Path, system: str) -> list[Check]:
    """W1–W7 sul pacchetto scompattato in una cartella nuova (non sulla cartella di PyInstaller)."""
    with tempfile.TemporaryDirectory(prefix="astrotwo-package-") as tmp:
        folder = extract(package, Path(tmp))
        executable = folder / (f"{APP_NAME}.exe" if system == "Windows" else APP_NAME)
        checks = [check_contents(folder, system), check_opengl32sw(folder, system), check_no_hands(folder, executable),
                  check_native_licenses(folder, system), check_self(executable), check_smoke_profile(executable),
                  check_gl_probe(executable, folder, system)]
    for check in checks:
        check.name = f"{check.name} ({package.name})"
    return checks


def check_appimage(appimage: Path) -> list[Check]:
    """W5 sul contenuto estratto, W3 e W4 lanciando l'AppImage stessa (``APPIMAGE_EXTRACT_AND_RUN``: niente FUSE)."""
    with tempfile.TemporaryDirectory(prefix="astrotwo-appimage-") as tmp:
        folder = extract_appimage(appimage, Path(tmp))
        checks = [check_no_hands(folder, folder / APP_NAME), check_native_licenses(folder, "Linux")]
    for function in (check_self, check_smoke_profile):
        checks.append(function(appimage, {"APPIMAGE_EXTRACT_AND_RUN": "1"}))
    for check in checks:
        check.name = f"{check.name} ({appimage.name})"
    return checks


# --------------------------------------------------------------------------
# Costruzione
# --------------------------------------------------------------------------


def write_report(report: Report, tag: str) -> Path:
    path = DIST / f"build-report-{tag}.json"
    data = asdict(report)
    path.write_bytes((json.dumps(data, indent=2, ensure_ascii=False, default=str) + "\n").encode("utf-8"))
    return path


def build(args: argparse.Namespace) -> int:
    system, tag = current_system()
    report = Report()
    DIST.mkdir(exist_ok=True)
    BUILD.mkdir(parents=True, exist_ok=True)
    if not args.skip_tests:
        result = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=ROOT,
                                stdin=subprocess.DEVNULL)
        if result.returncode != 0:
            raise BuildError("test di default falliti: nessun pacchetto")
    info = build_info(system, args.skip_tests)
    report.info = info
    stage = stage_files(info, system)
    icon = make_icon(system)
    entry = BUILD / "launch.py"
    entry.write_bytes(b"import sys\n\nfrom astrotwo.app_bundle import main\n\nsys.exit(main())\n")
    spec = BUILD / f"{APP_NAME}-{tag}.spec"
    mesa = stage_mesa(args.mesa_dir, system)
    spec.write_bytes(spec_text(entry=entry, stage=stage, icon=icon, system=system, mesa=mesa).encode("utf-8"))
    folder = run_pyinstaller(spec)
    report.steps.append({"pyinstaller": str(folder.relative_to(ROOT))})
    inventory = add_native_licenses(folder, system)
    report.steps.append({"native_libraries": {origin: sum(1 for i in inventory if i["origin"] == origin)
                                              for origin in sorted({i["origin"] for i in inventory})}})
    packages = []
    if system == "Windows":
        packages.append(make_zip(folder, DIST / package_name(info["version"], tag, ".zip")))
    else:
        packages.append(make_tar(folder, DIST / package_name(info["version"], tag, ".tar.gz")))
        if args.appimagetool is not None:
            appdir = make_appdir(folder, icon)
            packages.append(make_appimage(appdir, DIST / package_name(info["version"], tag, ".AppImage"),
                                          args.appimagetool, args.appimage_runtime))
    for package in packages:
        if package.suffix == ".AppImage":
            report.checks += check_appimage(package)
        else:
            report.checks += check_package(package, system)
        report.packages.append({"file": package.name, "bytes": package.stat().st_size, "sha256": sha256(package),
                                "sha256_file": write_sha256(package).name})
    failed = [c for c in report.checks if c.status != "ok"]
    report.status = "ok" if not failed else "failed: " + ", ".join(c.name for c in failed)
    write_report(report, tag)
    for check in report.checks:
        print(f"{check.status.upper():6} {check.name}: {json.dumps(check.detail, ensure_ascii=False, default=str)[:3000]}")
    for package in report.packages:
        print(f"PACCHETTO {package['file']} {package['bytes']} byte SHA-256 {package['sha256']}")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--skip-tests", action="store_true", help="salta i test (già eseguiti dal workflow)")
    parser.add_argument("--appimagetool", type=Path, metavar="PERCORSO",
                        help="appimagetool per l'AppImage (solo Linux; senza, solo il .tar.gz)")
    parser.add_argument("--appimage-runtime", type=Path, metavar="PERCORSO",
                        help="runtime statico dell'AppImage (type2-runtime) fissato dal workflow")
    parser.add_argument("--mesa-dir", type=Path, metavar="CARTELLA",
                        help="solo Windows: cartella x64 di mesa-dist-win estratta dal workflow (D65-13)")
    args = parser.parse_args(argv)
    try:
        return build(args)
    except BuildError as exc:
        print(f"BUILD_FAILED {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
