# Megatest della 1.1.0: guida per il proprietario

Guida passo per passo al megatest a mano della **1.1.0** (sprint W4, `mdfiles/62-megatest-1-0.md` §3.16 e §3.17,
`mdfiles/65-windows-linux.md`). Scritta il 2026-12-17 (sprint W4a). Le prove sono le **W1–W18** della `62` §3.16,
nell'ordine in cui conviene farle, più una **prova rapida del `.dmg` 1.1.0** sul Mac (§5). Il resoconto va in
`docs/megatest-runs/1.1.0.md` (D63-1): per ogni prova OK, KO o «non fatta», con una nota se serve.

**Regola di stop** (decisione del proprietario del 2026-12-17, `63` §3.1): dopo il candidato 1.1.0 solo un difetto
**bloccante** (dati o numeri sbagliati, funzione bloccata, file non valido, crash) fa un nuovo build. Tutto il resto
(testo, aspetto, lentezza della VM, servizio esterno giù) va nella lista **1.1.1**. Nel dubbio decidi tu.

**Mai una chiave API vera nelle VM**: nelle prove W7 e W12 si usa solo una chiave finta (`sk-finta-123`).

## 1. Cosa serve

- Il Mac con Apple silicon e almeno **80 GB liberi** (Windows ~64 GB, Ubuntu ~40 GB: puoi creare e cancellare una VM
  alla volta).
- **UTM** (gratuito): <https://mac.getutm.app> (o dal Mac App Store, a pagamento, stessa app). Versione 4.x o più
  recente.
- I pacchetti candidati in `~/Progetti/dist/1.1.0/`, ognuno con il suo `.sha256`:
  - `AstroTwo-1.1.0-windows-x86_64.zip`
  - `AstroTwo-1.1.0-linux-x86_64.AppImage`
  - `AstroTwo-1.1.0-linux-x86_64.tar.gz`
  - `AstroTwo-1.1.0.dmg` (per §5)
