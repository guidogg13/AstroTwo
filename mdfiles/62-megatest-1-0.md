# 62-megatest-1-0.md — Megatest a mano prima della 1.0

**Stato:** approvato

> Creato il 2026-11-10 (sprint D2, Fase D) su richiesta del proprietario: il
> piano dei rilasci (decisione del 2026-11-09, confermata il 2026-11-10) dice
> che dalla beta 5 si va alla 1.0 **dopo un megatest fatto a mano**. Questo
> file è l'elenco delle prove. Non è un modulo di codice: le sezioni che
> parlano di codice dicono «non applicabile» con il motivo.

## 2. Scopo

Dare a chi prova AstroTwo a mano, prima del rilascio della 1.0, un elenco di
prove brevi, una per riga, con il risultato atteso, che copra tutte le aree
dell'app usate da un astrofisico.

## 3. Cosa fa

### 3.1 Come si fa il megatest

- **Chi:** il proprietario o una persona da lui indicata, sul Mac.
- **Su quale app:** il megatest si fa **sull'app installata dal `.dmg`
  candidato** (`63` passo 9): il `.dmg` prodotto da `scripts/make_dmg.py`
  (`63` passo 7 o 8), controllato con le prove K1–K3, e AstroTwo trascinata
  in `/Applications`. Mai con `uv run astrotwo` né aprendo direttamente
  `dist/AstroTwo.app`.
