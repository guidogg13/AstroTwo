# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Guido Ratti
"""Script dei pacchetti di Windows e Linux (``scripts/build_windows_linux.py``, ``mdfiles/65-windows-linux.md`` §3.9).

I pacchetti si costruiscono solo sui runner del workflow manuale: qui si provano, senza PyInstaller, le parti che non
dipendono dal sistema (scelta dei plugin, nomi, zip e tar, AppDir, impronte, ambiente dei controlli, specifica).
"""

from __future__ import annotations

import importlib.util
import platform
import sys
import tarfile
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("build_windows_linux", ROOT / "scripts" / "build_windows_linux.py")
bwl = importlib.util.module_from_spec(_spec)
sys.modules["build_windows_linux"] = bwl
_spec.loader.exec_module(bwl)


def test_only_windows_and_linux_x86_64(monkeypatch):
    for system, machine in (("Darwin", "arm64"), ("Windows", "ARM64"), ("Linux", "aarch64"), ("FreeBSD", "amd64")):
        monkeypatch.setattr(platform, "system", lambda s=system: s)
        monkeypatch.setattr(platform, "machine", lambda m=machine: m)
        with pytest.raises(bwl.BuildError):
            bwl.current_system()
    monkeypatch.setattr(platform, "system", lambda: "Windows")
    monkeypatch.setattr(platform, "machine", lambda: "AMD64")
    assert bwl.current_system() == ("Windows", "windows")
    monkeypatch.setattr(platform, "system", lambda: "Linux")
    monkeypatch.setattr(platform, "machine", lambda: "x86_64")
    assert bwl.current_system() == ("Linux", "linux")


def test_keep_entry_per_system():
    keep = bwl.keep_entry
    assert keep("PySide6/plugins/platforms/qwindows.dll", "Windows")
    assert keep("PySide6\\plugins\\platforms\\qoffscreen.dll", "Windows")
    assert not keep("PySide6/plugins/platforms/qminimal.dll", "Windows")
    assert not keep("PySide6/plugins/sqldrivers/qsqlite.dll", "Windows")
    assert keep("PySide6/Qt/plugins/platforms/libqxcb.so", "Linux")
    assert keep("PySide6/Qt/plugins/xcbglintegrations/libqxcb-glx-integration.so", "Linux")
    assert not keep("PySide6/Qt/plugins/platforms/libqvnc.so", "Linux")
    assert keep("PySide6/translations/qtbase_it.qm", "Windows") and not keep("PySide6/translations/qtbase_de.qm",
                                                                             "Windows")
    assert not keep("PySide6/Qt/qml/QtQuick/qmldir", "Linux")
    assert keep("astropy/units/core.py", "Linux") and keep("PySide6/opengl32sw.dll", "Windows")


def test_needed_plugins_are_kept():
    """Ogni plugin che l'autocontrollo vuole (P8) passa il filtro della costruzione."""
    from astrotwo.app_bundle import QT_PLUGINS_NEEDED

    for system, key, prefix in (("Windows", "win32", "PySide6/plugins/"), ("Linux", "linux", "PySide6/Qt/plugins/")):
        for name in QT_PLUGINS_NEEDED[key]:
            assert bwl.keep_entry(prefix + name, system), name


def test_package_names_and_sha256_file(tmp_path):
    assert bwl.package_name("1.1.0", "windows", ".zip") == "AstroTwo-1.1.0-windows-x86_64.zip"
    assert bwl.package_name("1.1.0", "linux", ".AppImage") == "AstroTwo-1.1.0-linux-x86_64.AppImage"
    package = tmp_path / "AstroTwo-1.1.0-linux-x86_64.tar.gz"
    package.write_bytes(b"abc")
    written = bwl.write_sha256(package)
    assert written.name == package.name + ".sha256"
    assert written.read_bytes() == (b"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad  "
                                    b"AstroTwo-1.1.0-linux-x86_64.tar.gz\n")