- Le immagini di installazione (gratuite, dai siti ufficiali):
  - **Windows 11 ARM64**: <https://www.microsoft.com/software-download/windows11arm64> → *Download Windows 11 Disk
    Image (ISO) for Arm64* → lingua → file `Win11_…_Arm64.iso` (~5 GB). Windows funziona anche senza attivazione per
    il tempo del megatest (con la scritta «Attiva Windows»).
  - **Ubuntu 24.04 LTS Desktop per PC a 64 bit (amd64)**: <https://ubuntu.com/download/desktop> → `ubuntu-24.04.x-
    desktop-amd64.iso` (~6 GB). Attenzione: **amd64**, non la versione ARM.

## 2. Come si copiano i pacchetti nelle VM

Il modo più semplice, uguale per le due VM: il Mac fa da piccolo server web solo per la durata della copia.

1. Sul Mac, nel Terminale:

   ```bash
   cd ~/Progetti/dist/1.1.0
   python3 -m http.server 8000
   ```

   Se macOS chiede se Python può accettare connessioni in entrata, rispondi **Consenti**.
2. Nella VM (rete «Condivisa», quella di default di UTM), apri il browser su **<http://192.168.64.1:8000>**: c'è
   l'elenco dei file. Scarica il pacchetto e il suo `.sha256` nella cartella *Download* / *Downloads*.
   Se l'indirizzo non risponde: sul Mac `ipconfig getifaddr bridge100` dà l'indirizzo giusto (di solito
   `192.168.64.1`).
3. Finita la copia, sul Mac **Ctrl+C** nel Terminale ferma il server.

## 3. Windows 11 ARM in UTM

### 3.1 Creare la VM (una volta sola, ~45 minuti)

1. UTM → **+** (Crea una nuova macchina virtuale) → **Virtualize** (non *Emulate*) → **Windows**.
2. Spunta **Install Windows 10 or higher** e **Install drivers and SPICE tools** (UTM prepara TPM 2.0 e avvio sicuro,
   che Windows 11 richiede). **Boot ISO Image** → *Browse…* → il file `Win11_…_Arm64.iso` → *Continue*.
3. Memoria **8192 MB**, CPU **4** core → *Continue*. Disco **64 GB** → *Continue*. Cartella condivisa: nessuna →
   *Continue*. Nome `Win11-AstroTwo` → **Save**.
4. Avvia la VM (▶). Quando compare «Press any key to boot from CD or DVD», premi subito un tasto nella finestra
   della VM. (Se lo perdi e vedi la shell UEFI: scrivi `exit`, poi *Boot Manager* → il lettore DVD.)
5. Installazione di Windows: lingua e tastiera italiane → **Installa** → «Non ho un codice Product Key» → **Windows 11
   Pro** → accetta → **Personalizzata** → il disco vuoto → *Avanti*. La VM si riavvia più volte da sola.
6. Configurazione iniziale: paese, tastiera. Per un **account locale** (senza account Microsoft): alla schermata della
   rete premi **Maiusc+F10**, scrivi `start ms-cxh:localonly` e Invio, poi crea l'utente (es. `prova`) con una
   password. Se quel comando non apre niente: `OOBE\BYPASSNRO` e Invio (la VM si riavvia; poi «Non ho Internet» →
   «Continua con la configurazione limitata»). Rispondi **no** a tutte le domande sulla privacy.
7. Sul desktop: Esplora file → l'unità CD **UTM** (o *spice-guest-tools*) → `spice-guest-tools-….exe` → installa e
   riavvia. Servono per la risoluzione dello schermo e gli appunti condivisi.
8. Annota nel resoconto: versione di Windows (**Impostazioni → Sistema → Informazioni**: es. 24H2, build …) e che la
   scheda video è «Microsoft Basic Display Adapter» o il driver di UTM (*Gestione dispositivi → Schede video*).

AstroTwo è un programma **x86_64**: su Windows 11 ARM gira nell'**emulazione di Windows** (Prism), senza installare
niente. È lento, come il disegno software del cielo: tempi e fluidità si annotano, non si giudicano.

### 3.2 Prove su Windows (in quest'ordine)

Copia lo `.zip` e lo `.zip.sha256` nella cartella **Download** (§2).

- [ ] **W1 — impronta.** In PowerShell:

  ```powershell
  cd $HOME\Downloads
  (Get-FileHash .\AstroTwo-1.1.0-windows-x86_64.zip -Algorithm SHA256).Hash.ToLower()
  Get-Content .\AstroTwo-1.1.0-windows-x86_64.zip.sha256
  ```

  Atteso: la prima riga uguale all'impronta all'inizio della seconda.
- [ ] **W2 — avvio senza diritti di amministratore.** Tasto destro sullo `.zip` → **Proprietà** → se c'è, spunta
  **Annulla blocco** → *OK*. Tasto destro → **Estrai tutto…** → `C:\Users\<utente>\AstroTwo-1.1.0` → apri la cartella
  `AstroTwo` → doppio clic su **AstroTwo.exe**. Atteso: SmartScreen «Windows ha protetto il PC» → **Ulteriori
  informazioni → Esegui comunque**; nessuna richiesta di diritti di amministratore; si apre la finestra di AstroTwo.
- [ ] **W3 — cielo con l'OpenGL software (Mesa 26.3.1, D65-13).** Al primo avvio: o il messaggio `GL_UNAVAILABLE` e
  «dal prossimo avvio … OpenGL software», oppure subito il disegno software. Chiudi e riapri AstroTwo se lo chiede.
  Atteso: **il cielo si vede**; nella barra di stato e nei messaggi «OpenGL di ripiego in uso (llvmpipe …)». Annota il
  testo esatto del renderer (atteso: `llvmpipe (LLVM 23.1.6, …)`). **Il cielo che non si vede dopo il riavvio è un
  KO bloccante** (dal 2026-12-17 Mesa 26.3.1 è nel pacchetto proprio per questo, e il workflow ha già provato il
  contesto 4.1 core sul runner: controllo W7).
- [ ] **W4 — survey e catalogo.** *Go to* `M 45` → **Catalog in view…** → Gaia DR3 → clic su una stella. Atteso:
  survey e catalogo come su macOS; scheda della sorgente con i valori.
- [ ] **W5 — profilo ed esportazioni.** Profilo di `51 Peg` → **Export…** ECSV e PDF in *Documenti*. Atteso: cinque
  sezioni fino a «Done»; file scritti; l'ECSV si apre nel **Blocco note** con gli a capo giusti e i caratteri non
  ASCII leggibili (°, Å, η).
- [ ] **W6 — scorciatoie.** **F11**, **Ctrl+Maiusc+N**, **Ctrl+Maiusc+A**, **Ctrl+,**. Atteso: schermo intero, modo
  notte, assistente, impostazioni; nessuna presa dal sistema.
- [ ] **W7 — chiave API finta.** Impostazioni dell'assistente → salva la chiave **finta** `sk-finta-123`. Atteso:
  testo «system key store: Windows Credential Manager»; in **Pannello di controllo → Gestione credenziali →
  Credenziali di Windows** c'è la voce `dev.pages.astrotwo.ai`. Poi cancella la chiave in AstroTwo: la voce sparisce.
  Nessun file con la chiave in `%LOCALAPPDATA%\AstroTwo` né nella cartella dell'app (Esplora file → cerca
  `sk-finta`: nessun risultato).
- [ ] **W17 — niente mani.** Barra degli strumenti e menu. Atteso: nessun pulsante né voce del controllo con le mani.
- [ ] **W16 — licenze.** **Help → Licenses…**. Atteso: `THIRD_PARTY_LICENSES` del pacchetto (c'è `pywin32-ctypes`;
  c'è «Mesa llvmpipe per Windows … Mesa 26.3.1 … LLVM 23.1.6»; non c'è più «Mesa 11.2.2»); in fondo l'inventario
  delle librerie native; `SOURCES.txt` senza `.dmg` né `AstroTwo.app`; nessuna componente «da completare».
- [ ] **W8 — cartelle.** Chiudi AstroTwo; Esplora file → `%LOCALAPPDATA%\AstroTwo\`. Atteso: c'è `Cache\`; nessuna
  cartella `Library` in `C:\Users\<utente>`.
- [ ] **W15 — sessione da un altro sistema.** Sul Mac (1.1.0 o 1.0) apri un file FITS e salva la sessione; copiala
  nella VM (§2) e aprila in AstroTwo. Atteso: errore dichiarato (`file_unreadable` o `path_not_absolute`), nessun
  crash (limite documentato, D65-10).

## 4. Ubuntu 24.04 x86_64 emulato in UTM

### 4.1 Creare la VM (una volta sola, 1–2 ore: l'emulazione è lenta)

1. UTM → **+** → **Emulate** (non *Virtualize*: serve un PC x86_64) → **Linux**.
2. **Boot ISO Image** → il file `ubuntu-24.04.x-desktop-amd64.iso` → *Continue*.
3. Architettura **x86_64**, sistema di default (*Standard PC (Q35 + ICH9, 2009)*), memoria **8192 MB**, CPU **4** core
   → *Continue*. Disco **40 GB** → *Continue*. Cartella condivisa: nessuna → *Continue*. Nome `Ubuntu-AstroTwo` →
   **Save**.
4. Avvia (▶) → *Try or Install Ubuntu*. Installazione: lingua italiana → **Installa Ubuntu** → installazione
   interattiva, **selezione predefinita** (non serve quella estesa) → niente software di terze parti → **Cancella il
   disco e installa Ubuntu** (è il disco vuoto della VM) → utente `prova` con password, **«Richiedi la password per
   accedere»** (serve per W12: il portachiavi di GNOME si sblocca con la password di accesso).
5. A installazione finita: spegni la VM, in UTM → la VM → **CD/DVD → Clear** (togli l'ISO), riavvia.
6. Nel Terminale della VM: `sudo apt update && sudo apt install -y spice-vdagent` (appunti condivisi e risoluzione),
   poi riavvia.
7. Annota nel resoconto: `lsb_release -d`, `echo $XDG_SESSION_TYPE` (`wayland` o `x11`), `ldd --version | head -1`.

### 4.2 Prove su Linux (in quest'ordine)

Copia l'AppImage, il `.tar.gz` e i due `.sha256` in **Scaricati** (§2).

- [ ] **W9 — impronte e avvio dell'AppImage senza `libfuse2`.**

  ```bash
  cd ~/Scaricati
  sha256sum -c AstroTwo-1.1.0-linux-x86_64.AppImage.sha256
  sha256sum -c AstroTwo-1.1.0-linux-x86_64.tar.gz.sha256
  chmod +x AstroTwo-1.1.0-linux-x86_64.AppImage
  ./AstroTwo-1.1.0-linux-x86_64.AppImage
  ```

  Atteso: due righe «OK»; AstroTwo si avvia senza installare niente (`libfuse2` non serve).
- [ ] **W10 — cielo, survey e catalogo.** Come W3 e W4: disegno software dichiarato (Mesa llvmpipe del sistema, già
  OpenGL 4.5); *Go to* `M 45`, Gaia DR3, clic su una stella.
- [ ] **W18 — senza tema GTK.** **File → Open…** e un altro dialogo. Atteso: stile di Qt (Fusion) e, se c'è, il
  dialogo dei file del desktop; nessun errore per il tema GTK mancante (D65-14).
- [ ] **W11 — profilo ed esportazioni.** Come W5, file in *Documenti*; l'ECSV si apre in **Editor di testo**.
- [ ] **W12 — chiave finta con GNOME Keyring.** Impostazioni dell'assistente → chiave **finta** `sk-finta-123`. Atteso:
  la voce compare in **Password e chiavi** (Seahorse: `sudo apt install -y seahorse` se manca) e sparisce quando la
  cancelli in AstroTwo. (Senza Secret Service: `KEYCHAIN_UNAVAILABLE` e nessuna chiave salvata: già provato sui
  runner, facoltativo qui.)
- [ ] **W13 — cartelle.** `ls ~/.cache/astrotwo ~/.local/share/astrotwo; ls -d ~/Library`. Atteso: le prime due ci
  sono; `~/Library` no.
- [ ] **W14 — avvio dal `.tar.gz`.**

  ```bash
  mkdir -p ~/astrotwo-tar && tar -xzf ~/Scaricati/AstroTwo-1.1.0-linux-x86_64.tar.gz -C ~/astrotwo-tar
  ~/astrotwo-tar/AstroTwo/AstroTwo
  ```

  Atteso: come W9.
- [ ] **W16 — licenze** (Linux). **Help → Licenses…**. Atteso: c'è `SecretStorage`; in fondo l'inventario con, per le
  librerie di Ubuntu, il pacchetto e il sorgente esatto; `SOURCES.txt` senza `.dmg`.
- [ ] **W17 — niente mani** (Linux). Come su Windows.

## 5. Prova rapida del `.dmg` 1.1.0 sul Mac

Stesso codice della 1.0 per macOS, con Astropy 8.0.3 (D65-15) e la versione 1.1.0. Prove brevi: il resto è coperto
dai test e dai controlli V1–V10 del build.

- [ ] **K1 — impronta.** `cd ~/Progetti/dist/1.1.0 && shasum -a 256 -c AstroTwo-1.1.0.dmg.sha256` → «OK».
- [ ] **K2 — installazione.** Apri il `.dmg`, trascina **AstroTwo** su **Applications** (sostituisci la 1.0), espelli;
  primo avvio con **Impostazioni di Sistema → Privacy e sicurezza → Apri comunque** (`docs/installation.md`).
- [ ] **K3 — versione.** **AstroTwo → About AstroTwo**: versione **1.1.0**.
- [ ] **K4 — cielo e catalogo.** *Go to* `M 45` → **Catalog in view…** Gaia DR3 → clic su una stella: valori nella
  scheda.
- [ ] **K5 — profilo.** Profilo di `51 Peg` fino a «Done», **Export…** ECSV: il file si apre.
- [ ] **K6 — licenze.** **Help → Licenses…**: `astropy 8.0.3`; nessun pulsante del controllo con le mani.
- [ ] **K7 — chiave.** Le impostazioni dell'assistente leggono ancora la chiave salvata con la 1.0 nel Portachiavi
  (se ne avevi una): nessuna richiesta di reinserirla.

## 6. Dopo il megatest

Scrivi gli esiti (OK / KO / non fatta, con note) e le informazioni annotate (versioni di Windows e Ubuntu, sessione
grafica, renderer di W3 e W10) e passali a Claude Code, che li mette in `docs/megatest-runs/1.1.0.md` (sprint W4b).
Le VM si possono tenere per la 1.1.1 o cancellare da UTM (tasto destro → *Delete*).
