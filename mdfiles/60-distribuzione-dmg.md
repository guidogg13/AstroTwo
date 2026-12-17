# 60-distribuzione-dmg.md — Costruzione e consegna di AstroTwo.app e del `.dmg`

**Stato:** approvato

> Parte A (sprint **60a**, questo file completo): costruzione di `dist/AstroTwo.app` per macOS su Apple Silicon.
> Parte B (sprint **60b**, scritta il 2026-11-10 nello sprint D5c): immagine disco `.dmg` con `hdiutil`, §3.10
> (decisione del proprietario del 2026-11-10).
> Decisioni del proprietario del 2026-10-25 registrate qui: **A2** (PyInstaller), **A6** (firma ad hoc, nessuna
> notarizzazione per la prima beta; Developer ID rinviata), Python di uv, forma della versione, icona fornita dal
> proprietario.

## 2. Scopo

Produrre con un solo comando ripetibile, partendo da `uv.lock`, un'app macOS `AstroTwo.app` autonoma (Python e tutte
le librerie dentro, l'utente non installa niente) che rispetta le licenze di AstroTwo e delle sue dipendenze.

## 3. Cosa fa

### 3.1 Perimetro

- **Piattaforma:** macOS su Apple Silicon (`arm64`) soltanto. Nessuna app `x86_64` né `universal2`.
- **macOS minimo:** non scelto a mano. Lo script lo **legge** dai binari inclusi: è il massimo dei `minos` di
  `LC_BUILD_VERSION`. Lo scrive in `LSMinimumSystemVersion`, nel rapporto della costruzione e nella finestra Licenze.
  Con PySide6 **6.11.3** (D60-4 (b), decisione del proprietario del 2026-11-04) il valore atteso è **15.0**: i
  moduli di collegamento (`PySide6/*.abi3.so`, `libpyside6`, `libshiboken6`, `shiboken6/Shiboken.abi3.so`) hanno
  `minos 15.0`, le librerie e i plugin di Qt 13.0, numpy e scipy 14.0 (misurati nell'indagine A1 sulle ruote
  6.11.3). Con PySide6 6.12.0 valeva 26.0 (misurato il 2026-10-25): quei moduli avevano `minos 26.0` e `sdk 26.0`
  già nella ruota ufficiale, etichettata `macosx_14_0_universal2` e in contrasto col minimo ufficiale di Qt 6.12
  (14.4). Il valore esatto si legge sull'app costruita (V-a); se una dipendenza cambia, il rapporto lo dice.
- **Firma (A6, decisione del proprietario del 2026-10-25):** solo **ad hoc** (`codesign --sign -`), necessaria perché
  macOS su Apple Silicon non avvia codice non firmato. **Nessuna notarizzazione.** Chi scarica l'app dovrà usare
  "Apri comunque" (Impostazioni di Sistema → Privacy e sicurezza): il sito lo spiegherà (60b). La firma con
  certificato **Developer ID** e la notarizzazione sono **rinviate** (registrate in §13 e in `decisioni-aperte.md`).
- **Strumento (A2, decisione del proprietario del 2026-10-25):** **PyInstaller** in modalità cartella (`onedir`,
  mai file unico), che produce il pacchetto `.app` (`BUNDLE`). Motivi: usa lo stesso ambiente bloccato da `uv.lock`
  su cui girano i test, si ricostruisce senza rete, lascia le librerie Qt come `.framework` separati. Il confronto
  con Briefcase è in §8.

### 3.2 Identità dell'app

| Chiave | Valore | Origine |
|---|---|---|
| Nome (`CFBundleName`, `CFBundleDisplayName`) | `AstroTwo` | proprietario |
| `CFBundleIdentifier` | `dev.pages.astrotwo` | `01` §6, decisione del 2026-10-16 |
| `CFBundleShortVersionString` | `0.1.0` (parte `MAJOR.MINOR.PATCH` della versione) | proprietario, 2026-10-25 |
| `CFBundleVersion` | `1`: numero di build intero, cresce di 1 a ogni app consegnata | proprietario, 2026-10-25 |
| `CFBundleExecutable` | `AstroTwo` | — |
| `LSMinimumSystemVersion` | letto dai binari (§3.1) | — |
| `LSArchitecturePriority` | `arm64` | — |
| `NSHighResolutionCapable` | `true` | — |
| `NSHumanReadableCopyright` | `Copyright © 2026 Guido Ratti. GPL-3.0-or-later.` | `01` §6.1 |
| `CFBundleIconFile` | `AstroTwo.icns`, solo se il file sorgente dell'icona c'è (§3.6) | proprietario |

**Versione (decisione del proprietario del 2026-10-25).** Una sola versione, scritta in due forme che si
corrispondono:

- `pyproject.toml`: `version = "0.1.0b1"` (forma normale PEP 440, quella dei metadati del pacchetto);
- `astrotwo.__version__ = "0.1.0-beta.1"` (SemVer, DC4 di `02-convenzioni.md`): è la versione **mostrata** (About,
  Licenze) e **scritta** nei file (sessioni, FITS, VOTable, PNG, HiPS);
- un test controlla che le due siano la stessa versione (`packaging.version.Version` di entrambe è uguale).

Il numero di build (`CFBundleVersion`) sta in `pyproject.toml`, tabella `[tool.astrotwo.bundle]`, chiave
`build = 1`, e si aumenta a mano quando si consegna una nuova app.

### 3.3 Ambiente di costruzione

Lo script `scripts/build_app.py` (eseguito con `uv run python scripts/build_app.py`) fa, nell'ordine, e si ferma al
primo errore con un messaggio che dice il passo e il motivo:

1. **Controlli iniziali.** macOS su `arm64`; `uv`, `codesign`, `iconutil`, `otool`, `ditto` presenti (strumenti del
   sistema e di Xcode Command Line Tools). Stato di git: il commit corrente si registra. Se ci sono modifiche non
   salvate, la costruzione si ferma, a meno di `--allow-dirty`, che il rapporto e `BUILD_INFO.json` dichiarano.
2. **Python.** `uv python install 3.12.16`, versione fissata in una costante dello script (`PYTHON_VERSION`): è
   CPython di **python-build-standalone** gestito da uv (rilascio `20261026`, D60-5; prima `20261003`, decisione del
   proprietario del 2026-10-25: **non** il Python di Homebrew del `.venv`, costruito per macOS 26 e legato alle librerie di
   Homebrew). Un aggiornamento si fa solo su richiesta esplicita, come per `uv.lock` (`01` §6).
3. **Ambiente separato** `build/env/`, creato da zero a ogni costruzione con
   `uv sync --frozen --python <Python del passo 2> --group dev --group build` e `UV_PROJECT_ENVIRONMENT=build/env`.
   `--frozen`: si usa `uv.lock` così com'è; se non corrisponde a `pyproject.toml` la costruzione si ferma. Il
   `.venv` di sviluppo non si tocca.
4. **Test.** I test di default (stessi marcatori di `pyproject.toml`: niente rete, Portachiavi, `perf`, `gl`) girano
   **in `build/env/`**, perché il Python dell'app non è quello del `.venv`. Un fallimento ferma la costruzione.
   `--skip-tests` salta questo passo solo per prove ripetute dello script: `BUILD_INFO.json` lo dichiara e il
   rapporto lo scrive in testa.
5. **Licenze.** `scripts/third_party_licenses.py --check` eseguito in `build/env/`: se `THIRD_PARTY_LICENSES` non
   corrisponde all'ambiente che finisce nell'app, la costruzione si ferma.
6. **Icona.** Se esiste `assets/icon/AstroNew.svg` (§3.6), si genera `build/AstroTwo.icns` (immagini PNG disegnate
   con `QSvgRenderer` di Qt in `build/env/`, poi `iconutil`); se manca, si costruisce senza icona e il rapporto lo
   scrive.
7. **PyInstaller** dall'ambiente `build/env/`, con la specifica generata dallo script in `build/AstroTwo.spec`
   (nessun file `.spec` scritto a mano nel repository): contenuto in §3.4, esclusioni in §3.5. Uscita in
   `dist/AstroTwo.app`, che prima si cancella se esiste. La cancellazione tocca solo `dist/AstroTwo.app` e
   `build/`, cartelle ignorate da git.
8. **Qt dalla ruota (D60-3, decisione del proprietario del 2026-10-25):** ogni binario di Qt dell'app (i
   `.framework` e i plugin tenuti, sotto `Contents/Frameworks/PySide6/Qt/`) si sostituisce con la copia esatta del
   file della ruota di PySide6 in `build/env/` (universale `x86_64` + `arm64`, intestazioni originali), perché
   PyInstaller toglie la parte `x86_64` e riscrive le intestazioni Mach-O (§3.7 punto 4). Poi:
   **firma ad hoc** di tutto il pacchetto (`codesign --force --deep --sign -`), poi
   `codesign --verify --deep --strict`.
9. **Controlli dell'app costruita** (§3.8). Un controllo fallito ferma la costruzione e lascia l'app per l'esame,
   ma con il nome `dist/AstroTwo.app` sostituito da `dist/AstroTwo-FAILED.app`.
10. **Rapporto** sul terminale e in `dist/build-report.json`: versione, build, commit, impronta SHA-256 di
    `uv.lock`, Python, PyInstaller, macOS minimo, dimensione dell'app (byte e MB, `du -sk`), dimensione delle parti
    più grandi (Qt, scipy, astropy…), durata di ogni passo, esito dei controlli, tempo di avvio (§3.8 punto 7).

### 3.4 Contenuto dell'app

```
AstroTwo.app/Contents/
├── Info.plist                 §3.2
├── MacOS/AstroTwo             bootloader di PyInstaller
├── Frameworks/                Python, estensioni compilate, librerie (sys._MEIPASS)
│   └── PySide6/Qt/lib/*.framework   librerie Qt separate, non modificate (§3.7)
└── Resources/
    ├── AstroTwo.icns          solo con l'icona (§3.6)
    ├── licenses/              §3.7
    │   ├── LICENSE  NOTICE  THIRD_PARTY_LICENSES  SOURCES.txt
    └── BUILD_INFO.json        versione, build, commit, uv.lock, Python, PyInstaller, data, test eseguiti sì/no
```