- **Prima di cominciare:**
  - Mac con macOS 15 o successivo, Apple silicon (`docs/installation.md`);
  - **TOPCAT** installato (per SAMP e per i confronti);
  - per l'assistente: **Ollama** o **LM Studio** con un modello scaricato, e
    una chiave API di un provider cloud;
  - il `.dmg` candidato **e** il suo file `.sha256`, nella stessa cartella
    (per esempio *Downloads*), e nessuna copia precedente di AstroTwo in
    `/Applications` (spostarla nel Cestino prima di cominciare);
  - un file FITS con WCS (per esempio un'immagine DSS scaricata da SkyView) e
    un catalogo VOTable o CSV con colonne di posizione;
  - cache vuota: **AstroTwo → Settings… → Clear cache**.
- **Come si scrive l'esito:** una copia di questo elenco con, per ogni prova,
  **OK**, **KO** con una riga di descrizione, oppure **non fatta** con il
  motivo (es. servizio giù). Si annotano la data, la versione dell'app
  (**About AstroTwo**) e la versione di macOS.
- **Regole:** una prova si fa **una volta sola, come scritta**; se il
  risultato non è quello atteso si scrive KO e si va avanti (niente
  correzioni durante il megatest). Il servizio che non risponde è
  «non fatta», non KO, salvo che l'app non lo dica (allora è KO).
- **Durata prevista:** circa due ore.
- **Esito della 1.0:** si rilascia solo con **zero KO**, oppure con i KO
  che il proprietario dichiara non bloccanti, scritti nelle note di rilascio.

### 3.1bis Il `.dmg` candidato (K)

Prove aggiunte nello sprint D6 (decisione D60-7 del proprietario del
2026-11-11). Si fanno per prime, nell'ordine.

| # | Prova | Risultato atteso |
|---|---|---|
| K1 | Nel Terminale, nella cartella del `.dmg`: `shasum -a 256 -c AstroTwo-<versione>.dmg.sha256` | Una riga `AstroTwo-<versione>.dmg: OK`; nessun `FAILED` (`docs/installation.md`) |
| K2 | Doppio clic sul `.dmg` | Si monta il volume **«AstroTwo <versione>»**; la finestra del Finder mostra **solo** due voci: **AstroTwo** e il collegamento **Applications** (icona con la freccia del collegamento); nessuno sfondo né disposizione speciale delle icone (D60-7) |
| K3 | Trascinare **AstroTwo** sul collegamento **Applications** della stessa finestra, poi espellere il volume | AstroTwo è copiata in `/Applications` (`ls -d /Applications/AstroTwo.app` la trova); il volume si espelle senza errori |

### 3.2 Avvio e installazione (A)

| # | Prova | Risultato atteso |
|---|---|---|
| A1 | Primo avvio di AstroTwo da `/Applications` (installata in K3), con «Apri comunque» se il `.dmg` non è notarizzato (`docs/installation.md`) | L'app si apre; nessun messaggio di errore; **AstroTwo → About AstroTwo** dice la versione 1.0 candidata |
| A2 | Chiudere e riaprire l'app | Si riapre con le stesse preferenze; nessuna finestra di errore |
| A3 | **Help → Licenses…** | Elenco delle licenze di terze parti, Qt (LGPL) compresa; si chiude senza errori |
| A4 | **App senza firma Developer ID (la 1.0, A6-b decisa il 2026-11-11).** Portare il `.dmg` candidato su un Mac come lo riceve un utente, cioè **scaricato** (browser, AirDrop o posta: solo così macOS gli mette l'attributo di quarantena; controllo: `xattr -p com.apple.quarantine AstroTwo-<versione>.dmg` stampa una riga). Possibilmente un altro Mac; senza AstroTwo in `/Applications`. Poi K1–K3 e primo avvio con doppio clic, seguendo `docs/installation.md` («First launch») | Al primo doppio clic macOS **mostra l'avviso** e non apre l'app; in **Impostazioni di Sistema → Privacy e sicurezza → Sicurezza** c'è **«Apri comunque»**; dopo la conferma e la password l'app si apre; i passi coincidono con quelli di `docs/installation.md` (una differenza nei nomi dei pulsanti o nell'ordine è KO **non bloccante**, da correggere nella pagina); al secondo avvio nessun avviso. Annotare la versione di macOS |
| A4bis | **Solo per una versione firmata Developer ID e notarizzata** (A6-b: non la 1.0; altrimenti «non fatta»): come A4, poi `spctl --assess --type execute -vv /Applications/AstroTwo.app` | L'app si apre **senza** avviso né «Apri comunque»; `spctl` dice `accepted` e `source=Notarized Developer ID` |

### 3.3 Atlante HiPS (H)

| # | Prova | Risultato atteso |
|---|---|---|
| H1 | Avvio con la cache vuota | Compare il survey di default; la barra di stato mostra posizione, valore del pixel con unità, ordine HiPS e risoluzione sotto il cursore |
| H2 | Campo *Go to* (⌘L): `M 31`, Invio | La vista si centra su M 31; il comando `view.goto` compare nel pannello Comandi |
| H3 | *Go to*: `00:42:44.3 +41:16:09` | Stessa posizione di H2 entro pochi secondi d'arco |
| H4 | **Data → HiPS survey…**, `CDS/P/2MASS/color` | Il survey cambia; i crediti del survey sono visibili |
| H5 | Trascinare, zoom con la rotella e con ⌘+ / ⌘− | La vista si muove senza scatti visibili; nessun riquadro nero che resta |
| H6 | **View → Coordinate grid** in ICRS, poi in Galactic | Griglia visibile con le etichette; cambio di sistema immediato |
| H7 | **Tools → Distance** tra due stelle note (per esempio le due componenti di Albireo) | Distanza angolare con unità; il comando è registrato |
| H8 | **Tools → Simbad pointer** su una stella brillante | Compare il nome SIMBAD dell'oggetto con la fonte |
| H9 | **View → Night mode** (⌃⌘N), poi di nuovo | Tutta l'interfaccia diventa rossa, poi torna com'era |

### 3.4 Immagini FITS (F)

| # | Prova | Risultato atteso |
|---|---|---|
| F1 | **File → Open image…** (⌘O) con il FITS preparato | L'immagine compare al posto giusto nel cielo, sopra il survey; un livello nuovo nel pannello Layers |
| F2 | Puntare una stella dell'immagine | Il valore del pixel dell'immagine (con l'unità di `BUNIT`, se c'è) nella barra di stato; le coordinate coincidono con quelle del survey sotto |
| F3 | Nel pannello Layers: opacità al 50 %, poi visibilità spenta | L'immagine diventa trasparente, poi sparisce; il survey resta |
| F4 | Aprire un file che non è un FITS rinominato `.fits` | Finestra con un messaggio chiaro; l'app non si chiude; nessun livello nuovo |

### 3.5 Cataloghi (C)

| # | Prova | Risultato atteso |
|---|---|---|
| C1 | *Go to* `Pleiades`, zoom fino a un campo di circa 15′ (le stelle di Gaia DR3 nel campo devono essere meno di 5000), **Data → Catalog in view…** Gaia DR3 (correzione D62-7: con tutto il campo delle Pleiadi l'app risponde, giustamente, `REGION_TOO_LARGE` «ridurre il raggio») | Simboli sulle stelle; nel pannello Layers il numero di righe, il servizio e l'epoca dichiarata (J2016.0) |
| C2 | Selezionare una riga nel pannello Table | La sorgente si evidenzia nel cielo; cliccare una sorgente nel cielo seleziona la sua riga |
| C3 | **File → Open catalog…** con il VOTable o CSV preparato | Nuovo livello catalogo; se il file non dichiara sistema o epoca, il pannello Layers lo dice (nessuna epoca assunta) |
| C4 | Catalogo SIMBAD nella stessa vista | Secondo livello catalogo con colore diverso; i due livelli si accendono e si spengono a parte |

### 3.6 Incrocio (X)

| # | Prova | Risultato atteso |
|---|---|---|
| X1 | **Data → Cross-match catalogs…** Gaia DR3 × SIMBAD (C1, C4), migliore corrispondenza, 2″, metodo locale | Nuovo catalogo con le coppie e la colonna della separazione; report con criteri, epoche e conteggi |
| X2 | Stessi due cataloghi in TOPCAT (*Pair Match*, 2″, *Best match*) | Stesso numero di coppie di X1 (una differenza si scrive con le coppie in più o in meno) |
| X3 | Stesso incrocio con il metodo XMatch del CDS | Risultato con lo stesso numero di coppie di X1, oppure, se il CDS è giù, un messaggio chiaro e nessun risultato parziale presentato come completo |
| X4 | Modo «righe di A senza corrispondenza» | Catalogo con le sole righe senza coppia; conteggio = righe di A − coppie di X1 |

### 3.7 Cone search e ADQL (Q)

| # | Prova | Risultato atteso |
|---|---|---|
| Q1 | **Data → Cone search…** su un servizio della lista, centro della vista, 5′ | Nuovo livello catalogo; la query è nella provenienza del livello |
| Q2 | **Data → ADQL query…**, esempio Gaia DR3, **Insert view centre and radius**, **Check**, poi invio sincrono | Tabella con le righe; numero di righe uguale a quello della stessa query in TOPCAT |
| Q3 | ADQL con un errore di sintassi | Messaggio di errore del servizio, leggibile; nessun livello vuoto creato |
| Q4 | La stessa query in modo asincrono | Stesso risultato di Q2; la finestra mostra l'avanzamento e permette di annullare |

### 3.8 MOC (M)

| # | Prova | Risultato atteso |
|---|---|---|
| M1 | **File → Open MOC…** con il `Moc.fits` di un survey HiPS scaricato con il browser (per esempio `https://skies.esac.esa.int/2MASSColor/Moc.fits`; correzione D62-7: il MocServer risponde HTTP 413 alla richiesta del MOC di un survey intero) | Area colorata nel cielo; nel pannello Layers l'ordine del MOC e l'ordine a cui è disegnato |
| M2 | Zoom molto vicino al bordo del MOC | Il bordo resta coerente; la nota «disegnato all'ordine …, per eccesso» quando l'ordine di disegno è minore |
| M3 | Aprire un file `.json` che non è un MOC | Messaggio chiaro; nessun livello |

### 3.9 SAMP con TOPCAT (S)

| # | Prova | Risultato atteso |
|---|---|---|
| S1 | Avviare TOPCAT, poi **Tools → SAMP → Connect** | AstroTwo usa l'hub di TOPCAT; **Connected applications** elenca TOPCAT |
| S2 | Inviare il catalogo Gaia DR3 di C1 a TOPCAT | La tabella compare in TOPCAT con lo stesso numero di righe |
| S3 | In TOPCAT selezionare alcune righe di quella tabella | Le stesse righe si selezionano in AstroTwo |
| S4 | Da TOPCAT inviare una posizione (*coord.pointAt.sky*) | La vista di AstroTwo si centra su quella posizione |
| S5 | Da TOPCAT inviare una sua tabella | Nuovo livello catalogo in AstroTwo, con il nome dichiarato come testo esterno |
| S6 | Chiudere TOPCAT | AstroTwo lo dice; nessun blocco; **Connect** di nuovo avvia un hub suo |

### 3.10 Profili di un oggetto (P)

| # | Prova | Risultato atteso |
|---|---|---|
| P1 | **Data → Object profile…** `51 Peg` | Le cinque sezioni arrivano in parallelo, in meno di un minuto; ogni valore ha la sua provenienza (servizio, server, tabella, data) |
| P2 | Profilo di `TRAPPIST-1` | Sette pianeti nella sezione Pianeti; distanza con il metodo dichiarato; SED con punti infrarossi |
| P3 | Profilo di `3C 273` | Nessuna distanza inventata: o la distanza di Bailer-Jones dichiarata come tale, o «nessuna distanza» con il motivo |
| P4 | Profilo da coordinate `344.3665854 20.7688325`, epoca J2000.0 (51 Peg; correzione D62-7: il nucleo di M 31 ha 40 oggetti SIMBAD entro 10″) | Un solo oggetto SIMBAD vicino: bersaglio risolto per posizione, dichiarato (avviso «per posizione», `PROFILE_POSITIONAL_MATCH`); poi, con `10.684708 41.268750` (nucleo di M 31): finestra dei candidati, nessuna scelta automatica |
| P5 | Avviare un profilo e premere **Cancel** subito dopo l'arrivo della prima sezione | Le sezioni già arrivate restano; le altre risultano annullate |
| P6 | **Rerun with fresh data** su 51 Peg | Nuovo comando; i valori non vengono dalla cache (provenienza senza «cache») |
| P7 | Tasto destro su una sorgente del catalogo di C1 → **Profile of this source**, prima su una stella brillante (nota a SIMBAD), poi su una stella debole | Stella brillante: profilo della sorgente, con l'identificativo Gaia DR3. Stella debole non in SIMBAD: messaggio chiaro che per ora il profilo richiede un oggetto noto a SIMBAD (D62-3), in inglese e in italiano; nessuna sezione |

### 3.11 Esportazioni (E)

| # | Prova | Risultato atteso |
|---|---|---|
| E1 | Profilo di 51 Peg → **Export… → Values with provenance (ECSV)** | File ECSV leggibile in TOPCAT; una riga per valore con servizio, server, interrogazione, data |
| E2 | **Export… → Profile sheet (PDF)**, lasciando la lingua proposta | La lingua proposta è **inglese**, anche con l'app in italiano (L2); il PDF è tutto in inglese: intestazioni, avvisi e note |
| E3 | Esportare di nuovo lo stesso PDF in inglese con un altro nome, poi confrontare i due file (`shasum -a 256`) | Impronte **identiche** |
| E4 | Lo stesso PDF scegliendo «italiano» | Intestazioni e avvisi in italiano; impronta diversa da E3 |
| E5 | Su 51 Peg: **Export… → SED plot (PNG)** e **Load SED points as catalog**; poi **SED plot (PNG)** del profilo di `TRAPPIST-1` (correzione D62-7: 51 Peg non ha limiti superiori; TRAPPIST-1 ha il limite superiore di AllWISE W4, verificato sul build 8) | PNG della SED; nuovo livello `SED * 51 Peg` nel cielo e nella tabella; nel secondo PNG i limiti superiori come frecce |
| E6 | **File → Export view as PNG…** | PNG della vista con i crediti dei dati |
| E7 | Esportare in una cartella senza permesso di scrittura | Finestra «The export was not written» con il motivo; nessun file a metà |

### 3.12 Assistente IA (I)

| # | Prova | Risultato atteso |
|---|---|---|
| I1 | Pannello dell'assistente (⌃⌘A), provider locale **Ollama** oppure **LM Studio** (uno dei due basta; correzione D62-7), nessuna chiave | Il pannello dice *local · nothing leaves the Mac*; **Test the model** riesce |
| I2 | Con il modello locale di I1 (Ollama o LM Studio): *«Go to the Pleiades and load Gaia DR3»* | Carta di conferma (rete), poi i due comandi nel pannello Comandi con origine IA (se il catalogo risponde `REGION_TOO_LARGE`, il messaggio chiaro è l'esito giusto: vedi C1) |
| I3 | Provider cloud: **Add**, chiave incollata, **Save** | La chiave è nel Portachiavi di macOS (Accesso Portachiavi, voce di AstroTwo); in nessun file di `~/Library/Application Support/AstroTwo/` e in nessun log |
| I4 | Con il provider cloud: *«Make a profile of 51 Peg»* | Profilo eseguito come comando; nella risposta ogni numero ha il segno «verificato» rispetto al risultato del comando |
| I5 | Chiedere un numero che nessun comando ha dato (es. *«what is the mass of 51 Peg b in kg?»* senza profilo) | Il numero è segnato come «non viene da un comando»; con la modalità rigorosa la risposta si rigenera una volta |
| I6 | **What was sent** | Mostra la richiesta esatta mandata al provider, senza la chiave |
| I7 | Spegnere la rete e chiedere qualcosa | Messaggio chiaro di provider non raggiungibile; l'app resta usabile senza assistente |

### 3.13 Sessioni (R)

| # | Prova | Risultato atteso |
|---|---|---|
| R1 | Dopo H2, C1, X1 e P1: **File → Save session…** | File di sessione scritto |
| R2 | Chiudere l'app, riaprirla, **File → Open session…** | I comandi vengono rieseguiti nello stesso ordine; stessi livelli, stessi conteggi di righe; le esportazioni non si rieseguono da sole |
| R3 | Nel pannello Comandi, **Rerun** sull'esportazione PDF di E2 | Il file è riscritto **identico** (stessa impronta di E2) |

### 3.14 Lingue (L)

| # | Prova | Risultato atteso |
|---|---|---|
| L1 | **Settings… → Language → Italiano**, riavvio | Menu, pannelli, finestre e messaggi in italiano; i numeri con il punto decimale |
| L2 | Con l'app in italiano, ripetere E2 | Lingua proposta per il PDF: **inglese**; nessuna parola italiana nel PDF |
| L3 | Provocare un errore (es. F4) con l'app in italiano | Messaggio in italiano, con il codice dell'errore nei dettagli |
| L4 | Tornare all'inglese, riavvio | Tutto in inglese |
| L5 | Guardare la barra dei menu di macOS con l'app **installata in `/Applications`** dal `.dmg` (K3) aperta (correzione del D5b) | Il primo menu si chiama **AstroTwo**, non «python» (`40` §3.9; chi prova dal codice con `uv run astrotwo` vede lo stesso nome) |
| L6 | (Correzione del D5b.) Con l'app in italiano e in inglese, caricare un catalogo con **una sola** riga (es. cone search di 2″ su una stella isolata) e guardare barra di stato e pannello Layers | Singolare giusto: «Rete: 1 comando, …» / «Network: 1 command, …», «1 riga» / «1 row»; mai «1 comandi», «1 apps» (`40` §3.9) |

### 3.14bis Barra di stato e pannello Messaggi (U)

Prove aggiunte dopo la prova a mano del proprietario del 2026-11-10 (app dal codice, M45, CDS giù).
Insieme a L5 e L6 controllano, **sull'app installata dal `.dmg`**, le quattro
correzioni dello sprint D5b: barra in basso che non copre **Annulla** e mostra
un testo leggibile (U1, U2); «Rete: 1 comando» al singolare (L6); errore lungo
che si legge tutto (U3); nome **AstroTwo** nella barra dei menu (L5).

| # | Prova | Risultato atteso |
|---|---|---|
| U1 | *Go to* `M 45`, **Data → Catalog in view…** Gaia DR3, e guardare la barra di stato in basso a destra mentre carica | Titolo leggibile e tradotto («Loading catalog…» / «Caricamento catalogo…»), mai il nome interno `catalog.load_region` (che compare solo nel suggerimento); il titolo non copre la barra di avanzamento né **Cancel** / **Annulla** |
| U2 | Come U1 con la finestra stretta al minimo (trascinare il bordo) | Il titolo si accorcia con «…», **Annulla** resta intero e cliccabile; nessuna scritta sovrapposta |
| U3 | Provocare un errore con un testo lungo (es. D9, o il CDS giù con un catalogo VizieR) e guardare il pannello **Messages** / **Messaggi** | Passando sopra la riga, il suggerimento mostra tutto il testo; con la riga selezionata **Details…** / **Dettagli…** (o doppio clic) apre una finestra con il testo completo selezionabile; **Copy** / **Copia** (o ⌘C) mette il testo completo negli appunti (incollarlo in TextEdit per controllare) |

### 3.15 Servizi giù e mirror (D)

| # | Prova | Risultato atteso |
|---|---|---|
| D1 | Se il CDS è giù il giorno della prova: profilo di Vega | SIMBAD dal mirror di Harvard, dichiarato nella provenienza; la serie SED di VizieR saltata, con l'avviso; mai un vuoto in silenzio |
| D2 | Se il CDS è su: simulare il guasto bloccando `cds.unistra.fr` nel file `/etc/hosts`, poi profilo di Vega | Come D1 |
| D3 | Survey HiPS con il CDS giù (D1 o D2) | Il survey si apre da un mirror ufficiale, dichiarato |
| D4 | Rete spenta: *Go to* `M 31` dopo averlo già visitato | Tile dalla cache, con l'indicazione della cache; nomi non in cache → messaggio chiaro |
| D5 | Rete spenta: profilo nuovo | Sezioni in errore con il motivo; nessun valore inventato; l'app resta usabile |
| D6 | SIMBAD irraggiungibile (bloccare `simbad.cds.unistra.fr` e `simbad.harvard.edu` nel file `/etc/hosts`): profilo di `51 Peg` | La sezione Pianeti mostra il pianeta 51 Peg b trovato con il nome scritto, con l'avviso «identity not verified»; **mai** «No planet in the archive» se l'archivio dei pianeti non è stato interrogato (D25-23) |
| D7 | Come D6, bloccando anche l'archivio Gaia (`gea.esac.esa.int`): profilo da coordinate `346.6223 -5.0414` | Intestazione della sezione Pianeti «Planets · Not checked» (non «Arrived»), avviso con il motivo, mai «No planet in the archive»; nel PDF «Status: not checked» |
| D9 | Bloccare solo il mirror di Harvard (`simbad.harvard.edu`) in `/etc/hosts` in un giorno in cui il CDS risponde 404 (o bloccare entrambi): profilo di `Vega` | Errore della sezione Identità «no server answers (tried 2 …)» che riporta anche il **primo errore** (il messaggio del server del CDS) |
| D8 | Esportare un PDF e un PNG (E2, E6), poi `ls -l` sui file | Permessi `-rw-r--r--` (0644 con l'umask normale), non `-rw-------` |

### 3.16 Windows e Linux nelle macchine virtuali UTM (W) — sprint W4, rilascio 1.1

**Sprint W4b (decisione del proprietario del 2026-12-22): prove W1–W18 rinviate alla 1.1.1.** La 1.1.0 è uscita
con Windows e Linux **sperimentali** («not yet tested by hand»), provati solo dai test automatici dei runner (`63`
§3.1, eccezione al passo 9; `65` §3.13, lista «1.1.1»). Le prove qui sotto restano valide e si fanno sui pacchetti
della 1.1.1 (o su quelli della 1.1.0, se la 1.1.1 non cambia Windows e Linux). Esito della 1.1.0:
`docs/megatest-runs/1.1.0.md` (W1–W18 non fatte).

Aggiunta nello sprint W2 (2026-11-16, `65` §3.10); dal 2026-12-16 (decisione del proprietario nel brief del W3) il
megatest in UTM e il rilascio 1.1 sono lo sprint **W4**. Aggiornata nel W3 con gli esiti dei runner (`65` §3.11):
W3 con Mesa 11.2.2 su Windows (D65-13), W12 con il messaggio vero, W16 con l'inventario delle librerie, nuove W17
(niente mani) e W18 (Linux senza tema GTK, D65-14). **Sprint W4a (decisioni del proprietario del 2026-12-17):**
D65-6 decisa come (a) (le due VM qui sotto), D65-13 decisa come (b) (Mesa 26.3.1 di mesa-dist-win nel pacchetto
Windows: W3 diventa una prova con il cielo atteso), versione **1.1.0** per macOS, Windows e Linux. **Guida passo per
passo per il proprietario** (creazione delle VM in UTM, copia dei pacchetti, prove in ordine con una casella ciascuna,
prova rapida del `.dmg`): `docs/megatest-1.1.md`. Si fa sui pacchetti scaricati dagli artefatti del
workflow manuale `build-windows-linux` (non sul `.dmg`), in due macchine virtuali UTM sul Mac: **Windows 11 ARM**
(AstroTwo x86_64 nell'emulazione di Windows) e **Ubuntu 24.04 x86_64 emulato** (QEMU). Prove brevi: il resto è già
coperto dalle prove automatiche sui runner (test di default, impronte dei file di dati, autocontrollo e prova di fumo
dentro i pacchetti, e dal W4a il contesto OpenGL software 4.1 core su Windows, controllo W7 del workflow).

**Limiti delle VM, da scrivere nel resoconto:** nessuna GPU con OpenGL 4.1 → il cielo si vede solo col **disegno
software** (D65-8: lento, la fluidità non si giudica qui); emulazione x86_64 lenta (tempi di avvio e di risposta non
rappresentativi: si annotano, non si giudicano); niente scala HiDPI vera (P20 resta da verificare su una macchina
vera); su Ubuntu emulato la sessione grafica è quella della VM (X11 o Wayland, da annotare); la rete è quella del
Mac (i servizi giù valgono come per il megatest della 1.0).

| # | Prova | Risultato atteso |
|---|---|---|
| W1 | Windows: scaricare lo `.zip` e il `.sha256`, controllare l'impronta in PowerShell (`docs/installation.md`) | Le due impronte coincidono |
| W2 | Windows: **Extract All…** in una cartella dell'utente, doppio clic su `AstroTwo.exe` | SmartScreen «Windows protected your PC» → **More info → Run anyway**; nessuna richiesta di diritti di amministratore; finestra di AstroTwo |
| W3 | Windows: primo avvio nella VM | Messaggio `GL_UNAVAILABLE` e «dal prossimo avvio … OpenGL software» (o subito il disegno software, se Qt lo sceglie da solo); dopo il riavvio **il cielo si vede**, con «OpenGL di ripiego in uso (llvmpipe …)» nei messaggi e nella barra di stato; annotare il renderer (atteso `llvmpipe (LLVM 23.1.6, …)`: Mesa 26.3.1 di mesa-dist-win nel pacchetto, D65-13 decisa il 2026-12-17). Il cielo che non si vede dopo il riavvio (`software_failed` o `GL_UNAVAILABLE`) è un **KO bloccante** |
| W4 | Windows: *Go to* `M 45`, **Catalog in view…** Gaia DR3, clic su una stella | Survey e catalogo come su macOS; scheda della sorgente con i valori |
| W5 | Windows: profilo di `51 Peg`, poi **Export…** ECSV e PDF in `Documenti` | Cinque sezioni fino a «Done»; file scritti; l'ECSV si apre in Blocco note con a capo corretti e caratteri non ASCII leggibili |
| W6 | Windows: scorciatoie **F11**, **Ctrl+Shift+N**, **Ctrl+Shift+A**, **Ctrl+,** | Schermo intero, modo notte, assistente, impostazioni; nessuna scorciatoia presa dal sistema |
| W7 | Windows: impostazioni dell'assistente, salvare una chiave **finta** (es. `sk-finta-123`), poi cancellarla | Testo «system key store: Windows Credential Manager»; la voce `dev.pages.astrotwo.ai` compare e poi sparisce in **Gestione credenziali → Credenziali di Windows**; nessun file con la chiave nella cartella dell'app né in `%LOCALAPPDATA%\AstroTwo` |
| W8 | Windows: chiudere AstroTwo e guardare `%LOCALAPPDATA%\AstroTwo\` | `Cache\` presente; nessuna cartella `Library` nella home |
| W9 | Linux: `sha256sum -c` dell'AppImage e del `.tar.gz`, `chmod +x`, avvio dell'AppImage | Impronte OK; AstroTwo si avvia senza installare `libfuse2` |
| W10 | Linux: come W3 e W4 | Disegno software dichiarato (Mesa llvmpipe); survey e catalogo come su macOS |
| W11 | Linux: profilo di `51 Peg` ed **Export…** ECSV e PDF | Come W5 |
| W12 | Linux: chiave finta nell'assistente con GNOME Keyring attivo (sessione di Ubuntu) | La voce compare e sparisce in *Passwords and Keys* (Seahorse); senza Secret Service (es. sessione senza portachiavi) nelle impostazioni `KEYCHAIN_UNAVAILABLE` (Secret Service non disponibile), chiave non salvata da nessuna parte, il resto funziona (già provato sui runner: `tests/test_keys_os_store.py`) |
| W13 | Linux: `ls ~/.cache/astrotwo ~/.local/share/astrotwo` dopo W10–W11 | Cartelle presenti; nessuna `~/Library` |
| W14 | Linux: avvio dal `.tar.gz` scompattato (`./AstroTwo/AstroTwo`) | Come W9 |
| W15 | Una sessione salvata su macOS con un file aperto, aperta su Windows | Errore dichiarato (`file_unreadable` / `path_not_absolute`), nessun crash: limite documentato (D65-10) |
| W16 | Licenze: **Help → Licenses…** su Windows e su Linux | `THIRD_PARTY_LICENSES` del pacchetto (con `pywin32-ctypes` e «Mesa llvmpipe per Windows», Mesa 26.3.1 e LLVM 23.1.6, su Windows; `SecretStorage` su Linux), in fondo l'inventario delle librerie native (su Linux con il pacchetto di Ubuntu e il sorgente esatto); `SOURCES.txt` senza `.dmg` né `AstroTwo.app`; nessuna componente «da completare» (D65-7) |
| W17 | Windows e Linux: barra degli strumenti e menu | Nessun pulsante né voce del controllo con le mani (D65-12: solo macOS, solo sul branch `gesti-mani`); il controllo W5 dei pacchetti l'ha già verificato sui file |
| W18 | Linux: **File → Open…** e un dialogo qualunque | Stile di Qt (Fusion) e, se c'è, il dialogo dei file del portale del desktop; nessun errore per il tema GTK mancante (D65-14); AstroTwo parte anche su Ubuntu 24.04 con la `libstdc++` del sistema |

### 3.17 Prova rapida del `.dmg` 1.1.0 (K, sprint W4)

**Esito (2026-12-22, Guido):** `.dmg` 1.1.0 installato in Applicazioni, About 1.1.0, cielo funzionante, profilo di
51 Peg completato con il grafico SED: «tutto ok» (K2, K3, K4 per il cielo, K5); K1, K6, K7 non riportate a parte
(`docs/megatest-runs/1.1.0.md`).

Aggiunta nello sprint W4a (decisione del proprietario del 2026-12-17: un nuovo `.dmg` 1.1.0 per macOS, stesso codice
della 1.0 con Astropy 8.0.3, D65-15). Non si rifà tutto il megatest della 1.0: il codice per macOS non cambia e i
controlli V1–V10 del build e i test lo coprono. Prove K1–K7 in `docs/megatest-1.1.md` §5: impronta, installazione
con «Apri comunque», About 1.1.0, cielo e catalogo, profilo di 51 Peg con l'export ECSV, licenze con `astropy 8.0.3` e
nessun pulsante del controllo con le mani, chiave del Portachiavi della 1.0 ancora letta.

## 4. Cosa NON fa

- Non sostituisce i test automatici (`uv run python -m pytest -q`) né le
  misure della pagina di validazione (`docs/validation.md`).
- Non misura i tempi in modo preciso: i tempi del profilo sono nel `25`
  §3.17; qui si scrive solo un ritardo evidente.
- Non prova la costruzione del `.dmg` (`60`): parte dal `.dmg` già costruito;
  ne controlla solo l'impronta e il contenuto (K1–K3).

## 5. Livello e dipendenze

- **Livello:** non applicabile (elenco di prove, non un modulo dell'app).
- **Dipende da:** tutti i moduli dell'app in fase codice (05, 10–19, 20 parte SED, 25, 30–35, 40–44, 60).
- **Usato da:** piano dei rilasci (`panoramica.md` §2): la 1.0 si rilascia dopo il megatest.

## 6. Input e output

| Direzione | Nome | Tipo | Unità / formato | Note |
|---|---|---|---|---|
| in | `.dmg` candidato alla 1.0 e il suo `.sha256` | file | — | app costruita con `scripts/build_app.py`, `.dmg` e impronta con `scripts/make_dmg.py` (`63` passi 6–8) |
| in | file di prova | FITS, VOTable/CSV, MOC | — | §3.1 |
| out | esito del megatest | testo | una riga per prova: OK / KO / non fatta | con data, versione dell'app e di macOS |

## 7. Interfaccia pubblica

Non applicabile: è un elenco di prove a mano, senza codice.

## 8. Librerie e standard di riferimento

| Libreria / standard | Uso nel megatest | Motivazione |
|---|---|---|
| TOPCAT | confronto di incroci e query (X2, Q2), prove SAMP (S1–S6) | programma di riferimento della comunità, indipendente da AstroTwo |
| SAMP 1.3 (IVOA) | prove S1–S6 | standard dei collegamenti tra programmi VO |
| `shasum -a 256` (macOS) | K1, E3, R3 | impronta del `.dmg` (K1); confronto byte per byte dei file esportati |

## 9. Regole e vincoli

- Le prove si fanno sull'app installata in `/Applications` dal `.dmg`
  candidato (`63` passo 9), non sul codice né su `dist/AstroTwo.app`.
- Un risultato atteso che dipende da un servizio esterno si giudica solo se il
  servizio risponde; altrimenti «non fatta», con il servizio e l'ora.
- Ogni KO si scrive con la prova, cosa si è visto e, se possibile, il file di
  sessione o lo screenshot fatto dalla persona che prova.
- Regola d'oro n. 1: in I4 e I5 nessun numero dell'assistente deve comparire
  come verificato se non viene da un comando.

## 10. Casi limite ed errori

| Caso limite | Comportamento | Identificatore errore |
|---|---|---|
| Servizio esterno giù durante una prova | prova «non fatta», con servizio e ora; D1–D3 se è il CDS | — |
| TOPCAT non installato | prove S e X2, Q2 «non fatte» | — |
| Nessun modello locale o nessuna chiave | prove I1–I2 o I3–I6 «non fatte» | — |
| L'app si chiude da sola | KO bloccante, con la prova in corso | — |
| K1 dà `FAILED` o K2 mostra altre voci | KO bloccante: il `.dmg` non è il candidato giusto; si ricostruisce (`63` passo 7 o 8) | — |

## 11. Esposizione all'IA

Non applicabile: il megatest è fatto da una persona; le prove dell'assistente sono in §3.12.

## 12. Test di accettazione

| # | Descrizione | Passi | Atteso | Verifica |
|---|---|---|---|---|
| T1 | Elenco completo | rileggere §3 | tutte le aree chieste dal proprietario (atlante, FITS, cataloghi, incrocio, ADQL, MOC, SAMP con TOPCAT, profili, esportazioni anche in inglese, assistente locale e con chiave, sessioni, lingue, servizi giù e mirror) hanno almeno una prova | lettura |
| T2 | Prove eseguibili | una persona che non ha scritto il file fa il megatest | ogni prova si capisce senza chiedere | esito del megatest |

## 13. Decisioni aperte

- **D62-1 — Scelte minori del megatest: APPROVATE dal proprietario il
  2026-11-10** (proposte da Claude Code lo stesso giorno, approvate così
  come sono): (1) numero 62 (il 61 resta alla strategia
  dei test); (2) prove sull'app costruita dal `.dmg`, non su `uv run`;
  (3) rilascio con zero KO o con i KO dichiarati non bloccanti dal
  proprietario nelle note di rilascio; (4) servizio esterno giù = «non
  fatta», non KO; (5) prove di confronto con TOPCAT (X2, Q2) dentro il
  megatest, oltre alla pagina di validazione.

**Decisioni sulle prove automatiche dello sprint D12 (2026-11-12): DECISE dal proprietario il 2026-11-13**
(esito delle prove in `docs/megatest-runs/1.0.0.md`; correzioni nello sprint D13, commit D13a, nel candidato
build 8):

- **D62-2 — Grafico della SED assente nell'app costruita: DECISA (proposta (a)) e corretta.** `backend_qtagg` e
  `backend_qt` tolti da `EXCLUDES` di `scripts/build_app.py` (`matplotlib.pyplot` resta escluso: il codice usa solo
  `Figure` e i backend). In più, **prova di fumo dentro l'app costruita** (controllo **V10**, `60` §3.8): l'eseguibile
  con `--smoke-profile` apre la finestra Profili con Qt `offscreen` e le risposte registrate (nessuna rete), fa un
  profilo completo di 51 Peg, controlla che tutte le sezioni arrivino a «Done» e che **Export…** e **Load SED points
  as catalog** siano attivi, esporta ECSV, PDF e PNG e carica i punti della SED; se fallisce, il build fallisce. Ogni
  altra esclusione di `build_app.py` è controllata: nessun import di AstroTwo, neanche dentro una funzione (test sul
  codice), e nessun modulo escluso caricato dalla prova di fumo né dalla suite completa eseguita con i moduli esclusi
  bloccati (`60` §3.5). Test: `tests/test_smoke_profile.py` (la prova passa; senza `backend_qtagg` fallisce come nel
  build 7).
- **D62-3 — «Profile of this source» su una riga Gaia DR3 assente da SIMBAD: DECISA (2026-11-13).** Per la 1.0 il
  messaggio dice chiaramente che il profilo, per ora, richiede un oggetto noto a SIMBAD (in italiano e in inglese:
  `NAME_NOT_FOUND`, ragione `profile_needs_simbad`, `25` §10, `43` §10), non «nome non trovato». Nessun ripiego per
  posizione. Il profilo partendo da un `source_id` di Gaia va nella **Roadmap**, dopo la 1.0 (`README.md`). Limite
  noto nelle note di rilascio. P7 riscritta.
- **D62-4 — Livello a corpo ignoto che blocca gli altri caricamenti: DECISA (2026-11-13), correggere.** Un catalogo
  senza colonne di posizione confermate non si disegna nel cielo, quindi non entra nel controllo di sovrapposizione
  (`05` §13, `_overlay`): non blocca più cone search, ADQL, FITS e MOC. Se un **altro** livello disegnato a corpo
  ignoto blocca il dato nuovo, l'errore nomina **quel livello** (`BODY_UNKNOWN`, ragione `overlay_blocked_by`), non il
  file che si sta aprendo. La regola del `19` (corpo ignoto non sovrapponibile, non forzabile) non cambia.
- **D62-5 — Immagini del README: DECISA (2026-11-13), proposta (a).** Le tre immagini le fa Guido durante il
  megatest a mano; i riferimenti restano nel `README.md`; segnate come mancanti nel `64`. **Cambiata dal proprietario il
  2026-11-15:** le immagini arrivano dopo la 1.0; i riferimenti alle immagini mancanti sono tolti dal `README.md`
  e D62-5 va nella lista «1.0.1» (`64` §3.9, note di rilascio).
- **D62-6 — Dettagli di lingua e di aspetto: DECISA (2026-11-13), corretti tutti.** PDF italiano: stato delle
  sezioni tradotto («completata», «in parte», «errore», «annullata») e note fisse del motore in italiano (es.
  «confermato dall'incrocio ufficiale di Gaia»; le note con valori dentro restano in inglese, come in DD-3), colonne
  «Separazione» e «Note» non più a contatto; dialogo «Position columns» inglese senza la riga italiana; nomi dei
  servizi in inglese («Gaia archive», «IRSA AllWISE (sources)», «IRSA images (SIA 2)»); «celestial sky» / «cielo» al
  posto di «body celestial» / «corpo celestial» nei livelli; messaggio di `MOC_TYPE_REQUIRED` senza la sintassi dei
  parametri; titolo della barra di stato con margini e cornice nel calcolo del «…» (U1: da guardare a mano).
- **D62-7 — Testo delle prove: DECISA (2026-11-13), corretto.** C1 (campo stretto), P4 (coordinate di 51 Peg, poi
  il nucleo di M 31 per la finestra dei candidati), E5 (un oggetto con limiti superiori), M1 (`Moc.fits` del survey),
  I1–I2 (Ollama o LM Studio). Nelle prove automatiche l'assistente si può provare anche con Ollama, se è acceso
  (decisione del 2026-11-13).

**Decisione sulle prove automatiche sul build 8 (sprint D13c): DECISA dal proprietario il 2026-11-13** (esito in
`docs/megatest-runs/1.0.0.md`; correzioni nello sprint D14, commit D14a, nel candidato build 9):

- **D62-8 — Due difetti del build 8 trovati dalle prove automatiche: DECISA, correggere tutti e tre i punti.**
  1. **VOTable dei cataloghi validi rispetto allo schema**, valori e unità invariati: un `INFO A2NOTE` per colonna
     con un'unità non standard, ciascuno con un **ID univoco** (`A2NOTE`, `A2NOTE_2`, …; il nome resta `A2NOTE`),
     anche nei sottoinsiemi salvati (`save_subset`, che prima teneva solo la prima nota); ID dei `FIELD` univoci
     anche per nomi di colonna che Astropy riduce allo stesso ID (`14`, `13`, `05` §13 D05-7).
  2. **«Immagini: done» tradotto nel PDF italiano** («Immagini: completata»: la stessa traduzione delle righe
     «Stato:», `25`).
  3. **Nessuna etichetta italiana nell'interfaccia inglese:** «SIMBAD (Harvard mirror)» (nome del servizio in
     inglese anche in italiano, come D62-6) e «Ollama (local)» / «LM Studio (local)», tradotti «(locale)» solo
     nell'interfaccia italiana (`14`, `30`, `44`).
  **Perché non torni** (due controlli nuovi nella suite, senza rete): **(a)** `tests/core/test_votable_schema.py`:
  ogni tipo di VOTable che AstroTwo scrive (catalogo esportato, sottoinsieme salvato, tabella mandata via SAMP,
  punti della SED, risultato di un incrocio, risultato di una query ADQL) è validato con Astropy
  `verify="exception"` (unica eccezione ammessa: l'avviso `W50` sulle unità **della fonte** che D05-7 scrive così
  come sono e dichiara con `EXPORT_UNIT_NOT_STANDARD`), con un controllo degli ID ripetuti e con `votlint` di
  STILTS (zero errori; gli avvisi sulle unità VOUnit, come `'electron'`, restano avvisi), che funziona senza rete
  e si salta solo dove STILTS non c'è; **(b)** `tests/ui/test_language_purity.py`: con l'interfaccia in inglese
  nessun testo visibile (finestra principale, impostazioni dell'assistente, Licenze, Profili, ricerca a cono,
  ADQL), nessun testo inglese del file delle traduzioni, del catalogo dei messaggi e dei nomi dei servizi e
  nessuna stringa delle pagine del PDF contiene parole italiane (elenco chiuso nel test); viceversa per
  l'interfaccia italiana, le traduzioni, i testi italiani del catalogo e le etichette e gli stati del PDF italiano
  (non per i nomi propri dei servizi, D62-6, né per le note del motore con valori dentro, DD-3).
  **Assistente IA** (decisione dello stesso giorno): lettura **180 s** per i provider locali (Ollama, LM Studio),
  60 s per quelli in rete (`30` §3.7). Prova I2 da rifare sul build 9.
  **Candidato:** il build 8 non è più il candidato (spostato in `dist/scartati/AstroTwo-1.0.0-build8.dmg` con il
  suo `.sha256`); autorizzato il **candidato 1.0.0 build 9**, senza firma Developer ID (A6-b); niente tag, push,
  release, Zenodo. **Regola di stop** (`63` §3.1, `64`): dopo il build 9 solo un difetto **bloccante** (dati o numeri
  sbagliati, funzione bloccata, file non valido, crash) giustifica un build 10; ogni altro difetto va nella lista
  «1.0.1» del `64` e delle note di rilascio, senza nuovo build.

## 14. Registro modifiche

| Data | Chi | Cosa è cambiato |
|---|---|---|
| 2026-11-10 | Claude Code | Creazione del file (stato: bozza), sprint D2, brief del proprietario del 2026-11-10 punto (d): prove brevi con risultato atteso per avvio, atlante, FITS, cataloghi, incrocio, cone search e ADQL, MOC, SAMP con TOPCAT, profili, esportazioni (anche in inglese, byte per byte), assistente locale e con chiave, sessioni, lingue, servizi giù e mirror; D62-1 aperta. |
| 2026-11-10 | Claude Code | **Decisioni del proprietario del 2026-11-10 (dopo D2b):** D62-1 **approvata** (§13; scelte già scritte in §3.1). Nuove prove D6 e D7 (D25-23, assenze solo dopo una richiesta) e D8 (permessi dei file esportati, decisione del 2026-11-10). Stato `bozza` invariato. |
| 2026-11-10 | Claude Code | **Decisioni del proprietario del 2026-11-10 (sprint D3b):** D7 con l'intestazione «Not checked» e la riga di stato del PDF; nuova prova D9 (messaggio del primo server quando cadono tutti). Stato `bozza` invariato. |
| 2026-11-10 | Claude Code | **Sprint D4 (decisioni del proprietario del 2026-11-10):** nuova prova A4 (app firmata Developer ID e notarizzata, solo se la candidata lo è; firma preparata in `60` §3.12, non ancora eseguita). Stato `bozza` invariato. |
| 2026-11-10 | Claude Code | **Sprint D5b (prova a mano del proprietario del 2026-11-10):** nuove prove L5 (nome «AstroTwo» nella barra dei menu, corretto anche avviando dal codice), L6 (plurali) e §3.14bis U1–U3 (titolo leggibile del comando senza coprire Annulla, finestra stretta, messaggi lunghi con suggerimento, Dettagli…, doppio clic e Copia). Stato `bozza` invariato. |
| 2026-11-11 | Claude Code | **Sprint D6 (decisioni del proprietario del 2026-11-11):** il megatest si fa sull'app installata dal `.dmg` candidato (`63` passo 9; §3.1, §9); nuove prove **K1–K3** del `.dmg` (impronta con `shasum -a 256 -c`, volume con sole due voci AstroTwo e Applications, trascinamento in `/Applications`; D60-7), A1 riscritta di conseguenza; le quattro correzioni del D5b richiamate in §3.14bis (U1, U2, U3) e in L5, L6, L5 sull'app installata; §4, §6, §8, §10 aggiornati. Stato `bozza` invariato. |
| 2026-11-11 | Claude Code | **Sprint D8 (A6-b decisa dal proprietario il 2026-11-11: 1.0 senza firma Developer ID):** A4 riscritta per l'app senza firma (avviso al primo avvio e «Apri comunque» secondo `docs/installation.md`, `.dmg` scaricato con l'attributo di quarantena); la prova «nessun avviso» resta come A4bis per la prima versione firmata. |
| 2026-11-12 | Claude Code | **Sprint D12 (decisioni del proprietario del 2026-11-12: prove automatiche prima del megatest a mano, sul candidato build 7):** esito delle prove automatiche in `docs/megatest-runs/1.0.0.md` (84 prove: 48 ok, 9 problema, 27 non fatte, da fare a mano); nuove decisioni aperte **D62-2** (grafico della SED assente nell'app costruita, bloccante, build 8), **D62-3** (profilo di una riga Gaia assente da SIMBAD), **D62-4** (livello a corpo ignoto che blocca gli altri), **D62-5** (immagini del README), **D62-6** (dettagli di lingua e di aspetto), **D62-7** (testo di C1, P4, E5, M1, I1–I2) in §13. Nessuna correzione al codice né alle prove. Stato `bozza` invariato. |
| 2026-11-13 | Claude Code | **Sprint D13 (decisioni del proprietario del 2026-11-13):** D62-2…D62-7 decise (§13); testo di C1, P4, E5, M1, I1, I2 corretto (D62-7) e P7 riscritta per il messaggio di D62-3. Stato `bozza` invariato. |
| 2026-11-13 | Claude Code | **Sprint D13c (prove automatiche sul candidato build 8):** nuova decisione aperta **D62-8** (§13): ID `A2NOTE` ripetuti nei VOTable dei cataloghi con più unità non standard, «Immagini: done» nel PDF italiano; consiglio build 9. Testo di E5 completato (TRAPPIST-1 e Vega hanno limiti superiori). Stato `bozza` invariato. |
| 2026-11-14 | Claude Code | **Sprint D14a (decisioni del proprietario del 2026-11-13):** **D62-8 decisa** (§13): tre correzioni (VOTable validi con ID univoci, «Immagini: completata» nel PDF italiano, etichette inglesi nell'interfaccia inglese), due controlli nuovi nella suite (schema dei VOTable, lingua dell'interfaccia e dei PDF), lettura 180 s per i provider locali, build 8 scartato, candidato build 9 autorizzato, regola di stop. Stato `bozza` invariato. |
| 2026-11-16 | Claude Code | **Sprint W2b (Windows e Linux):** nuova §3.16 «Windows e Linux nelle macchine virtuali UTM (W)», prove W1–W16 per il W3 sui pacchetti del workflow `build-windows-linux`, con i limiti delle VM (OpenGL solo software, emulazione lenta, niente HiDPI vero). Le prove per macOS e la 1.0 non cambiano. Stato: bozza. |
| 2026-11-17 | Claude Code | **Sprint D15a (decisioni del proprietario del 2026-11-15):** **approvato dal proprietario** (stato `approvato`). Megatest **superato** sul build 9: parte a mano fatta da Guido, tutte le prove ok tranne tre non fatte per Gaia e CDS giù («Aperture», I4, profilo di TRAPPIST-1 dall'assistente); un problema non bloccante (righe lunghe tagliate nel pannello dell'assistente) nella lista «1.0.1»; esito in `docs/megatest-runs/1.0.0.md`. D62-5 cambiata: immagini dopo la 1.0, riferimenti tolti dal README, voce nella lista «1.0.1». La §3.16 (W, Windows e Linux) resta per la 1.1. |
| 2026-12-16 | Claude Code | **Sprint W3 (decisioni del proprietario del 2026-12-16):** §3.16 rinominata «sprint W4» (megatest in UTM e rilascio 1.1 nel W4); W3 con Mesa 11.2.2 di `opengl32sw.dll` (D65-13 aperta), W12 con `KEYCHAIN_UNAVAILABLE` e le prove sui runner, W16 con l'inventario delle librerie native e `SOURCES.txt` per sistema (D65-7 completata); nuove W17 (niente mani, D65-12) e W18 (Linux senza tema GTK né `libstdc++` nel pacchetto, D65-14). Stato invariato. |
| 2026-12-17 | Claude Code | **Sprint W4a (decisioni del proprietario del 2026-12-17; modifica di un file approvato chiesta dal proprietario nel brief del W4a, punto g):** §3.16 con D65-6 (a) e D65-13 (b) decise, W3 con il cielo atteso (Mesa 26.3.1, KO bloccante se non si vede), W16 con Mesa 26.3.1, rimando alla guida `docs/megatest-1.1.md`; nuova §3.17 prova rapida del `.dmg` 1.1.0 (K1–K7). Stato `approvato` invariato. |
| 2026-12-22 | Claude Code | **Sprint W4b (decisioni del proprietario del 2026-12-22; modifica di un file approvato chiesta dal proprietario nel brief del W4b, punto e):** §3.16 con le prove W1–W18 rinviate alla 1.1.1 (Windows e Linux sperimentali nella 1.1.0); §3.17 con l'esito della prova rapida del `.dmg` 1.1.0 fatta da Guido (ok). Stato `approvato` invariato. |
