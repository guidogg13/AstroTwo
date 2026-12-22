# 65-windows-linux.md — AstroTwo su Windows e Linux

**Stato:** bozza

> Sprint **W1** (2026-11-16): analisi di portabilità, correzioni piccole e sicure, workflow dei test su tre sistemi.
> Decisioni del proprietario del **2026-11-16** registrate qui: AstroTwo arriva anche su Windows e Linux con **un
> solo codice Python** (cambia solo il pacchetto, decisione del 2026-11-07); pacchetti costruiti con **GitHub
> Actions** (runner `windows-latest` e `ubuntu-latest`); prove a mano in macchine virtuali **UTM** sul Mac, alla fine
> (W3); la **versione Mac 1.0 non si tocca** (nessun cambio di comportamento su macOS, nessun nuovo `.dmg`); sprint
> W1 analisi + prove automatiche, W2 correzioni + pacchetti, W3 megatest + rilascio 1.1.
>
> Sprint **W2** (2026-11-16): il brief del proprietario del 2026-11-16 decide **D65-1, D65-2, D65-3, D65-4, D65-5,
> D65-7, D65-8, D65-9, D65-10** come nel consiglio di §13 e chiede di correggere i punti «bloccante» e «da
> correggere» (§3.7), il test dell'identità dei byte sui tre runner (§3.8), il workflow manuale dei pacchetti (§3.9),
> la documentazione e la sezione Windows/Linux della `62` per il W3. D65-6 (macchine virtuali) resta aperta.
>
> Sprint **W3** (2026-12-16, decisioni del proprietario del 2026-12-16): si fanno adesso le versioni per Windows e
> Linux; lavoro sul branch `windows-linux` (push solo lì, il merge su `main` lo decide il proprietario); workflow veri
> sui runner fino al verde, licenze complete dei pacchetti, nessun controllo con le mani su Windows e Linux (**D65-12**,
> decisa), chiavi API provate sui runner, documenti. Restano valide D65-1…D65-5, D65-7…D65-10; **D65-11 decisa**
> (nessuna firma per Windows e Linux nella 1.1). Megatest in UTM e rilascio 1.1: sprint **W4**. Dettagli in §3.11.
>
> Sprint **W4a** (2026-12-17, decisioni del proprietario del 2026-12-17): `windows-linux` unito a `main` (avanzamento
> semplice) e spinto; versione **1.1.0** per macOS, Windows e Linux (anche un nuovo `.dmg`, stesso codice: la regola
> «la versione Mac 1.0 non si tocca» del W1 vale fino alla 1.0); **D65-6** decisa (a), **D65-13** decisa (b) (Mesa
> recente nel pacchetto Windows), **D65-15** decisa con una condizione (Astropy 8.0.3 solo con la suite verde sui tre
> sistemi e la validazione dei profili senza valori cambiati); niente controllo con le mani nella 1.1 (D65-12);
> regola di stop dopo il candidato 1.1.0 (`63` §3.1, lista «1.1.1»). Niente tag né release (sprint W4b, dopo il
> megatest del proprietario). Dettagli in §3.12.
>
> Sprint **W4b** (2026-12-22, decisioni del proprietario del 2026-12-22): **rilascio 1.1.0 senza il megatest a mano
> di Windows e Linux**; macOS provato a mano dal proprietario, Windows e Linux pubblicati come **sperimentali** («not
> yet tested by hand»); tag `v1.1.0` su `c4ccdbb`, release su GitHub, DOI di Zenodo; megatest W1–W18 nella lista
> «1.1.1». Dettagli in §3.13.

## 2. Scopo

Elencare tutto ciò che in AstroTwo dipende da macOS, con gravità e correzione proposta, e fissare come AstroTwo si
prova, si costruisce e si consegna su Windows e Linux senza cambiare niente su macOS.

## 3. Cosa fa

### 3.1 Metodo dell'analisi (W1)

- Ricerca in `src/`, `scripts/` e `tests/` di: percorsi (`Path.home()`, `~/Library`, separatori, `os.sep`), sistema
  (`sys.platform`, `platform.system`, `ctypes`), Portachiavi/`keyring`, scrittura di file di testo (fine riga,
  codifica), URL `file:`, `QSettings`, scorciatoie (`Meta`, `Ctrl`, `StandardKey`), font, OpenGL, SAMP, provider IA
  locali, nomi di file generati dai dati, processi esterni, `multiprocessing`, permessi POSIX nei test.
- Controllo di `uv.lock`: per ogni pacchetto con codice compilato, presenza delle ruote per `win_amd64`, `win_arm64`,
  `manylinux x86_64` e `aarch64` (§3.4).
- Lettura del codice di Astropy usato nelle esportazioni (`astropy.io.ascii.ui.write`, `astropy.io.votable.util`):
  il writer di testo unisce le righe con `os.linesep` e apre i file con la codifica di default del sistema; il writer
  VOTable apre il file in modalità testo (traduzione `\n` → `\r\n` su Windows).
- Gravità: **bloccante** = dati o file sbagliati, funzione bloccata, crash, oppure niente da consegnare;
  **da correggere** = funziona ma in modo sbagliato per quel sistema (posto dei file, privacy, scorciatoia);
  **solo aspetto** = testo, aspetto, comodità. Stessa scala della regola di stop della `63` §3.1.

### 3.2 Elenco dei punti

Le righe si riferiscono al commit del W1. «W1» nella colonna Stato = corretto in questo sprint (§3.3).