(Disposizione di PyInstaller 6 per un `.app`: i dati stanno in `Resources/` e sono raggiungibili anche da
`Frameworks/` con collegamenti simbolici; **da verificare** sull'app costruita, punto V3 di §3.11.)

Codice e dati di AstroTwo inclusi:

- il pacchetto `astrotwo` (codice compilato da PyInstaller nel suo archivio; nessun `.py` di `tests/`);
- `astrotwo/ui/i18n/astrotwo_it.qm` (non il `.ts`), `astrotwo/ui/icons/*.svg` con il loro `LICENSE` (Lucide),
  `astrotwo/core/data/naif/pck00011.tpc` con il suo `README.md`, agli stessi percorsi relativi al pacchetto: il
  codice che li trova con `Path(__file__)` (`main_window.py`, `planetary_data.py`) funziona senza modifiche;
- dalle librerie, i file di dati che leggono a runtime: dati di astropy e `astropy-iers-data`, file di
  `astroquery` e `pyvo`, `certifi/cacert.pem`, `libcspice.dylib` di `spiceypy`, dati di `pds4_tools`, i metadati
  (`*.dist-info`) dei pacchetti che leggono la propria versione con `importlib.metadata`. Si usano i "hook" di
  `pyinstaller-hooks-contrib`; quelli che mancano li aggiunge lo script (`collect_data_files`,
  `copy_metadata`), e il punto 4 di §3.8 controlla che il codice li trovi davvero;
- da Qt: i moduli usati dal codice (`QtCore`, `QtGui`, `QtWidgets`, `QtOpenGL`, `QtOpenGLWidgets`, `QtSvg`) con
  le loro dipendenze dirette, i plugin `platforms/libqcocoa`, `platforms/libqoffscreen` (dal 2026-11-13, D62-2: solo
  per la prova di fumo V10 senza schermo; qtbase, stessa licenza LGPL-3.0, circa 250 kB), `styles/libqmacstyle`,
  `imageformats/libqsvg`,
  `iconengines/libqsvgicon` (e gli altri `imageformats` che il hook di PySide6 include di default) e la
  traduzione `translations/qtbase_it.qm` (usata da `load_translations` del `40`).

### 3.5 Esclusioni (per la dimensione)

Si escludono solo cose che il codice di AstroTwo non importa. L'elenco sta in una costante dello script, ogni voce
con il motivo:

- moduli Qt non usati: `QtQml`, `QtQuick*`, `QtDesigner*`, `QtHelp`, `QtPdf*`, `QtLabs*`, `QtLottie*`,
  `QtNetwork` (la rete passa da `requests`/`httpx2`), `QtDBus` (se non è una dipendenza dei moduli usati: **da
  verificare** con `otool -L`), la cartella `qml/` e le traduzioni di Qt diverse da `qtbase_it.qm`;
- `tkinter` e le librerie Tcl/Tk;
- i test delle librerie (`astropy/tests` e simili) **solo se** nessun modulo usato li importa (**da verificare**
  per astropy, che importa parti di `astropy.tests` in alcuni moduli);
- i backend di matplotlib diversi da quelli che il codice usa (**da verificare** prima del codice: quale backend usa
  AstroTwo). **Correzione del 2026-11-13 (D62-2, decisione del proprietario):** il codice usa `backend_agg` (PNG e
  PDF del profilo) **e `backend_qtagg`** (grafico della SED nella finestra Profili, `43`, import dentro
  `PhotometryView._plot`); fino al build 7 `backend_qtagg` e `backend_qt` erano esclusi per errore e nell'app il
  grafico non si apriva (finestra Profili ferma su «Running», Export… spento). Ora sono inclusi; resta escluso
  `matplotlib.pyplot` (il codice usa solo `Figure` e i backend).

Un'esclusione sbagliata la scopre il punto 4 di §3.8 (importazione di tutti i moduli di `astrotwo`), oltre ai test
dell'app costruita. **Il punto 4 non basta per gli import dentro le funzioni** (D62-2): dal 2026-11-13 ogni esclusione
è dimostrata non necessaria in tre modi: (1) test sul codice (`tests/test_smoke_profile.py`): nessun `import` di
`src/astrotwo`, **anche dentro una funzione**, nomina un modulo escluso; importare tutti i moduli non ne carica
nessuno; (2) la prova di fumo V10 non ne carica nessuno (un profilo completo con le esportazioni); (3) la suite
completa è stata eseguita una volta con tutti i moduli esclusi **bloccati** all'importazione (tranne `pytest` e
`PySide6.QtTest`, che servono solo ai test): esito nel registro di questo file. La prova di fumo V10 è nell'app
costruita, quindi un'esclusione sbagliata sul percorso del profilo ferma il build.

### 3.6 Icona

L'icona la fornisce il proprietario (decisione del 2026-10-25): file **`assets/icon/AstroNew.svg`** (SVG
1024×1024, consegnato il 2026-10-25; contiene solo `circle`, `rect`, `path`, `g` e `linearGradient`, nessuna
immagine esterna, più un manifesto C2PA nei metadati, che non si disegna). Lo script disegna con `QSvgRenderer` di
Qt (stesso PySide6 dell'app) le dimensioni richieste da `iconutil` (`icon_16x16` … `icon_512x512@2x`, cioè da 16
a 1024 pixel) in `build/AstroTwo.iconset/`, poi `iconutil -c icns`. Il file SVG non si modifica e non entra
nell'app (solo l'`.icns`). L'icona è un disegno originale del proprietario, con licenza **GPL-3.0-or-later** come il resto di AstroTwo
(dichiarazione del proprietario del 2026-10-25), scritta in `assets/icon/README.md`. Senza il file l'app si
costruisce con l'icona generica di macOS e il rapporto lo dice. Nessuna immagine presa da altri (regola d'oro 8).

### 3.7 Licenze dentro l'app

Requisiti di `01` §6.1, punti 1–5:

1. **`Contents/Resources/licenses/`** contiene, copiati senza modifiche dalla radice del progetto, `LICENSE`
   (GPL-3.0), `NOTICE` e `THIRD_PARTY_LICENSES`, più `SOURCES.txt`, generato dallo script.
2. **`THIRD_PARTY_LICENSES` completato** (generatore `scripts/third_party_licenses.py`, decisione del 2026-10-13):
   - **Python (PSF):** il `LICENSE` di CPython 3.12 (storia e licenza PSF) e, a parte, gli avvisi delle librerie che
     python-build-standalone include nel Python dell'app (per esempio OpenSSL, libffi, SQLite, XZ, bzip2, zlib,
     mpdecimal, expat; l'elenco esatto viene dal file `PYTHON.json` di quel rilascio: **da verificare prima del
     codice**). I testi sono copiati in `scripts/licenses/python/` con fonte, URL e SHA-256, come già per PySide6;
   - **Qt:** avvisi delle componenti di terze parti incluse nei moduli Qt dell'app (elenco "Licenses Used in Qt"),
     presi dai file `qt_attribution.json` e `LICENSES/` dei sorgenti ufficiali `qtbase` e `qtsvg` 6.11.3 (6.12.0 fino al 2026-11-03), con URL e
     SHA-256 degli archivi (**da verificare prima del codice**), copiati in `scripts/licenses/qt/`;
   - **PyInstaller:** il bootloader incluso nell'app (GPL-2.0-or-later con l'eccezione che permette di distribuire
     programmi costruiti con PyInstaller), con il suo testo di licenza. Lo strumento PyInstaller **non** si
     distribuisce: va con gli strumenti di sviluppo in fondo al file;
   - il generatore legge i pacchetti installati: con `build/env/` (passo 5 di §3.3) il file corrisponde a ciò che
     sta nell'app.
3. **`SOURCES.txt`** (inglese, come i testi di licenza) dice:
   - versione, build e commit di AstroTwo e il sorgente corrispondente (GPL-3.0 §6, D60-1): repository
     `https://github.com/guidogg13/AstroTwo`, tag `v<versione SemVer>` e commit, e l'archivio del sorgente accanto
     al `.dmg` (60b);
   - il sorgente esatto di **PySide6 e shiboken6 6.11.3** (`https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.11.3-src/pyside-setup-everywhere-src-6.11.3.zip`,
     SHA-256 già registrata in `scripts/third_party_licenses.py`) e di **Qt 6.11.3**
     (`https://download.qt.io/official_releases/qt/6.11/6.11.3/submodules/`, archivi `qtbase` e `qtsvg` con SHA-256);
     la versione di Qt si legge al momento della costruzione (`QLibraryInfo.version()`), e se non è quella dei link
     la costruzione si ferma;
   - **come sostituire le librerie Qt** (LGPL-3): sono i file `Contents/Frameworks/PySide6/Qt/lib/*.framework`;
     si sostituiscono con una versione compatibile (stessa versione minore di Qt, stessa ABI di PySide6) e si firma
     di nuovo l'app ad hoc (`codesign --force --deep --sign - AstroTwo.app`);
   - che le condizioni d'uso di AstroTwo **non vietano** l'analisi, il reverse engineering né la modifica (GPL-3.0;
     `01` §6.1 punto 4): AstroTwo non ha altre condizioni d'uso oltre alla GPL-3.0.