def _fake_onedir(tmp_path: Path) -> Path:
    folder = tmp_path / "AstroTwo"
    (folder / "_internal" / "licenses").mkdir(parents=True)
    executable = folder / "AstroTwo"
    executable.write_bytes(b"#!/bin/sh\n")
    executable.chmod(0o755)
    (folder / "_internal" / "licenses" / "LICENSE").write_bytes(b"GPL\n")
    return folder


def test_zip_and_tar_contain_the_folder(tmp_path):
    folder = _fake_onedir(tmp_path)
    archive = bwl.make_zip(folder, tmp_path / "p.zip")
    with zipfile.ZipFile(archive) as z:
        assert sorted(z.namelist()) == ["AstroTwo/AstroTwo", "AstroTwo/_internal/licenses/LICENSE"]
    tar = bwl.make_tar(folder, tmp_path / "p.tar.gz")
    out = tmp_path / "estratto"
    extracted = bwl.extract(tar, out)
    assert extracted == out / "AstroTwo" and (extracted / "_internal" / "licenses" / "LICENSE").read_bytes() == b"GPL\n"
    if sys.platform != "win32":
        assert (extracted / "AstroTwo").stat().st_mode & 0o111  # eseguibile anche dopo il tar
    with tarfile.open(tar) as t:
        assert all(name == "AstroTwo" or name.startswith("AstroTwo/") for name in t.getnames())


def test_appdir_layout(tmp_path, monkeypatch):
    monkeypatch.setattr(bwl, "BUILD", tmp_path / "build")
    folder = _fake_onedir(tmp_path)
    icon = tmp_path / "icon.png"
    icon.write_bytes(b"\x89PNG")
    appdir = bwl.make_appdir(folder, icon)
    assert (appdir / "usr" / "lib" / "astrotwo" / "AstroTwo").is_file()
    assert (appdir / "AppRun").read_bytes().startswith(b"#!/bin/sh\n")
    desktop = (appdir / "astrotwo.desktop").read_text(encoding="utf-8")
    assert "Exec=AstroTwo" in desktop and "Icon=astrotwo" in desktop and "Categories=Science;Astronomy;" in desktop
    assert (appdir / "astrotwo.png").is_file() and (appdir / ".DirIcon").is_file()
    if sys.platform != "win32":
        assert (appdir / "AppRun").stat().st_mode & 0o111


def test_clean_environment_has_no_uv_and_a_fake_home(tmp_path):
    env = bwl.clean_environment(tmp_path)
    assert ".venv" not in env["PATH"] and "uv" not in env["PATH"].lower().split("/")
    assert env.get("HOME") == str(tmp_path)


def test_spec_text_per_system(tmp_path):
    stage = tmp_path / "stage"
    text = bwl.spec_text(entry=tmp_path / "launch.py", stage=stage, icon=None, system="Linux")
    compile(text, "spec", "exec")
    assert "keyring.backends.SecretService" in text and "keyring.backends.macOS" not in text
    assert "BUNDLE(" not in text and "COLLECT(" in text and "'tkinter'" in text
    text = bwl.spec_text(entry=tmp_path / "launch.py", stage=stage, icon=tmp_path / "a.ico", system="Windows",
                         mesa=[("C:/b/mesa/opengl32sw.dll", "."), ("C:/b/mesa/libgallium_wgl.dll", ".")])
    assert "keyring.backends.Windows" in text and "a.ico" in text
    assert "('C:/b/mesa/opengl32sw.dll', '.')" in text and "without_wheel_opengl32sw" in text
    compile(text, "spec", "exec")


def test_report_file_option(qapp, tmp_path, monkeypatch, capsys):
    """``--report-file`` dell'avvio dell'app: il rapporto va nel file (l'eseguibile di Windows senza console)."""
    from astrotwo import app_bundle

    monkeypatch.setattr(app_bundle, "self_check", lambda keychain=False: {"ok": True, "checks": []})
    target = tmp_path / "r.json"
    assert app_bundle.main(["--self-check", "--report-file", str(target)]) == 0
    assert target.read_text(encoding="utf-8").startswith("{") and capsys.readouterr().out == ""
    assert app_bundle.main(["--self-check", "--report-file"]) == 2


