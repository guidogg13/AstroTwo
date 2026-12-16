# Licenze di `opengl32sw.dll` nel pacchetto di Windows

`opengl32sw.dll` della ruota di PySide6 6.11.3 (ripiego OpenGL software di D65-8) è **Mesa 11.2.2 llvmpipe con LLVM
3.6.2** (versioni lette dalla DLL il 2026-12-16, sprint W3, `mdfiles/65-windows-linux.md` §3.11).

- `MESA-11.2.2-license.txt`: testo di `docs/license.html` (senza i tag HTML) di
  `https://mesa.freedesktop.org/archive/older-versions/11.x/11.2.2/mesa-11.2.2.tar.xz`, SHA-256
  `40e148812388ec7c6d7b6657d5a16e2e8dabba8b97ddfceea5197947647bdfb4`;
- `LLVM-3.6.2-LICENSE.TXT`: `LICENSE.TXT` di `https://releases.llvm.org/3.6.2/llvm-3.6.2.src.tar.xz`, SHA-256
  `f60dc158bfda6822de167e87275848969f0558b3134892ff54fced87e4667b94`.

# Runtime di Microsoft Visual C++ (pacchetto di Windows)

`MSVC-RUNTIME-2015-2022-LICENSE.txt`: testo (paragrafi di `word/document.xml`, senza formattazione) di
«MICROSOFT SOFTWARE LICENSE TERMS – MICROSOFT VISUAL C++ 2015 - 2022 RUNTIME», file
`https://visualstudio.microsoft.com/wp-content/uploads/2026/07/Visual-C-Runtime-2015-2022-License-1-2-1.docx`
(SHA-256 `f1e3d56ceb2ad68aae0711b910375009e651ac5530fa0760f0dea6e81e54fae1`) collegato dalla pagina
`https://visualstudio.microsoft.com/license-terms/vs2022-cruntime/`, letto il 2026-12-16 (sprint W3). Vale per
`vcruntime140*.dll`, `msvcp140*.dll` e `concrt140.dll` incluse senza modifiche dal Python e dalla ruota di PySide6.