4. **Librerie Qt non modificate e separate** (`01` §6.1 punto 2): restano `.framework` distinti, mai uniti in un
   unico eseguibile né ridotti (`strip` disattivato per Qt, nessun `upx`). La firma ad hoc riscrive la firma
   (obbligatoria su Apple Silicon) e PyInstaller può riscrivere i percorsi delle librerie nelle intestazioni
   Mach-O. **Verificato il 2026-10-25 (V-e):** PyInstaller 6.22.3 toglie la parte `x86_64` dei binari universali
   di Qt e riscrive identificativo (`LC_ID_DYLIB`) e percorsi di ricerca (`LC_RPATH`); il codice `arm64` resta
   identico (differenze solo nei primi ~5 KB, l'intestazione). Per questo lo script rimette i file della ruota
   (§3.3 punto 8, D60-3). Il controllo V5 di §3.8 confronta ogni binario Qt dell'app con quello della ruota, **tolta
   la firma** da entrambe le copie (`codesign --remove-signature`) e ignorato il solo campo `vmsize` del segmento
   `__LINKEDIT`: la firma ad hoc dell'app è più grande di quella del linker della ruota e lo ingrandisce, e
   `--remove-signature` non lo riporta indietro (verificato il 2026-10-25: è l'unica differenza, un campo per
   parte del file universale). Tutto il resto del file deve essere identico; che si carichino lo provano V4 e V7.
   Non si può evitare di rifirmare i binari di Qt: nella ruota i `.framework` come pacchetti non sono firmati
   (lo è solo il binario, dal linker) e macOS chiede che ogni pacchetto annidato nell'app sia firmato.

### 3.8 Controlli sull'app costruita (passo 9 di §3.3)

Ogni controllo ha un nome (V1…V10) che compare nel rapporto con l'esito.

- **V1 — Firma:** `codesign --verify --deep --strict` riuscito; firma ad hoc (`Signature=adhoc`).
- **V2 — Nessun riferimento esterno:** tutti i Mach-O dell'app (`otool -L` e `LC_RPATH`) fanno riferimento solo
  a `@rpath`, `@loader_path`, `@executable_path`, `/System/Library/` e `/usr/lib/`; nessun percorso contiene
  `/opt/homebrew`, `/usr/local`, il `.venv`, `build/env` o la cartella del progetto.
- **V3 — Disposizione:** i file di §3.4 esistono ai loro percorsi; `Info.plist` ha le chiavi di §3.2;
  `LSMinimumSystemVersion` coincide con il massimo dei `minos` dei binari.
- **V4 — Autocontrollo** dell'app (`AstroTwo --self-check`, §7) eseguito con un ambiente vuoto
  (`env -i HOME=<cartella temporanea> PATH=/usr/bin:/bin`, cartella di lavoro `/`), senza `uv` né `.venv` nel
  `PATH`: deve uscire con 0 e un rapporto JSON in cui ogni voce è `ok`. **HOME temporanea anche per V7**
  (2026-10-25): con la HOME vera l'app costruita legge all'avvio la chiave del profilo IA e macOS chiede il permesso
  del Portachiavi (firma ad hoc nuova, §10), cosa vietata nei controlli automatici; con una HOME temporanea macOS
  non trova il Portachiavi di login, e impostazioni e cache sono quelle di un utente nuovo.
- **V5 — Qt non modificato:** §3.7 punto 4 (file della ruota, tolta la firma e ignorato `vmsize` di `__LINKEDIT`).
- **V6 — Nessuna scrittura nell'app:** impronta (percorso, dimensione, SHA-256, data) di ogni file dell'app prima e
  dopo V4, V10 e V7: devono essere uguali. Nessun `__pycache__` né `.pyc` creato.
- **V7 — Avvio reale:** l'app si lancia (`open -n -W --stdout <file> dist/AstroTwo.app --args
  --quit-after-first-view`), mostra la finestra, disegna la prima vista del cielo (segnale `first_shown` del `41`),
  scrive la riga `astrotwo: first_view` ed esce da sola. Si misura con un orologio esterno il tempo dal lancio a
  quella riga (prova che la prima vista c'è stata, non solo che l'app è uscita), una volta "a freddo" (prima
  esecuzione dopo la costruzione) e una "a caldo". La misura **si riporta** e non ferma la costruzione (obiettivo P5 del `41`, D41-8). Se non c'è uno
  schermo (sessione senza interfaccia grafica), V7 è "non eseguito" con il motivo.
- **V8 — Licenze:** i file di `Resources/licenses/` sono uguali byte per byte a quelli del progetto (per
  `SOURCES.txt`: a quello generato); `THIRD_PARTY_LICENSES` contiene le sezioni Python, Qt e PyInstaller.
- **V9 — Dimensione:** riportata, con le dieci cartelle più grandi; nessun limite bloccante (si riporta e basta).
- **V10 — Prova di fumo della finestra Profili** (dal 2026-11-13, D62-2, decisione del proprietario): l'eseguibile
  `AstroTwo --smoke-profile <cartella>` (§7) con `QT_QPA_PLATFORM=offscreen`, l'ambiente vuoto di V4 (HOME
  temporanea) e un proxy verso una porta chiusa (`HTTP(S)_PROXY=http://127.0.0.1:9`, solo `127.0.0.1` diretto: nessuna
  rete). La cartella è `tests/analysis/data/profile` del repository (risposte vere registrate dei servizi del
  profilo, **fuori dall'app**). Un server HTTP locale risponde al posto di SIMBAD, archivio Gaia, IRSA, NASA Exoplanet
  Archive, VizieR (SED sintetica di un punto), MocServer e tile HiPS. La prova apre la finestra Profili, fa un profilo
  **completo** di 51 Peg (cinque sezioni), controlla che **tutte le sezioni arrivino a «Done»** e la scheda a «Done in
  … s», che il grafico della SED ci sia, che **Export…** e **Load SED points as catalog** siano attivi; poi esporta
  ECSV, PDF e PNG della SED (file non vuoti) e carica i punti della SED come catalogo (nuovo livello). Ogni eccezione
  Python non gestita (anche dentro uno slot di Qt, il caso di D62-2), ogni finestra d'errore e ogni richiesta non
  registrata fanno fallire la prova. **Se V10 fallisce, il build fallisce** (l'app va in `AstroTwo.failed.app`). Gira
  tra le impronte di V6 (nessuna scrittura nell'app).

### 3.9 Finestra "Licenses" / "Licenze" (requisito 1 di `01` §6.1; cambia il `40`)

- Nuova voce **Licenses…** / **Licenze…** nel menu dell'app, subito sotto **About AstroTwo** / **Informazioni su
  AstroTwo** (ruolo `ApplicationSpecificRole` di Qt; in un menu Help dove l'About resta nel menu Help, cioè fuori
  da macOS, la voce lo segue lì). Nella finestra About c'è anche un pulsante **Licenses…**.
- La finestra (non modale, una sola aperta) ha schede, ciascuna con testo di sola lettura e un campo di ricerca:
  1. **AstroTwo:** nome, versione SemVer, build, commit (da `BUILD_INFO.json` se c'è), copyright, licenza
     GPL-3.0-or-later; poi `NOTICE` e il testo di `LICENSE`;
  2. **Third-party** / **Terze parti:** `THIRD_PARTY_LICENSES` (comprende Python, Qt, PyInstaller);
  3. **Sources** / **Sorgenti:** `SOURCES.txt` (sorgenti di AstroTwo, PySide6 e Qt, sostituzione di Qt);
  4. **Data credits** / **Crediti dei dati:** i testi di riconoscimento della tabella di `01` §6.1, nella lingua
     originale (inglese), con la fonte di ciascuno; quelli segnati "da verificare" lì compaiono con la scritta
     "acknowledgement text not yet verified" / "testo di riconoscimento non ancora verificato".
- I file si trovano con una sola funzione (`license_files` di §7): nell'app costruita in
  `Contents/Resources/licenses/`; nello sviluppo nella radice del progetto (e `SOURCES.txt` generato al volo nella
  stessa forma). Un file mancante non è un errore che blocca: la scheda mostra il messaggio `LICENSE_FILE_MISSING`
  con il nome del file e il percorso cercato.
- Aprire la finestra non è un comando del `05`: è una lettura che non cambia lo stato (come l'About oggi). Le
  stringhe dell'interfaccia sono tradotte (A9); i testi di licenza no.
- La finestra About di oggi (che mostra tutto `THIRD_PARTY_LICENSES`) diventa: nome, versione, build, copyright,
  una riga di licenza, il pulsante Licenses….

### 3.10 Parte B — immagine disco `.dmg` (sprint 60b, scritta il 2026-11-10)

**Decisione del proprietario del 2026-11-10:** strumento **`hdiutil`** (già in macOS, nessuna dipendenza nuova;
supera l'orientamento `dmgbuild` di A2 del 2026-10-09), con uno script come quello della firma: **senza
`--execute` stampa solo i comandi** (prova a secco, testabile senza costruire l'app).

**Strumento:** `scripts/make_dmg.py` (fuori dal pacchetto, non incluso nell'app). Passi, nell'ordine:

1. cartella di lavoro **nuova** `build/dmg-root/` (si cancella solo se sta dentro `build/`, altrimenti
   `DMG_STAGING_UNSAFE`);
2. copia di `dist/AstroTwo.app` con **`ditto`** (conserva firme, attributi estesi e collegamenti simbolici) e
   collegamento simbolico **`Applications` → `/Applications`** (destinazione assoluta), creato dallo script in
   Python e non da una shell (l'utente trascina l'app sul collegamento; D60-7, conferma del proprietario del
   2026-11-11). La cartella contiene **solo** `AstroTwo.app` e `Applications`: nessun file di aspetto
   (`.background`, `.DS_Store`);
3. `hdiutil create -volname "AstroTwo <versione>" -srcfolder build/dmg-root -fs HFS+ -format UDZO
   dist/AstroTwo-<versione>.dmg`; `<versione>` è la forma SemVer di `astrotwo.__version__` (DC4), come i `.dmg`
   delle beta fatti a mano (`AstroTwo-0.1.0-beta.5.dmg`);
4. `hdiutil verify` dell'immagine;
5. impronta SHA-256 in `dist/AstroTwo-<versione>.dmg.sha256` (`<impronta>  <nome>`, formato di `shasum -a 256`),
   calcolata dallo script e da pubblicare con il rilascio (`63` passi 12 e 16).

**Con `--signed`** (firma Developer ID, A6-b, §3.12) lo script prende i piani di `scripts/sign_notarize.py`
e li mette nell'ordine giusto: **firma dell'app prima della copia** (passo 2), **firma e notarizzazione del
`.dmg` dopo `hdiutil verify`** e prima dell'impronta (il ticket cambia il file). Senza `--signed` l'app resta con
la firma ad hoc di `build_app.py` (A6) e il sito spiega «Apri comunque»; **è la strada della 1.0** (A6-b, decisione
del proprietario del 2026-11-11). La firma ad hoc basta per partire su Apple silicon (macOS non esegue codice arm64
senza firma): `build_app.py` firma con `codesign --force --deep --sign - AstroTwo.app` e il controllo V1 (§3.8)
richiede `codesign --verify --deep --strict` riuscito e `Signature=adhoc`; `make_dmg.py` copia l'app con `ditto`,
che conserva la firma. Senza notarizzazione Gatekeeper blocca il primo avvio dell'app scaricata finché l'utente non
sceglie «Apri comunque» (`docs/installation.md`). Le credenziali restano nel Portachiavi:
le opzioni di credenziali sono rifiutate come in `sign_notarize.py` (`SIGN_CREDENTIALS_REFUSED`); in prova a
secco il Portachiavi non si legge.

**Regole:** un `.dmg` con lo stesso nome **non si sovrascrive mai** (`DMG_EXISTS`: si cancella a mano o si
cambia versione); senza app costruita la prova a secco stampa comunque i comandi con una nota, `--execute` si
ferma (`DMG_APP_MISSING`); nessuna personalizzazione dell'aspetto della finestra del `.dmg` (sfondo, posizioni
delle icone): Finder mostra l'app e il collegamento (D60-7, approvata il 2026-11-11). Punti già noti che restano: sorgente di AstroTwo
(D60-1) decisa prima di una distribuzione pubblica; verifica del marchio «AstroTwo» (`01` §6.1 punto 7) prima
della distribuzione pubblica; testo «Apri comunque» sul sito (`63` passo 16).

### 3.11 Verifiche da fare prima del codice

- V-a: elenco esatto delle librerie incluse nel Python di python-build-standalone `20261026` per macOS `aarch64`
  (`PYTHON.json`) e i loro testi di licenza; URL e SHA-256 dell'archivio.
- V-b: URL e SHA-256 degli archivi `qtbase` e `qtsvg` 6.11.3; elenco delle componenti di terze parti dei moduli Qt
  inclusi (da `qt_attribution.json`).
- V-c: versioni di `pyinstaller` e `pyinstaller-hooks-contrib` per il gruppo `build`: **pyinstaller 6.22.3**
  (2026-09-12) e **pyinstaller-hooks-contrib 2026.8** (2026-09-30), le più recenti con almeno due settimane al
  2026-10-25 (la 2026.9 è del 2026-10-20); licenze (GPL-2.0-or-later con eccezione del bootloader; hooks: Apache-2.0 o
  GPL-2.0, **da verificare** per i file inclusi) e impronte nel `uv.lock` uguali a quelle di PyPI.
- V-d: quali moduli Qt dipendono da `QtDBus`; quale backend di matplotlib usa AstroTwo; se astropy funziona senza
  `astropy/tests`.
- V-e: disposizione di PyInstaller 6 dentro `.app` (dati in `Resources/`, collegamenti da `Frameworks/`) e se
  PyInstaller riscrive i percorsi nelle intestazioni dei `.framework` di Qt (V5).

### 3.12 Firma Developer ID e notarizzazione (A6-b: preparate il 2026-11-10, non eseguite; non per la 1.0, decisione del 2026-11-11)

**Decisione del proprietario del 2026-11-11 (A6-b):** la **1.0 esce senza firma Developer ID e senza
notarizzazione**: si usa il passo 8 della `63` (`.dmg` senza firma Developer ID, app con la firma ad hoc di
`build_app.py`) e si salta il passo 7. Firma Developer ID e notarizzazione arrivano in una versione successiva;
`scripts/sign_notarize.py` e `make_dmg.py --signed` restano come sono, pronti per allora. Quello che segue vale
da quella versione.

**Decisione del proprietario del 2026-11-10:** specifica e script si preparano oggi, **ma non si eseguono**
finché l'account Apple Developer non è pronto. Le credenziali stanno **solo nel Portachiavi** (profilo salvato
di `notarytool`), mai in file, script, log o repository (regola d'oro 5). La beta resta firmata ad hoc (A6);
questa sezione vale dalla prima versione firmata Developer ID.

**Strumento:** `scripts/sign_notarize.py` (fuori dal pacchetto, non incluso nell'app). **Senza `--execute` non
esegue niente**: stampa i comandi (prova a secco) e non legge il Portachiavi. Tre sottocomandi, nell'ordine:

1. **`app`** — firma `dist/AstroTwo.app` (uscita di `build_app.py`, firmata ad hoc) con il certificato «Developer
   ID Application: …» del Portachiavi di login: **dall'interno verso l'esterno**, mai `codesign --deep` per
   firmare (Apple lo sconsiglia): prima ogni file Mach-O fuori dai `.framework` (librerie `.dylib` e moduli `.so`,
   riconosciuti dal numero magico, collegamenti simbolici esclusi), dal più profondo; poi ogni `.framework` di Qt;
   poi l'eseguibile `Contents/MacOS/AstroTwo`; poi l'app. Ogni firma: `--options runtime` (runtime rinforzato,
   obbligatorio per la notarizzazione), `--timestamp` (marca temporale di Apple), `--force`. I **diritti**
   (`ENTITLEMENTS`, scritti in `build/entitlements.plist` solo con `--execute`) vanno sull'eseguibile e sull'app:
   oggi il solo `com.apple.security.cs.allow-unsigned-executable-memory` (ctypes e cffi), **da verificare** alla
   prima firma vera (T19); nessun `disable-library-validation` (stesso certificato per tutto) e nessun
   `get-task-allow`. Poi `codesign --verify --deep --strict` e `codesign -dv` (autorità, Team ID, runtime, marca
   temporale) nel rapporto.
2. **`dmg DMG`** — firma il `.dmg` con lo stesso certificato (`--timestamp`). Il `.dmg` lo crea
   `scripts/make_dmg.py` (§3.10) **dopo** il passo 1; `make_dmg.py --signed` esegue i tre passi nell'ordine.
3. **`notarize DMG`** — `xcrun notarytool submit DMG --keychain-profile astrotwo-notary --wait`; con esito
   `Accepted`: `xcrun stapler staple DMG` (ticket nel `.dmg`), `xcrun stapler validate`, `spctl --assess --type
   open --context context:primary-signature`. Esito rifiutato: il registro di Apple (`notarytool log`) in
   `dist/notary-log.json` e uscita 1. Si notarizza il `.dmg` (che contiene l'app firmata): il ticket copre anche
   l'app, che Gatekeeper verifica in rete alla prima apertura; il ticket si aggiunge al solo `.dmg` (D60-6 (3)).

**Credenziali (una volta, a mano, dal proprietario):** `xcrun notarytool store-credentials astrotwo-notary`
(chiede Apple ID, Team ID e una password specifica per l'app creata su appleid.apple.com, oppure una chiave API di
App Store Connect, e le salva nel Portachiavi); il certificato «Developer ID Application» si importa nel
Portachiavi di login. Lo script conosce solo il **nome** del profilo e del certificato: rifiuta le opzioni
`--password`, `--apple-id`, `--team-id`, `--key`, `--key-id`, `--issuer` (`SIGN_CREDENTIALS_REFUSED`), non legge
variabili d'ambiente né file di credenziali, non scrive credenziali nel rapporto `dist/sign-report.json` (comandi
ed esiti) né nel terminale. Il nome del certificato (nome e Team ID) non è un segreto ma è personale: non si
scrive nel repository; si passa con `--identity` o si trova da solo se ce n'è uno solo.

**Cosa fa il proprietario prima della prima firma (elenco del 2026-11-10, sprint D4c; ogni passo a mano, nel
proprio Terminale, mai dentro una sessione dell'assistente, perché una password scritta lì finirebbe nella
conversazione):**

1. **Account:** iscrizione all'**Apple Developer Program** (developer.apple.com/programs) con un Apple ID con
   autenticazione a due fattori; come persona fisica (il nome che appare nel certificato è quello della persona)
   o come organizzazione (serve il numero D-U-N-S). Quota annuale: **da verificare** sul sito al momento
   dell'iscrizione. Solo il titolare dell'account («Account Holder») può creare i certificati Developer ID.
2. **Strumenti:** Xcode o i Command Line Tools (`xcode-select --install`), che contengono `codesign`,
   `notarytool` e `stapler`; controllo: `xcrun notarytool --version`.
3. **Certificato «Developer ID Application»:** in Xcode → Settings → Accounts → Manage Certificates → «+» →
   **Developer ID Application** (oppure da developer.apple.com → Certificates, con una richiesta creata da
   Accesso Portachiavi). Il certificato con la sua chiave privata va nel **Portachiavi di login** di questo Mac;
   controllo: `security find-identity -v -p codesigning` mostra una riga `"Developer ID Application: <nome>
   (<TEAMID>)"`. Una copia di riserva della chiave privata (file `.p12` con password) va tenuta fuori dal
   repository.
4. **Password specifica per l'app:** account.apple.com → Accesso e sicurezza → Password specifiche per le app →
   nuova password (per esempio «AstroTwo notarytool»). Non si scrive in nessun file.
5. **Profilo nel Portachiavi:** `xcrun notarytool store-credentials astrotwo-notary --apple-id <Apple ID>
   --team-id <TEAMID>`; il comando **chiede** la password specifica (non scriverla sulla riga di comando) e
   salva tutto nel Portachiavi di login con il nome `astrotwo-notary`. Controllo senza segreti:
   `xcrun notarytool history --keychain-profile astrotwo-notary` (elenco degli invii, vuoto la prima volta).
6. Dire a Claude Code che l'account è pronto: si esegue la sequenza sotto e la prova T19.

**Quando l'account è pronto (sequenza):** `build_app.py` → `make_dmg.py --signed` (prova a secco) →
`make_dmg.py --signed --execute` (firma dell'app, `.dmg`, firma e notarizzazione del `.dmg`, impronta; §3.10) →
prova T19 → `A6-b` decisa. I sottocomandi di `sign_notarize.py` restano usabili uno per uno.

## 4. Cosa NON fa

- Non pubblica niente: né sito, né server, né GitHub (passi del rilascio: `63`). Il `.dmg` lo crea
  `scripts/make_dmg.py` (§3.10) solo con `--execute`.
- Non firma con un certificato Developer ID e non notarizza (A6, rinviata): `scripts/sign_notarize.py` è
  preparato (§3.12) ma **non eseguito** finché l'account Apple Developer non è pronto (decisione del 2026-11-10);
  la 1.0 esce senza (A6-b, decisione del 2026-11-11).
- Non produce app per Intel, `universal2`, Windows o Linux.
- Non cambia `uv.lock` né aggiorna dipendenze, salvo aggiungere il gruppo `build` (PyInstaller).
- Non installa niente nel sistema dell'utente e non scrive dentro l'app costruita.
- Non aggiorna da solo l'app (nessun aggiornamento automatico nella v1).
- Non tocca il Portachiavi durante la costruzione né nei test automatici; l'autocontrollo lo usa solo con
  `--self-check-keychain`, eseguito a mano (§7).
- Non modifica le librerie Qt (§3.7 punto 4) né il kernel della NAIF.
- Non inventa testi di riconoscimento: quelli "da verificare" in `01` §6.1 restano segnati così nella finestra.

## 5. Livello e dipendenze

- **Livello:** distribuzione (60–69). Non è un livello dell'app: impacchetta i livelli 1–3 e l'interfaccia.
  Funziona senza IA come l'app.
- **Dipende da:** `01-architettura.md` (§6, §6.1: identificativo, licenze, requisiti), `02-convenzioni.md` (DC4),
  `40-ui-finestra-principale.md` (menu, About, traduzioni), `41-ui-visualizzatore-cielo.md` (`first_shown`, P5),
  `31-ia-chiavi-portachiavi.md` (backend macOS, `KeychainKeys` con servizio di prova), `19-core-dati-planetari.md`
  (kernel NAIF), `04-cache.md` (cartella della cache, fuori dall'app); `uv.lock`, `THIRD_PARTY_LICENSES`.
- **Usato da:** nessuno (il 60b userà `dist/AstroTwo.app`).

## 6. Input e output

| Direzione | Nome | Tipo | Unità / formato | Note |
|---|---|---|---|---|
| in | `uv.lock`, `pyproject.toml` | file | TOML | versioni bloccate, gruppo `build`, `[tool.astrotwo.bundle] build` |
| in | sorgenti `src/astrotwo/` e dati | file | — | §3.4 |
| in | `LICENSE`, `NOTICE`, `THIRD_PARTY_LICENSES` | file | testo UTF-8 | copiati senza modifiche |
| in | `assets/icon/AstroNew.svg` | file, facoltativo | SVG 1024×1024 | §3.6 |
| in | opzioni dello script | riga di comando | `--allow-dirty`, `--skip-tests`, `--keep-build` | §3.3, §7 |
| out | `dist/AstroTwo.app` | pacchetto macOS | `.app` arm64, firmato ad hoc | §3.4 |
| out | `dist/build-report.json` | file | JSON UTF-8 | §3.3 punto 10; dimensioni in byte e MB, tempi in secondi |
| out | `build/` | cartella di lavoro | — | ambiente, specifica, icona; cancellata a ogni costruzione |
| out | codice di uscita dello script | intero | 0 riuscita, 1 controllo fallito, 2 prerequisito mancante | — |

## 7. Interfaccia pubblica

**Strumento di costruzione** — `scripts/build_app.py` (fuori dal pacchetto, non incluso nell'app):

- **`main`** — esegue i passi di §3.3; opzioni `--allow-dirty`, `--skip-tests`, `--keep-build` (non cancella
  `build/env` se esiste ed è stato creato dallo stesso `uv.lock` e dallo stesso Python, per prove ripetute;
  dichiarato nel rapporto); restituisce il codice di uscita di §6.
- **`spec_text`** — testo della specifica di PyInstaller generata (dati, metadati, esclusioni, `Info.plist`).
- **`keep_entry`** — filtro dei file di Qt (plugin, traduzioni, QML) di §3.4–§3.5, usato dalla specifica generata.
- **`make_iconset`** — PNG dell'iconset da un SVG con `QSvgRenderer` (§3.6).
- **`minimum_macos`** — massimo dei `minos` dei Mach-O di una cartella.
- **`check_bundle`** — controlli V1–V10 su un'app; restituisce l'elenco degli esiti (nome, `ok`/`failed`/`not_run`,
  dettaglio). Usabile anche da solo su un'app già costruita (`--check-only dist/AstroTwo.app`).

**Firma e notarizzazione** — `scripts/sign_notarize.py` (§3.12; fuori dal pacchetto): **`main`** (sottocomandi
`app`, `dmg`, `notarize`; `--execute`, `--identity`, `--profile`; senza `--execute` prova a secco), **`signing_order`**
(codice da firmare dall'interno verso l'esterno), **`app_plan`**, **`dmg_plan`**, **`notarize_plan`** (comandi),
**`developer_identities`** e **`choose_identity`** (certificato dall'uscita di `security find-identity`),
**`check_no_credentials`**, **`ENTITLEMENTS`**, **`KEYCHAIN_PROFILE`** (`astrotwo-notary`).

**Immagine disco** — `scripts/make_dmg.py` (§3.10; fuori dal pacchetto): **`main`** (`--execute`, `--app`,
`--signed`, `--identity`, `--profile`; senza `--execute` prova a secco), **`version`**, **`dmg_path`**,
**`volume_name`**, **`create_steps`**, **`build_plan`** (con i piani di `sign_notarize.py` se `signed`),
**`run_plan`**, **`sha256_file`**, **`FILESYSTEM`** (`HFS+`), **`FORMAT`** (`UDZO`).

**Nel pacchetto** — `src/astrotwo/app_bundle.py` (nuovo file, corrispondenza di questo `.md` nel codice dell'app):

- **`is_bundled`** — vero se il codice gira dentro l'app costruita (PyInstaller, `sys.frozen`).
- **`license_files`** — percorsi di `LICENSE`, `NOTICE`, `THIRD_PARTY_LICENSES`, `SOURCES.txt` e di
  `BUILD_INFO.json` (quando c'è), nell'app o nel progetto (§3.9).
- **`sources_text`** — testo di `SOURCES.txt` (generato dallo script per l'app; nello sviluppo, stessa funzione).
- **`self_check(keychain=False)`** — rapporto JSON (voci con nome, `ok`/`failed` e dettaglio): Python e
  `sys.path` dentro l'app; importazione di tutti i moduli di `astrotwo` (`pkgutil.walk_packages`); file di §3.4
  presenti e leggibili; percorsi di `QLibraryInfo` dentro l'app; plugin `cocoa` e SVG caricabili; `qtbase_it.qm`
  e `astrotwo_it.qm` caricabili; `certifi.where()` dentro l'app; dati IERS di `astropy-iers-data` leggibili;
  kernel NAIF caricato dal `19`; backend macOS di `keyring` caricabile **senza** accedere al Portachiavi; cartella
  della cache (`04`) fuori dall'app. Con `keychain=True` (solo a mano): con `KeychainKeys(service=
  "dev.pages.astrotwo.selfcheck")` del `31` scrive, rilegge e cancella una chiave di prova, mai quella delle
  chiavi vere (`dev.pages.astrotwo.ai`).
- **`main`** — punto d'ingresso dell'app: `--self-check` e `--self-check-keychain` stampano il rapporto ed
  escono (0 se tutto `ok`, 1 altrimenti) senza aprire finestre; `--quit-after-first-view` avvia l'app normale ed
  esce dopo il primo `first_shown` del `41` scrivendo `astrotwo: first_view` (per V7), tramite il parametro
  `on_first_view` di `astrotwo.ui.main_window.main` (funzione chiamata con l'applicazione alla prima vista);
  `--gl-probe` (dal 2026-12-17, D65-13, controllo W7 dei pacchetti di Windows: `65` §3.12) apre un contesto OpenGL
  con il disegno software di D65-8 e il formato del cielo (4.1 core) su una superficie fuori schermo e stampa
  `{"ok", "platform", "version", "profile", "renderer", "gl_version", "required", "modules"}` (uscita 0 solo se il
  contesto è almeno 4.1 core e software; su macOS, senza ripiego software, `ok` è falso; non si usa nel `.dmg`);
  `--smoke-profile <cartella>` (dal 2026-11-13, D62-2) esegue la prova di fumo V10 (`astrotwo.smoke_profile.run`,
  rapporto JSON `{"ok", "checks", "errors", "missing"}`; uscita 0 solo se riuscita); senza opzioni chiama
  `astrotwo.ui.main_window.main`.

**Interfaccia** — `src/astrotwo/ui/licenses_dialog.py` (nuovo file, parte di §3.9 e del `40`):

- **`LicensesDialog`** — finestra delle Licenze con le quattro schede di §3.9.

## 8. Librerie e standard di riferimento

| Libreria / standard | Uso nel modulo | Motivazione |
|---|---|---|
| PyInstaller 6.22.3 + pyinstaller-hooks-contrib 2026.8 (gruppo `build`) | costruzione dell'`.app` (`onedir` + `BUNDLE`) | A2: stesso ambiente di `uv.lock`, ricostruzione senza rete, Qt in `.framework` separati, hook pronti per PySide6 e per le librerie scientifiche; bootloader con eccezione di licenza per distribuire |
| uv (`uv python install`, `uv sync --frozen`) | Python 3.12.16 di python-build-standalone e ambiente bloccato | A4; Python costruito per una versione di macOS più vecchia di quella minima delle ruote (da verificare con V-a), senza librerie di Homebrew |
| `codesign`, `iconutil`, `sips`, `otool`, `ditto` (macOS) | firma ad hoc, icona, controlli Mach-O, copie | strumenti di sistema, nessuna dipendenza in più |
| `packaging` | confronto delle due forme della versione | già dipendenza di sviluppo |
| Info.plist (Apple, Bundle Programming Guide) | chiavi di §3.2 | standard del sistema |
| LGPL-3.0 (§4, §6), GPL-3.0 (§6) | §3.7 | `01` §6.1 |

**Confronto con Briefcase (fatto il 2026-10-25, scelta del proprietario: PyInstaller).** Briefcase (BSD-3)
copierebbe le ruote senza modifiche in `site-packages` (Qt più facile da sostituire, nessun dato da dichiarare), ma
usa un proprio Python, installa le librerie con pip dai propri `requires` invece che da `uv.lock`, ha bisogno della
rete a ogni costruzione pulita e produce un'app più grande. PyInstaller invece chiede di dichiarare i dati, e per
questo ci sono i controlli V4 e V5.

## 9. Regole e vincoli

- **Riproducibilità:** due costruzioni dallo stesso commit, dallo stesso `uv.lock` e dallo stesso Python danno
  un'app con gli stessi file, a parte la firma, `BUILD_INFO.json` (data) e i file con data di PyInstaller.
  `BUILD_INFO.json` permette di risalire a commit, lock e strumenti.
- **Nessuna chiave API** né dato dell'utente nell'app, nel rapporto o in `build/` (regola d'oro 5): lo script non
  legge il Portachiavi, `QSettings` né la cache.
- **Nessuna scrittura nell'app** in esecuzione (V6): cache in `~/Library/Caches/AstroTwo/` (`04`), impostazioni in
  `~/Library/Preferences/` (`QSettings`), sessioni dove le salva l'utente; nessun `.pyc` scritto
  (`sys.dont_write_bytecode` impostato all'avvio dall'app costruita).
- **Le versioni nell'app sono quelle di `uv.lock`**; il Python è quello fissato in §3.3 punto 2.
- **Licenze:** §3.7; ogni nuova dipendenza o file incluso aggiorna `THIRD_PARTY_LICENSES` nello stesso commit
  (`01` §6).
- **Nessun numero scientifico** viene calcolato qui; l'autocontrollo verifica che i dati ci siano, non i loro
  valori (quelli li verificano i test dei moduli, eseguiti al passo 4 nello stesso ambiente).

## 10. Casi limite ed errori

Lo script scrive i suoi messaggi in italiano sul terminale (è uno strumento di sviluppo, fuori dal catalogo dei
messaggi dell'app); l'app costruita usa il catalogo (`40` §3.7.1).

| Caso limite | Comportamento | Identificatore errore |
|---|---|---|
| Mac Intel o macOS non `arm64` | lo script si ferma, uscita 2 | `BUILD_UNSUPPORTED_PLATFORM` (script) |
| `uv`, `codesign` o `iconutil` mancanti | si ferma dicendo quale strumento manca e come installarlo, uscita 2 | `BUILD_TOOL_MISSING` (script) |
| Modifiche non salvate in git | si ferma, salvo `--allow-dirty` (dichiarato in `BUILD_INFO.json`) | `BUILD_DIRTY_TREE` (script) |
| `uv.lock` non aggiornato rispetto a `pyproject.toml` | `uv sync --frozen` fallisce: si ferma | `BUILD_LOCK_MISMATCH` (script) |
| Python 3.12.16 non scaricabile (rete assente, primo uso) | si ferma; con il Python già installato da uv la costruzione non usa la rete | `BUILD_PYTHON_UNAVAILABLE` (script) |
| Un test fallisce in `build/env/` | si ferma, uscita 1 | `BUILD_TESTS_FAILED` (script) |
| `THIRD_PARTY_LICENSES` non aggiornato | si ferma, uscita 1 | `BUILD_LICENSES_OUTDATED` (script) |
| Qt di versione diversa da quella dei link di `SOURCES.txt` | si ferma, uscita 1 | `BUILD_QT_VERSION_MISMATCH` (script) |
| Icona mancante | costruisce senza icona, avviso nel rapporto | `BUILD_ICON_MISSING` (avviso) |
| Repository non ancora pubblico o tag non ancora creato (D60-1) | costruisce, avviso nel rapporto (si controlla solo che il tag esista in locale; la visibilità del repository non si controlla dalla rete) | `BUILD_SOURCE_NOT_PUBLIC` (avviso) |
| Un controllo V1–V6 o V8 fallisce | app rinominata `AstroTwo-FAILED.app`, uscita 1 | `BUILD_CHECK_FAILED` con il nome del controllo |
| V7 senza schermo | "non eseguito" con il motivo, nessun fallimento | — |
| Nell'app: file di licenza mancante | la scheda mostra il messaggio, nessun blocco | `LICENSE_FILE_MISSING` (catalogo, `en`/`it`, parametri `file`, `path`) |
| Nell'app: voce dell'autocontrollo fallita | rapporto con la voce `failed` e il dettaglio, uscita 1 | — (rapporto JSON) |
| Prima apertura di una chiave salvata da un altro programma (es. il `.venv` di sviluppo) o da una costruzione precedente | macOS chiede all'utente di permettere l'accesso al Portachiavi: la firma ad hoc cambia a ogni costruzione, quindi la richiesta torna dopo ogni nuova app. Non è un errore del `31`; si spiega nel testo del sito (60b) | — |
| App scaricata (con l'attributo di quarantena) | Gatekeeper la blocca: "Apri comunque" (A6, 60b) | — |
| Firma (§3.12): opzione di credenziali sulla riga di comando | rifiutata, nessun comando eseguito, uscita 2 | `SIGN_CREDENTIALS_REFUSED` (script) |
| Firma: nessun certificato «Developer ID Application», più di uno senza `--identity`, o nome non valido/assente | si ferma, uscita 2 | `SIGN_IDENTITY_MISSING`, `SIGN_IDENTITY_AMBIGUOUS`, `SIGN_IDENTITY_INVALID` (script) |
| Firma: app non costruita o `.dmg` assente | si ferma, uscita 2 | `SIGN_APP_MISSING`, `SIGN_DMG_MISSING` (script) |
| Firma: un comando fallisce (`codesign`, `notarytool`, `stapler`, `spctl`) | si ferma al primo, uscita 1, uscita del comando nel rapporto; notarizzazione rifiutata → registro di Apple in `dist/notary-log.json` | — (rapporto) |

## 11. Esposizione all'IA

Non applicabile: è la costruzione dell'app, non uno strumento che l'IA può invocare. La finestra Licenze non è un
comando del `05`.

## 12. Test di accettazione

Test automatici in `tests/` (di default, senza rete né Portachiavi), salvo quelli segnati "costruzione", che girano
dentro lo script (§3.8) o a mano sull'app costruita.

| # | Descrizione | Passi | Atteso | Verifica |
|---|---|---|---|---|
| T1 | Versione coerente | leggere `pyproject.toml` e `astrotwo.__version__` | `Version("0.1.0b1") == Version("0.1.0-beta.1")`; `__version__` è SemVer valido | test |
| T2 | Specifica generata | `spec_text` con un progetto finto | contiene i dati di §3.4, le esclusioni di §3.5, `dev.pages.astrotwo`, `CFBundleShortVersionString` `0.1.0`, `CFBundleVersion` `1`, nessun percorso assoluto del progetto nell'`Info.plist` | test |
| T3 | macOS minimo | `minimum_macos` su una cartella con Mach-O di `minos` noti (copiati da librerie di sistema o della ruota) | il massimo | test |
| T4 | Riferimenti esterni (V2) | `check_bundle` V2 su una cartella con un Mach-O che punta a `/opt/homebrew` | V2 `failed` con il file e il percorso | test |
| T5 | Licenze nello sviluppo | `license_files()` nel progetto | i quattro file trovati; `sources_text` contiene gli URL di PySide6 e Qt 6.11.3 e la frase sulla sostituzione di Qt | test |
| T6 | Finestra Licenze | aprire la voce di menu (pytest-qt, `offscreen`), in inglese e in italiano | quattro schede; testo di `LICENSE` uguale al file; la scheda dei crediti contiene i testi di SIMBAD e DSS di `01` §6.1; voce subito dopo About | ispezione dei widget |
| T7 | File di licenza mancante | `license_files` puntato a una cartella senza `SOURCES.txt` | la scheda mostra `LICENSE_FILE_MISSING` con nome e percorso | test |
| T8 | About ridotto | aprire About | versione `0.1.0-beta.1`, copyright, pulsante Licenses… che apre la finestra | test |
| T9 | Autocontrollo nello sviluppo | `self_check()` senza Portachiavi nel `.venv` | voci comuni `ok` (moduli, dati, traduzioni, kernel, backend caricabile); le voci "dentro l'app" sono `not_bundled` | test |
| T10 | Autocontrollo e Portachiavi | `self_check()` senza `keychain=True` con un backend finto che fallisce se usato | il backend non viene mai chiamato | test |
| T11 | `THIRD_PARTY_LICENSES` | `third_party_licenses.py --check` | contiene le sezioni Python (PSF + componenti di python-build-standalone), Qt (attribuzioni di `qtbase`/`qtsvg`), bootloader di PyInstaller | test esistente esteso |
| T12 | Costruzione completa | `uv run python scripts/build_app.py` su un albero pulito | uscita 0; V1–V6, V8, V9, V10 `ok`; V7 `ok` con schermo; rapporto con dimensione e tempi | costruzione |
| T13 | App autonoma | V4 con `env -i`, poi a mano: `.venv` rinominato, `uv` fuori dal `PATH`, app copiata in un'altra cartella, doppio clic | l'app si apre, il cielo HiPS si carica (con rete), nessun errore nel pannello Messaggi | a mano, esito nel registro |
| T14 | Portachiavi nell'app | a mano: `AstroTwo.app/Contents/MacOS/AstroTwo --self-check-keychain` | voce `keychain_roundtrip` `ok`; nessuna voce rimasta con servizio `dev.pages.astrotwo.selfcheck` | a mano |
| T15 | Nessuna scrittura (V6) | impronte prima/dopo V4 e V7 | identiche | costruzione |
| T16 | Qt non modificato (V5) | binari Qt dell'app contro la ruota, tolte le firme | identici | costruzione |
| T18 | Icona | `make_iconset` su `assets/icon/AstroNew.svg` in una cartella temporanea | dieci PNG con le dimensioni di `iconutil`, non vuote; `.icns` creato | test (salta se `iconutil` manca) |
| T19 | Firma Developer ID e notarizzazione (§3.12) | test (sempre): identità dall'uscita di `security`, ordine di firma su un'app finta, opzioni `--options runtime --timestamp` senza `--deep`, diritti minimi, profilo del Portachiavi e nessuna credenziale nei comandi, opzioni di credenziali rifiutate, prova a secco che non esegue né scrive niente; **a mano, con l'account pronto**: la sequenza di §3.12 con `--execute`, poi l'app scaricata da un altro Mac si apre con doppio clic senza «Apri comunque» | test: tutto come atteso, nessun comando eseguito; a mano: `Accepted`, `stapler validate` e `spctl` riusciti; se l'app non parte col runtime rinforzato, il diritto mancante si aggiunge solo con la prova, scritto qui | `tests/test_sign_notarize.py`; prova a mano **non ancora eseguita** |
| T20 | `.dmg` con `hdiutil` (§3.10) | test (sempre, `tests/test_make_dmg.py`): app finta, nessun comando eseguito; ordine dei passi senza e con `--signed`; prova a secco senza app; `.dmg` esistente mai sovrascritto; credenziali rifiutate; percorso `--execute` con strumenti finti e impronta scritta; cartella di lavoro fuori da `build/` rifiutata; cartella data a `hdiutil` con **solo** `AstroTwo.app` (copiata) e il collegamento `Applications` → `/Applications` (D60-7). A mano, al primo rilascio (`63` passo 8): `make_dmg.py --execute`, aprire il `.dmg`, trascinare l'app su Applicazioni, avvio | test: tutto come atteso; a mano: `.dmg` montabile con l'app e il collegamento, `shasum -a 256 -c` sull'impronta | test e prova a mano |
| T21 | Prova di fumo e esclusioni (V10, D62-2) | `tests/test_smoke_profile.py` (sempre): la prova in un processo a parte con `offscreen` e senza rete; la stessa prova con `backend_qtagg` reso non importabile; analisi degli `import` di `src/astrotwo` (anche nelle funzioni); importazione di tutti i moduli | la prova passa (cinque sezioni «done», pulsanti attivi, esportazioni e catalogo SED) senza caricare moduli esclusi; senza `backend_qtagg` fallisce come il build 7; nessun import né modulo caricato tra le esclusioni | test |
| T17 | Ripetibilità | due costruzioni di seguito dallo stesso commit | stessi file (stesso elenco e stesse impronte), tranne firma, `BUILD_INFO.json` e file con data | a mano, una volta |

## 13. Decisioni aperte

- **A2 — Strumento di costruzione: DECISA il 2026-10-25** dal proprietario: **PyInstaller** (`onedir` + `BUNDLE`),
  dopo il confronto con Briefcase di §8. Per il `.dmg` lo strumento si decide nel 60b (orientamento `dmgbuild`).
- **A6 — Firma e notarizzazione: DECISA per la prima beta il 2026-10-25** dal proprietario: niente Apple Developer
  Program; firma **ad hoc** soltanto, **nessuna notarizzazione**; il sito spiegherà "Apri comunque". **Firma
  Developer ID e notarizzazione: RINVIATE** (voce `A6-b` in `decisioni-aperte.md`, Gruppo 3), da riprendere prima
  di una versione non beta.
- **A6-b — Firma Developer ID e notarizzazione per la 1.0: DECISA dal proprietario il 2026-11-11:** la 1.0 esce
  **senza** firma Developer ID e **senza** notarizzazione (firma ad hoc, «Apri comunque» spiegato in
  `docs/installation.md` e nelle note di rilascio); passo 8 della `63`, passo 7 saltato. Firma Developer ID e
  notarizzazione in una versione successiva, con `scripts/sign_notarize.py` e `make_dmg.py --signed` invariati
  (§3.12, prova T19 allora). Tolta da `decisioni-aperte.md`.
- **Python dell'app: DECISO il 2026-10-25** dal proprietario: CPython 3.12 di python-build-standalone gestito da uv,
  ambiente separato da `uv.lock`, test eseguiti in quell'ambiente; macOS minimo letto dai binari (15.0 con PySide6 6.11.3).
- **Versione: DECISA il 2026-10-25** dal proprietario: §3.2.
- **Icona: DECISA il 2026-10-25** dal proprietario: la fornisce il proprietario, consegnata lo stesso giorno in
  `assets/icon/AstroNew.svg` (§3.6); disegno originale del proprietario, licenza GPL-3.0-or-later.
- **D60-1 — Sorgente di AstroTwo per la GPL-3.0 (§6): DECISA il 2026-10-25** dal proprietario: **(a) + (b)** —
  repository GitHub pubblico `https://github.com/guidogg13/AstroTwo` con un tag per ogni versione
  (`v0.1.0-beta.1`) e archivio del sorgente (`git archive` del commit) accanto al `.dmg`. Oggi il repository è
  privato: il proprietario lo renderà pubblico al momento della pubblicazione (prima del 60b non serve).
  `SOURCES.txt` riporta l'indirizzo del repository, il tag della versione e il commit; finché il repository non è
  pubblico la costruzione scrive l'avviso `BUILD_SOURCE_NOT_PUBLIC` nel rapporto (non bloccante nel 60a). Opzioni
  che c'erano: (a) repository pubblico con tag; (b) archivio accanto al `.dmg`; (c) offerta scritta.
- **D60-2 — Scelte minori: CONFERMATE dal proprietario il 2026-10-25:** numero di build in `[tool.astrotwo.bundle]`; `--skip-tests`,
  `--allow-dirty` e `--keep-build` come opzioni dichiarate nel rapporto; voce Licenze nel menu dell'app (non in
  Help); V7 e V9 riportati senza bloccare.
- **D60-3 — V5 fallito alla prima costruzione: DECISA il 2026-10-25** dal proprietario: **(b)** — dopo PyInstaller
  i binari di Qt si sostituiscono con le copie esatte della ruota (universali, intestazioni originali) e l'app si
  firma di nuovo (§3.3 punto 8); circa 25–30 MB in più. Causa: PyInstaller toglie la parte `x86_64` e riscrive
  `LC_ID_DYLIB` e `LC_RPATH` (codice `arm64` identico). Opzione scartata: (a) accettare la modifica e dichiararla in
  `SOURCES.txt`.

- **D60-5 — Pin di python-build-standalone aggiornato: DECISA il 2026-11-04** dal proprietario: Python dell'app
  **CPython 3.12.16, python-build-standalone `20261026`** (archivio `install_only_stripped`, SHA-256
  `353d5f1b4fd2715e7053f12f068435d5bbad16b91e057006b5d01e0925709a7e`; archivio `pgo+lto-full` delle licenze
  `016758f4881e5f71d63eddfbcdd53f25c5a9152435a863e4dc0770758eae32c3`, uguali a `SHA256SUMS` del rilascio). Motivo: la
  release `20261003` (Python 3.12.15) non è più offerta da uv, che installa oggi per Python 3.12 la `20261026`
  (3.12.16): il controllo `BUILD_PYTHON_UNAVAILABLE` fermava la costruzione e il workaround (download a mano, file
  `BUILD` scritto a mano, `UV_PYTHON_INSTALL_DIR`) non era riproducibile. Con il pin sulla release che uv installa, la
  costruzione parte con il solo `uv run python scripts/build_app.py`. Verificato: i nove testi di licenza della cartella
  `python/licenses/` sono identici a quelli già in `scripts/licenses/python/`, e `libpython` è sempre condivisa con le
  stesse componenti; nessun avviso di licenza cambia tranne la versione. Un nuovo aggiornamento si fa solo su richiesta
  esplicita.
- **D60-4 — macOS minimo 26.0 per colpa della ruota di PySide6 6.12.0: DECISA il 2026-11-04** dal proprietario:
  **(b)** — downgrade a **PySide6 6.11.3** (`pyside6-essentials` e `shiboken6` fissati a `==6.11.3`), che porta il
  minimo reale a **macOS 15.0**. Motivo: i moduli di collegamento di PySide6 e shiboken6 6.12.0 sono compilati con
  `minos 26.0` (con ogni probabilità senza `MACOSX_DEPLOYMENT_TARGET`: la ruota è etichettata `macosx_14_0` e Qt 6.12
  dichiara 14.4), quindi `LSMinimumSystemVersion` era 26.0 e su macOS 14 e 15 dyld rifiuta di caricarli. L'indagine
  A1 ha misurato con 6.11.3: binding `minos 15.0`, Qt e plugin 13.0, numpy e scipy 14.0; 154 test di `tests/ui` passati
  in un ambiente isolato. Opzioni scartate: (a) accettare macOS 26 come minimo; (c) aspettare una ruota 6.12 corretta
  (la segnalazione al progetto Qt for Python resta da fare, a cura del proprietario). Conseguenze: tutti i riferimenti
  a PySide6/Qt 6.12.0 diventano 6.11.3 (URL e SHA-256 dei sorgenti in §3.7, avvisi di Qt rigenerati da `qtbase`
  6.11.3: cambiano le versioni di Vulkan Memory Allocator, FreeType, HarfBuzz, libpng, MD4C, PCRE2 e sparisce la voce
  XSVG); D60-3 riconfermata (Qt copiato dalla ruota senza modifiche, controllo V5). Quando una ruota 6.12.x
  corretta sarà disponibile si potrà risalire con una nuova decisione. Il minimo 15.0 sul sito lo aggiorna il
  proprietario dopo la release.

- **D60-6 — Scelte minori della firma Developer ID e della notarizzazione: APPROVATE dal proprietario il
  2026-11-10** (i diritti minimi si verificano alla prima firma vera, T19; il punto (5) superato dal 60b:
  `.dmg` creato da `scripts/make_dmg.py`, §3.10). Testo della proposta: (1) script separato `scripts/sign_notarize.py`, prova a secco senza `--execute`;
  (2) diritti minimi: solo `allow-unsigned-executable-memory`, da verificare alla prima firma; (3) si notarizza
  il `.dmg` e il ticket si aggiunge al solo `.dmg` (l'app è coperta dallo stesso invio, verifica in rete alla
  prima apertura); alternativa: notarizzare prima l'app (zip), aggiungere il ticket all'app e poi creare il
  `.dmg`, un invio in più; (4) nome del profilo `astrotwo-notary`; (5) il `.dmg` resta creato a mano finché il 60b
  non decide lo strumento.

- **D62-2 (dal `62`) — Esclusioni e prova di fumo: DECISA dal proprietario il 2026-11-13** (proposta (a) più la prova
  di fumo): §3.4 (plugin `offscreen`), §3.5 (backend di matplotlib, prove sulle esclusioni), §3.8 (V10), §7
  (`--smoke-profile`), T21. Modifica del file approvato autorizzata dalla decisione, annotata nel registro.

- **D60-7 — Scelte minori del `.dmg`: APPROVATE dal proprietario il 2026-11-11** (proposte da Claude Code il
  2026-11-10, sprint D5c, confermate tutte e cinque così come sono; in più il proprietario chiede che dentro il
  `.dmg` ci sia il collegamento simbolico ad `/Applications`, già creato da `make_dmg.py`, ora controllato da un
  test sul contenuto della cartella preparata per `hdiutil`, §3.10 punto 2, T20; nessuna finestra
  personalizzata):
  (1) file system HFS+ e formato UDZO (zlib), leggibili da ogni macOS supportato (APFS e ULFO/ULMO possibili, più
  recenti); (2) nome `AstroTwo-<versione SemVer>.dmg` e volume «AstroTwo <versione>», come i `.dmg` delle beta;
  (3) nessuna personalizzazione della finestra del `.dmg` (sfondo, posizioni delle icone, licenza all'apertura);
  (4) impronta SHA-256 in un file `.sha256` accanto al `.dmg`; (5) un `.dmg` esistente non si sovrascrive mai.

## 14. Registro modifiche

| Data | Chi | Cosa è cambiato |
|---|---|---|
| 2026-10-25 | Claude Code | Creazione del file (stato: bozza), sprint 60a. Decisioni del proprietario del 2026-10-25: A2 (PyInstaller, dopo il confronto con Briefcase), A6 (firma ad hoc senza notarizzazione per la prima beta; Developer ID rinviata), Python di python-build-standalone gestito da uv, forma della versione (`0.1.0b1` / `0.1.0-beta.1`, build `1`), icona fornita dal proprietario. Parte A (app) completa; parte B (`.dmg`, 60b) da completare. Aperte D60-1, D60-2, D60-3. |
| 2026-10-25 | Claude Code | **Approvato dal proprietario** (stato `approvato`). Icona: disegno originale del proprietario, GPL-3.0-or-later (§3.6). D60-1 decisa (a) + (b): repository GitHub pubblico con tag per versione e archivio del sorgente accanto al `.dmg` (§3.7, §10, §13). D60-2 confermata. |
| 2026-10-25 | Claude Code | Codice dello sprint 60a: verifiche V-a…V-e fatte (§3.7, §3.11); D60-3 aperta dal fallimento di V5 alla prima costruzione e decisa (b) dal proprietario (§3.3 punto 8, §3.7 punto 4, §13); V7 misura fino alla riga `first_view`, `on_first_view` di `main_window.main`, `keep_entry` (§3.8, §7). Stato `approvato` invariato. |
| 2026-10-25 | Claude Code | **Costruzione e verifica dello sprint 60a (commit `3b697a7`, albero pulito, nessuna opzione):** 943 test di default passati in `build/env` (Python 3.12.15 di python-build-standalone); V1–V9 tutti `ok`: firma ad hoc, nessun riferimento esterno, autocontrollo in ambiente vuoto, 14 binari di Qt uguali alla ruota (tolta la firma, D60-3), nessuna scrittura nell'app, avvio, licenze. **Dimensione 248,1 MB** (260 100 096 byte; PySide6 82,7 MB di cui Qt 50,3, scipy 32,8, Pillow 11,5). **Avvio fino alla prima vista: 2,59 s a freddo, 1,96 s a caldo** (eseguibile, ambiente vuoto con HOME temporanea, cache vuota, iMac di sviluppo); lancio con `open` riuscito. Prove a mano: T13 — `.venv` rinominato, `uv` fuori dal `PATH`, app copiata fuori dal progetto e aperta con `open`: scaricati in HTTPS i 12 tile di ordine 0 di DSS2 (cielo intero), `properties` e `Moc.fits`; copia identica prima e dopo (1951 file); T14 — `--self-check-keychain` con il Portachiavi di login: `keychain_roundtrip` ok, nessuna voce rimasta. Controlli V4 e V7 con HOME temporanea (con la HOME vera l'app leggeva la chiave del profilo IA e macOS chiedeva il permesso, §10). Aperta D60-4 (macOS minimo 26.0 per la ruota di PySide6). T17 (ripetibilità) non ancora eseguito. Stato `approvato` invariato. |
| 2026-11-04 | Claude Code | **Sprint A1b, D60-4 decisa (b):** PySide6/shiboken6 6.12.0 → **6.11.3** per portare il minimo reale a macOS 15.0 (§3.1, §3.7, §13); sorgenti e SHA-256 6.11.3 verificati (MD5 uguali a `md5sums.txt` per `qtbase` e `qtsvg`); avvisi di Qt rigenerati (7 versioni cambiate, XSVG tolta); D60-3 riconfermata. Stato `approvato` invariato. |
| 2026-11-04 | Claude Code | **Sprint A1c, D60-5 decisa:** pin di python-build-standalone da `20261003` (3.12.15) a `20261026` (3.12.16), la release che uv installa oggi per Python 3.12; SHA-256 verificati sull'archivio ufficiale; testi di licenza identici; eliminato il workaround (`UV_PYTHON_INSTALL_DIR`, `BUILD` a mano). §3.3, §3.11, §9, §13 aggiornati. Stato `approvato` invariato. |
| 2026-11-10 | Claude Code | **Decisione del proprietario del 2026-11-10 (A6-b: preparare, non eseguire):** nuovo §3.12 (firma Developer ID dall'interno verso l'esterno con runtime rinforzato e marca temporale, firma del `.dmg`, notarizzazione con `notarytool --keychain-profile`, ticket, controlli; credenziali solo nel Portachiavi, opzioni di credenziali rifiutate), §4, §7, §10 (cinque righe), §12 T19, §13 D60-6 (scelte minori da confermare). Codice: `scripts/sign_notarize.py` (prova a secco senza `--execute`), test `tests/test_sign_notarize.py`; **nessun comando di firma o notarizzazione eseguito**. Stato `approvato` invariato. |
| 2026-11-10 | Claude Code | **Sprint D4c (brief del proprietario del 2026-11-10, punto f):** §3.12 — elenco dei passi del proprietario prima della prima firma (Apple Developer Program, strumenti, certificato «Developer ID Application» nel Portachiavi di login, password specifica per l'app, profilo `astrotwo-notary` salvato con `notarytool store-credentials`, controlli senza segreti). Nessun comando eseguito. Stato `approvato` invariato. |
| 2026-11-10 | Claude Code | **Sprint D5c (decisioni del proprietario del 2026-11-10):** parte B (60b) scritta: §3.10 con `hdiutil` e `scripts/make_dmg.py` (prova a secco senza `--execute`, collegato a `sign_notarize.py` con `--signed`), §3.12 passo 2 e sequenza, §4, §7, T20; **D60-6 approvata** (diritti minimi da verificare alla prima firma vera); nuova **D60-7** (scelte minori del `.dmg`). Codice: `scripts/make_dmg.py`, `tests/test_make_dmg.py`; nessun `.dmg` creato. Stato `approvato` invariato. |
| 2026-11-11 | Claude Code | **Sprint D6 (decisione del proprietario del 2026-11-11):** **D60-7 approvata** (HFS+ UDZO, nome `AstroTwo-<versione>.dmg`, nessuna personalizzazione della finestra, impronta nel file `.sha256`, mai sovrascrivere). Collegamento `Applications` → `/Applications` dentro il `.dmg` confermato: §3.10 punto 2 (creato dallo script in Python, cartella con sole due voci), T20 con il nuovo test `test_staged_folder_holds_only_the_app_and_the_applications_link`. Nessun `.dmg` creato. Stato `approvato` invariato. |
| 2026-11-11 | Claude Code | **Sprint D8 (decisione del proprietario del 2026-11-11):** **A6-b decisa**: 1.0 senza firma Developer ID né notarizzazione, passo 8 della `63`, passo 7 saltato, `sign_notarize.py` invariato per una versione successiva (§3.10 con la firma ad hoc che basta su Apple silicon e il controllo V1, §3.12, §4, §13). Modifica di un file approvato su decisione del proprietario. |
| 2026-11-13 | Claude Code | **Sprint D13a (D62-2 decisa dal proprietario il 2026-11-13):** `backend_qtagg` e `backend_qt` di matplotlib tolti dalle esclusioni (§3.5, il motivo «solo per le palette» era sbagliato); plugin `platforms/libqoffscreen` nell'app (§3.4); nuovo controllo bloccante **V10** (prova di fumo della finestra Profili dentro l'app costruita, §3.8) con l'opzione `--smoke-profile` (§7) e il modulo `astrotwo.smoke_profile`; prove sulle esclusioni (§3.5) e T21. Il file resta `approvato`. |
| 2026-11-13 | Claude Code | **Sprint D13a–D13b (prove sulle esclusioni e primo build con V10):** suite completa eseguita una volta con tutti i moduli di `EXCLUDES` **bloccati** all'importazione (tranne `pytest` e `PySide6.QtTest`): 1334 passati; 32 errori solo nelle fixture di due file di test (`warm_matplotlib` usa `matplotlib.pyplot`, codice dei test, non dell'app); 2 fallimenti dei test dei messaggi per la nuova sotto-voce, corretti prima del commit D13a; tentativi d'importazione bloccati: `matplotlib.pyplot` (le fixture) e `tkinter` (dentro un `try` di una libreria, nessun test ne dipende). Nessun modulo escluso serve al codice di AstroTwo. **Build 8** (commit `2784e5a`): V1–V10 tutti `ok`, V10 con 13 voci ok dentro l'app costruita; `.dmg` `96419e22…8c58`. Il file resta `approvato`. |
| 2026-11-16 | Claude Code | **Sprint W2b (Windows e Linux, decisioni del proprietario del 2026-11-16 nel brief del W2):** §7 — autocontrollo per sistema (`QT_PLUGINS_NEEDED`, `KEYRING_BACKENDS` di `app_bundle`; su Linux senza Secret Service in esecuzione il backend incluso basta) e nuova opzione `--report-file FILE` di `--self-check` e `--smoke-profile` (rapporto anche in un file: l'eseguibile di Windows senza console), usate dai controlli W3–W4 dei pacchetti di Windows e Linux (`65` §3.9). Su macOS nessun cambio di comportamento: plugin e backend controllati sono gli stessi, l'opzione non si usa nel `.dmg`. Test: `test_t10_self_check_never_touches_the_keychain` per sistema, `test_report_file_option`. Stato `approvato` invariato. |
| 2026-12-17 | Claude Code | **Sprint W4a (D65-13 decisa dal proprietario il 2026-12-17; modifica chiesta nel brief del W4a, punto c):** §7 — nuova opzione `--gl-probe` dell'avvio (`app_bundle.gl_probe`, anche con `--report-file`), usata dal controllo W7 dei pacchetti di Windows (`65` §3.12). Su macOS nessun cambio di comportamento (l'opzione non si usa nel `.dmg`). Test `test_gl_probe_option`. Stato `approvato` invariato. |
