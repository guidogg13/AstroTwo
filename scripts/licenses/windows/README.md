# Licenze di Mesa per Windows nel pacchetto di Windows

Dal 2026-12-17 (D65-13, decisione del proprietario, sprint W4a, `mdfiles/65-windows-linux.md` §3.12) il pacchetto di
Windows contiene **Mesa 26.3.1 di mesa-dist-win** al posto di `opengl32sw.dll` della ruota di PySide6 (Mesa 11.2.2,
LLVM 3.6.2): dalla cartella `x64` di
`https://github.com/pal1000/mesa-dist-win/releases/download/26.3.1/mesa3d-26.3.1-release-msvc.7z`
(SHA-256 `64e84cf13d67dd354640bf443ed0445e6a83afd06a5729f0750b3744d633b3f1`, uguale a quella pubblicata da GitHub)
`opengl32.dll` (rinominata `opengl32sw.dll`, SHA-256 `2ae2472a…51bbb3`) e `libgallium_wgl.dll` (llvmpipe, SHA-256
`8f6a0670…6ef6c4`). Versioni lette dalla DLL il 2026-12-17: «Mesa 26.3.1 (git-f367ac0da2)», «LLVM 23.1.6».
`opengl32.dll` chiede solo `libgallium_wgl.dll`, `GDI32.dll`, `KERNEL32.dll`; `libgallium_wgl.dll` solo DLL di
Windows (nessun runtime di Visual C++).

- `MESA-26.3.1-license.txt` (`docs/license.rst`) e `MESA-26.3.1-MIT.txt`, `-Apache-2.0.txt`, `-SGI-B-2.0.txt`,
  `-BSL-1.0.txt` (cartella `licenses/`) di `https://archive.mesa3d.org/mesa-26.3.1.tar.xz`, SHA-256
  `4e4e438eac7b840a9383988cbb7c08dad8041da544b9319fc26d319fa7348961`. I file GPL dei sorgenti (`include/drm-uapi`,
  `src/freedreno/vulkan`, con la Linux-syscall-note o in alternativa MIT) sono del kernel Linux e di driver per Linux,
  non compilati in `libgallium_wgl.dll`; due script Python BSD-3-Clause di `src/gallium/frontends/torx` non sono nel
  binario.
- `LLVM-23.1.6-LICENSE.TXT`: `llvm/LICENSE.TXT` del tag `llvmorg-23.1.6`
  (`https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.6/llvm/LICENSE.TXT`, SHA-256
  `8d85c1057d742e597985c7d4e6320b015a9139385cff4cbae06ffc0ebe89afee`).
- `DirectX-Headers-1.619.1-LICENSE.txt`: `LICENSE` del tag `v1.619.1` di `microsoft/DirectX-Headers` (versione di
  `subprojects/DirectX-Headers.wrap` di Mesa 26.3.1; usato dal driver d3d12 compilato in `libgallium_wgl.dll`),
  SHA-256 `903df5512f7d02609fed0c780a9b704f5a3eeb6e4d84ebe42a29845c81899a3c`.
- `mesa-dist-win-LICENSE.txt`: `LICENSE` del tag `26.3.1` di `pal1000/mesa-dist-win`, SHA-256
  `9cd0121dc070f0ac65c1fc266bee74bdbbc22cea4210ae72ae0c1f076448d4cc`.

Fino al W3 (2026-12-16) qui c'erano i testi di Mesa 11.2.2 e LLVM 3.6.2 di `opengl32sw.dll` della ruota di PySide6,
tolti con la sostituzione.

# Runtime di Microsoft Visual C++ (pacchetto di Windows)

`MSVC-RUNTIME-2015-2022-LICENSE.txt`: testo (paragrafi di `word/document.xml`, senza formattazione) di
«MICROSOFT SOFTWARE LICENSE TERMS – MICROSOFT VISUAL C++ 2015 - 2022 RUNTIME», file
`https://visualstudio.microsoft.com/wp-content/uploads/2026/07/Visual-C-Runtime-2015-2022-License-1-2-1.docx`
(SHA-256 `f1e3d56ceb2ad68aae0711b910375009e651ac5530fa0760f0dea6e81e54fae1`) collegato dalla pagina
`https://visualstudio.microsoft.com/license-terms/vs2022-cruntime/`, letto il 2026-12-16 (sprint W3). Vale per
`vcruntime140*.dll`, `msvcp140*.dll` e `concrt140.dll` incluse senza modifiche dal Python e dalla ruota di PySide6.
