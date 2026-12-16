# Avvisi delle componenti di terze parti di Qt incluse in AstroTwo.app

`QT_THIRD_PARTY_NOTICES.txt` è ricavato il 2026-10-25 (`mdfiles/60-distribuzione-dmg.md` §3.7, §3.11 V-b) dai
sorgenti ufficiali di Qt 6.12.0, la versione delle librerie di PySide6 6.12.0 incluse nell'app:

- `https://download.qt.io/official_releases/qt/6.12/6.12.0/submodules/qtbase-everywhere-src-6.12.0.tar.xz`,
  SHA-256 `a951bd163c7b80fc6b8c88d7668fb56abf91c152373e13c10666763238131307` (MD5 uguale a `md5sums.txt` del sito);
- `https://download.qt.io/official_releases/qt/6.12/6.12.0/submodules/qtsvg-everywhere-src-6.12.0.tar.xz`,
  SHA-256 `e4ab39534ec97987b1b9b60ef7f4d3253d5912a69f8c713a01753174a4029331` (MD5 uguale a `md5sums.txt`).

Per ogni file `qt_attribution.json` di `qtbase`: nome, versione, uso in Qt, licenza, copyright e testo integrale
(il `LicenseFile` indicato, altrimenti `LICENSES/<LicenseId>.txt`). Criterio prudente: tutte le componenti dei
moduli inclusi (`QtCore`, `QtGui`, `QtWidgets`, `QtDBus`, `QtOpenGL`, `QtOpenGLWidgets`, plugin `cocoa`) e di
`src/3rdparty`, escluse solo quelle di altre piattaforme o di moduli non inclusi: `cmake/`, `D3D12MemoryAllocator`,
`android`, `gradle`, `wasm`, `wayland`, `wintab`, `xcb`, `libpsl` (QtNetwork), `sqlite` (QtSql), `zlib` (QtCore usa
la zlib di sistema, `otool -L`), `testinternal`, `testlib`, `tests/`, `util/`. L'elenco può quindi comprendere
componenti non compilate nella build di macOS. `qtsvg` non dichiara `qt_attribution.json`: si riporta il suo testo
`LICENSES/HPND-sell-variant.txt`. La licenza di Qt stesso (LGPL-3.0) è nella voce di `pyside6-essentials`.

## Componenti solo Windows o solo Linux (sprint W3, 2026-12-16, `mdfiles/65-windows-linux.md` §3.11)

`QT_PLATFORM_NOTICES_Windows.txt` e `QT_PLATFORM_NOTICES_Linux.txt` sono ricavati dai sorgenti ufficiali
`qtbase-everywhere-src-6.11.3.tar.xz` (SHA-256 `46de0710b594945a5d446ae44354daa386141c6903c53781b2ca547bc62f8f8f`, MD5
uguale a `md5sums.txt` del sito, la versione delle librerie di PySide6 6.11.3), con lo stesso formato e lo stesso
criterio prudente del file di macOS, per le cartelle che quel file esclude perché di altre piattaforme:
Windows `src/3rdparty/D3D12MemoryAllocator`, `src/3rdparty/wintab`, `src/3rdparty/zlib`; Linux `src/3rdparty/xcb`,
`src/3rdparty/wayland` (tutti i protocolli) e `src/3rdparty/zlib`. Nei pacchetti il testo della voce di Qt è
`QT_THIRD_PARTY_NOTICES.txt` seguito dal file del sistema.