| # | Punto | File e riga | Gravità | Correzione proposta | Stato |
|---|---|---|---|---|---|
| P1 | **Chiavi API**: il 31 usa solo il backend macOS di `keyring`; fuori da macOS `KEYCHAIN_UNAVAILABLE` (l'assistente IA non si usa, il resto funziona). Regola d'oro n. 5 e `01` S2/S5 parlano solo del Portachiavi di macOS | `src/astrotwo/ai/keychain_keys.py:105` | bloccante (per l'IA) | Backend forzato per sistema, mai la scelta automatica di `keyring` né file in chiaro: Gestione credenziali di Windows, Secret Service su Linux; senza Secret Service `KEYCHAIN_UNAVAILABLE` come oggi | **W2** (D65-1) |
| P2 | **Esportazioni con fine riga del sistema**: VOTable (export, SAMP, sottoinsiemi, SED), CSV, ECSV del 14 e del 25, MOC, file di sessione e `properties` dei HiPS scritti in modalità testo o con `os.linesep` di Astropy → `\r\n` su Windows | `catalogs.py` (`save_subset`), `vo_protocols.py:263, 314, 346`, `profile_export.py:927`, `moc.py:670, 672`, `commands.py:3412`, `hips.py:2414` | bloccante | VOTable scritti in memoria e poi in binario (`write_votable_file`, `catalogs.py:1864`); testo di Astropy con `\n` (`ascii_table_text`, `catalogs.py:1877`); `newline="\n"` in ogni `write_text`. Su macOS stessi byte di prima (test) | **W1** |
| P3 | **ECSV nella codifica di default del sistema**: Astropy apre il file senza `encoding` → cp1252 su Windows; un nome o una descrizione non ASCII (η, Å, °) dà `UnicodeEncodeError` o un file non UTF-8 | `vo_protocols.py:346`, `profile_export.py:927` | bloccante | UTF-8 esplicito (insieme a P2) | **W1** |
| P4 | **URL `file:` ricevuti via SAMP**: `unquote("/C:/dati/t.xml")` non è un percorso di Windows → copia del VOTable di TOPCAT non riuscita | `vo_protocols.py:2970` | bloccante | Su Windows `nturl2path.url2pathname` (`file_url_path`, `vo_protocols.py:2714`); su macOS e Linux invariato | **W1** |
| P5 | **Privacy verso l'IA**: i percorsi assoluti nei testi mandati al provider si riducono al nome del file (32 §3.7) solo nella forma POSIX; `C:\Users\…\m45.fits` passerebbe intero | `tool_registry.py:231, 314` | da correggere | Su Windows anche `C:\…`, `C:/…`, `\\server\…`; su macOS e Linux nessun cambio | **W1** |
| P6 | **Cartelle dei dati** sotto `~/Library/…`: cache (`Caches/AstroTwo`), punti SED (`Application Support/AstroTwo/Profiles`), VOTable ricevuti via SAMP (`…/SAMP/received`). Su Windows e Linux funzionano ma creano `Library` nella home | `core/cache.py:134`, `analysis/profile_export.py:181`, `ui/samp_link.py:50` | da correggere | Una funzione per sistema, macOS invariato; posti proposti in **D65-2** | **W2** (D65-2) |
| P7 | **Nessun pacchetto** per Windows e Linux: `build_app.py` si ferma fuori da macOS arm64; `make_dmg.py` e `sign_notarize.py` sono solo macOS | `scripts/build_app.py:367` | bloccante (niente da consegnare) | Nuovo script del W2 con PyInstaller `onedir` (stesso strumento, A2) sui runner; formati in **D65-3**, **D65-4**, architetture in **D65-5** | **W2b** (§3.9, da provare sui runner) |
| P8 | **Controlli dell'app costruita** pensati per il `.app`: plugin `libqcocoa.dylib`/`libqmacstyle.dylib`, backend `keyring.backends.macOS`, cartella `Contents` | `src/astrotwo/app_bundle.py:64, 237, 286` | bloccante (per i pacchetti) | Elenco dei plugin e del backend per sistema (`qwindows.dll`, `libqxcb.so`/`libqwayland*.so`), radice del pacchetto da `sys._MEIPASS` | **W2b** (§3.9) |
| P9 | **`THIRD_PARTY_LICENSES`** descrive l'app per macOS: su Windows `keyring` porta `pywin32-ctypes`, su Linux `SecretStorage`, `jeepney`, `cryptography`, `cffi`; Qt porta altre librerie (xcb, ICU…) | `scripts/third_party_licenses.py`, `THIRD_PARTY_LICENSES` | bloccante (obblighi di licenza) | Un file per pacchetto, generato sul runner; test per sistema | **W2b** (D65-7, §3.9; testi di `QT_PLATFORM_EXTRAS` da completare nel W3) |
| P10 | **OpenGL 4.1 core** obbligatorio per il cielo (41 §3.13): senza GPU (macchina virtuale, desktop remoto, driver vecchi) `GL_UNAVAILABLE`, cielo non disegnato | `ui/sky_renderer_gl.py:29`, `ui/main_window.py:3399` | da correggere (bloccante per le prove in UTM) | **D65-8** | **W2** (D65-8) |
| P11 | **Scorciatoie con `Meta`**: `Meta+Ctrl+F` (schermo intero), `Meta+Ctrl+N` (modo notte), `Meta+Ctrl+A` (assistente). Su macOS `Meta` è ⌃ (⌃⌘F, scorciatoia standard); su Windows e Linux è il tasto Windows/Super, spesso preso dal sistema (Win+Ctrl+F di Windows cerca i computer in rete) | `ui/main_window.py:2142, 2143, 2173` | da correggere | Tabella per sistema, macOS invariato; proposta in **D65-9** | **W2** (D65-9) |
| P12 | **Testi «macOS Keychain»** nell'interfaccia (campo della chiave, avviso) | `ui/ai_panel.py:1014`, `ui/main_window.py:1648`, traduzioni | solo aspetto | Testo per sistema dopo D65-1 | **W2** |
| P13 | **Impostazioni** senza scorciatoia su Windows (`StandardKey.Preferences` vuota lì) | `ui/main_window.py:2110` | solo aspetto | Con D65-9 | **W2** |
| P14 | **File temporanei di SAMP**: `TemporaryDirectory` cancellata all'uscita; su Windows un file ancora aperto da TOPCAT non si cancella (`PermissionError` alla chiusura) | `vo_protocols.py:2915` | da verificare (runner o W3) | `ignore_cleanup_errors=True` solo se la prova lo mostra | da verificare |
| P15 | **File di sessione** con percorsi assoluti dei file: una sessione salvata su un sistema non si riapre su un altro (`file_unreadable`, `path_not_absolute`) | `core/commands.py:554` | solo aspetto | Limite dichiarato in `05` e nella documentazione; nessun cambio | **W2** (D65-10, documentato) |
| P16 | **PNG e PDF** non uguali byte per byte tra sistemi: le etichette del PNG usano i font del sistema; il PDF ha la data di creazione. I dati (CSV, ECSV, VOTable, FITS, MOC, JSON) sì | `ui/export_view.py`, `analysis/profile_export.py` | solo aspetto | Regola in **D65-10** | **W2** (D65-10: fuori dalle impronte) |
| P17 | **Nome nella barra dei menu** (`set_macos_app_name`): solo macOS, altrove non fa niente (già così) | `ui/main_window.py:3354, 3400` | nessuno | — | ok |
| P18 | **Icona e voce di menu del sistema**: `.icns` solo per il `.app`; servono `.ico` (Windows) e `.desktop` + PNG (Linux) | `scripts/build_app.py`, `assets/` | solo aspetto | Nel W2, dal file SVG dell'icona | **W2b** (`.ico` e PNG dall'SVG) |
| P19 | **Font dell'interfaccia** del sistema (SF su macOS, Segoe UI su Windows, quello della distribuzione su Linux); cifre tabellari con `tnum` | `ui/main_window.py:690`, `ui/catalog_panel.py:89` | solo aspetto | Nessuno; si guarda nel W3 | W3 |
| P20 | **Schermi HiDPI con scala frazionaria** (125 %, 150 % su Windows): il disegno usa `devicePixelRatioF`; precisione del clic entro 1 pixel (41) da verificare | `ui/sky_renderer_gl.py:448-516`, `ui/sky_viewer.py:886` | da verificare (W3) | — | da verificare |
| P21 | **Documentazione** per gli utenti solo macOS («Apri comunque», `.dmg`) | `docs/installation.md`, `README.md` | solo aspetto | Nel W2/W3 con i pacchetti (Windows SmartScreen «Ulteriori informazioni → Esegui comunque») | **W2b** (`docs/installation.md`) |
| P22 | **Test** non portabili: `import pwd` (non esiste su Windows), backend Security di macOS importato in testa al file, permessi POSIX (`umask`, `chmod`), confronto di `THIRD_PARTY_LICENSES` | `tests/votable_check.py`, `tests/ai/test_keychain_keys.py`, `tests/ai/test_messages_keychain.py`, `tests/analysis/test_profile_export.py`, `tests/ui/test_export_png.py`, `tests/core/test_cache.py`, `tests/test_third_party_licenses.py` | da correggere (solo test) | `pwd` facoltativo; test del Portachiavi di macOS solo su macOS; permessi POSIX saltati su Windows; confronto delle licenze solo su macOS fino a D65-7 | **W1** |
| P23 | **Estrazione del repository su Windows**: `core.autocrlf` di git sul runner convertirebbe i file in CRLF e i confronti byte per byte dei test fallirebbero | `.github/workflows/tests.yml` | da correggere (solo CI) | `git config --global core.autocrlf false` prima del checkout | **W1** |
| P24 | **Astropy 8.0.1 su Windows**: un VOTable `BINARY`/`BINARY2` con una colonna `long` e `null="-9223372036854775808"` (`oid` di ogni risposta di SIMBAD) dà `OverflowError` (`fast_binparse_long` riceve il null come `long` del C, 32 bit su Windows): niente SIMBAD, niente profilo | `astropy/io/votable/src/fast_converters.pyx:154` (Astropy 8.0.1) | bloccante | Solo su Windows e solo con Astropy 8.0.1: `Long.binparse` in Python puro (`src/astrotwo/core/astropy_windows.py`, caricato da `astrotwo.core`); corretto upstream in Astropy 8.0.2 (commit `5e39dece70`): aggiornamento in **D65-15** | **W3** |
| P25 | **Cache su Windows sotto carico**: attese del lucchetto di SQLite oltre 5 s (`fsync` e antivirus) → `database is locked` (T9 del 04 sul runner: 37 errori su ≥ 1200 operazioni) | `core/cache.py:262` | da correggere | 30 s solo su Windows (**D65-16**, decisa) | **W3** |
| P26 | **Python dei runner**: con `UV_PYTHON=3.12` uv prendeva il Python 3.12.10 del runner Windows (`hostedtoolcache`), non python-build-standalone 3.12.16 del Mac: pacchetto con un altro Python e altre licenze | `.github/workflows/*.yml` | bloccante (per i pacchetti) | `UV_PYTHON=3.12.16`, `UV_PYTHON_PREFERENCE=only-managed`; la generazione delle licenze rifiuta un altro Python | **W3** |
| P27 | **Librerie di Ubuntu nel pacchetto Linux**: PyInstaller porta ~60 librerie di sistema, tra cui la pila GTK3 di `libqgtk3` (LGPL) e `libstdc++`/`libgcc_s` (con un Mesa del sistema più nuovo possono non caricarsi) | `scripts/build_windows_linux.py` | da correggere | **D65-14** (decisa): niente `libqgtk3`, `libstdc++` e `libgcc_s` dal sistema, librerie non più chieste tolte (`readelf` `NEEDED`); le restanti nell'inventario delle licenze | **W3** |
| P28 | **OpenGL software di Windows**: `opengl32sw.dll` di PySide6 6.11.3 è Mesa 11.2.2 con LLVM 3.6.2 (2016), probabilmente solo OpenGL 3.3 core; il cielo vuole 4.1 core | `PySide6/opengl32sw.dll` | da verificare (W4) | **D65-13** (aperta: prova nella VM del W4, poi eventualmente un Mesa recente per Windows) | da verificare |
| P29 | **`SOURCES.txt` dei pacchetti** con il testo del `.dmg` (`.dmg`, `AstroTwo.app/Contents/Frameworks`, `codesign`) | `app_bundle.sources_text` | da correggere (obblighi LGPL) | Testo per sistema (`sources_text(info, system)`), macOS invariato | **W3** |
| P30 | **Test di Windows** legati al sistema dei test, non all'app: server finti che vedono `ConnectionAbortedError` (WinError 10053) invece di `BrokenPipeError`, URL `file:` convertiti con `unquote`, lettura di file senza `encoding` (cp1252) | `tests/ai/fake_providers.py`, `tests/ui/test_samp.py`, `tests/ai/test_provider_adapter.py` | da correggere (solo test) | `ConnectionError`, `url2pathname`, UTF-8 esplicito | **W3** |
| P32 | **Universal CRT nel pacchetto Windows** (`ucrtbase.dll`, 43 `api-ms-win-*.dll` portate dal Python): parte di Windows 10 e 11, non coperte dai termini del runtime di Visual C++ | `scripts/build_windows_linux.py` | solo aspetto (licenze) | Escluse dal pacchetto (`WINDOWS_SYSTEM_DLLS`) | **W3** |
| P33 | **FITS mappati in memoria su Windows**: `_read_fits` del 13 apre con il `memmap` di Astropy; un file mappato non si cancella e i file temporanei di download (14), SSA e LINK di ASTRORES (D13-17) davano `PermissionError` (WinError 32): tabelle FITS da rete non caricate | `core/catalogs.py:846` | bloccante | Su Windows `memmap=False` (`_FITS_TABLE_OPEN`), stessi valori; macOS e Linux invariati | **W3** |
| P34 | **Privacy della sessione su Windows**: il controllo dei percorsi completi nel blocco `conversations` (05 §3.4) cerca nel testo JSON, dove `\` diventa `\\`: `C:\Users\…` passava | `core/commands.py:3398` | da correggere (privacy) | Su Windows si cerca anche nei testi veri (`_strings_of`); macOS e Linux invariati | **W3** |
| P35 | **Tabella ricevuta via SAMP su Windows** (`SampHub` senza `on_table_reference`): `file:///C:/…` convertito con `unquote` → `/C:/…`, tabella non letta (P4 aveva corretto solo `save_votable`) | `core/vo_protocols.py:3043` | bloccante | `file_url_path` su Windows; macOS e Linux invariati | **W3** |
| P36 | **Voce della cache letta e riscritta insieme su Windows**: `os.replace` del file di una voce aperta in quel momento da `get` di un altro thread → `PermissionError` (WinError 5) a chi chiama, non un `CacheError`: il comando falliva invece di usare il dato senza salvarlo (T9 su `tests.yml`, 17 dicembre; raro, dipende dai tempi) | `core/cache.py` (`put`) | bloccante | su Windows fino a 7 nuovi tentativi in circa 1,9 s (`_REPLACE_PAUSES`), poi voce non salvata con `CACHE_UNAVAILABLE` (`entry_not_saved`, già dichiarato nel 04); macOS e Linux invariati | **W4a** |
| P31 | **Geometria della finestra di prova su Windows** (`offscreen`): testo della barra di stato tagliato, un `view.set_center` in più all'avvio, limiti di zoom diversi; causa: `offscreen` su Windows non trova font (`QT_QPA_FONTDIR` vuota nella ruota di PySide6), testi misurati con metriche di ripiego | `tests/conftest.py` | da correggere (solo test) | Nei test `QT_QPA_FONTDIR=%WINDIR%\Fonts` su Windows e stile Fusion ovunque (già quello di macOS e Linux) | **W3** |

**Controllati e senza problemi:** provider IA locali (`provider_adapter.py:227-233`: solo URL `http://localhost:11434/v1`
e `:1234/v1`, AstroTwo non avvia Ollama né LM Studio; su Windows la risoluzione di `localhost` prima in `::1` è da
verificare nel W3); `QSettings` (Qt sceglie il posto nativo: registro `HKCU\Software\pages.dev\astrotwo` su Windows,
`~/.config/pages.dev/astrotwo.conf` su Linux); file temporanei (`tempfile`, `os.replace`: atomico anche su Windows, un
file di destinazione aperto da un altro programma dà l'errore dichiarato); separatori (nessun percorso di file
costruito con `"/"`: le `"/"` trovate sono URL e nomi di tabelle ADQL); nomi di file generati dai dati
(`sed_catalog_path`: solo `[A-Za-z0-9_-]`; VOTable ricevuti: `AAAAMMGGThhmmssZ-n.xml`, senza `:`); scritture
binarie (FITS, PNG, tile); hub SAMP (`pyvo` scrive `~/.samp` nella home, come TOPCAT su ogni sistema; server solo su
`127.0.0.1`); PDF del profilo (font DejaVu dentro matplotlib, uguale ovunque); `multiprocessing` non usato;
`pytest-timeout` con metodo `thread` (funziona su Windows).

### 3.3 Correzioni fatte nel W1 (nessun cambio su macOS)

1. **Scrittura dei file di testo con `\n` e UTF-8 su ogni sistema** (P2, P3). Due funzioni del 13
   (`src/astrotwo/core/catalogs.py`):
   - `write_votable_file(vot, target)`: Astropy scrive in un `BytesIO`, i byte vanno su disco con `write_bytes`.
     Usata da `save_subset` (13), `_write_votable_file` (14: export, SAMP, SED del 25);
   - `ascii_table_text(table, **kwargs)`: testo di `astropy.io.ascii.write` in memoria; se `os.linesep` non è
     `\n` (solo Windows) `\r\n` → `\n`. Usata dal CSV e dall'ECSV del 14 e dall'ECSV del 25, scritti in UTF-8.
   - `newline="\n"` nei `write_text` di MOC JSON e ASCII (16), file di sessione (05), `properties` dei HiPS (12).
   - Su macOS e Linux i byte sono **identici** a quelli di prima: provato dai test `test_votable_bytes_unchanged_where_lf`
     e `test_ascii_bytes_unchanged_where_lf` (confronto con la scrittura diretta di Astropy). Un test statico
     (`test_text_writes_declare_newline`) impedisce nuove scritture di testo senza `newline`.
2. **URL `file:` di SAMP su Windows** (P4): `file_url_path` del 14, chiamata solo con `os.name == "nt"`.
3. **Percorsi di Windows nei testi per l'IA** (P5): seconda espressione `_WINDOWS_PATH` del 32, applicata solo con
   `os.name == "nt"`.
4. **Test portabili** (P22) e **workflow** (P23, §3.5).

Nessuna funzione nuova per l'utente, nessun messaggio nuovo, nessuna dipendenza nuova.

### 3.4 Ruote delle dipendenze in `uv.lock` (2026-11-16)

- `win_amd64` e `manylinux x86_64`: tutte presenti (i soli pacchetti senza ruota Windows, `cffi` e `cryptography`, si
  installano solo su Linux come dipendenze di `SecretStorage`).
- **`win_arm64` mancanti**: `pyerfa` (dipendenza di Astropy), `astropy-healpix`, `mocpy`, `reproject`, `spiceypy`,
  `spherical-geometry`, `numcodecs`, `google-crc32c`. Un pacchetto Windows ARM64 nativo oggi non si fa.
- **`linux aarch64` mancante**: `spherical-geometry` (solo sorgente, da compilare).
- PySide6 6.11.3: `manylinux_2_34_x86_64` → serve **glibc 2.34** o più (Ubuntu 22.04, Debian 12, Fedora 35, RHEL 9 e
  successive). Il pacchetto Linux va costruito sul sistema più vecchio ammesso (D65-4).

### 3.5 Workflow dei test (`.github/workflows/tests.yml`)

- Avvio: push su `main`, pull request, a mano (`workflow_dispatch`). Permessi in sola lettura.
- Matrice `macos-latest`, `windows-latest`, `ubuntu-latest`, `fail-fast: false` (si vede ogni sistema).
- Passi: `core.autocrlf false`; checkout; su Linux le librerie di sistema per Qt (`libegl1 libgl1 libxkbcommon0
  libfontconfig1 libdbus-1-3`); `astral-sh/setup-uv` con uv **0.13.7** (quella del Mac); `uv sync --locked`
  (Python 3.12 di uv); stampa di sistema, `os.linesep`, codifica di default e versione di Qt; `ruff check .`;
  `uv run --frozen python -m pytest -q -p no:cacheprovider -ra --junitxml=…` (test di default di `pyproject.toml`:
  niente rete, Portachiavi reale, prestazioni, OpenGL); rapporto JUnit come artefatto.
- `QT_QPA_PLATFORM=offscreen` su tutti e tre (come `tests/conftest.py`). **Niente `PYTHONUTF8`**: su Windows si prova
  la codifica di default, come nell'app.
- Niente pacchetti, niente rete, niente segreti. Il **push** che lo attiva lo decide il proprietario.

### 3.6 Cosa si è provato sul Mac e cosa resta ai runner

- **Provato sul Mac** (suite di default e `tests/test_platform_portability.py`): stessi byte su macOS; con
  `os.linesep = "\r\n"` simulato, CSV, ECSV e VOTable esportati senza `\r` e in UTF-8; conversione degli URL `file:` di
  Windows (`nturl2path`); riduzione dei percorsi di Windows con `os.name = "nt"` simulato; controllo statico delle
  scritture di testo; workflow letto come YAML valido.
- **Solo sui runner veri:** traduzione `\n` → `\r\n` dei file aperti in modalità testo (dipende da come è compilato
  Python, non si simula); codifica cp1252 di default; caricamento di PySide6 e del plugin `offscreen` su Windows e
  Linux; i ~1400 test di default su Windows e Linux (permessi, percorsi, nomi con `\`, blocchi dei file aperti);
  `KEYCHAIN_UNAVAILABLE` reale fuori da macOS (`test_keychain_unavailable_outside_macos`); copia SAMP di un URL
  `file:///C:/…` (`test_samp_file_url_windows`). I risultati del primo run vanno nel W2.
- **Solo a mano (W3):** OpenGL vero, scorciatoie, font, HiDPI, SAMP con TOPCAT, Ollama, pacchetti.

### 3.7 Correzioni del W2 (sprint W2a; nessun cambio su macOS)

1. **Chiavi API (P1, P12; D65-1).** `_system_backend` del 31: macOS invariato (`_macos_backend`); Windows
   `WinVaultKeyring`, Linux `SecretService.Keyring`, presi da `SYSTEM_STORES` e creati direttamente; `priority` che
   solleva → `KEYCHAIN_UNAVAILABLE` `store_unavailable`; modulo non importabile → `store_not_loadable`; sistema senza
   archivio previsto → `unsupported_system`. Testi «macOS Keychain» solo su macOS, altrove «system key store: …»
   (`store_name`), tradotti. Regola d'oro n. 5 in `CLAUDE.md` e `01` S5 aggiornate.
2. **Cartelle (P6; D65-2).** `default_cache_root(system)` e nuova `default_data_root(system)` del 04: Windows
   `%LOCALAPPDATA%\AstroTwo\Cache\` e `%LOCALAPPDATA%\AstroTwo\`; Linux `$XDG_CACHE_HOME/astrotwo/` e
   `$XDG_DATA_HOME/astrotwo/` (variabili solo se assolute, se no `~/.cache` e `~/.local/share`); punti SED in
   `…/Profiles/`, VOTable SAMP in `…/SAMP/received/`; macOS invariato. Nei test la home finta copre anche
   `USERPROFILE` e `LOCALAPPDATA` (i test non toccano mai le cartelle vere, anche su Windows).
3. **OpenGL di ripiego dichiarato (P10; D65-8)**, solo Windows e Linux: `configure_opengl` prima della `QApplication`
   (variabile `ASTROTWO_OPENGL=software|native`, altrimenti `QSettings` `opengl/fallback`); Windows
   `AA_UseSoftwareOpenGL` (`opengl32sw.dll` di Qt, Mesa llvmpipe), Linux `LIBGL_ALWAYS_SOFTWARE=1`. Dopo un
   `GL_UNAVAILABLE` col disegno nativo: `opengl/fallback=software` e messaggio `GL_SOFTWARE` `next_start` («riavviare
   AstroTwo»); se anche il software non va: `software_failed`, nessun altro tentativo automatico (niente cicli). Un
   renderer software (`llvmpipe`, `softpipe`, `GDI Generic`…, anche scelto da Qt da solo) si dichiara con
   `GL_SOFTWARE` `in_use` e nella barra di stato. Su macOS non si legge niente e non c'è ripiego (41 v1).
   **Da verificare nel W3:** che `opengl32sw.dll` di PySide6 dia OpenGL 4.1 core (il workflow dei pacchetti controlla
   solo che ci sia).
4. **Scorciatoie (P11, P13; D65-9).** `platform_shortcuts`: macOS ⌃⌘F, ⌃⌘N, ⌃⌘A, ⌘, invariate; Windows e Linux F11,
   Ctrl+Shift+N, Ctrl+Shift+A, Ctrl+, (mai il tasto Windows/Super).
5. **Identità dei byte (D65-10, §3.8).**

Messaggi nuovi: `GL_SOFTWARE` (`in_use`, `next_start`), ragioni nuove di `KEYCHAIN_UNAVAILABLE`. Nessuna
dipendenza nuova (le librerie di `keyring` per Windows e Linux erano già in `uv.lock`).

### 3.8 Identità dei byte tra sistemi (D65-10)

- `scripts/export_fingerprints.py` scrive da un **caso fisso** senza rete i file di dati: CSV, ECSV e VOTable del 14,
  sottoinsieme VOTable del 13, MOC FITS, JSON e testo del 16, ECSV dei valori e VOTable della SED del 25 (profilo di
  51 Peg dalle risposte registrate, `tests/data/fingerprint_profile.json`, senza miniature), file di sessione del 05
  (un comando di conversione di unità: nessun percorso). Provenienza fissa (origine `pleiadi.xml`, non il percorso
  della cartella temporanea) e orologio fisso (`datetime.now` dei moduli 04 calcolatrici, 05, 13, 14 → 2026-11-16
  12:00 UTC): la «data fissa» di T9.
- Impronte di riferimento in `tests/data/export_fingerprints.json` (calcolate su macOS);
  `tests/test_export_fingerprints.py` le confronta su ogni sistema, controlla che nei file non ci siano `\r` né il
  percorso della cartella di lavoro.
- Workflow `tests`: ogni sistema scrive `fingerprints-<os>.json` (anche se un test è fallito) e lo carica come
  artefatto; il job `fingerprints` li scarica e li confronta (`--compare`): un file diverso o mancante fa fallire il
  workflow.
- Fuori dalle impronte (D65-10): PNG e PDF (font del sistema, data del PDF: stesso contenuto, non stessi byte) e le
  sessioni con file aperti (percorsi assoluti: **una sessione non si riapre su un altro sistema**, limite dichiarato in
  `docs/installation.md`).

### 3.9 Pacchetti di Windows e Linux (sprint W2b; D65-3, D65-4, D65-5, D65-7)

- **Workflow** `.github/workflows/build-windows-linux.yml`, **solo a mano** (`workflow_dispatch`): nessun avvio
  automatico, nessuna firma (D65-11), nessuna release né tag; i pacchetti restano **artefatti del workflow** (30
  giorni). Job `windows` su `windows-latest`, job `linux` su **`ubuntu-22.04`** (glibc 2.35, D65-4); uv 0.13.7,
  `uv sync --locked` (gruppo `build` compreso), Qt `offscreen`.
- **Script** `scripts/build_windows_linux.py` (gira solo su Windows o Linux x86_64, D65-5; `BuildError` altrove):
  test di default (se non `--skip-tests`), `THIRD_PARTY_LICENSES` del pacchetto generato sul runner
  (`third_party_licenses.py --package`, D65-7), icona dall'SVG (`.ico` 16–256 px su Windows, PNG 256 su Linux),
  PyInstaller **`onedir`** (A2) con gli stessi dati, moduli ed esclusioni del `.app` (`build_app.astrotwo_datas`,
  `DATA_PACKAGES`, `EXCLUDES`), plugin di Qt del sistema (`QT_PLUGINS_KEEP`: `qwindows`, `libqxcb`, Wayland,
  `offscreen` per i controlli, formati d'immagine di qtbase e qtsvg), moduli di `keyring` del sistema
  (`HIDDEN_IMPORTS`), su Windows `opengl32sw.dll` della ruota di PySide6 accanto alle DLL di Qt (D65-8).
- **Pacchetti** (in `dist/`, ognuno con il suo `.sha256` nel formato di `sha256sum`):
  `AstroTwo-<versione>-windows-x86_64.zip` (cartella `AstroTwo\` con `AstroTwo.exe`, D65-3);
  `AstroTwo-<versione>-linux-x86_64.tar.gz` (cartella `AstroTwo/`) e `AstroTwo-<versione>-linux-x86_64.AppImage`
  (AppDir con `AppRun`, `astrotwo.desktop`, icona; `appimagetool` 1.9.1 e runtime statico `type2-runtime` 20251108
  fissati per URL e SHA-256 nel workflow: non serve `libfuse2`, D65-4).
- **Controlli sui pacchetti** (scompattati in una cartella nuova, come li riceve l'utente; l'AppImage lanciata con
  `APPIMAGE_EXTRACT_AND_RUN=1`), con una home finta e il `PATH` del sistema: **W1** contenuto (eseguibile,
  `BUILD_INFO.json`, i quattro file di licenza, plugin di Qt del sistema, `THIRD_PARTY_LICENSES` con le dipendenze
  del sistema); **W2** `opengl32sw.dll` su Windows; **W3** autocontrollo `--self-check` (60 §7, ora per sistema: P8);
  **W4** prova di fumo `--smoke-profile` con le risposte registrate di `tests/analysis/data/profile` (come V10 del
  `.dmg`: Qt `offscreen`, proxy verso una porta chiusa, nessuna rete). Un controllo fallito → workflow rosso; il
  rapporto è in `dist/build-report-<sistema>.json` (anche lui artefatto).
- **Autocontrollo per sistema (P8, 60):** `QT_PLUGINS_NEEDED` e `KEYRING_BACKENDS` di `app_bundle` per
  `sys.platform`; su Linux senza Secret Service in esecuzione (runner) il backend incluso basta (`store_unavailable`
  annotato, voce `ok`). Nuova opzione `--report-file FILE` dell'avvio: il rapporto di `--self-check` e
  `--smoke-profile` va anche in un file, perché l'eseguibile di Windows senza console può non avere lo standard
  output. Su macOS nessun cambio di comportamento (l'opzione non si usa).
- **Licenze per pacchetto (D65-7):** `third_party_licenses.py --package FILE` scrive il file del sistema corrente
  (dipendenze installate lì, Python del runner, avvisi di Qt, bootloader di PyInstaller con l'eseguibile giusto);
  il file nella radice resta quello di macOS (stessi byte). **Da completare prima del rilascio 1.1 (W3):** testi
  integrali delle componenti elencate in `QT_PLATFORM_EXTRAS` (Windows: zlib, D3D12MemoryAllocator e wintab, Mesa
  llvmpipe di `opengl32sw.dll`; Linux: xcb e xkbcommon, ICU, runtime dell'AppImage), oggi dichiarate per nome e
  licenza nel file del pacchetto.
- **Non provato sul Mac** (solo sui runner, al primo run dopo il push): PyInstaller su Windows e Linux, nomi esatti
  dei plugin di Qt 6.11.3 (es. `qmodernwindowsstyle.dll`, plugin Wayland), presenza di `opengl32sw.dll` nella ruota,
  standard output dell'eseguibile senza console, `appimagetool` sul runner. Sul Mac: test di unità dello script
  (`tests/test_build_windows_linux.py`: filtro dei plugin, nomi, zip e tar, AppDir, `.sha256`, ambiente, specifica,
  `--report-file`) e dei file delle licenze per sistema.

### 3.10 Megatest di Windows e Linux (W3)

Nuova sezione **§3.16 della `62`** (prove W1–W16): pacchetti scaricati dagli artefatti, due VM UTM (Windows 11 ARM
con l'emulazione x86_64, Ubuntu 24.04 x86_64 emulato; configurazione da D65-6), limiti delle VM scritti (OpenGL solo
software, emulazione lenta, niente HiDPI vero). Le prove della 1.0 per macOS non cambiano.

### 3.11 Sprint W3: workflow veri, correzioni, licenze, niente mani (2026-12-16)

Branch `windows-linux` (da `main` `836aa99`; il ramo remoto, fermo al W1, è avanzato senza conflitti). Push solo lì;
merge su `main` deciso dal proprietario. Nessuna release, tag, versione o `.dmg` nuovi.

1. **Workflow sui runner.** `tests.yml` si lancia anche a mano su un ramo (`gh workflow run tests.yml --ref
   windows-linux`), con l'input `pytest_args` solo per le diagnosi (vuoto = suite di default). `build-windows-linux.yml`
   ha l'input `skip_tests` (default falso) per i giri intermedi; il build finale gira con i test. In entrambi il Python
   è quello di uv, python-build-standalone **3.12.16** (`UV_PYTHON=3.12.16`, `UV_PYTHON_PREFERENCE=only-managed`, P26).
2. **Correzioni dai fallimenti reali** (§3.2): P35 (tabella SAMP ricevuta su Windows), P24 (Astropy 8.0.1 su Windows, `src/astrotwo/core/astropy_windows.py`),
   P25/D65-16 (lucchetto della cache), P26 (Python), P29 (`SOURCES.txt`), P30 e P31 (test). Prima del W3 su Windows la
   raccolta dei test si fermava (`import pwd` in `tests/ui/test_samp.py`) e su Linux 8 test del profilo fallivano per
   1 ulp di differenza della libm nella posizione propagata di eta Tau (Cone Search di IRSA registrato riconosciuto
   ora con RA e Dec entro 10⁻⁹ gradi, `tests/analysis/profile_fakes.py`).
3. **Licenze complete dei pacchetti (D65-7).** `THIRD_PARTY_LICENSES` del pacchetto: Python 3.12.16+20261026 con i
   testi delle librerie di quel sistema (`PACKAGE_PYTHON_LICENSES`; un altro Python fa fallire la generazione); avvisi
   di Qt 6.11.3 di macOS più quelli solo Windows (D3D12MemoryAllocator, wintab, zlib) o solo Linux (xcb, wayland, zlib)
   da `qtbase` 6.11.3; Windows: Mesa 11.2.2 e LLVM 3.6.2 di `opengl32sw.dll`, termini di Microsoft del runtime di
   Visual C++ 2015-2022 (testo integrale); Linux: runtime statico dell'AppImage (type2-runtime 20251108 con musl,
   libfuse 3.15.0 LGPL-2.1, squashfuse 0.5.2, zstd, zlib). Testi e provenienza (URL, SHA-256) in `scripts/licenses/`.
   Dopo PyInstaller lo script aggiunge l'**inventario delle librerie native**: per ogni file `.dll`/`.pyd`/`.so*`
   l'origine (ruota Python con la sua voce, Python, runtime di Microsoft, oppure pacchetto di Ubuntu 22.04 con versione,
   sorgente esatto, link a Launchpad e file `copyright` integrale). Una libreria senza origine nota **ferma la
   costruzione**; il controllo **W6** rilegge l'inventario nel pacchetto scompattato (anche nell'AppImage estratta) e
   fallisce se un file manca o avanza. `SOURCES.txt` per sistema: fonti di PySide6, Qt, Mesa/LLVM (Windows), runtime
   dell'AppImage e librerie di Ubuntu (Linux), come sostituire le librerie Qt; su Windows l'eccezione delle DLL di
   Microsoft, che restano sotto i termini di Microsoft.
4. **Contenuto dei pacchetti.** Linux (D65-14): niente `libqgtk3` né la pila GTK3, niente `libstdc++`/`libgcc_s`,
   librerie di sistema non più chieste da nessun file tolte (`readelf` `NEEDED`): da ~78 a 34 librerie di Ubuntu.
   Windows (P32): niente Universal CRT (`ucrtbase.dll`, `api-ms-win-*.dll`), parte di Windows 10 e 11.
5. **Niente mani (D65-12).** PyInstaller esclude `mediapipe`, `cv2` e `astrotwo.ui.hand_control`; i workflow non
   installano extra (test); controllo **W5** sui pacchetti: nessun file né cartella con `mediapipe`, `opencv`, `cv2`,
   `hand_control`, `hand_landmarker` e nessun modulo di quei nomi nell'archivio PYZ dell'eseguibile (letto con
   `PyInstaller.archive.readers`; un archivio illeggibile fa fallire W5).
6. **Chiavi API sui runner (D65-1).** `tests/test_keys_os_store.py`, attivo solo con `ASTROTWO_KEY_STORE_EXPECT`:
   Windows (Gestione credenziali del runner) e Linux con GNOME Keyring in una sessione D-Bus: la chiave finta va e torna
   con il backend forzato del 31 (mai `keyring.get_keyring`) e nessun file della home finta la contiene, anche dal
   dialogo delle impostazioni; Linux senza Secret Service: `KEYCHAIN_UNAVAILABLE`, nulla salvato, il testo
   `KEYCHAIN_UNAVAILABLE…` nelle impostazioni; nessun backend su file installato.

7. **Esito sui runner (2026-12-16, commit `e0df06f`).** `tests.yml` (run `49897829685`): Windows 1407 passati,
   Ubuntu 1431 passati (più il passo GNOME Keyring), macOS vedi report dello sprint; nessun xfail su Windows (con WAL,
   D65-16, T9 passa). `build-windows-linux.yml` con i test (run `49897835837`): verde su Windows e Linux, controlli
   W1–W6 ok su `.zip`, `.tar.gz` e AppImage. Artefatti (in `dist/windows-linux-W3/`, fuori dal repository):
   `AstroTwo-1.0.0-windows-x86_64.zip` 135 796 686 byte, SHA-256
   `f3dad853640d1dceadda5e3a24b9ad7598af2846a6ba06d6d9d256488cca6072`; `AstroTwo-1.0.0-linux-x86_64.AppImage`
   158 730 744 byte, `858300d274f3d8a58be248449f17554ebdf0709206c82ab8ff2bd299e5b3046e`;
   `AstroTwo-1.0.0-linux-x86_64.tar.gz` 170 499 917 byte, `20a40ff19484bfe0b85731897c0c88d53cc0604e23a3bcc2b7b29ef7220f71a8`.
   La versione nei nomi è ancora 1.0.0: la 1.1 si fissa nel W4. Inventario: Windows 225 librerie (189 delle ruote, 25
   del Python, 11 di Microsoft), Linux 265 (230 delle ruote, 1 del Python, 34 di Ubuntu).

### 3.12 Sprint W4a: candidato 1.1.0 (2026-12-17)

1. **Unione su `main`.** `windows-linux` (`f3db13a`) unito a `main` con un avanzamento semplice (`main` era il punto
   di partenza `836aa99`, nessun commit in più) e spinto; `tests.yml` sui tre sistemi su `main` (esito al punto 7).
2. **Mesa per Windows (D65-13 (b)).** Nel pacchetto Windows, al posto di `opengl32sw.dll` della ruota di PySide6
   (Mesa 11.2.2, LLVM 3.6.2, P28): **mesa-dist-win 26.3.1**, build MSVC, cartella `x64` di
   `mesa3d-26.3.1-release-msvc.7z` (URL e SHA-256 `64e84cf1…b3f1` fissati nel job `windows` del workflow, uguale
   all'impronta pubblicata da GitHub). `opengl32.dll` di Mesa diventa `opengl32sw.dll` (il nome che Qt carica con
   `AA_UseSoftwareOpenGL`) e chiede `libgallium_wgl.dll` (llvmpipe con LLVM 23.1.6 statico; «Mesa 26.3.1
   (git-f367ac0da2)» letto dalla DLL); nessuna delle due chiede il runtime di Visual C++. Le due DLL vanno nella
   **radice di `_internal`** (nel percorso di ricerca delle DLL dell'app: `SetDllDirectory` e `PATH` di PyInstaller),
   non in `_internal/PySide6/`, dove una `LoadLibrary` semplice di Qt non guarda; la copia della ruota raccolta
   dall'hook di Qt di PyInstaller si toglie (`without_wheel_opengl32sw`). Lo script controlla le impronte delle due
   DLL (`MESA_FILES`) prima di PyInstaller (`--mesa-dir`, obbligatorio su Windows).
   **Driver:** mesa-dist-win sceglie da solo GLonD3D12 quando trova `dxil.dll`, e GLonD3D12 arriva solo a OpenGL 3.3
   core (manuale di mesa-dist-win 26.3.1): il ripiego software di Windows (41, D65-8) imposta
   `GALLIUM_DRIVER=llvmpipe` (OpenGL 4.5 core), se l'utente non l'ha già impostata (`WINDOWS_GALLIUM_DRIVER`).
   **Controlli:** W2 riscritto (una sola `opengl32sw.dll` e `libgallium_wgl.dll` nella radice di `_internal`, con le
   impronte fissate e la versione dentro la DLL); nuovo **W7** (`--gl-probe` del 60 nel pacchetto scompattato, con la
   piattaforma `windows` di Qt sul runner: contesto con lo stesso formato del cielo, almeno **4.1 core**, renderer
   software, DLL di Mesa caricate dal pacchetto, lette con `GetModuleFileNameW`). Su Linux W2 e W7 non applicabili
   (Mesa del sistema). Origine `mesa` nell'inventario delle librerie native (W6).
   **Licenze:** voce «Mesa llvmpipe per Windows» con i testi di Mesa 26.3.1 (`docs/license.rst` e `licenses/`: MIT,
   Apache-2.0, SGI-B-2.0, BSL-1.0; i file GPL dei sorgenti sono intestazioni del kernel Linux e driver per Linux, non
   compilati per Windows), LLVM 23.1.6 (Apache-2.0 WITH LLVM-exception), DirectX-Headers 1.619.1 (MIT, driver d3d12
   dentro la DLL) e mesa-dist-win (MIT); provenienza e SHA-256 in `scripts/licenses/windows/README.md`; tolti i testi
   di Mesa 11.2.2 e LLVM 3.6.2. `SOURCES.txt` di Windows con il sorgente di Mesa 26.3.1 (`archive.mesa3d.org`,
   SHA-256), il pacchetto e il tag di mesa-dist-win e il sorgente di LLVM 23.1.6.
3. **Astropy 8.0.3 (D65-15).** `uv.lock`: Astropy 8.0.1 → 8.0.3 e, perché 8.0.3 chiede `astropy-iers-data ≥
   0.2026.10.19`, `astropy-iers-data` 0.2026.10.5.1.0.7 → 0.2026.12.14.0.39.43; `pyproject.toml` `astropy>=8.0.3`;
   `THIRD_PARTY_LICENSES` della radice rigenerato (solo le due versioni). Correzione solo Windows di P24 tolta
   (`src/astrotwo/core/astropy_windows.py` e il suo caricamento in `astrotwo.core`); `tests/core/test_astropy_windows.py`
   sostituito da `tests/core/test_votable_long_null.py`, che prova su **ogni sistema**, runner Windows compreso, che
   Astropy stesso legge la risposta vera di SIMBAD registrata e un `BINARY2` sintetico con i valori estremi (stesso
   numero di test: 2). Confronti per la condizione di D65-15 al punto 7.
4. **Versione 1.1.0** (`63` passi 3–5): `pyproject.toml` (build 10), `src/astrotwo/__init__.py`, `CITATION.cff`
   (`date-released` = giorno del commit della versione; `doi` = DOI «concept» di tutte le versioni finché Zenodo non
   dà quello della 1.1.0, passo 14); `.zenodo.json` senza versione (invariato). Nomi dei pacchetti con 1.1.0.
5. **Documenti per gli utenti:** `README.md` e `docs/installation.md` per macOS, Windows e Linux (non più «coming in
   1.1»; Mesa 26.3.1 su Windows). Guida al megatest per il proprietario: `docs/megatest-1.1.md` (`62` §3.16, §3.17).
6. **Niente mani** (D65-12) e **niente tag né release** (W4b).
7. **Esiti (2026-12-17).**
   - **`tests.yml`.** Sul commit dell'unione (`f3db13a`): macOS e Windows verdi, Ubuntu annullato dal push di W4a-1.
     Su W4a-1 (`d9e5766`, Astropy 8.0.3, esecuzione 50072223738): Ubuntu verde al primo giro; macOS con
     `test_t23_adql_async_and_cancel` (annullamento di un lavoro ADQL asincrono: finestra ancora occupata dopo 15 s,
     intermittente, passa in locale e alla ripetizione) e Windows con il T9 della cache (P36, corretto in W4a-2); alla
     ripetizione dei due job **verdi tutti e tre**. Su W4a-2 (`c4ccdbb`, esecuzione 50085169674): Ubuntu verde; macOS annullato da GitHub al primo giro (nessun runner macOS libero, «capacity constraints»), verde alla ripetizione; Windows: primo giro fermo verso il 90 % per oltre un'ora (sotto, osservazioni) e annullato, secondo giro 1415 passati e 1 fallito (`test_t11_sections_arrive_in_the_order_of_their_times[exoplanet-identity]`, test di tempi: la sezione astrometria ha superato i 3 s del servizio rallentato apposta sul runner lento), terzo giro **verde**; impronte delle esportazioni **uguali sui tre sistemi**. Il workflow del build sullo stesso commit ha eseguito la suite completa su Windows e Linux prima dei pacchetti, verde.
   - **D65-15, condizione del proprietario.** Suite verde sui tre sistemi (sopra) e in locale (1454 passati, 7 saltati).
     Profili: con le risposte registrate (51 Peg, Vega, eta Tau, TRAPPIST-1) **stessi valori** con 8.0.1 e 8.0.3 (due
     ambienti affiancati, cambiano solo date e durate); validazione in rete con `scripts/validate_profiles.py` sugli
     oggetti con i servizi che rispondevano: 51 Peg (9 nella tolleranza, 0 fuori, 6 non misurati), Vega (3/0/6),
     eta Tau (3/0/8, con 8.0.3 SIMBAD «too busy»), TRAPPIST-1 (45/0/6), Barnard's Star (0/0/3): **stessi valori ed
     esiti** nelle due versioni; 3C 273 e M 13 non misurabili (SIMBAD del CDS 404, mirror di Harvard sovraccarico).
     Esportazioni: cambiano solo le stringhe di provenienza (versione di Astropy, poi di AstroTwo) e le impronte T9 sono
     state rigenerate per questo. Esito: **Astropy 8.0.3 nella 1.1** e correzione solo Windows di P24 tolta.
   - **Test di rete** (a parte, Mac, `c4ccdbb`): 32 passati, 17 falliti, 3 saltati. I falliti per servizi giù o
     sovraccarichi (SIMBAD del CDS 404, mirror di Harvard «TAP service too busy», VizieR, XMatch e HiPS catalogue del
     CDS non raggiungibili); i tre profili di `test_network_three_objects` falliscono allo stesso modo con 8.0.1 e
     8.0.3. Uno non è un servizio giù: `test_read_moc_url_network`, il MocServer del CDS ora risponde a `get=moc` con un
     MOC **2.1** (`MOCDIM = FREQUENCY.SPACE`, CDSjavaAPI 7.5), rifiutato con l'errore dichiarato `MOC_VERSION_UNSUPPORTED`
     (D16-6); i `Moc.fits` dei HiPS sono ancora 1.x. Cambio del servizio, non della 1.1: proposta al proprietario nel
     report del W4a.
   - **Build di prova** (`d9e5766`, senza test, esecuzione 50072221005): W1–W7 ok; W7 sul runner Windows: contesto
     **OpenGL 4.6 core**, «llvmpipe (LLVM 23.1.6, 256 bits)», «4.6 (Core Profile) Mesa 26.3.1 (git-f367ac0da2)»,
     `opengl32sw.dll` e `libgallium_wgl.dll` caricate da `_internal` del pacchetto.
   - **Candidato 1.1.0** (`c4ccdbb`, build 10), in `~/Progetti/dist/1.1.0/`:

     | File | Byte | SHA-256 | Controlli |
     |---|---|---|---|
     | `AstroTwo-1.1.0.dmg` | 121 871 579 | `376431c45ed5bac56748b3d6ddf7be8d0a6f20e62c3eca918187448b99b2ea92` | `build_app.py`: 1454 test, V1–V10 ok; `make_dmg.py --execute` con `hdiutil verify`; `.dmg` montato: app 1.1.0, firma ad hoc valida, `--self-check` ok |
     | `AstroTwo-1.1.0-windows-x86_64.zip` | 151 245 680 | `f09fd896af1cb6c7150bbc70b5980ea426ded08f5828c4e976373a372c268b7b` | workflow con i test (esecuzione 50085185233): W1–W7 ok, W7 OpenGL 4.6 core llvmpipe, 226 librerie native con licenza |
     | `AstroTwo-1.1.0-linux-x86_64.AppImage` | 158 763 512 | `f4966528fca51ec286353418116815bd215687ede2becf74a2aadb0c98178acd` | stesso workflow: W3–W6 ok, 265 librerie native con licenza |
     | `AstroTwo-1.1.0-linux-x86_64.tar.gz` | 170 536 380 | `90defe53041b7a3f638d4e69abfde674ed9c6d213577c4ee5dbf39bde98362a7` | stesso workflow: W1–W7 ok (W2 e W7 non applicabili su Linux) |

     I rapporti dei build sono accanto ai pacchetti (`build-report-macos.json`, `-windows.json`, `-linux.json`):
     commit `c4ccdbb`, `dirty: false`, test eseguiti.
   - **Test saltati** (rapporti JUnit dell'esecuzione 50072223738): macOS 8, Ubuntu 14, Windows 38. Tutti i saltati
     solo su Windows o Ubuntu sono per strumenti solo macOS (`.dmg`, `iconutil`, librerie Mach-O, Portachiavi, menu di
     macOS), per il `THIRD_PARTY_LICENSES` della radice (quello del Mac, D65-7: i pacchetti hanno il proprio, controllato
     da W1 e W6), per permessi POSIX che su Windows non esistono (§3.2), per confronti che hanno senso solo dove la fine
     riga è già LF, e per `SIGALRM` di pytest-timeout (P30). Nessuno nasconde un difetto: ciò che saltano è provato
     altrove (W1–W7 nei pacchetti, test di Windows e Linux degli stessi percorsi) o non esiste su quel sistema.
   - **Osservazioni per la 1.1.1** (decide il proprietario): `test_t23_adql_async_and_cancel` intermittente sul
     runner macOS; `test_t11_sections_arrive_in_the_order_of_their_times` intermittente sul runner Windows (margine di
     3 s); su Windows, nella prima esecuzione di `tests.yml` su `c4ccdbb`, la suite si è fermata verso il 90 %
     (test d'interfaccia tra `test_image_base` e `test_samp`) per oltre un'ora senza che scattasse il limite di 120 s per
     test (metodo `thread` di pytest-timeout: probabile chiamata nativa di Qt che tiene il GIL); annullata e ripetuta;
     lo stesso commit ha passato la suite completa su Windows nel workflow del build. Proposta: `faulthandler_timeout`
     di pytest per avere la pila del test fermo; `scripts/validate_profiles.py` si ferma su tutto il giro quando SIMBAD
     non risponde per un oggetto; MOC 2.1 dal MocServer.

### 3.13 Sprint W4b: rilascio 1.1.0 (2026-12-22)

**Decisioni del proprietario del 2026-12-22.** La 1.1.0 si rilascia **adesso, senza il megatest a mano di Windows e
Linux nelle VM** (eccezione al passo 9 della `63`, decisa dal proprietario). **macOS** provato a mano da Guido sul
`.dmg` 1.1.0 installato in Applicazioni: versione 1.1.0, cielo funzionante, profilo di 51 Peg completato con il
grafico SED, «tutto ok» (`docs/megatest-runs/1.1.0.md`). **Windows e Linux pubblicati come sperimentali**, «not yet
tested by hand»: provati solo dai test automatici sui runner (`tests.yml`, `build-windows-linux` con W1–W7); scritto in
modo chiaro nelle note di rilascio, nel `README.md` (sezione *Download* con l'etichetta «Experimental») e in
`docs/installation.md`, con l'invito a segnalare i problemi (GitHub Issues, unico canale pubblico). Confermate le decisioni del
W4a: P36, tag `v1.1.0` sul candidato `c4ccdbb` (nessun nuovo build), DOI «concept» in `CITATION.cff` finché Zenodo non
dà quello della 1.1.0. Esiti del rilascio (tag, release, impronte riscaricate, DOI): sotto la lista, e `63` passi 10–14.

**Lista «1.1.1»** (regola di stop della `63` §3.1; le voci 1–6 sono anche nelle note di rilascio, «Planned for 1.1.1»):

| # | Voce | Da dove | Perché non è nella 1.1.0 |
|---|---|---|---|
| 1 | **Megatest W1–W18** di Windows e Linux nelle VM UTM (`62` §3.16, guida `docs/megatest-1.1.md`, D65-6 (a)); con l'esito, Windows e Linux perdono l'etichetta «Experimental» | Decisione del proprietario del 2026-12-22 | Rilascio adesso, Windows e Linux sperimentali |
| 2 | **MOC 2.1 dal MocServer del CDS** (`MOCDIM = FREQUENCY.SPACE`): oggi rifiutato con `MOC_VERSION_UNSUPPORTED` (D16-6); decidere se leggerne la parte spaziale (`16`) | Test di rete del W4a (`test_read_moc_url_network`, §3.12 punto 7) | Cambio del servizio, errore dichiarato; i `Moc.fits` dei HiPS sono ancora 1.x |
| 3 | **`scripts/validate_profiles.py` non si ferma** su tutto il giro quando SIMBAD non risponde per un oggetto: passa al successivo e lo scrive | Validazione del W4a (§3.12 punto 7) | Strumento di validazione, non dell'app |
| 4 | **`faulthandler_timeout`** di pytest, per avere la pila del test fermo (blocco della suite verso il 90 % sul runner Windows senza che scattasse il limite di 120 s; il 2026-12-17 anche il job macOS di `tests.yml` su `f8bbac8` annullato dopo 2 ore, esecuzione 50119190577) | `tests.yml` del W4a | Solo la suite dei test |
| 5 | **Test intermittenti** sui runner lenti: `test_t23_adql_async_and_cancel` (macOS), `test_t11_sections_arrive_in_the_order_of_their_times` (Windows, margine di 3 s) | `tests.yml` del W4a | Passano alla ripetizione e in locale; solo tempi dei runner |
| 6 | Dalla lista «1.0.1» (`64` §3.9), non ancora fatte: righe lunghe tagliate nel pannello dell'assistente; immagini del README (D62-5) | `64` §3.9 | Solo aspetto e documentazione |
| 7 | **Test di rete legati a SIMBAD:** con SIMBAD giù (CDS e Harvard) i nomi si risolvono con NED, che dà altre posizioni senza epoca o non conosce il nome; `test_moc_from_image_blocks_dss_network` (M 45 da NED: RA 56,869° invece di 56,601°, altro ritaglio DSS, area 4,1538 invece di 4,1399 deg²; il MOC resta identico al ricalcolo pixel per pixel), `test_demo_pleiadi` (Alcyone non in NED), i profili di `test_network_three_objects` (controparte Gaia non trovata senza epoca). Proposta: coordinate fisse nei test che non provano il risolutore dei nomi, o salto dichiarato quando risponde solo NED | Test di rete del W4b (2026-12-22) | Comportamento dichiarato di AstroTwo (servizio usato scritto, epoca mai assunta); solo i test |
| 8 | **Descrizione in `.zenodo.json`:** dice ancora «a macOS application» (e la parola chiave `macOS`); aggiornarla a macOS, Windows e Linux prima del prossimo archivio (il record della 1.1.0 ha già quel testo) | Verifica del record Zenodo della 1.1.0 (W4b) | Solo metadati; da decidere il testo |

**Esiti del rilascio (2026-12-22):**

- **Documenti** (commit `dca3e55`, solo documentazione): `README.md` con la sezione *Download* (macOS «Tested by
  hand», Windows e Linux «Experimental») e l'invito a segnalare i problemi; `docs/installation.md` con l'avviso nelle
  sezioni Windows e Linux e i limiti; `docs/megatest-runs/1.1.0.md`. Suite di default: 1454 passati, 7 saltati; ruff
  pulito.
- **Test di rete** (Mac, a parte, su `main` dopo `f8bbac8`, stesso codice di `c4ccdbb`): 29 passati, 20 falliti, 3
  saltati (HTTP 404 del CDS con la sonda). **Nessun errore di AstroTwo:** SIMBAD (CDS e Harvard: timeout, 503, 504),
  VizieR, XMatch, HiPS catalogue del CDS, MAST TAP e EPN-TAP di Parigi giù o sovraccarichi; con SIMBAD giù i nomi da
  NED (voce 7 sopra); MOC 2.1 del MocServer (voce 2). Riprovato a parte `test_moc_from_image_blocks_dss_network`:
  stesso esito, causa verificata (centro di M 45 da NED; con il centro di SIMBAD dalla cache l'area è 4,13991 deg²).
- **Tag** `v1.1.0` (annotato, «AstroTwo 1.1.0») su `c4ccdbb`; push di `main` (`f8bbac8..dca3e55`) e del tag.
- **Release su GitHub** «AstroTwo 1.1.0», non pre-release, «latest», con i quattro pacchetti e i quattro `.sha256`
  (https://github.com/guidogg13/AstroTwo/releases/tag/v1.1.0). File riscaricati con `gh release download`: dimensioni
  uguali, `shasum -a 256 -c` OK su tutti e quattro, `.sha256` identici agli originali.
- **Zenodo:** record 25530772, DOI della versione **`10.5281/zenodo.25530772`**, DOI «concept»
  `10.5281/zenodo.24314749` (`isVersionOf`), autore «Ratti, Guido», licenza `gpl-3.0-or-later`, versione `v1.1.0`
  (dal tag, come per la 1.0.0), data 2026-12-22; `CITATION.cff` con il DOI della versione e `date-released`
  2026-12-22 (passo 14), `README.md` con il DOI della 1.1.0 (commit `fbc9a86`, solo metadati, spinto); note della
  release su GitHub aggiornate con il DOI.

## 4. Cosa NON fa

- Non cambia niente su macOS: nessun comportamento nuovo, nessun nuovo `.dmg`, la 1.0 resta quella del build 9.
- Non costruisce pacchetti nel W1 e non li firma (Authenticode di Windows: non previsto; da decidere se servirà).
- Non sceglie in silenzio posti dei file, backend delle chiavi, formati dei pacchetti, scorciatoie: sono D65-n.
- Non porta AstroTwo su Windows ARM64 nativo né su Linux ARM64 (§3.4, D65-5).
- Non fa il push del workflow, non crea tag né release.
- Nel W3 non porta il controllo con le mani su Windows e Linux (D65-12), non unisce `windows-linux` né `gesti-mani` a
  `main`, non fa il megatest in UTM né il rilascio 1.1 (sprint W4), non aggiorna Astropy (D65-15).
- Nel W4b non fa nuovi build (si pubblicano i pacchetti costruiti da `c4ccdbb`), non tocca `gesti-mani` né il sito
  (`astrotwo-site`: testo per il proprietario in `dist/sito-1.1.0.md`, fuori dal repository).
- Nel W4a non tocca `gesti-mani`, non crea tag né release (W4b, dopo il megatest del proprietario), non porta il
  controllo con le mani in nessun sistema della 1.1.

## 5. Livello e dipendenze

- **Livello:** trasversale (distribuzione e test, fascia 60–69); tocca il codice dei livelli 1–3 solo nei punti di §3.2.
- **Dipende da:** `01-architettura.md` (S2, S5, A2), `04-cache.md`, `05-comandi-sessione.md`, `13`, `14`, `16`, `12`,
  `25`, `31`, `32`, `40`, `41`, `60-distribuzione-dmg.md`, `62-megatest-1-0.md`, `63-checklist-rilascio.md`.
- **Usato da:** sprint W2 e W3; `62` e `63` per la 1.1.

## 6. Input e output

- **Input:** il codice di `main`, `uv.lock`, i runner di GitHub Actions.
- **Output del W1:** questo file; le correzioni di §3.3; `tests/test_platform_portability.py`;
  `.github/workflows/tests.yml`. **Output previsti del W2:** pacchetti Windows e Linux (formati D65-3, D65-4) con
  impronta SHA-256, file di licenze per pacchetto (D65-7).

## 7. Interfaccia pubblica

- `astrotwo.core.catalogs.write_votable_file(vot, target) -> None`
- `astrotwo.core.catalogs.ascii_table_text(table, **kwargs) -> str`
- `astrotwo.core.vo_protocols.file_url_path(path: str) -> str` (solo Windows)
- Workflow `tests` di GitHub Actions (§3.5, §3.8).
- W2: `astrotwo.ai.keychain_keys.SYSTEM_STORES`, `store_name(system=None) -> str`;
  `astrotwo.core.cache.default_cache_root(system=None)`, `default_data_root(system=None) -> Path`;
  `astrotwo.ui.main_window.platform_shortcuts(platform_name=None)`, `configure_opengl(system=None) -> str`;
  `astrotwo.ui.sky_renderer_gl.opengl_choice`, `apply_software_opengl`, `is_software_renderer`, `SOFTWARE_GL_KEY`,
  `SOFTWARE_GL_ENV`; `scripts/export_fingerprints.py` (`fingerprints()`, `write_case(folder)`, `--output`,
  `--compare`).
- W3: `astrotwo.core.cache.SQLITE_LOCK_TIMEOUT` (`astrotwo.core.astropy_windows` tolto nel W4a, D65-15);
  `astrotwo.app_bundle.sources_text(info, system=None)`, `PACKAGE_EXTRA_SOURCES`; in `scripts/build_windows_linux.py`
  `check_no_hands`, `check_native_licenses`, `native_inventory`, `add_native_licenses`, `prune_linux_binaries`,
  `HANDS_EXCLUDES`, `LINUX_EXCLUDED_LIBS`, `WINDOWS_SYSTEM_DLLS`; in `scripts/third_party_licenses.py`
  `PACKAGE_PYTHON`, `PACKAGE_PYTHON_LICENSES`, `QT_PLATFORM_NOTICES`; input `pytest_args` di `tests.yml` e
  `skip_tests` di `build-windows-linux.yml`.
- W4a: `astrotwo.app_bundle.gl_probe() -> dict` e opzione `--gl-probe` dell'avvio (60);
  `astrotwo.ui.sky_renderer_gl.WINDOWS_GALLIUM_DRIVER`; in `scripts/build_windows_linux.py` `MESA_VERSION`,
  `MESA_FILES`, `MESA_MARKER`, `stage_mesa`, `without_wheel_opengl32sw`, `check_gl_probe`, `gl_probe_check`, opzione
  `--mesa-dir`; variabili `MESA_URL`, `MESA_SHA256` del job `windows` di `build-windows-linux.yml`.

## 8. Librerie e standard di riferimento

- Python `nturl2path` (conversione URL `file:` ↔ percorso di Windows), `pathlib`, `io`.
- Astropy `io.ascii` e `io.votable` (writer invariati, solo la destinazione cambia).
- `keyring` 25.x: backend `Windows.WinVaultKeyring` e `SecretService.Keyring` (per D65-1).
- PyInstaller 6.22.3 (A2) per i pacchetti del W2; AppImage (D65-4).
- XDG Base Directory Specification; cartelle note di Windows (`%LOCALAPPDATA%`, `%APPDATA%`) per D65-2.
- GitHub Actions: `actions/checkout@v4`, `astral-sh/setup-uv@v6`, `actions/upload-artifact@v4` (versioni da
  ricontrollare al primo run).

## 9. Regole e vincoli

- **macOS invariato:** ogni correzione o è identica su macOS (provato da un test che confronta i byte) o è dietro
  `os.name == "nt"` / `sys.platform`. Un cambio che non si può provare così va al W2 come decisione.
- **Esportazioni di dati identiche byte per byte su tutti i sistemi** (CSV, ECSV, VOTable, FITS, MOC, sessione,
  `properties`): fine riga `\n`, UTF-8. Per PNG e PDF vale D65-10.
- Regola d'oro n. 5 (chiavi solo in un archivio sicuro del sistema, mai in file): resta, la forma per Windows e Linux è
  D65-1 e cambia `CLAUDE.md` e `01` solo con la decisione del proprietario.
- Test: `uv run python -m pytest -q`, ruff pulito; il numero di test non scende.

## 10. Casi limite ed errori

- Un valore di testo con `\r\n` dentro (raro) in un CSV o ECSV esportato su Windows diventa `\n`: su macOS e Linux
  non cambia niente. Da ricontrollare quando i runner Windows girano.
- Un VOTable salvato con un nome che finisce in `.gz` va ancora ad Astropy, che lo comprime come prima (su macOS
  invariato); su Windows il testo dentro il gzip avrebbe ancora `\r\n`: caso raro, da ricontrollare nel W2.
- Linux senza Secret Service (server senza sessione grafica): l'IA dà `KEYCHAIN_UNAVAILABLE` `store_unavailable`;
  il resto funziona (regola d'oro n. 7). Mai un ripiego su file.
- Windows o Linux senza OpenGL 4.1: `GL_UNAVAILABLE`, poi disegno software dal prossimo avvio (D65-8, §3.7); se
  anche il software non arriva a 4.1 core, `GL_UNAVAILABLE` e nessun altro tentativo (`ASTROTWO_OPENGL` per forzare).
- `LOCALAPPDATA` o `XDG_*` relativi o vuoti: si usano i default del sistema (specifica XDG).
- Sessione aperta su un altro sistema: errori `file_unreadable` / `path_not_absolute` del 05 (D65-10).

## 11. Esposizione all'IA

Non applicabile: nessuno strumento nuovo; P5 rafforza solo la riduzione dei percorsi del 32 §3.7 su Windows.

## 12. Test di accettazione

- **T1** (W1) Esportazioni VOTable e testo con gli stessi byte di prima su macOS e Linux
  (`test_votable_bytes_unchanged_where_lf`, `test_ascii_bytes_unchanged_where_lf`).
- **T2** (W1) Con `os.linesep` di Windows simulato, CSV/ECSV/VOTable senza `\r`, UTF-8
  (`test_ascii_text_lf_with_windows_linesep`, `test_exports_without_cr_with_windows_linesep`).
- **T3** (W1) Nessuna scrittura di testo senza `newline` in `src/` (`test_text_writes_declare_newline`).
- **T4** (W1) URL `file:` di Windows → percorso (`test_file_url_path_windows`; `test_samp_file_url_windows` sul runner).
- **T5** (W1) Percorsi di Windows ridotti al nome solo su Windows
  (`test_windows_paths_reduced_to_file_names_only_on_windows`).
- **T6** (runner) Suite di default verde su `macos-latest`; elenco dei fallimenti di `windows-latest` e
  `ubuntu-latest` portato nel W2.
- **T7** (W2b, runner) Pacchetti: controlli W1–W4 di §3.9 sui pacchetti scompattati (contenuto e licenze,
  `opengl32sw.dll`, `--self-check`, `--smoke-profile`); sul Mac `tests/test_build_windows_linux.py`.
- **T8** (W3) Megatest a mano in UTM (D65-6), `62` §3.16 (W1–W16).
- **T9** (W2, runner) Stessa esportazione con data fissa → stessa impronta SHA-256 sui tre sistemi (D65-10):
  `test_t9_fingerprints_equal_reference` su ogni runner e job `fingerprints` del workflow (§3.8).
- **T10** (W2) Chiavi: solo il backend del sistema, mai la scelta di `keyring` (`test_keychain_forced_backend_per_system`,
  `test_keychain_unavailable_without_system_store`); cartelle per sistema (`test_folders_per_system`,
  `test_sed_and_samp_folders_follow_the_data_root`); scorciatoie (`test_shortcuts_per_system`); OpenGL
  (`test_opengl_choice_and_software_renderers`, `test_apply_software_opengl`, `test_configure_opengl_*`,
  `test_opengl_fallback_declared`).

- **T11** (W3, runner) Pacchetti senza controllo con le mani (D65-12): **W5** su `.zip`, `.tar.gz` e AppImage estratta;
  sul Mac `test_w5_no_hands_files_and_modules`, `test_w5_unreadable_archive_fails`,
  `test_spec_excludes_hands_and_workflows_install_no_extra`.
- **T12** (W3, runner) Licenze complete: **W6** (ogni libreria nativa nell'inventario di `THIRD_PARTY_LICENSES`, e
  viceversa); costruzione fermata da una libreria senza origine (`test_add_native_licenses_refuses_unknown`); file per
  sistema con i testi di Python, Qt, Mesa/LLVM e Microsoft (Windows), runtime dell'AppImage (Linux)
  (`test_package_file_per_system`); `SOURCES.txt` per sistema (`test_sources_text_of_the_packages`); D65-14
  (`test_prune_linux_binaries_d65_14`).
- **T13** (W3, runner) Chiavi API nell'archivio vero del sistema e mai in file (`tests/test_keys_os_store.py`: Windows,
  Linux con GNOME Keyring, Linux senza Secret Service).
- **T14** (W3) Correzioni solo Windows provate sul Mac contro il comportamento di riferimento: lucchetto della cache
  (`test_sqlite_lock_timeout_per_system`). Dal W4a la lettura dei VOTable con `long` e null a 64 bit si prova su ogni
  sistema senza correzioni (`tests/core/test_votable_long_null.py`, D65-15).
- **T15** (W4a, runner) Mesa per Windows (D65-13): **W2** e **W7** sul `.zip` scompattato (contesto OpenGL software
  almeno 4.1 core con le DLL del pacchetto); sul Mac `test_build_workflow_pins_mesa_for_windows`,
  `test_stage_mesa_checks_files_and_digests`, `test_wheel_opengl32sw_removed`, `test_w2_mesa_files`,
  `test_w7_gl_probe_report`, `test_gl_probe_option`, `test_apply_software_opengl` (`GALLIUM_DRIVER`), licenze in
  `test_package_file_per_system`.
- **T16** (W4a) Astropy 8.0.3 (D65-15): suite verde sui tre runner; profili con le risposte registrate identici
  (valori) con 8.0.1 e 8.0.3; validazione di rete dei profili (`scripts/validate_profiles.py`) senza valori cambiati.

## 13. Decisioni aperte

**Decise dal proprietario il 2026-11-16 (brief del W2), come nel consiglio:** D65-1 (a), D65-2 (a), D65-3 (a), D65-4
(a) su `ubuntu-22.04` con `.tar.gz`, D65-5 (a), D65-7 (a), D65-8 (b), D65-9 come proposto, D65-10 (a).
**Decise dal proprietario il 2026-12-16 (sprint W3):** D65-11 (a) nessuna firma per Windows e Linux nella 1.1; D65-12
(brief del W3) controllo con le mani solo macOS; D65-14 (a) e D65-16 (a) durante lo sprint, come nel consiglio.
**Decise dal proprietario il 2026-12-17 (sprint W4a):** D65-6 (a) (Windows 11 ARM con l'app x64 nell'emulazione di
Windows e Ubuntu 24.04 x86_64 emulato); D65-13 (b) (Mesa recente di mesa-dist-win nel pacchetto Windows, versione e
SHA-256 fissate, licenze; deve dare OpenGL 4.1 in software: §3.12 punto 2); D65-15 Astropy 8.0.3 nella 1.1 **solo** se
la suite è verde sui tre sistemi e la validazione dei profili non cambia nessun valore, e allora senza la correzione
solo Windows; altrimenti resta 8.0.1, scritto qui (§3.12 punti 3 e 7).
**Aperte:** nessuna. La tabella resta come memoria delle proposte.

| ID | Domanda | Proposte | Consiglio |
|---|---|---|---|
| **D65-1** | Dove tenere le **chiavi API** su Windows e Linux (regola d'oro n. 5, `01` S2/S5, 31)? | (a) backend forzato per sistema, come oggi su macOS: **Gestione credenziali di Windows** (`keyring.backends.Windows.WinVaultKeyring`), **Secret Service** su Linux (`keyring.backends.SecretService.Keyring`: GNOME Keyring, KWallet ≥ 5.97, KeePassXC); mai `keyrings.alt` né file; senza servizio `KEYCHAIN_UNAVAILABLE`. (b) IA solo su macOS nella 1.1 | **(a)**: stesse garanzie del Portachiavi (archivio cifrato dell'utente, nessun file nostro); le librerie sono già in `uv.lock`. Cambia il testo della regola d'oro n. 5 («archivio sicuro del sistema: Portachiavi su macOS, Gestione credenziali su Windows, Secret Service su Linux») |
| **D65-2** | **Cartelle** di cache, punti SED e VOTable ricevuti via SAMP su Windows e Linux | (a) Windows: `%LOCALAPPDATA%\AstroTwo\Cache\`, `%LOCALAPPDATA%\AstroTwo\Profiles\`, `%LOCALAPPDATA%\AstroTwo\SAMP\received\`; Linux (XDG): `$XDG_CACHE_HOME/astrotwo/` (di default `~/.cache/astrotwo/`), `$XDG_DATA_HOME/astrotwo/Profiles/` e `…/SAMP/received/` (di default `~/.local/share/astrotwo/`); macOS invariato. (b) `QStandardPaths` di Qt. (c) lasciare `~/Library/…` | **(a)**: posti standard di ciascun sistema, calcolati dalle variabili d'ambiente senza Qt (il 04 è livello 1) e senza dipendenze nuove; `LOCALAPPDATA` e non `APPDATA` perché sono dati grandi o locali, da non copiare nei profili di rete |
| **D65-3** | **Pacchetto Windows** | (a) `.zip` della cartella `onedir` di PyInstaller (si scompatta e si avvia `AstroTwo.exe`); (b) installatore Inno Setup per utente (senza diritti di amministratore, menu Start, disinstallazione); (c) MSI/MSIX | **(a) per la 1.1**, (b) dopo se gli utenti lo chiedono: lo zip non richiede diritti di amministratore (PC universitari), non lascia tracce, si costruisce e si prova in modo più semplice; senza firma Authenticode Windows mostra SmartScreen in entrambi i casi |
| **D65-4** | **Pacchetto Linux** | (a) **AppImage** (un file, tutte le distribuzioni con glibc ≥ 2.34); (b) `.tar.gz` della cartella `onedir`; (c) Flatpak; (d) `.deb`/`.rpm` | **(a)**, costruito su **`ubuntu-22.04`** (glibc 2.35, la più vecchia compatibile con PySide6 6.11.3: con `ubuntu-latest` = 24.04 il pacchetto non partirebbe su Ubuntu 22.04 e Debian 12), con il runtime statico (non serve `libfuse2`, assente di default da Ubuntu 22.04); più (b) come copia dello stesso contenuto, a costo quasi zero. Flatpak e `.deb` chiedono un pacchetto per sistema e manutenzione |
| **D65-5** | **Architetture** | (a) solo **x86_64** (Windows e Linux) nella 1.1; (b) anche ARM64 | **(a)**: le ruote `win_arm64` di 8 dipendenze non esistono (§3.4); Windows 11 ARM esegue i programmi x86_64 in emulazione. Linux ARM64 da riconsiderare quando `spherical-geometry` avrà la ruota |
| **D65-6** | **Macchine virtuali UTM** per il W3 (Mac con Apple Silicon) | (a) Windows 11 ARM in UTM (virtualizzazione, AstroTwo x86_64 in emulazione Prism) + Ubuntu 24.04 x86_64 **emulato** in UTM (QEMU, lento); (b) Ubuntu 24.04 ARM64 con Rosetta per Linux e librerie `amd64` in multiarch; (c) runner ARM di GitHub (`windows-11-arm`, `ubuntu-24.04-arm`) per le prove automatiche, se il repository è pubblico | **(a)** per il megatest, con una prova breve all'inizio del W2 per sapere se l'emulazione regge; in nessuna delle due VM c'è una GPU con OpenGL 4.1: serve D65-8 per vedere il cielo. (b) solo se (a) è troppo lento; (c) utile ma da verificare (visibilità del repository) |
| **D65-7** | **Licenze di terze parti** per Windows e Linux | (a) un `THIRD_PARTY_LICENSES` per pacchetto, generato da `scripts/third_party_licenses.py` sul runner, con le dipendenze di quel sistema e i componenti di Qt inclusi; test per sistema; (b) un file unico con le dipendenze di tutti i sistemi | **(a)**: ogni pacchetto dichiara esattamente ciò che contiene (come il `.dmg`, `60` §3.7); il file di macOS resta quello di oggi |
| **D65-8** | **OpenGL** senza GPU adatta (VM, desktop remoto, driver vecchi) | (a) come oggi: `GL_UNAVAILABLE` e cielo non disegnato; (b) Windows: Mesa `llvmpipe` di Qt (`opengl32sw.dll`, se è nelle ruote di PySide6: **da verificare**) quando l'OpenGL nativo è sotto 4.1, dichiarato nella barra di stato; Linux: Mesa `llvmpipe` del sistema (già 4.5 core) | **(b)**, solo Windows e Linux: senza, il cielo non si vede nelle VM del W3; un ripiego dichiarato e lento è meglio di niente. Prima va verificato che `opengl32sw.dll` ci sia (altrimenti va incluso Mesa per Windows, licenza MIT) |
| **D65-9** | **Scorciatoie** su Windows e Linux (40) | Schermo intero **F11** (`StandardKey.FullScreen`), modo notte **Ctrl+Shift+N**, assistente **Ctrl+Shift+A**, impostazioni **Ctrl+,**; macOS invariato (⌃⌘F, ⌃⌘N, ⌃⌘A, ⌘,) | Come proposto: niente tasto Windows/Super (preso dal sistema), F11 è la convenzione di Windows e dei desktop Linux |
| **D65-10** | **Identità byte per byte** tra sistemi | (a) dati (CSV, ECSV, VOTable, FITS, MOC, sessione, `properties`) identici, provati con impronte sui tre runner; PNG e PDF «stesso contenuto», non stessi byte (font del sistema, data del PDF); sessioni non portabili tra sistemi (percorsi assoluti), dichiarato; (b) anche PNG identici, con un font dentro l'app | **(a)**: i dati scientifici sono quelli che devono essere riproducibili; per il PNG servirebbe disegnare tutto il testo con un font nostro, lavoro grande per un guadagno piccolo |
| **D65-11** | **Firma dei pacchetti** di Windows (Authenticode) e di Linux (W2) | (a) nessuna firma nella 1.1: impronta SHA-256 accanto a ogni pacchetto, istruzioni per SmartScreen in `docs/installation.md` (come il `.dmg` 1.0 senza Developer ID); (b) certificato Authenticode (OV/EV, a pagamento, o Azure Trusted Signing) per lo `.zip`; (c) firma GPG dell'AppImage | **(a)** per la 1.1: stessa scelta del Mac 1.0 (A6-b), nessun costo; SmartScreen chiede una volta sola. (b) da riconsiderare se gli utenti Windows lo chiedono; (c) poco usata dagli utenti dell'AppImage |
| **D65-12** | **Controllo con le mani** (prototipo sul branch `gesti-mani`) su Windows e Linux | — | **Deciso dal proprietario il 2026-12-16 (brief del W3): solo macOS.** Le versioni Windows e Linux non lo hanno; il branch `gesti-mani` non si unisce a `main` in questo sprint. Quando un giorno verrà unito: la funzione disattivata e il pulsante nascosto fuori da macOS (controllo su `sys.platform`), l'extra «hands» (`mediapipe`, OpenCV) mai nei build di Windows e Linux. Garanzie già nel W3: PyInstaller esclude `mediapipe`, `cv2` e `astrotwo.ui.hand_control`; i workflow non installano extra; il controllo **W5** fallisce se un pacchetto contiene file o moduli del controllo con le mani o `hand_landmarker.task` |
| **D65-13** | **OpenGL software su Windows**: `opengl32sw.dll` di PySide6 6.11.3 è Mesa 11.2.2 con LLVM 3.6.2 (P28) | (a) provare nella VM del W4 e decidere dopo; (b) includere subito un Mesa recente per Windows (mesa-dist-win, MIT; versione e SHA-256 fissati nel workflow, licenze nel pacchetto, ~+30 MB); (c) nessun ripiego su Windows, limite scritto | **(a)** (deciso come passo dal proprietario il 2026-12-16): se nella VM il cielo non si vede, consiglio (b) |
| **D65-14** | **Librerie di Ubuntu nel pacchetto Linux** (P27) | (a) togliere `libqgtk3` (e la pila GTK3) e `libstdc++`/`libgcc_s`; (b) togliere solo `libqgtk3`; (c) lasciare tutto, documentato | **Deciso (a) dal proprietario il 2026-12-16**: meno librerie LGPL, `libstdc++` del sistema (≥ quella di 22.04) per il Mesa del sistema; le librerie rimaste nell'inventario delle licenze (§3.11); da provare nel W4 (W18 della `62`) |
| **D65-15** | **Aggiornare Astropy** 8.0.1 → 8.0.3 (P24 corretto upstream in 8.0.2) | (a) con la prossima versione per macOS (1.0.1 o 1.1): `uv.lock`, `THIRD_PARTY_LICENSES`, test di rete e validazione, poi togliere `astropy_windows.py`; (b) subito su `windows-linux` (cambia anche macOS) | **(a)**: nel W3 macOS resta invariato (regola dello sprint); la correzione solo Windows si spegne da sola con un Astropy non in `AFFECTED` |
| **D65-16** | **Lucchetto di SQLite della cache su Windows** (P25; `04` §3: 5 s) | (a) 30 s solo su Windows; (b) 30 s ovunque; (c) 5 s e limite dichiarato | **Deciso (a) dal proprietario il 2026-12-16**: `SQLITE_LOCK_TIMEOUT` del 04, macOS e Linux invariati. **Seconda parte (2026-12-16)**: con 30 s il T9 sul runner del build dava ancora 5 `database is locked`; deciso giornale **WAL solo su Windows** (`SQLITE_JOURNAL_MODE`); se T9 fallisse ancora sui runner, limite dichiarato su Windows (xfail con motivo nel 04 e qui) |

## 14. Registro modifiche

| Data | Autore | Modifica |
|---|---|---|
| 2026-11-16 | Claude Code | Creazione del file (stato: bozza), sprint W1, su richiesta del proprietario (decisioni del 2026-11-16 nella nota in testa). Analisi di portabilità: 23 punti (P1–P23) con file, riga, gravità e correzione; ruote di `uv.lock` per sistema; correzioni del W1 senza cambi su macOS (P2–P5, P22, P23); workflow `.github/workflows/tests.yml` (non spinto); D65-1…D65-10 aperte con consiglio. |
| 2026-11-16 | Claude Code | **Sprint W2a** (brief del proprietario del 2026-11-16): D65-1, 2, 3, 4, 5, 7, 8, 9, 10 decise come nel consiglio (D65-6 aperta). Correzioni senza cambi su macOS (§3.7): chiavi per sistema (31), cartelle per sistema (04, 25, 40), OpenGL di ripiego dichiarato (41), scorciatoie (40), testi della chiave (40, 44). Identità dei byte (§3.8): `scripts/export_fingerprints.py`, impronte di riferimento, test T9 e job `fingerprints` del workflow `tests`. Stati P1, P6, P10–P13, P15, P16 → W2. Stato del file: bozza. |
| 2026-11-16 | Claude Code | **Sprint W2b:** §3.9 pacchetti (workflow manuale `build-windows-linux.yml`, `scripts/build_windows_linux.py`, `.zip` di Windows, AppImage e `.tar.gz` di Linux su `ubuntu-22.04`, `.sha256`, controlli W1–W4 sui pacchetti scompattati, autocontrollo per sistema e `--report-file` nel 60, licenze per pacchetto con le componenti da completare); §3.10 megatest W1–W16 nella `62` §3.16; `docs/installation.md` per Windows e Linux con i limiti; P7, P8, P9, P18, P21 → W2b; T7, T8. Stato del file: bozza. |
| 2026-12-16 | Claude Code | **Sprint W3** (decisioni del proprietario del 2026-12-16; branch `windows-linux`): nota in testa, §3.2 P24–P34, nuova §3.11 (workflow veri, correzioni, licenze complete con inventario delle librerie native e W6, D65-14, Universal CRT, niente mani con W5, chiavi sui runner), §4, §7, §12 T11–T14, §13 D65-11/12/14/16 decise e D65-13, D65-15 aperte. Esiti dei runner e artefatti nel report dello sprint e in `panoramica.md`. Stato del file: bozza. |
| 2026-12-17 | Claude Code | **Sprint W4a** (decisioni del proprietario del 2026-12-17): nota in testa, nuova §3.12 (unione su `main`, Mesa 26.3.1 per Windows con W2 riscritto e nuovo W7, Astropy 8.0.3 senza la correzione solo Windows, versione 1.1.0, documenti, guida al megatest), §4, §7, §12 T14–T16, §13 D65-6, D65-13, D65-15 decise. Stato del file: bozza. |
| 2026-12-17 | Claude Code | **Sprint W4a, P36:** nuovo punto P36 (cache: `os.replace` del file di una voce letta da un altro thread su Windows → `PermissionError`; ora nuovi tentativi per circa 1,9 s, poi `CACHE_UNAVAILABLE`), trovato da `tests.yml` sul runner Windows (esecuzione 50072223738); `04` §3 e registro annotati. Stato invariato (`bozza`). |
| 2026-12-17 | Claude Code | **Sprint W4a, esiti:** §3.12 punto 7 (tests.yml, D65-15 con i confronti dei profili, test di rete, build di prova e candidato 1.1.0 con byte, SHA-256 e controlli, test saltati, osservazioni per la 1.1.1). Stato invariato (`bozza`). |
| 2026-12-22 | Claude Code | **Sprint W4b (decisioni del proprietario del 2026-12-22):** nota in testa, nuova §3.13 (rilascio 1.1.0 senza megatest a mano di Windows e Linux, sperimentali; lista «1.1.1» con 8 voci; esiti: documenti, test di rete, tag `v1.1.0` su `c4ccdbb`, release con impronte riscaricate, DOI `10.5281/zenodo.25530772`), §4. Stato invariato (`bozza`). |
| 2026-12-22 | Claude Code | **Canale delle segnalazioni (decisione del proprietario del 2026-12-22):** GitHub Issues è l'unico canale pubblico per problemi e proposte; §3.13, `README.md`, `docs/installation.md` e note della release `v1.1.0` allineati. Lista «1.1.1» invariata. Stato invariato (`bozza`). |