def _workflow(name: str) -> dict:
    yaml = pytest.importorskip("yaml")
    data = yaml.safe_load((ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8"))
    data["on"] = data.pop(True, data.get("on"))  # YAML 1.1 legge «on» come vero
    return data


def test_build_workflow_manual_only_without_release():
    """Workflow dei pacchetti: solo a mano, sola lettura, x86_64 su windows-latest e ubuntu-22.04, strumenti
    dell'AppImage fissati per impronta, nessuna release, tag o push (65 §3.9)."""
    data = _workflow("build-windows-linux.yml")
    assert list(data["on"]) == ["workflow_dispatch"] and data["permissions"] == {"contents": "read"}
    assert data["jobs"]["windows"]["runs-on"] == "windows-latest"
    assert data["jobs"]["linux"]["runs-on"] == "ubuntu-22.04"
    env = data["jobs"]["linux"]["env"]
    for key in ("APPIMAGETOOL_SHA256", "APPIMAGE_RUNTIME_SHA256"):
        assert len(env[key]) == 64 and int(env[key], 16) >= 0
    text = (ROOT / ".github" / "workflows" / "build-windows-linux.yml").read_text(encoding="utf-8")
    for forbidden in ("gh release", "action-gh-release", "git tag", "git push", "secrets."):
        assert forbidden not in text
    steps = [s for job in data["jobs"].values() for s in job["steps"]]
    assert any("scripts/build_windows_linux.py" in s.get("run", "") for s in steps)
    assert sum(s.get("uses", "").startswith("actions/upload-artifact") for s in steps) == 2


def test_build_workflow_pins_mesa_for_windows():
    """D65-13 (sprint W4a): Mesa di mesa-dist-win fissato per versione, URL e SHA-256 nel job Windows; lo script le
    riceve con ``--mesa-dir`` e controlla anche le impronte delle due DLL."""
    data = _workflow("build-windows-linux.yml")
    env = data["jobs"]["windows"]["env"]
    assert env["MESA_URL"] == ("https://github.com/pal1000/mesa-dist-win/releases/download/26.3.1/"
                               "mesa3d-26.3.1-release-msvc.7z")
    assert env["MESA_SHA256"] == "64e84cf13d67dd354640bf443ed0445e6a83afd06a5729f0750b3744d633b3f1"
    runs = " ".join(s.get("run", "") for s in data["jobs"]["windows"]["steps"])
    assert "sha256sum -c" in runs and "--mesa-dir" in runs and "x64/opengl32.dll" in runs
    assert bwl.MESA_VERSION == "26.3.1" and set(bwl.MESA_FILES) == {"opengl32.dll", "libgallium_wgl.dll"}


def test_stage_mesa_checks_files_and_digests(tmp_path, monkeypatch):
    monkeypatch.setattr(bwl, "BUILD", tmp_path / "build")
    assert bwl.stage_mesa(None, "Linux") == []
    with pytest.raises(bwl.BuildError, match="--mesa-dir"):
        bwl.stage_mesa(None, "Windows")
    mesa = tmp_path / "x64"
    mesa.mkdir()
    with pytest.raises(bwl.BuildError, match="manca"):
        bwl.stage_mesa(mesa, "Windows")
    for name in bwl.MESA_FILES:
        (mesa / name).write_bytes(b"non Mesa")
    with pytest.raises(bwl.BuildError, match="impronta"):
        bwl.stage_mesa(mesa, "Windows")
    monkeypatch.setattr(bwl, "MESA_FILES", {name: (target, bwl.sha256(mesa / name))
                                            for name, (target, _) in bwl.MESA_FILES.items()})
    entries = bwl.stage_mesa(mesa, "Windows")
    assert sorted(Path(src).name for src, dest in entries) == ["libgallium_wgl.dll", "opengl32sw.dll"]
    assert {dest for _, dest in entries} == {"."}


def test_wheel_opengl32sw_removed():
    binaries = [("PySide6/opengl32sw.dll", "C:/wheel/opengl32sw.dll", "BINARY"),
                ("PySide6\\opengl32sw.dll", "C:/wheel/opengl32sw.dll", "BINARY"),
                ("opengl32sw.dll", "C:/b/mesa/opengl32sw.dll", "BINARY"),
                ("PySide6/Qt6Core.dll", "C:/wheel/Qt6Core.dll", "BINARY")]
    assert [e[0] for e in bwl.without_wheel_opengl32sw(binaries)] == ["opengl32sw.dll", "PySide6/Qt6Core.dll"]


def test_w2_mesa_files(tmp_path, monkeypatch):
    folder = tmp_path / "AstroTwo"
    internal = folder / "_internal"
    internal.mkdir(parents=True)
    assert bwl.check_opengl32sw(folder, "Linux").status == "ok"
    assert bwl.check_opengl32sw(folder, "Windows").status == "failed"
    (internal / "opengl32sw.dll").write_bytes(b"stub")
    (internal / "libgallium_wgl.dll").write_bytes(b"x" + bwl.MESA_MARKER + b"y")
    monkeypatch.setattr(bwl, "MESA_FILES", {"opengl32.dll": ("opengl32sw.dll", bwl.sha256(internal / "opengl32sw.dll")),
                                            "libgallium_wgl.dll": ("libgallium_wgl.dll",
                                                                   bwl.sha256(internal / "libgallium_wgl.dll"))})
    assert bwl.check_opengl32sw(folder, "Windows").status == "ok"
    (internal / "PySide6").mkdir()
    (internal / "PySide6" / "opengl32sw.dll").write_bytes(b"vecchia")  # quella della ruota non deve restare
    assert bwl.check_opengl32sw(folder, "Windows").status == "failed"


def test_w7_gl_probe_report(tmp_path):
    folder = tmp_path / "AstroTwo"
    inside = {"opengl32sw.dll": str(folder / "_internal" / "opengl32sw.dll"),
              "libgallium_wgl.dll": str(folder / "_internal" / "libgallium_wgl.dll")}
    good = {"ok": True, "version": "4.5", "profile": "core", "renderer": "llvmpipe (LLVM 23.1.6, 256 bits)",
            "modules": inside}
    assert bwl.gl_probe_check(0, good, folder).status == "ok"
    assert bwl.gl_probe_check(1, {**good, "ok": False, "version": "3.3"}, folder).status == "failed"
    outside = {**inside, "libgallium_wgl.dll": r"C:\Windows\System32\libgallium_wgl.dll"}
    assert bwl.gl_probe_check(0, {**good, "modules": outside}, folder).status == "failed"
    assert bwl.gl_probe_check(0, {**good, "modules": {}}, folder).status == "failed"
    assert bwl.gl_probe_check(0, None, folder, "niente rapporto").status == "failed"
    assert bwl.check_gl_probe(folder / "AstroTwo", folder, "Linux").status == "ok"  # non applicabile


def test_gl_probe_option(qapp, tmp_path, monkeypatch):
    """``--gl-probe`` dell'avvio (D65-13): rapporto JSON nel file e uscita 0 solo se ``ok``."""
    import json

    from astrotwo import app_bundle

    monkeypatch.setattr(app_bundle, "gl_probe", lambda: {"ok": False, "version": "2.1"})
    target = tmp_path / "gl.json"
    assert app_bundle.main(["--gl-probe", "--report-file", str(target)]) == 1
    assert json.loads(target.read_text(encoding="utf-8"))["version"] == "2.1"
    monkeypatch.setattr(app_bundle, "gl_probe", lambda: {"ok": True})
    assert app_bundle.main(["--gl-probe"]) == 0


def test_tests_workflow_compares_fingerprints():
    """Workflow dei test: impronte di ogni sistema come artefatto e job che le confronta (D65-10)."""
    data = _workflow("tests.yml")
    job = data["jobs"]["fingerprints"]
    assert job["needs"] == "tests" and job["if"] == "always()"
    assert any("--compare" in s.get("run", "") for s in job["steps"])
    steps = data["jobs"]["tests"]["steps"]
    assert any("export_fingerprints.py --output" in s.get("run", "") for s in steps)


# D65-12 (sprint W3): il controllo con le mani è solo macOS, mai nei pacchetti di Windows e Linux.


def test_w5_no_hands_files_and_modules(tmp_path, monkeypatch):
    """W5: un pacchetto con file o moduli del controllo con le mani fallisce; uno pulito passa."""
    folder = tmp_path / "AstroTwo"
    (folder / "_internal" / "astropy").mkdir(parents=True)
    (folder / "_internal" / "astropy" / "units.py").write_text("x = 1\n", encoding="utf-8")
    executable = folder / "AstroTwo"
    executable.write_bytes(b"exe")
    clean = ["astrotwo", "astrotwo.ui.main_window", "astrotwo.ui.hand_icons_unrelated_name", "cv", "numpy"]
    monkeypatch.setattr(bwl, "archived_modules", lambda exe: clean)
    assert bwl.check_no_hands(folder, executable).status == "ok"
    for module in ("mediapipe", "mediapipe.tasks.python", "cv2", "cv2.data", "astrotwo.ui.hand_control"):
        monkeypatch.setattr(bwl, "archived_modules", lambda exe, m=module: [*clean, m])
        check = bwl.check_no_hands(folder, executable)
        assert check.status == "failed" and check.detail == [f"modulo {module}"]
    monkeypatch.setattr(bwl, "archived_modules", lambda exe: clean)
    for relative in ("_internal/mediapipe/__init__.py", "_internal/opencv_python.libs/libavcodec.so",
                     "_internal/cv2/cv2.abi3.so", "_internal/astrotwo/ui/hand_landmarker.task",
                     "_internal/astrotwo/ui/hand_control.pyc"):
        path = folder / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"x")
        check = bwl.check_no_hands(folder, executable)
        assert check.status == "failed" and any(relative.split("/")[-1] in item or relative.split("/")[1] in item
                                                for item in check.detail), (relative, check.detail)
        path.unlink()
        if path.parent != folder / "_internal" and not any(path.parent.iterdir()):
            path.parent.rmdir()
    assert bwl.check_no_hands(folder, executable).status == "ok"


def test_w5_unreadable_archive_fails(tmp_path):
    """Un eseguibile di cui non si legge l'archivio Python non passa W5 «per difetto»."""
    folder = tmp_path / "AstroTwo"
    folder.mkdir()
    (folder / "AstroTwo").write_bytes(b"non un eseguibile di PyInstaller")
    check = bwl.check_no_hands(folder, folder / "AstroTwo")
    assert check.status == "failed" and "archivio" in check.detail


def test_spec_excludes_hands_and_workflows_install_no_extra(tmp_path):
    """PyInstaller esclude mediapipe, cv2 e hand_control anche se installati; i workflow non installano extra
    (l'extra «hands» del branch gesti-mani non entra mai nei pacchetti)."""
    for system in ("Windows", "Linux"):
        text = bwl.spec_text(entry=tmp_path / "launch.py", stage=tmp_path / "stage", icon=None, system=system)
        for module in ("'mediapipe'", "'cv2'", "'astrotwo.ui.hand_control'"):
            assert module in text.split("    excludes=", 1)[1].split("\n", 1)[0]
    for name in ("build-windows-linux.yml", "tests.yml"):
        text = (ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8")
        assert "uv sync --locked" in text
        for forbidden in ("--extra", "--all-extras", "hands"):
            assert forbidden not in text, (name, forbidden)


# D65-7 completata (sprint W3): inventario delle librerie native e controllo W6.


def test_classify_native_libraries():
    runtime = {"numpy", "pyside6-essentials"}
    by_path = {"numpy.libs/libscipy_openblas.so": "numpy", "PySide6/Qt6Core.dll": "PySide6_Essentials",
               "mediapipe/libmp.so": "mediapipe"}
    by_name = {"libscipy_openblas.so": {"numpy"}, "Qt6Core.dll": {"PySide6_Essentials"}}
    python = {"libpython3.12.so.1.0", "_ssl.pyd", "VCRUNTIME140.dll"}
    ubuntu = {"package": "libgtk-3-0", "version": "3.24.33-1ubuntu2.2", "source": "gtk+3.0",
              "source_version": "3.24.33-1ubuntu2.2", "copyright": "Copyright GTK"}

    def classify(relative, system, dpkg=lambda path: None):
        return bwl.classify_native(relative, system, runtime, by_path, by_name, python, dpkg=dpkg)

    assert classify("_internal/numpy.libs/libscipy_openblas.so", "Linux")["origin"] == "wheel"
    assert classify("_internal/PySide6/Qt6Core.dll", "Windows")["package"] == "PySide6_Essentials"
    assert classify("_internal/libpython3.12.so.1.0", "Linux")["origin"] == "python"
    assert classify("_internal/VCRUNTIME140.dll", "Windows")["origin"] == "microsoft"  # anche se è nel Python
    assert classify("_internal/opengl32sw.dll", "Windows")["origin"] == "mesa"  # D65-13
    assert classify("_internal/libgallium_wgl.dll", "Windows")["origin"] == "mesa"
    assert classify("_internal/libgallium_wgl.dll", "Linux")["origin"] == "unknown"
    assert classify("_internal/api-ms-win-core-file-l1-1-0.dll", "Windows")["origin"] == "unknown"  # mai nel pacchetto
    assert not bwl.keep_entry("api-ms-win-core-file-l1-1-0.dll", "Windows") and not bwl.keep_entry("ucrtbase.dll",
                                                                                                    "Windows")
    assert bwl.keep_entry("VCRUNTIME140.dll", "Windows") and bwl.keep_entry("python312.dll", "Windows")
    assert classify("_internal/mediapipe/libmp.so", "Linux")["origin"] == "unknown"  # fuori dalle dipendenze
    assert classify("_internal/libmistero.so.1", "Linux")["origin"] == "unknown"
    assert classify("_internal/libmistero.dll", "Windows")["origin"] == "unknown"
    found = classify("_internal/libc.so.6", "Linux", dpkg=lambda path: ubuntu)  # libc.so.6 esiste su ogni Linux
    if Path("/usr/lib/x86_64-linux-gnu/libc.so.6").exists() or Path("/lib/x86_64-linux-gnu/libc.so.6").exists():
        assert found["origin"] == "system" and found["source"] == "gtk+3.0"


def test_native_section_and_w6(tmp_path):
    folder = tmp_path / "AstroTwo"
    (folder / "_internal" / "licenses").mkdir(parents=True)
    (folder / "_internal" / "numpy.libs").mkdir()
    (folder / "_internal" / "numpy.libs" / "libopenblas.so").write_bytes(b"x")
    (folder / "_internal" / "libgtk-3.so.0").write_bytes(b"x")
    (folder / "_internal" / "astropy.py").write_text("x", encoding="utf-8")
    inventory = [
        {"file": "_internal/libgtk-3.so.0", "origin": "system", "package": "libgtk-3-0",
         "version": "3.24.33-1ubuntu2.2", "source": "gtk+3.0", "source_version": "3.24.33-1ubuntu2.2",
         "copyright": "Files: *\nCopyright: GTK team\nLicense: LGPL-2+"},
        {"file": "_internal/numpy.libs/libopenblas.so", "origin": "wheel", "package": "numpy"},
    ]
    assert bwl.native_files(folder, "Linux") == [i["file"] for i in inventory]
    section = bwl.native_section(inventory)
    assert "https://launchpad.net/ubuntu/+source/gtk+3.0/3.24.33-1ubuntu2.2" in section and "LGPL-2+" in section
    licenses = folder / "_internal" / "licenses" / "THIRD_PARTY_LICENSES"
    licenses.write_text("THIRD_PARTY_LICENSES\n" + section, encoding="utf-8")
    assert bwl.listed_natives(licenses.read_text(encoding="utf-8")) == {i["file"] for i in inventory}
    assert bwl.check_native_licenses(folder, "Linux").status == "ok"
    (folder / "_internal" / "libnuova.so.1").write_bytes(b"x")  # libreria senza voce: W6 fallisce
    check = bwl.check_native_licenses(folder, "Linux")
    assert check.status == "failed" and check.detail["senza voce"] == ["_internal/libnuova.so.1"]
    licenses.write_text("THIRD_PARTY_LICENSES senza inventario\n", encoding="utf-8")
    assert bwl.check_native_licenses(folder, "Linux").status == "failed"


def test_add_native_licenses_refuses_unknown(tmp_path, monkeypatch):
    folder = tmp_path / "AstroTwo"
    (folder / "_internal" / "licenses").mkdir(parents=True)
    (folder / "_internal" / "licenses" / "THIRD_PARTY_LICENSES").write_text("x\n", encoding="utf-8")
    monkeypatch.setattr(bwl, "native_inventory", lambda f, s: [{"file": "_internal/x.so", "origin": "unknown",
                                                                  "reason": "origine non trovata"}])
    with pytest.raises(bwl.BuildError):
        bwl.add_native_licenses(folder, "Linux")


def test_prune_linux_binaries_d65_14(tmp_path):
    """D65-14: niente libstdc++/libgcc_s; le librerie di sistema chieste solo da un plugin tolto (libqgtk3) spariscono,
    quelle ancora chieste restano; Python e ruote sempre."""
    base = tmp_path / "python"
    site = tmp_path / "venv" / "lib" / "python3.12" / "site-packages"
    system = tmp_path / "usr" / "lib"
    for folder in (base / "lib", site / "PySide6" / "Qt" / "lib", system):
        folder.mkdir(parents=True)
    entries = [
        ("libpython3.12.so.1.0", str(base / "lib" / "libpython3.12.so.1.0"), "BINARY"),
        ("PySide6/Qt/lib/libQt6Gui.so.6", str(site / "PySide6" / "Qt" / "lib" / "libQt6Gui.so.6"), "BINARY"),
        ("libxkbcommon.so.0", str(system / "libxkbcommon.so.0"), "BINARY"),
        ("libgtk-3.so.0", str(system / "libgtk-3.so.0"), "BINARY"),
        ("libpango-1.0.so.0", str(system / "libpango-1.0.so.0"), "BINARY"),
        ("libstdc++.so.6", str(system / "libstdc++.so.6"), "BINARY"),
        ("libgcc_s.so.1", str(system / "libgcc_s.so.1"), "BINARY"),
    ]
    needed = {"libQt6Gui.so.6": ["libxkbcommon.so.0", "libstdc++.so.6"], "libpython3.12.so.1.0": [],
              "libxkbcommon.so.0": [], "libgtk-3.so.0": ["libpango-1.0.so.0"], "libpango-1.0.so.0": []}
    kept = bwl.prune_linux_binaries(entries, base_prefix=str(base), needed=lambda src: needed[Path(src).name])
    assert [e[0] for e in kept] == ["libpython3.12.so.1.0", "PySide6/Qt/lib/libQt6Gui.so.6", "libxkbcommon.so.0"]
    assert "libqgtk3.so" not in bwl.QT_PLUGINS_KEEP["Linux"]["platformthemes"]
    assert not bwl.keep_entry("PySide6/Qt/plugins/platformthemes/libqgtk3.so", "Linux")
    spec = bwl.spec_text(entry=tmp_path / "launch.py", stage=tmp_path / "stage", icon=None, system="Linux")
    assert "prune_linux_binaries" in spec
    assert 'if \'Windows\' == "Linux"' in bwl.spec_text(entry=tmp_path / "launch.py", stage=tmp_path / "stage",
                                                       icon=None, system="Windows")
