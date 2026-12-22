# INDICE.md — elenco di tutti i file di `mdfiles/`

**Stato:** bozza

Una riga di descrizione e lo stato per ogni file. Stati ammessi:
`bozza` | `in revisione` | `approvato`. Per i file non ancora scritti si usa
`non esiste`. Lo stato qui deve sempre corrispondere alla testa del file.

Aggiornare questo file a ogni creazione o cambio di stato (regola di `CLAUDE.md`).

**Ultimo aggiornamento:** 2026-12-22 — **sprint W4b (AstroTwo 1.1.0 rilasciata, decisioni del proprietario del 2026-12-22):** `65-windows-linux.md` (`bozza`, invariato) con la nuova §3.13 (rilascio senza megatest a mano di Windows e Linux, sperimentali; lista «1.1.1»; esiti); `63-checklist-rilascio.md` (`approvato`, invariato: eccezione al passo 9 per la 1.1.0); `62-megatest-1-0.md` (`approvato`, invariato: W1–W18 rinviate alla 1.1.1, esito della prova del `.dmg` 1.1.0). Nessun file nuovo e nessun cambio di stato. Riepilogo invariato: approvato 30, bozza 7, non esiste 11, totale 48. **16 aperte.**

Prima, 2026-12-17 — **sprint W4a (candidato 1.1.0, decisioni del proprietario del 2026-12-17):** `65-windows-linux.md` (`bozza`, invariato) con §3.12, P36 e D65-6, D65-13, D65-15 decise; `62-megatest-1-0.md` (`approvato`, invariato: §3.16 e nuova §3.17 per la 1.1.0, guida `docs/megatest-1.1.md`); `63-checklist-rilascio.md` (`approvato`, invariato: regola di stop della 1.1.0); `41`, `60` (`approvato`, invariati: Mesa 26.3.1 e `--gl-probe` su Windows); `04-cache.md` (`approvato`, invariato: P36, sostituzione dei file su Windows). Nessun file nuovo e nessun cambio di stato. Riepilogo ricontato dalle righe delle tabelle: approvato 30, bozza 7, non esiste 11, totale 48. **16 aperte.**

Prima, 2026-12-16 — **sprint W3 (Windows e Linux, decisioni del proprietario del 2026-12-16):** `65-windows-linux.md` (`bozza`, invariato) con §3.11, punti P24–P34 e D65-11…D65-16; `62-megatest-1-0.md` (`approvato`, invariato: §3.16 per il W4 con W17–W18, su richiesta del proprietario); `04-cache.md` (`approvato`, invariato: D65-16, lucchetto di SQLite 30 s su Windows, autorizzato dal proprietario). Nessun file nuovo e nessun cambio di stato. Riepilogo ricontato dalle righe delle tabelle: approvato 30, bozza 7, non esiste 11, totale 48. **19 aperte.**

Prima, 2026-11-17 — **sprint D15b (AstroTwo 1.0.0 rilasciata):** tag `v1.0.0` su `499e110`, release su GitHub, DOI di Zenodo `10.5281/zenodo.24314750` (concept `10.5281/zenodo.24314749`); `64-cosa-manca-1-0.md` (`bozza`, invariato) con i passi 10–17. Nessun file nuovo e nessun cambio di stato. Riepilogo ricontato dalle righe delle tabelle: approvato 30, bozza 7, non esiste 11, totale 48. **18 aperte.**

Prima, 2026-11-17 — **sprint D15a (rilascio della 1.0.0, decisioni del proprietario del 2026-11-15 e del 2026-11-17):** `62-megatest-1-0.md` **approvato** dal proprietario (megatest superato sul build 9, tre prove non fatte per Gaia e CDS giù, esito in `docs/megatest-runs/1.0.0.md`); `64-cosa-manca-1-0.md` (`bozza`, invariato) con il passo 9 fatto e la lista «1.0.1» (voci 2 e 3). Nessun file nuovo. Riepilogo ricontato dalle righe delle tabelle: approvato 30, bozza 7, non esiste 11, totale 48. **18 aperte.**

Prima, 2026-11-16 — **sprint W2b (Windows e Linux: pacchetti, documenti, megatest):** `65-windows-linux.md` (`bozza`, invariato) con §3.9 pacchetti e §3.10 megatest; `62-megatest-1-0.md` (`bozza`, invariato) con la nuova §3.16 (W1–W16); registro di `60` (`approvato`, stato invariato: autocontrollo per sistema e `--report-file`). Nessun file nuovo in `mdfiles/` e nessun cambio di stato. Riepilogo ricontato dalle righe delle tabelle: approvato 29, bozza 8, non esiste 11, totale 48. **18 aperte.**

Prima, 2026-11-16 — **sprint W2a (Windows e Linux, decisioni del proprietario del 2026-11-16 nel brief del W2):** `65-windows-linux.md` (`bozza`, invariato) con le correzioni del W2a (§3.7) e l'identità dei byte (§3.8); D65-1…D65-5 e D65-7…D65-10 decise, D65-6 aperta, nuova D65-11; registri di `01`, `04`, `31`, `40`, `41` (tutti `approvato`, solo sezioni interessate e registro, stato invariato). Nessun file nuovo in `mdfiles/` e nessun cambio di stato. Riepilogo ricontato dalle righe delle tabelle: approvato 29, bozza 8, non esiste 11, totale 48. **18 aperte.**

Prima, 2026-11-16 — **sprint W1 (Windows e Linux, decisioni del proprietario del 2026-11-16):** nuovo `65-windows-linux.md` (`bozza`) su richiesta del proprietario: analisi di portabilità (23 punti con file, riga, gravità e correzione), correzioni piccole senza cambi su macOS, workflow `.github/workflows/tests.yml` (non spinto), `D65-1`…`D65-10` aperte (Gruppo 2); registri di `05`, `12`, `13`, `14`, `16`, `25`, `32` (tutti `approvato`, solo registro, stato invariato). Riepilogo ricontato dalle righe delle tabelle: approvato 29, bozza 8, non esiste 11, totale 48. **26 aperte** (le 10 nuove bloccano il W2, non la 1.0).

Prima, 2026-11-14 — **sprint D14b–D14c:** candidato 1.0.0 build 9 (commit `499e110`, `.dmg` `0a4f78ac…0281`) e parte automatica del megatest sul build 9 (`docs/megatest-runs/1.0.0.md`); `64` (`bozza`, invariato) aggiornato con i passi 3–9 e la lista «1.0.1»; nessun file nuovo in `mdfiles/` e nessun cambio di stato. Riepilogo ricontato dalle righe delle tabelle: approvato 29, bozza 7, non esiste 11, totale 47. **16 aperte, nessuna blocca la 1.0.**

Prima, 2026-11-14 — **sprint D14a:** decisioni del proprietario del 2026-11-13 su `D62-8` scritte nei file di origine e corrette nel codice: `05`, `13`, `14`, `25`, `30`, `44`, `63` (tutti `approvato`, solo le sezioni interessate e il registro, stato invariato), `62` e `64` (`bozza`, invariati); nessun file nuovo in `mdfiles/` e nessun cambio di stato. Riepilogo ricontato dalle righe delle tabelle: approvato 29, bozza 7, non esiste 11, totale 47. **16 aperte, nessuna blocca la 1.0.**

Prima, 2026-11-13 — **sprint D13b–D13c:** candidato 1.0.0 build 8 (commit `2784e5a`, `.dmg` `96419e22…8c58`) e parte automatica del megatest sul build 8 (`docs/megatest-runs/1.0.0.md`); `62` (`bozza`, invariato) con la nuova `D62-8` in §13 e il testo di E5 completato; `64` (`bozza`, invariato) e `60` (`approvato`, solo registro) aggiornati; nessun file nuovo in `mdfiles/` e nessun cambio di stato. Riepilogo ricontato dalle righe delle tabelle: approvato 29, bozza 7, non esiste 11, totale 47. **17 aperte** (`D62-8` da decidere prima del rilascio).

Prima, 2026-11-13 — **sprint D13a:** decisioni del proprietario del 2026-11-13 su `D05-7` e `D62-2`…`D62-7` scritte nei file di origine e corrette nel codice: `05`, `13`, `14`, `25`, `40`, `41`, `43`, `60` (tutti `approvato`, solo §3/§10/§13 e registro dove serve, stato invariato), `62` (`bozza`, invariato: §13 e testo di C1, P4, E5, M1, I1, I2, P7); nessun file nuovo in `mdfiles/` e nessun cambio di stato. Riepilogo ricontato dalle righe delle tabelle: approvato 29, bozza 7, non esiste 11, totale 47. **16 aperte, nessuna blocca la 1.0.**

Prima, 2026-11-12 — **sprint D12:** prove automatiche del megatest sul candidato build 7 (`docs/megatest-runs/1.0.0.md`, fuori da `mdfiles/`: 84 prove, 48 ok, 9 problema, 27 non fatte); `62` (`bozza`, invariato) con le nuove `D62-2`…`D62-7` in §13 (`D62-2` bloccante: build 8); `64` aggiornato (`bozza`, invariato); nessun file nuovo in `mdfiles/` e nessun cambio di stato. Riepilogo ricontato dalle righe delle tabelle: approvato 29, bozza 7, non esiste 11, totale 47. **23 aperte.**

Prima, 2026-11-12 — **sprint D11:** verifica delle unità dopo D05-6 senza rete (`docs/validation-runs/2026-11-12-units/`); nuova `D05-7` nel `05` (approvato, solo §13 e registro, stato invariato); `64` aggiornato (`bozza`, invariato); nessun file nuovo in `mdfiles/` e nessun cambio di stato. Riepilogo ricontato dalle righe delle tabelle: approvato 29, bozza 7, non esiste 11, totale 47. **17 aperte.**

Prima, 2026-11-11 — **sprint D10b:** candidato 1.0.0 build 7 (`.dmg` fuori dal repository), quarta misura di validazione, `64` aggiornato (`bozza`, invariato); nessun file nuovo in `mdfiles/` e nessun cambio di stato. Riepilogo ricontato dalle righe delle tabelle: approvato 29, bozza 7, non esiste 11, totale 47. **16 aperte.**

Prima, 2026-11-11 — **sprint D10a:** D05-6 decisa (proposta (a)) e corretta nel codice: `05` (approvato, §3.1 e §13), registri di `18` e `25` (approvati, stato invariato); 16 aperte; nessun file nuovo in `mdfiles/` e nessun cambio di stato. Riepilogo ricontato dalle righe delle tabelle: approvato 29, bozza 7, non esiste 11, totale 47.

Prima, 2026-11-11 — **sprint D9:** versione 1.0.0 e `.dmg` candidato; nuova D05-6 nel `05` (17 aperte); `64` aggiornato; nessun file nuovo in `mdfiles/` e nessun cambio di stato. Riepilogo ricontato dalle righe delle tabelle: approvato 29, bozza 7, non esiste 11, totale 47.

Prima, 2026-11-11 — **sprint D8:** A6-b decisa, D14-15 e D42-1 confermate (16 aperte); `64` aggiornato; nessun file nuovo in `mdfiles/` e nessun cambio di stato. Riepilogo ricontato dalle righe delle tabelle: approvato 29, bozza 7, non esiste 11, totale 47.

Prima, 2026-11-11 — **sprint D7:** nuovo `64-cosa-manca-1-0.md` (`bozza`), rapporto «cosa manca alla 1.0»; smistamento delle decisioni aperte in `decisioni-aperte.md` §0. Riepilogo ricontato dalle righe delle tabelle: approvato 29, bozza 7, non esiste 11, totale 47. **19 aperte.**

Prima, 2026-11-11 — **sprint D6:** `63-checklist-rilascio.md` **approvato** dal proprietario (correzione su `date-released`); D60-7, D63-1, D63-2 decise; `62` con le prove K1–K3 del `.dmg`. Riepilogo: approvato 29, bozza 6, non esiste 11, totale 46 (corretta la tabella del riepilogo, rimasta a bozza 6 / totale 45 dopo lo sprint D5c). **19 aperte.**

Prima, 2026-11-10 — **sprint D5c:** nuovo `63-checklist-rilascio.md` (`bozza`); `60` §3.10 (60b, `hdiutil`), D60-6 approvata. Riepilogo: approvato 28, bozza 7, non esiste 11, totale 46. **22 aperte.**

Prima, 2026-11-10 — **sprint D5b:** quattro problemi della prova a mano corretti (`40` §3.5, §3.7, §3.9; `62` L5, L6, U1–U3). Nessun cambio di stato; riepilogo invariato: approvato 28, bozza 6, non esiste 11, totale 45. **20 aperte.**

Prima, 2026-11-10 — **sprint D5a:** D25-24 decisa e in codice (`25`, `02` §2, `43`); seconda misura ricalcolata senza rete (177 pass, 0 fail, 85 non misurati). Nessun cambio di stato; riepilogo invariato: approvato 28, bozza 6, non esiste 11, totale 45. **20 aperte.**

Prima, 2026-11-10 — **sprint D4c:** `.zenodo.json` coerente con `CITATION.cff` (file fuori da `mdfiles/`); `60` §3.12 con i passi del proprietario per la firma; file di stato controllati. Nessun cambio di stato; riepilogo invariato: approvato 28, bozza 6, non esiste 11, totale 45. **21 aperte.**

Prima, 2026-11-10 — **sprint D4:** errore dei survey HiPS con il messaggio del primo server (`12`); seconda misura di validazione (SIMBAD contro il mirror di Harvard: 175 pass, 2 fail, 85 non misurati; nuova D25-24 nel `25`); firma Developer ID e notarizzazione preparate e non eseguite (`60` §3.12, D60-6); `62` prova A4. Nessun cambio di stato; riepilogo invariato: approvato 28, bozza 6, non esiste 11, totale 45. **21 aperte.**

Prima, 2026-11-10 — **sprint D3b:** 404 con VOTable d'errore → mirror, messaggio del primo server quando cadono tutti, intestazione «Not checked» delle sezioni non controllate; registri di `13`, `14`, `25`, `43`, `62` aggiornati. Nessun cambio di stato; riepilogo invariato: approvato 28, bozza 6, non esiste 11, totale 45. **19 aperte.**

Prima, 2026-11-10 — **decisioni del proprietario dopo D2b (sprint D3):** DD-3 confermata, D25-23 e D14-16 decise (codice e test), D62-1 approvata, permessi normali dei file esportati; modifiche del D2 a `25`, `43`, `20`, `02` approvate; registri di `02`, `12`, `14`, `20`, `25`, `41`, `43`, `62` aggiornati. Nessun cambio di stato; riepilogo invariato: approvato 28, bozza 6, non esiste 11, totale 45. **19 aperte** (Gruppo 3 = 19).

Prima, 2026-11-10 — **sprint D2 (Fase D):** nuovo `62-megatest-1-0.md` (`bozza`, D62-1); DD-1 in codice con DD-3 (a) da confermare (`25` §3.15 e T36, `43` §3.10 e T17, registri di `20`, `43`, `25`); nuove D25-23 (`25` §13) e D14-16 (`14` §13) dalle misure di validazione (`docs/validation.md`: 22 dentro tolleranza, 0 fuori, 49 non misurati per servizi giù). Nessun cambio di stato; riepilogo: approvato 28, bozza 6, non esiste 11, totale 45. **23 aperte** (Gruppo 3 = 23).

Prima, 2026-11-10 — **decisioni del proprietario dopo D1b:** DD-1 decisa (esportazioni per le pubblicazioni sempre possibili in inglese; PDF della scheda del profilo con scelta di lingua, inglese di default) e scritta in `25` §3.15, `43` §3.10 e `02` §2 (modifiche a file approvati da approvare insieme a DD-3; stati invariati); DD-2 approvata; regola delle tolleranze in `docs/validation.md`; nuova **DD-3** (testi italiani del motore nel PDF «inglese»). Nessun file nuovo, nessun cambio di stato. **20 aperte** (Gruppo 3 = 20).

Prima, 2026-11-10 — **sprint D1 (Fase D):** documentazione in inglese per gli utenti (`README.md`, `docs/installation.md`, `docs/quickstart.md`), `CITATION.cff` validato, struttura della pagina di validazione (`docs/validation.md`, nessuna misura); nuove DD-1 e DD-2 (21 aperte). File fuori da `mdfiles/`: nessun cambio di stato. Riepilogo invariato: approvato 28, bozza 5, non esiste 11, totale 44.

Prima, 2026-11-10 — **Fase D avviata** (decisioni del proprietario: 1.0 citabile e verificabile, AstroTwo complementare ad Aladin, TOPCAT e DS9, megatest a mano; modifiche del C8b approvate), registrata in `panoramica.md`. Nessun cambio di stato. Riepilogo invariato: approvato 28, bozza 5, non esiste 11, totale 44.

Prima, 2026-11-09 — **sprint C8b: D25-22 decisa e applicata** (Gaia non richiesta con l'archivio già fermo nel profilo, Astrometria 35 s; `tap_query_cached` del `14`); `panoramica.md` con il piano dei rilasci (niente beta 6, beta 5 → 1.0 con megatest) e la Fase D registrata. Nessun cambio di stato. Riepilogo invariato: approvato 28, bozza 5, non esiste 11, totale 44.

Prima, 2026-11-09 — **sprint C8: tempi del profilo, D25-21 approvata e applicata.** `25` §3.17 (Cone Search di IRSA, `refresh` una volta per profilo, VizieR saltata con il CDS giù, tempo di sezione dalla partenza, 2 richieste per servizio), T30–T34, D25-22 nuova; `14` §3/§7 e `12` §7 aggiornati (modifiche limitate, annotate nei registri). Nessun cambio di stato. Riepilogo invariato: approvato 28, bozza 5, non esiste 11, totale 44.

Prima, 2026-11-08 — **sprint C7: tempi del profilo.** D25-20 e D32-4 confermate; `25` §3.16 (diagnosi, correzioni, misure), T29, D25-21 nuova; `32` §13; difetto di `cds_down_in_session` del `12` corretto nel codice. Nessun cambio di stato. Riepilogo invariato: approvato 28, bozza 5, non esiste 11, totale 44.

Prima, 2026-11-08 — **sprint C6b: strumento `object__profile` (25 strumenti IA), scheda dei profili chiesti dall'assistente, test dell'esportazione e di rete.** `32` §3.1, §3.2, §3.7bis (riassunto per il modello), D32-4 nuova; `25` §11; `34` T15; `43` §3.11. Nessun cambio di stato.

Prima, 2026-11-08 — **sprint C6 (decisioni del proprietario del 2026-11-08): esportazione, SED come catalogo e SAMP; Fase C chiusa salvo lo strumento dell'IA.** `43-ui-profili.md` **approvato** (D43-1…D43-8 e D43-10 confermate, D43-9 decisa: limiti superiori come frecce ovunque, D20-9 (3) cambiata nel `20`); D25-19 confermata; `25` §3.15 nuovo (comandi `object.export` — ECSV dei valori con provenienza, PDF della scheda, PNG della SED, VOTable dei punti — e `object.send_sed`, «Carica i punti SED come catalogo» = esportazione + `catalog.open_file`), nuova D25-20 da confermare; `05`, `20`, `40` aggiornati (stato invariato). Codice: `src/astrotwo/analysis/profile_export.py`, pulsanti della scheda in `ui/profiles.py`, `SampLink.send_catalog`. Conteggi: approvati 27 → 28, bozze 6 → 5.

Prima, 2026-11-08 — **sprint C5b: finestra Profili completa per C5** (riquadro della provenienza, aperture dal menu Data, dal «Vai a», dal cielo, dal puntatore SIMBAD e dalla tabella, dialogo dei candidati, Annulla con le sezioni conservate, pulsanti Riesegui con dati aggiornati e Mostra nel cielo, traduzioni; test in `tests/ui/test_profiles_open.py`). Il `43` resta `bozza` in attesa dell'approvazione del proprietario. Riepilogo invariato: approvato 27, bozza 6, non esiste 11, totale 44.

Prima, 2026-11-08 — **sprint C5a: finestra Profili in codice** (istruzione del proprietario del 2026-11-08, nell'ambito di D25-12; il `43` resta `bozza`): `src/astrotwo/ui/profiles.py` con schede, scheletro e stati delle sezioni, arrivo progressivo (`ProgressReport.detail` del 05, `on_resolved` del 25), «Riprova questa sezione», sezioni Identità/Immagini/Astrometria/Fotometria/Pianeti, grafico SED (`plot_sed_rows` del 20, frecce dei limiti superiori solo nella finestra, D43-9 provvisoria); voci di menu nel 40, 41, 42; traduzioni italiane. Registri di 05, 20, 25, 40, 41, 42 annotati. Riepilogo invariato: approvato 27, bozza 6, non esiste 11, totale 44.

Prima, 2026-11-08 — **sprint C5 (decisioni del proprietario del 2026-11-08): interfaccia del profilo, specifica.** D25-16 confermata tutta; D25-17 decisa ((1)–(9) confermati, (10): la sezione Pianeti cerca subito l'ospite per `hostname` senza attendere Gaia, avviso `PROFILE_PLANET_HOST_MISMATCH` se poi `gaia_dr3_id` dà un risultato diverso; codice e test T25 nel `25`, §3.14); D25-7 ribadita: **creato `43-ui-profili.md` in `bozza`** (finestra Profili, prende il posto della riga `43-ui-pannello-analisi.md` che non esisteva). Il codice dell'interfaccia aspetta l'approvazione del `43`. Nuove aperte D25-19 e D43-1…D43-10 (D43-9 nel Gruppo 2: conflitto con D20-9 (3)). Aperte 30. Riepilogo: approvato 27, bozza 6, non esiste 11, totale 44.

Prima, 2026-11-08 — **sprint C4 chiuso: Immagini e Pianeti.** Miniature DSS2, 2MASS e AllWISE colore (`hips_thumbnail` del 12, mirror ESASky di AllWISE verificato) e pianeti da `pscomppars`; D25-18 decisa (miniature subito sui mirror con il CDS già giù), nuova D25-17 da confermare; `25` e `12` aggiornati (annotazione nel registro, D25-12); aperte 21. Stati invariati. Riepilogo: bozza 5, approvato 27, non esiste 12, totale 44.

Prima, 2026-11-07 — **sprint C4 (decisioni del proprietario del 2026-11-07): profilo di un oggetto, parallelismo e Annulla.** D25-14 confermata, D20-9 decisa ((5) costante AB dalla definizione esatta), D25-15 aperta e decisa (VizieR SED 30 s); sezioni del profilo in parallelo (4 richieste contemporanee, tempi massimi per servizio e sezione) e Annulla con le sezioni arrivate conservate; `25`, `20`, `05`, `14` aggiornati (annotazione nel registro, D25-12); nuova D25-16 (scelte minori da confermare); aperte 20. Stati invariati. Riepilogo: bozza 5, approvato 27, non esiste 12, totale 44.

Prima, 2026-11-07 — **sprint C3 (decisioni del proprietario del 2026-11-07): profilo di un oggetto, fotometria e SED.** D25-13 decisa ((1)–(7) confermati; (8) pianeti esclusi dai candidati da coordinate, dichiarati); parte SED del `20` in codice (`src/astrotwo/analysis/photometry.py`, punti zero verificati sulle fonti ufficiali) e sezione `photometry` di `object.profile`; `20`, `25`, `05`, `14` aggiornati (annotazione nel registro, D25-12); nuove D25-14 e D20-9 (scelte minori da confermare, D20-9 (5) da decidere); aperte 21. Stati invariati. Riepilogo: bozza 5, approvato 27, non esiste 12, totale 44.

Prima, 2026-11-07 — **sprint C2 (decisioni del proprietario del 2026-11-07): profilo di un oggetto, motore.** `20-analisi-fotometria.md` (solo parte SED) e `25-analisi-profilo-oggetto.md` **approvati** dal proprietario (formula di D25-12); D25-1…D25-12 e D20-1…D20-8 decise; codice del motore del `25` (bersaglio, catena degli identificativi, identità, astrometria Gaia DR3, distanza con metodo dichiarato) e comando `object.profile` (05 §3.2: comandi dei livelli 2–4 registrati dal `40`); `simbad_object` e voce `nasa-exoplanet-tap` nel `14`; nuova D25-13 (scelte minori da confermare); aperte 20. Riepilogo: bozza 5, approvato 27, non esiste 12, totale 44.

Prima, 2026-11-07 — **sprint C1 (solo specifiche, decisione del proprietario del 2026-11-07): progetto del «Profilo di un oggetto in un minuto» (Fase C).** Creati in `bozza` `20-analisi-fotometria.md` (solo parte SED) e `25-analisi-profilo-oggetto.md` (AM1 proposta); verifiche dal vivo in `panoramica.md` §2 (Fase C); aperte 39 (Gruppo 2 = 20 nuove). Riepilogo: bozza 7, approvato 25, non esiste 12, totale 44.

Prima, 2026-11-07 — **sprint B4 (2026-11-07, regole decise dal proprietario, D14-14): ripiego sui mirror per SIMBAD e VizieR, più «Riesegui con dati aggiornati».** Mirror verificati il 2026-11-07 con richieste reali (CDS irraggiungibile): **SIMBAD TAP di Harvard entra** (M 31, Vega, `utype` MANGO uguali); **nessun TAPVizieR fuori da Strasburgo** (7 mirror ufficiali e registro VO); **SED di VizieR** su CfA e IDIA parziale e incoerente → non entra; MocServer e XMatch senza copie. Il 14 passa al mirror solo per timeout, connessione, 5xx, 429 o risposta non valida (mai 404/4xx, ADQL rifiutata o nessun risultato; `is_failover_error`), resta sul mirror per la sessione, avviso `SERVICE_MIRROR_FALLBACK` una volta per servizio, provenienza = server reale, tutti giù → `NET_TIMEOUT` `service_servers` con il numero dei server; puntatore SIMBAD (regione e magnitudini) e catalogo `simbad` sul mirror, collegamento del riquadro al server che ha risposto. Il 13 carica **Gaia DR3 dall'archivio Gaia dell'ESA** (`gaiadr3.gaia_source`, ICRS J2016.0) e **2MASS dall'IRSA** (`fp_psc`, senza `COOSYS`: regione con `CIRCLE('ICRS', …)` dichiarata e dialogo delle colonne) con stessa regione e `max_rows`, colonne non rinominate, avviso `CATALOG_ORIGINAL_ARCHIVE`; tutti giù → `catalog_servers`; altri identificativi → `vizier_no_mirror` con il suggerimento della query ADQL sull'archivio originale; MocServer giù → cache o `mocserver_no_mirror`. 05: campo `refresh` del comando e avviso `DATA_REFRESHED` (`fresh`/`cache_used`); 40: pulsante «Riesegui con dati aggiornati» (solo comandi di rete). **D42-2 confermata**, **D14-14** decisa, nuova **D14-15** (scelte minori, da confermare). Aperte 19. Test: 1068 passati di default (suite completa), ruff pulito; test di rete non nel commit (3 nuovi eseguiti a parte: passati).

Prima, 2026-11-06 — **sprint B3 (2026-11-06, decisioni del proprietario): cone search e query ADQL nell'interfaccia.** Data → **Cone search…** e **ADQL query…** / **Query ADQL…** (dopo Catalog in view…, prima dell'incrocio; dialoghi del `42` §3.8): servizio dall'elenco del 14 (SCS o TAP) o URL scritto, miei server salvati e tolti (`vo.add_server`/`vo.remove_server`, preferenza `vo/personal_servers`); cone search con centro della vista, sorgente selezionata o coordinate scritte (sistema ed epoca), raggio con unità, `max_rows` 100 000; query ADQL con editor a larghezza fissa, sei esempi (uno per servizio TAP dell'elenco), "Inserisci centro e raggio della vista", `validate_adql` con il carattere evidenziato prima di ogni richiesta, sincrona o asincrona (600 s, annullabile dalla barra di stato), testo del servizio tale e quale. Nuovi comandi `catalog.cone_search` e `catalog.tap_query` del `05` (`url` risolto e scritto nel comando registrato: la riesecuzione rifà la stessa richiesta; nuovo livello catalogo con `query` e provenienza; `ROW_LIMIT_EXCEEDED`; dialogo delle colonne senza `COOSYS`). 14: commenti `--` tolti prima dell'invio (Gaia ESA, IRSA e HEASARC li rifiutano, provato il 2026-11-06), TAP asincrona annullabile (`QUERY_CANCELLED`), `service_url` e `adql_to_send` pubbliche. IA: solo `catalog__cone_search` (32, 24 strumenti); `catalog.tap_query` non esposto (`33` rimandato). Nuova **D42-2** (scelte minori, da confermare). Aperte 19. Test: 1043 passati di default (suite completa), ruff pulito; test di rete non eseguiti nel commit. Esempi provati sui servizi veri: Gaia, IRSA, HEASARC, MAST sì; SIMBAD e VizieR no (CDS irraggiungibile il 2026-11-06). Ricerca nel registro VO dopo.
Prima: 2026-11-05 — **sprint B2 (2026-11-05, decisioni del proprietario): incrocio per posizione nell'interfaccia e rifiniture SAMP.** Nuovo comando `catalog.crossmatch` del `05` (due cataloghi caricati, `best`/`all`/`none`, `max_sep` con unità e default 2″ risolto alla registrazione, metodo locale o CDS XMatch, ICRS di default; nuovo livello catalogo con la tabella unita del 15 e il report `as_dict()`/`describe()` nel risultato; `CROSSMATCH_SERVICE_FAILED` che propone il locale, nessun ripiego automatico); dialogo Data → **Cross-match catalogs…** / **Incrocia cataloghi…** e voce nel menu contestuale della tabella, finestra del report (`42` §3.7); strumento `catalog__crossmatch` per l'IA (`32`); 15: colonne di posizione controllate prima del corpo; SAMP: 60 s di risposta per le tabelle e 10 s per il resto, avviso `no_reply_table` (la tabella può arrivare comunque), voci «Send whole table» / «Send only the selected rows (N)» spente con N = 0. **D15-10** decisa, **D40-9** chiusa, nuova **D42-1** (scelte minori, da confermare). Aperte 18. Riepilogo invariato: approvato 25, bozza 5, non esiste 13, totale 43.
Prima: 2026-11-05 — **sprint B1b (2026-11-05, correzioni SAMP dalla prova del proprietario con TOPCAT 4.10-8 vero):** (A) la barra contava l'hub di TOPCAT come programma (JSAMP lo chiama `hub`, pyvo `cli#hub`): ora l'hub si riconosce da `samp.hub-id` ed è mostrato a parte nel suggerimento; (B/C) i `table-id` `astrotwo-<livello>-<n>` si ripetevano a ogni avvio e TOPCAT scartava in silenzio la tabella ("Duplicate table-id") lasciando la selezione sulla tabella vecchia, e con D40-9 (4) la selezione arrivava prima che TOPCAT avesse caricato la tabella: ora `astrotwo-<avvio>-<livello>-<n>`, invio con chiamata sincrona a ogni destinatario (selezione dopo la risposta di caricamento, rifiuti e mancate risposte in `rejected` e avvisi `SAMP_NO_PEER` `rejected`/`no_reply`), righe sempre nell'ordine della tabella (prima nell'ordine mostrato); (D) registrazione stabile, ma le iscrizioni erano ridichiarate 12 volte a ogni collegamento: ora una. Spec 05, 14 (punti 7–9, T24), 40 (§3.5, §3.12, T21b); D40-9 (1)–(5) confermate, (6), estensione di (5) e (7) da confermare; nuova D40-10 (pulizia delle tabelle ricevute). Verificato con TOPCAT vero (tre avvii: tre tabelle, subset `AstroTwo` con le righe giuste su ciascuna). Prima, **sprint B1 (2026-11-05, decisioni del proprietario):** SAMP nell'interfaccia — Tools → SAMP (Connect, Disconnect, Connected applications, Send catalog, Send selected rows, Point at view center, Point at selected source), stato nella barra («SAMP: off» / «SAMP: N apps (own hub)»), preferenza "Connetti SAMP all'avvio" spenta di default, menu contestuali del cielo (`41` §3.20) e della tabella (`42` §3.6); hub già attivo (es. TOPCAT) o hub proprio con profilo web spento, spento pulito alla chiusura; ricezione dei tre tipi (`table.load.votable` → copia locale e `catalog.open_file`, `table.select.rowList` → `catalog.select` sulle tabelle note, `coord.pointAt.sky` → `view.set_center`) come comandi registrati con la nuova origine `requested_by = samp` e il client mittente (D05-5); comandi `samp.*` (classe `application`, non esposti all'IA); tempo massimo di 10 s per ogni chiamata all'hub, callback di `pyvo.samp` portate al thread principale con i segnali di Qt; corretto il 14: `pyvo.samp` iscriveva AstroTwo a `client.env.get` (variabili d'ambiente a chi le chiede), ora tolta prima della registrazione; nuovi codici `SAMP_TABLE_UNKNOWN`, `SAMP_TABLE_FETCH_FAILED`, sotto-voci `timeout` e `hub_shutdown`; D40-8 e D05-5 decise, **D40-9** (scelte minori: menu in Tools, 10 s, cartella dei VOTable ricevuti, tabella mandata prima della selezione) proposta e da confermare; 17 decisioni aperte. Immagini ancora fuori (D14-2). `05`, `14`, `40`, `41`, `42`, `03` modificati nel registro, stato `approvato` invariato. Riepilogo invariato: approvato 25, bozza 5, non esiste 13, totale 43.
Prima: 2026-11-04 — **sprint A1c e A3 (2026-11-04):** pin di python-build-standalone aggiornato a **`20261026` (CPython 3.12.16)**, la release che uv installa oggi per Python 3.12 (D60-5, decisa dal proprietario; SHA-256 dell'archivio `install_only_stripped` `353d5f1b…709a7e`, verificati sull'archivio ufficiale; testi di licenza identici), workaround eliminato (la costruzione parte con il solo `uv run python scripts/build_app.py`); errore alla chiusura `RuntimeError: Signal source has been deleted` corretto: i timer a 0 ms di `sky_viewer.py` (prima vista) e di `main_window.py` (intestazioni dei pannelli) ora hanno l'oggetto come contesto e si annullano se è distrutto; 2 test nuovi. Versione dell'app invariata. 16 decisioni aperte (D60-5 aperta e decisa lo stesso giorno). Prima: **sprint A1b (D60-4 decisa (b) dal proprietario):** PySide6 e shiboken6 passano da 6.12.0 a **6.11.3** (`pyproject.toml` con `==6.11.3`, `uv.lock`) per portare il minimo reale di AstroTwo da macOS 26.0 a **15.0** (binding 6.12.0 compilati con `minos 26.0`, probabilmente senza deployment target; con 6.11.3 binding 15.0, Qt e plugin 13.0, numpy e scipy 14.0); aggiornati `60` (D60-4, §3.1, §3.7, §13, registro), `app_bundle.py` (URL e SHA-256 dei sorgenti 6.11.3, verificati: MD5 uguali a `md5sums.txt`), generatore e testi delle licenze (avvisi di Qt rigenerati da `qtbase` 6.11.3: cambiano 7 versioni, tolta XSVG; testi LGPL/GPL di PySide6 identici), test e README (macOS 15). D60-3 riconfermata. 973 test passati, ruff pulito. Versione dell'app invariata (0.1.0-beta.3, build 3). 16 decisioni aperte (D60-4 chiusa).
Prima: 2026-10-31 — **correzione dello sprint 10b (2026-10-31):** nel test di rete IRSA ha risposto HTTP 504 al `properties` e `read_service` del `12` dava `HIPS_NOT_A_SERVICE`; ora HTTP 5xx e 429 sul `properties` danno `SERVICE_ERROR` (guasto del server, causa del ripiego sui mirror, D12-9) e `HIPS_NOT_A_SERVICE` resta per le risposte 2xx non valide e i 4xx diversi da 429; test offline con il `properties` del principale a 503. Nessuna decisione nuova. Riepilogo invariato.
Prima: 2026-10-31 — **sprint 10b (2026-10-31, richiesta del proprietario):** guasto del CDS (Strasburgo e MocServer irraggiungibili) → ripiego automatico dei survey HiPS del `12` sui **mirror**: principale → mirror dichiarati dal MocServer (`hips_service_url_N`) → tabella `MIRROR_FALLBACKS` verificata con richieste reali il 2026-10-31 (ESASky e IRSA per DSS2 a colori e 2MASS a colori, IRSA per DSS2 rosso; nessuna copia fuori da Strasburgo per PanSTARRS, Mellinger, Gaia), prima i mirror fuori da Strasburgo; cambio solo per timeout, connessione, 5xx, 429 o risposta non valida (mai 404); `properties` del mirror confrontato col principale; avvisi `HIPS_MIRROR_FALLBACK` (una volta per survey) e `HIPS_MIRROR_REJECTED`, `NET_TIMEOUT` `hips_servers` con il numero dei server; **D12-9** (cambio subito per il `properties`, dopo 3 tile di fila per i tile) e **D12-10** (chiave della cache dei tile indipendente dall'host) aperte e decise lo stesso giorno; `hips.set_survey` con `server`/`servers` (`05`); il `41` richiede al mirror i tile falliti prima del cambio e mostra il server nel tooltip della riga del survey. 17 decisioni aperte. Test di rete non eseguiti nel commit (`--no-network`). Riepilogo invariato.
Prima: 2026-10-29 — **sprint 10a (FASE: CODICE – SPRINT 10a, 2026-10-29):** SIMBAD di Strasburgo non risponde (e con esso Sesame) → `resolve_name` del `10` con ripiego **Strasburgo → mirror SIMBAD di Harvard → NED (ObjectLookup)**, solo per errori di rete o del servizio e mai per `NAME_NOT_FOUND`; indirizzi verificati con richieste reali e scritti in `10` §7; risultato con `service`, `origin` e avviso `NAME_RESOLVER_FALLBACK`; NED in frame `fk5` equinozio J2000.0 con epoca non dichiarata (la fonte non dice ICRS né epoca); una voce di cache per nome, voci di NED valide 24 ore; timeout dei nomi 5 s / 15 s (decisioni del proprietario del 2026-10-29); se tutti i servizi sono giù `NET_TIMEOUT` suggerisce le coordinate. Nessuna decisione aperta nuova. Test di rete non eseguiti nel commit (`--no-network`). Stato di `10` invariato (`approvato`); riepilogo invariato: approvato 25, bozza 5, non esiste 13, totale 43.
Prima: 2026-10-25 — **sprint 60a, codice e costruzione (FASE: CODICE – SPRINT 60a):** `60-distribuzione-dmg.md` **approvato** dal proprietario; `scripts/build_app.py` costruisce `dist/AstroTwo.app` da `uv.lock` (Python 3.12.15 di python-build-standalone, test in `build/env`, PyInstaller, Qt copiato dalla ruota — D60-3 (b) —, firma ad hoc, controlli V1–V9); finestra Licenze, `app_bundle.py`, `THIRD_PARTY_LICENSES` con Python, Qt e PyInstaller; versione 0.1.0b1 / 0.1.0-beta.1. Costruzione da albero pulito: 943 test passati, V1–V9 ok, **248,1 MB**, prima vista in **2,59 s a freddo / 1,96 s a caldo**; aperta senza `.venv` né `uv` carica il cielo (12 tile DSS2), Portachiavi ok dall'app; D60-1 e D60-3 decise, nuova **D60-4** (macOS minimo 26.0 per la ruota di PySide6 6.12.0); 17 decisioni aperte. Riepilogo: approvato 25, bozza 5, non esiste 13, totale 43. Prima: 2026-10-25 — **sprint 60a, specifica (decisioni del proprietario del 2026-10-25):** creato `60-distribuzione-dmg.md` (`bozza`, parte A: costruzione di `AstroTwo.app` completa; parte B `.dmg` per il 60b da completare) — A2 decisa (**PyInstaller**, dopo il confronto con Briefcase), A6 decisa per la prima beta (**firma ad hoc, nessuna notarizzazione**; Developer ID rinviata, `A6-b`), Python dell'app CPython 3.12.15 di python-build-standalone gestito da uv (macOS minimo letto dai binari, 14.4 oggi), versione `0.1.0b1` / `0.1.0-beta.1` con build 1, icona fornita dal proprietario; D41-10 confermata (2 000 simboli, 5 000 righe); nuova D60-1 (sorgente di AstroTwo per la GPL-3.0, blocca il 60b); 17 decisioni aperte (Gruppo 2 vuoto). In attesa dell'approvazione del `60` prima del codice. Riepilogo: approvato 24, bozza 6, non esiste 13, totale 43. Prima: 2026-10-25 — **sprint 9b (decisioni del proprietario del 2026-10-25):** D41-9 (b) — con un'immagine come base un centro fuori dalla sua proiezione dà `VIEW_CENTER_OUTSIDE_IMAGE` del `05` (per "Vai a" con una coppia di coordinate, sotto-voce `typed` con il frame di lettura) e il campo "Vai a" dice il frame («(ICRS)», «(Galactic)»); D41-10 (d) — nota `CATALOG_DENSE` sopra 2 000 simboli disegnati e 5 000 righe di default nella finestra Catalog in view (valori scelte minori da confermare); D13-22 (a) — per le posizioni conta solo la prima parola dell'UCD (UCD1+), anche in `TAP_SCHEMA`; 17 decisioni aperte. `05`, `13`, `40`, `41` modificati nel registro, stato `approvato` invariato. Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-25 — **sprint 9 (correzioni dopo la prova completa del proprietario, 2026-10-25):** regola di sistema **R10** del `35` (posizioni di pianeti, Luna e Sole non disponibili nella v1: l'IA lo dice e non propone azioni impossibili; `SYSTEM_RULES` versione 2); nota `CATALOG_EPOCH_PROPAGATED` nel pannello Messaggi dopo `catalog.set_columns` con il moto proprio (posizioni propagate all'epoca dell'immagine); scheda della sorgente tutta nella lingua dell'interfaccia (`DisplayPositions.epoch_origin` del 13, `position_reason_code` del `05`, voci `DISPLAY_EPOCH_SOURCE` e `SOURCE_NO_POSITION`; `EXPORT_FAILED` `offscreen`) con un test che scandisce le stringhe dell'interfaccia; corretto il 13: una seconda conferma uguale delle colonne perdeva l'epoca del COOSYS (D41-6); **B3** riprodotto ("Vai a" legge le coordinate nel frame mostrato, con il galattico il punto è a 119° dalla `TAN` dell'immagine base; il ricentramento vale solo senza immagine): aperta **D41-9**; aperte **D41-10** (campi larghi con migliaia di simboli, E5) e **D13-22** (colonne di moto proprio prese come posizioni); registrata **D32-3** (risultati più leggeri verso l'IA, rinviata a dopo la v1); 20 decisioni aperte. Test di rete non eseguiti (`--no-network`). `05`, `13`, `32`, `35`, `41` modificati nel registro, stato `approvato` invariato. Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-25 — **sprint 8f (rifiniture, 2026-10-25):** parametro di contesto riservato `layer_context` (`40` §3.7.1) con id, nome e tipo del livello: i messaggi di disegno di cataloghi e MOC e gli avvisi `CATALOG_EPOCH_*` dicono a quale livello si riferiscono («Catalog layer L2 «Gaia DR3»: …»; nome = testo esterno, `<layer_name>` verso l'IA); SkyCoord inutilizzato tolto da `test_messages_catalogs.py`; **test di rete**: 20 passati, 2 falliti — `test_t17_ut1_update_from_iers_network` (`datacenter.iers.org` risponde HTTP 400 «Request Rejected» a ogni percorso, radice compresa, anche da un'altra rete e con intestazioni da browser: non è URL, intestazioni né test; il mirror USNO `maia.usno.navy.mil` risponde 200; ripiego sul mirror USNO deciso dal proprietario il 2026-10-25 e implementato in `update_iers_table` (`18`), dopo il quale il test di rete passa se il mirror risponde) e `test_t7_epntap_real_service` (host `obspm.fr` non raggiungibile: connessione); prima, **sprint 8e della v1 (ultimo della traduzione dei messaggi, D40-3 chiusa):** convertiti a codice + `params` il `04` (cache), il `05` (comandi e sessione), i moduli IA `30`–`35` e i messaggi scritti direttamente da `40`, `41`, `42` e `44`, con la tabella di codici, ragioni e parametri scritta prima del codice in §10.1 di ogni `.md` (`CacheError`/`CacheWarning`, `CommandError`/`ResultMessage`, `KeychainError`, `ProviderError`/`ProviderAdapterError`/`ProviderNotice`/`ProfileError`, `ToolRegistryError`, `VerificationIssue`, `AssistantError`/`Availability`/`Note`, `ValueProblem` per le impostazioni); voci en/it del catalogo (circa 150 nuove: `COMMAND_PARAMETER_INVALID` con 40 ragioni, `SESSION_*` con messaggi annidati, `AI_*`, `KEYCHAIN_*`, `TOOL_*`, `PREFERENCE_*`, `UI_*`, `GL_UNAVAILABLE`, `EXPORT_*`, `CACHE_*`, sotto-voci aggiunte a `WCS_INVALID`, `WCS_MISSING`, `NO_WCS`, `COMMAND_CANCELLED`, `VIEW_UNDEFINED`, `OUT_OF_SKY`, `AI_NO_TOOLS`); codici nuovi non previsti dalle tabelle di §10 (`AI_PROFILE_INVALID`, `AI_RETRY`, `SESSION_SAVE_FAILED`, `PREFERENCE_VALUE_INVALID`, `UI_COMMAND_FAILED`, `MODULE_NOTE`, `SESSION_FINGERPRINT_CHANGE`, `SESSION_STATE_DIFFERENCE`, `KEYCHAIN_OPERATION`); il motivo per cui mancano le coordinate in `PixelGridGeometry.problem` è ora un `ResultMessage`; il pannello del `44` mostra motivo di indisponibilità, note, errori e avvisi dal catalogo (frase italiana aggiornata in `astrotwo_it.ts`/`.qm`). **Controllo finale:** `test_t18_every_code_used_anywhere_in_the_package_has_an_entry` scorre tutto `src/astrotwo` e fallisce per un codice o una ragione senza voce; i messaggi creati nei test sono controllati contro il catalogo (`tests/conftest.py`). Nessun comportamento scientifico cambia. Test di rete non eseguiti nel commit (`--no-network`), eseguiti una volta alla fine (esito in chat). Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-24 — **sprint 8d della v1, modulo 18 (8d completo): **Modulo 18 (calcolatrici) convertito** a codice + `params` (`CalculatorError(code, message, params=...)` con `relayed`; il modulo non ha avvisi con codice); `18` §10 con la tabella scritta prima del codice; voci en/it con sotto-voci aggiunte a `UNIT_UNKNOWN`, `UNIT_INCOMPATIBLE`, `NET_TIMEOUT`, `OPERATION_UNSUPPORTED`, `EPOCH_REQUIRED` e codici nuovi (`CALC_*`, `TIME_*`, `IERS_*`, `UNIT_*`, `PIXEL_*`); errori di 10, 11, 13, 14 e 17 rilanciati con i loro `params`; restano `05`, `30`–`35` e i messaggi dell'interfaccia (sprint 8e).** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-24 — **sprint 8d della v1, modulo 17: **Modulo 17 (misure) convertito** a codice + `params` (`MeasuresError(code, message, params=...)` con `relayed`, avvisi `ModuleWarning` in `MeasureReport.warnings`); `17` §10 con la tabella scritta prima del codice; voci en/it con sotto-voci aggiunte a `FRAME_UNKNOWN`, `MEMORY_LIMIT_EXCEEDED`, `OPERATION_UNSUPPORTED`, `NO_COORD_COLUMNS`, `EPOCH_REQUIRED`, `BODY_UNKNOWN`, `BODY_MISMATCH`, `NONFINITE_PIXELS` e codici nuovi (`PA_UNDEFINED`, `OFFSET_INVALID`, `POINT_OUT_OF_IMAGE`, `NO_WCS`, `PROFILE_STEP_INVALID`, `SHAPE_INVALID`, `DISTANCE_PRECISION_NOT_REACHED`, `AREA_PRECISION_NOT_REACHED`, `SELECTION_NOT_TWO_SOURCES`); errori del 10, 11 e 13 rilanciati con i loro `params`, `EPOCH_INVALID` del 13 incorporato come messaggio annidato; restano 18, `05`, `30`–`35`.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-24 — **sprint 8d della v1, modulo 15: **Modulo 15 (incrocio) convertito** a codice + `params` (`CrossmatchError(code, message, params=...)` con `relayed`, avvisi `ModuleWarning`); `15` §10 con la tabella scritta prima del codice; voci en/it con sotto-voci aggiunte a `TABLE_TOO_LARGE`, `BODY_UNKNOWN`, `BODY_MISMATCH`, `BODY_FORCED`, `MAX_SEP_INVALID`, `NO_COORD_COLUMNS`, `FRAME_UNKNOWN`, `SERVICE_ERROR` e codici nuovi (`KEY_COLUMN_INVALID`, `ERROR_ELLIPSE_INVALID`, avvisi dell'incrocio); errori del 10 e del 14 rilanciati con i loro `params`; restano 17, 18, `05`, `30`–`35`.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-24 — **sprint 8d della v1, modulo 19: **Modulo 19 (dati planetari) convertito** a codice + `params` (`PlanetaryDataError(code, message, params=...)` con `relayed`, avvisi `ModuleWarning`); `19` §10 con la tabella scritta prima del codice; nuovi codici annidati `BODY_CAUSE` (motivo del corpo di un livello) e `PDS_DOWNLOAD` (righe di `PDS_DOWNLOADED`, tipo `messages`); voci en/it con sotto-voci aggiunte a `BODY_UNSUPPORTED`, `BODY_UNKNOWN`, `BODY_MISMATCH`, `BODY_NORMALIZED`, `COORD_OUT_OF_RANGE`, `ADQL_INVALID`; errori del 14 rilanciati con i loro `params`; restano 15, 17, 18, `05`, `30`–`35`.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-24 — **sprint 8d della v1, modulo 16: **Modulo 16 (MOC) convertito** a codice + `params` (`MocError(code, message, params=...)` con `relayed`, avvisi `ModuleWarning`, nuovo codice `BODY_FORCED`); `16` §10 con la tabella di codici, ragioni e parametri scritta prima del codice; voci en/it del catalogo (sotto-voci aggiunte a `HEALPIX_ORDER_INVALID`, `BODY_UNKNOWN`, `REGION_INVALID`, `NO_COORD_COLUMNS`, `FRAME_UNKNOWN`, `PREVIEW_NOT_MEASURABLE`, `MOCSERVER_UNAVAILABLE`, `SERVICE_ERROR`, `FROM_CACHE`); errori del 10 e del 14 rilanciati con i loro `params`; restano 19, 15, 17, 18, `05`, `30`–`35`.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-24 — **sprint 8d della v1, modulo 14: **Modulo 14 (protocolli VO) convertito** a codice + `params` (`VoProtocolsError(code, message, params=...)`, avvisi `ModuleWarning`, `AdqlCheck` con `reason` e `quote`); `14` §10 con la tabella di codici, ragioni e parametri scritta prima del codice; voci en/it del catalogo (sotto-voci aggiunte a `NET_TIMEOUT`, `SERVICE_ERROR`, `FROM_CACHE`, `BODY_UNKNOWN`, `FORMAT_DECLARED`, `TABLE_TOO_LARGE`; il suggerimento dell'asincrona è una sotto-voce a parte); restano 16, 19, 15, 17, 18, `05`, `30`–`35`.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-24 — **sprint 8c-bis (codice): D40-7 decisa (messaggi annidati), modulo 13 con codice + `params` (`13` §10 con la tabella, `40` §3.7.1, `32`, `10`, `11`, `12` aggiornati); 16 decisioni aperte.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-24 — **sprint 8c (codice): modulo 12 con codice + `params` (`12` §10 con la tabella dei parametri, voci del catalogo, test), aperta D40-7; 17 decisioni aperte.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-24 — **sprint 8b (codice): catalogo dei messaggi `src/astrotwo/messages_catalog.py`, moduli 10 e 11 con codice + `params` (§10 aggiornate), `40` §3.7.1 con D40-5 e D40-6 decise; 16 decisioni aperte.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-24 — **sprint 8, solo specifiche (D40-3 decisa): `40` (nuove §3.7.1 e §3.7.2), `05`, `32`, `41`, `44` modificati, stato `approvato` invariato; aperte D40-5, D41-7, D41-8; 17 decisioni aperte; nessun codice.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-24 — **parte 4, sprint 4h (ultimo del 41: PNG della vista con crediti, cambio di base in un passo, test `perf`; `ui/export_view.py`): `05` e `41` modificati, stato `approvato` invariato; 15 decisioni aperte. Test 831 di default.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-23 — **parte 4, sprint 4g (distanza e puntatore Simbad del 41: `measure.distance` esteso con la forma cielo, `ui/sky_tools.py`, opzioni sul cielo, traduzioni; ruff come strumento di sviluppo): `05`, `32`, `40`, `41` modificati nel registro, stato `approvato` invariato; 15 decisioni aperte. Test 822 di default.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-23 — **parte 7, sprint 7c (decisioni e stabilità dei test): decise D32-1 (identificativi del gruppo fisso nella descrizione di `catalog`, `CATALOG_UNKNOWN` con le tabelle che cominciano con l'identificativo) e D13-21 (colonne candidate nel messaggio di `NO_COORD_COLUMNS`); nuova D32-2 (comando di ricerca nell'elenco dei cataloghi) rinviata a dopo la v1; scelte minori dello sprint 7b del 44 confermate; test instabili del 42 e del 41 resi deterministici. `05`, `13`, `32`, `44` modificati nel registro, stato `approvato` invariato; 15 decisioni aperte. Test 810 di default.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-23 — **parte 7, sprint 7b (numeri della risposta evidenziati secondo lo stato del 34, latenza, prove di Aggiorna, "Prova il modello" ed errori; prova reale del proprietario: identificativo sbagliato → ora `CATALOG_UNKNOWN` nel 13, `valid_tools` nel 32; scelte minori dello sprint 7a confermate; aperte D32-1 e D13-21): `13`, `32`, `44` modificati nel registro, stato `approvato` invariato; 16 decisioni aperte. Test 808 di default.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-22 — **parte 7, sprint 7a (pannello dell'assistente del 44: `ui/ai_panel.py` nell'area a destra, schede dei comandi e di conferma, consenso, impostazioni, "Cosa è stato inviato"; decisioni sullo sprint 6c: 12 scelte minori del 35 confermate, ultima richiesta dopo il limite con `tool_choice = none`): `30`, `35`, `40`, `44` modificati nel registro, stato `approvato` invariato; 14 decisioni aperte. Test 799 di default.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-22 — **parte 6, sprint 6c (assistente del 35: `ai/chat_assistant.py`, collegato alla coda del 40; decisioni sullo sprint 6b: 34 solo arrotondamento, scelte del 34 e del 32 confermate): `35`, `40`, `32`, `34` modificati nel registro, stato `approvato` invariato; 14 decisioni aperte. Test 780 di default.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-22 — **parte 6, sprint 6b (verifica dei numeri del 34: `ai/result_verification.py`; T5 corretto, fonte dei testi esterni una volta in testa in `catalog.rows` del 32): `32` e `34` modificati nel registro, stato `approvato` invariato; 14 decisioni aperte. Test 759 di default.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-22 — **parte 6, sprint 6a (registro degli strumenti per l'IA del 32: `ai/tool_registry.py`, testi esterni con due elenchi chiusi per percorso; scelte minori dello sprint 5b del 42 confermate): `32` e `42` modificati nel registro, stato `approvato` invariato; 14 decisioni aperte. Test 744 di default.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-22 — **parte 5, sprint 5b (dialoghi delle colonne di posizione e di moto proprio del 42, T7; scelte di 5a confermate; dati di test di Gaia sostituiti da dati sintetici): `42` modificato nel registro, stato `approvato` invariato; 14 decisioni aperte. Test 730 di default.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-21 — **parte 5, sprint 5a (pannello Tabella del 42: schede, ordinamento, selezione sincronizzata, record; filtro fuori dalla v1; testo di `PLANETARY_DATA_DISABLED`; `record_view` con colonne array): `13`, `19`, `40`, `42` modificati nel registro, stato `approvato` invariato; 14 decisioni aperte. Test 726 di default.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-21 — **parte 4, sprint 4f (MOC sul cielo, pannello dei livelli, sfondo HiPS sotto l'immagine, finestra della forzatura per i corpi diversi; D41-6 decisa): `05`, `13`, `16`, `19`, `41` modificati nel registro, stato `approvato` invariato; 14 decisioni aperte. Test 718 di default.** Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43. Prima: 2026-10-21 — **parte 4, sprint 4e (cataloghi sul cielo, clic e scheda della sorgente, epoca in ISO 8601 nella barra; D41-5 rinviata, nuova D41-6): `05`, `41` aggiornati, stato `approvato` invariato; 15 decisioni aperte.** Prima: 2026-10-20 — **parte 4, sprint 4d (immagine FITS locale come base della vista, griglia di pixel senza WCS valido; `view.set_overlays` nell'elenco del 32; nuova D41-5): `05`, `32` e `41` modificati nel registro, restano `approvato`**; Aperte 14. Test 690 di default. Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43; Prima: 2026-10-20 — **parte 4, sprint 4c (griglia, nord e barra di scala; nuovo comando `view.set_overlays`): `05`, `40` e `41` modificati nel registro, restano `approvato`**; Aperte 13. Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43; Prima: 2026-10-20 — **parte 4b-fix2: barra di stato a due campi, valore con ordine e risoluzione mai tagliato; `41` modificato nel registro, resta `approvato`**; Aperte 13. Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43; Prima: 2026-10-19 — **parte 4b-fix: "Vai a" M31 corretto (base `TAN` ricreata nel 05), ordine e risoluzione del valore del pixel, `pytest-timeout`; `05` e `41` modificati nel registro, restano `approvato`**; Aperte 13. Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43; Prima: 2026-10-18 — **parte 4, sprint 4b del 41 (tile FITS a colori, coordinate e valore sotto il mouse): `05` e `41` modificati nel registro (decisioni del proprietario del 2026-10-18 su limiti di colore e ordine del valore), restano `approvato`**; Aperte 13. Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43; Prima: 2026-10-17 — **licenza del progetto: A11 decisa (GPL-3.0-or-later, Guido Ratti), `LICENSE`/`NOTICE`/`CONTRIBUTING.md` nella radice, 01 aggiornato (§6.1), nessun file cambia stato**; Aperte 13 (Gruppo 1 = 0, Gruppo 2 = 2). Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43; Prima: **parte 4a-fix2: rotella del mouse corretta (NoScrollPhase = zoom, ignora pixelDelta; 1/6 di scatto per evento), nessun file cambia stato**; Prima: **parte 4a-fix2: log diagnostico degli ingressi del cielo (`ASTROTWO_DEBUG_INPUT=1`), nessun file cambia stato**; Prima: **parte 4a-fix: zoom con rotella/pizzico, pulsanti + e −, ⌘+/⌘−, "Vai a" con zoom a ~1° (41/40 aggiornati, nessun file cambia stato)**; Prima: **parte 4, sprint 4a: prima fetta del 41** (sfondo HiPS, zoom e spostamento come comandi, vista iniziale a cielo intero, scritta del survey); **D40-4 decisa (⌃⌘N)**; `field_of_view` nel risultato dei comandi di vista del 05. Aperte 14 (Gruppo 1 = 0). Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43.
Prima: 2026-10-17 — **parte 3b: correzioni dell'aspetto del 40** (foglio di stile dai mockup, icone Lucide con licenza verificata, intestazioni dei pannelli, stati vuoti, Night mode anche nella barra); **aperta D40-4** (scorciatoia della modalità notte, Gruppo 3). Aperte 15 (Gruppo 1 = 0). Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43.
Prima: **codice del 40 scritto** (parte 3 della v1: finestra principale, `uv run astrotwo`); D05-2 precisata (impronta sul contenuto restituito dal modulo) e scelte minori del 05 su `time` e `window` confermate; VizieR TAP invariato (503 temporaneo del CDS). Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43.
Prima: **test T8 del 31 corretto** (HOME temporanea dei test: macOS non trovava il Portachiavi di login); prima: **codice di 31 e 30 scritto** (parte 2 della v1, profili predefiniti); prima: **codice del 05 scritto** (parte 1 della v1, 39 comandi; scelte minori da confermare nel 05 §13). Prima: **D05-4 decisa** (tipo `record` nel 05, parametri dei `calc.*` nel 18,
adattatore scritto); `httpx2` accettato (01, 30); profili predefiniti dei provider IA (30, 31, 44). Aperte 14 (Gruppo 1 = 0).
Riepilogo invariato: approvato 24, bozza 5, non esiste 14, totale 43.
Prima di questo aggiornamento: 2026-10-16 — **D04 (cache da più thread) decisa e scritta; verifiche prima del codice della
v1; livello 1 allineato (10, 11, 12)**; adattatore del 18 fermo sulla nuova D05-4 (Gruppo 1). Aperte 15. Riepilogo
invariato: approvato 24, bozza 5, non esiste 14, totale 43.
Prima di questo aggiornamento: 2026-10-16 — **approvati dal proprietario 05, 30, 31, 32, 34, 35, 40, 41, 42, 44** (scelte
minori confermate, servizio del Portachiavi `dev.pages.astrotwo.ai`, identificativo `dev.pages.astrotwo` nel 01);
**"FASE: CODICE – interfaccia v1" dichiarata**. Riepilogo: approvato 24, bozza 5, non esiste 14, totale 43.
Prima di questo aggiornamento: 2026-10-16 — **specifiche dell'IA nella v1** (proposta della fase 1 sull'IA approvata dal
proprietario il 2026-10-16; nessun codice applicativo): creati in `bozza` `30`, `31`, `32`, `34`, `35`, `44`; modificati
05, 40, 41, 42 e gli approvati 01, 02, 03, 10 (restano `approvato`) e `CLAUDE.md`; nuovo mockup
`mockup/finestra-principale-ia.html`; regola dei commit con HTTP 429/502/503/504 come connessione (02 §8). Nessuna
nuova decisione aperta; aperte 14. Riepilogo: approvato 14, bozza 15, non esiste 14, totale 43.
Prima di questo aggiornamento: 2026-10-15 — **decisioni del proprietario sulle specifiche dell'interfaccia**: decise D05-1,
D05-2, D40-1, D41-1…D41-4 (05, 40, 41, 42 senza decisioni dei Gruppi 1 e 2 aperte); nuova D40-3; `format_coordinates`
nel 10 e `suggest_display_limits` nell'11 (restano `approvato`); linee guida visive nel 40; mockup in
`mdfiles/mockup/` (due pagine HTML statiche, non contate tra i file di specifica). Aperte 14. Riepilogo invariato:
approvato 14, bozza 9, non esiste 20, totale 43.
Prima di questo aggiornamento: 2026-10-15 — **specifiche della prima versione dell'interfaccia** (proposta della fase 1
approvata dal proprietario il 2026-10-15): nuovo file generale **`05-comandi-sessione.md`** (AM1 accettata, livello 1)
e **`40`, `41`, `42`** scritti in `bozza`; decise A9, D10-9, D11-8 e il raggio del puntatore Simbad; modificati i file
approvati 01, 02, 03, 10, 11, 12, 13, 17, 18 (restano `approvato`) e `CLAUDE.md` (formula "FASE: CODICE –
interfaccia v1"). Nessun codice. Aperte 20 (Gruppo 2 = 9, Gruppo 3 = 11). Riepilogo: approvato 14, bozza 9, non
esiste 20, totale 43.
Prima di questo aggiornamento: 2026-10-14 — **D16-8 decisa e applicata** (MOC da immagine: blocchi più angoli di
contorno; `moc_from_image` sulla DSS da 10,3 a 0,2 s) e **D14-13 aperta** (reindirizzamento http → https
dell'ESO); 16 e 14 modificati nel registro e restano `approvato`. Test 494 di default. Aperte 14. Riepilogo
invariato: approvato 14, bozza 5, non esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-14 — **`display_positions` nel 13** (D10-2 in un passo; T34) usata dalla demo
delle Pleiadi; **D16-8 aperta** (MOC da immagine con i blocchi: la regola decisa perde celle sul bordo, regola e
codice non applicati); 13 e 16 modificati nel registro e restano `approvato`. Test 492 di default. Aperte 14.
Riepilogo invariato: approvato 14, bozza 5, non esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-13 — **demo delle Pleiadi** (`examples/`, primo test con dati veri); difetto
del 16 trovato e corretto (testo di `filter_by_moc`), 16 modificato nel registro e resta `approvato`. Riepilogo
invariato: approvato 14, bozza 5, non esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-13 — **livello 1 chiuso** (decisioni del proprietario del 2026-10-13): D17-9
decisa e scritta (`distance_to` per ellisse, freccia, tracciato aperto; testo escluso), D19-9 decisa e scritta
(PDS4 da URL), D19-8 rimandata (PDS3 non ancora supportato); scelte minori di 18 e 19 confermate; 04 con 18 e
19 tra gli utenti della cache; testo di licenza di `pims` trovato e aggiunto a `THIRD_PARTY_LICENSES`; 04, 17, 19
modificati e restano `approvato`. Test 491 di default. Aperte 13. Riepilogo invariato: approvato 14, bozza 5,
non esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-13 — **livello 1 scritto per intero (04, 10–19)**: D17-8 e D18-7
decise e scritte; `THIRD_PARTY_LICENSES` creato (01 §6); `read_raw_pixel` nell'11; UT1 con le tabelle IERS
incluse; **modulo 19 scritto in P0–P4** (`planetary_data.py`, tabella dei nomi D12-6 anche nel 12); nuove aperte
D17-9, D19-8, D19-9 (Gruppo 3); 01, 11, 12, 17, 18, 19 modificati e restano `approvato`. Test 485 di default,
505 con la rete. Aperte 15. Riepilogo invariato: approvato 14, bozza 5, non esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-12 — **modulo 17 scritto in P1, P2, P4** (`measures.py`), **P3 (forme e
tag) ferma su D17-7** (nuova, Gruppo 3: geometria sferica, proposta `spherical-geometry`); decise D12-6,
D12-7, D12-8, D17-5; H10 SkyView rinviato con il motivo; codifica del MocServer scritta in 14 e 16; A10
HiPS nella riga di `01`; scelte minori di 12 e 16 confermate; 01, 12, 14, 16, 17 modificati e restano
`approvato`. Test 427 di default, 444 con la rete. Aperte 15. Prossimo: modulo 18 (proposta in attesa del
proprietario). Riepilogo invariato: approvato 14, bozza 5, non esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-12 — **modulo 12 scritto (P1–P5)** tranne i pezzi fermi H10 SkyView
(URL SIA non documentato da NASA), D12-6, D12-7, D12-8 (nuove, Gruppo 3); **D16-6, D16-7 decise**,
corpo misto e MOC planetari in FITS nel 16; A10 decisa per gli HiPS; 14 §12 rimanda a `02` §8; 12, 14,
16 modificati e restano `approvato`. Test 405 di default, 422 con la rete. Aperte 18. Prossimo: modulo
17 (proposta in attesa del proprietario). Riepilogo invariato: approvato 14, bozza 5, non esiste 23,
totale 42.
Prima di questo aggiornamento: 2026-10-11 — **regola dei commit in `02` §8 e modulo 16 scritto (P1–P5)**
tranne i pezzi fermi D16-6 (versione 2.1 del formato MOC) e D16-7 (complemento degli ST-MOC);
D13-20, D15-8, D15-9 decise; 02, 13, 15, 16 modificati e restano `approvato`. Test 359 di default,
373 con la rete. Aperte 18. Prossimo: modulo 12 (proposta in attesa del proprietario).
Riepilogo invariato: approvato 14, bozza 5, non esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-11 — **modulo 15 scritto (P1–P5)** tranne i pezzi fermi D15-8 e
D15-9; D13-19 (regione di `load_catalog`) e D15-6 decise; ECSV con il sistema delle posizioni,
ordine naturale dell'albero, ripetizioni dei test di rete solo per connessione/timeout; 13, 14,
15 modificati e restano `approvato`. Nuove aperte D13-20, D15-8, D15-9. Test 325 di default,
337 con la rete. Aperte 19. Prossimo: modulo 16 (proposta in attesa del proprietario).
Riepilogo invariato: approvato 14, bozza 5, non esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-11 — **pezzi fermi di 13 e 14 chiusi** (decisioni del
proprietario D14-10, D14-11, D14-12, D13-17, D13-18; 11, 13, 14 modificati e restano `approvato`):
ECSV, calibrazione della lista SIA nell'11, magnitudini SIMBAD, `LINK` ASTRORES, albero delle
collezioni; registro VO di default in HTTPS; `load_catalog` senza regione con `allow_partial`.
Nuove aperte D13-19 e D13-14c (Gruppo 3). Test 299 di default, 308 con la rete. Aperte 18.
Prossimo: modulo 15 (proposta di divisione in attesa del proprietario). Riepilogo invariato:
approvato 14, bozza 5, non esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-10 — **modulo 14 scritto (P1–P7) e P6 del 13**, tranne i
pezzi fermi su D14-10, D14-11, D14-12, D13-17, D13-18 (nuove, Gruppo 3); D14-5 decisa; riga
H23 di `03` annotata (IDHA). Test 293 di default, 301 con la rete. Aperte 21. Riepilogo
invariato: approvato 14, bozza 5, non esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-10 — **modulo 13 completo fino a P5** (P6 dopo il 14);
D13-14b, D13-15, D13-16 decise. Test 253 di default, 257 con la rete. Aperte 17.
Prossimo: modulo 14. Riepilogo invariato: approvato 14, bozza 5, non esiste 23,
totale 42.
Prima di questo aggiornamento: 2026-10-10 — **modulo 13: P1–P3 scritte, P4 e P5 quasi
complete** (mancano `calculated_column`, D13-15, e `time_filter`, D13-16); P6 dopo il
14; nel 10 `proper_motion_only` e `parse_sexagesimal`; D13-10…D13-14 decise, nuove
D13-14b, D13-15, D13-16. Test 247 di default, 251 con la rete. Aperte 20. Riepilogo
invariato: approvato 14, bozza 5, non esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-10 — D11-11 (limite delle operazioni 4 GB, display a
blocchi in `float32`); strumenti IA nel 32 (`01` §7); regola d'oro n. 8 anche in 10 e
17, validazione ≠ copia in `CLAUDE.md`; **modulo 13: specifica aggiornata, P1 scritta**,
P2 ferma su D13-14. Test 213 di default, 216 con la rete. Aperte 22. Riepilogo
invariato: approvato 14, bozza 5, non esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-10 — decisioni del proprietario applicate a 11, 12,
13, 14, 15, 18, 19 (restano `approvato`): nell'11 avviso `HHH_WCS_DIFFERS`, tetto di
memoria A10 (`MEMORY_LIMIT_EXCEEDED`), §11 nel 32; regola d'oro n. 8 (Hipsgen tolto,
grammatica di `search` nostra, server VO nostri, raggio del cross-match obbligatorio,
unità solo FITS/VOUnit, motivazioni nostre). Test 200 di default, 203 con la rete.
Prossimo modulo: 13. Aperte 19. Riepilogo invariato: approvato 14, bozza 5, non
esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-10 — **modulo 11 completo** (7 parti, un commit per
parte; test 197 di default, 200 con la rete); `04`, 10 e 11 completi. Aperte 19.
Riepilogo invariato: approvato 14, bozza 5, non esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-10 — regola d'oro n. 8 (AstroTwo scritto da zero);
decisioni sull'11 (divisione in 7 parti); nuova A11 (licenza). Aperte 19 (Gruppo
1 = 0, Gruppo 2 = 4, Gruppo 3 = 15). Riepilogo invariato: approvato 14, bozza 5,
non esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-09 — **codice della cache comune (`04`) e di
`resolve_name` (modulo 10) scritto**; precisazioni di `04` (limite sui dati, 5 × 10⁹
byte) e del `10` (prima la cache). Test: 103 superati di default, 106 con la rete.
Aperte 18. Riepilogo invariato: approvato 14, bozza 5, non esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-09 — nomi dei file Python in inglese (tabella in
`02` §3); nuova D11-8. Aperte 18 (Gruppo 1 = 0, Gruppo 2 = 3, Gruppo 3 = 15).
Riepilogo invariato: approvato 14, bozza 5, non esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-09 — **`04-cache.md` approvato** (CA1–CA4 decise);
12, 13, 14, 16 (e 11) collegati alla cache comune, senza cache proprie (restano
approvati); D11-7 decisa; nel 10 nuova `choose_grid_spacing` e conferme delle
interpretazioni; codice: `choose_grid_spacing` (modulo 10) e `star_centroid`
(modulo 11). Aperte 17 (Gruppo 1 = 0, Gruppo 2 = 3, Gruppo 3 = 14). Riepilogo:
approvato 14, bozza 5, non esiste 23, totale 42.
Prima di questo aggiornamento: 2026-10-09 — decise D10-7 e D10-8; **AM1 accettata: creato
`04-cache.md`** (bozza); applicate le decisioni in 10, 11, 17, 18 (restano
approvati); **modulo 10 scritto e testato** (60 superati, 1 saltato, 2 di rete
superati); vincolo LGPL-3 di WCSLIB per il 60. Aperte 22 (Gruppo 1 = 0,
Gruppo 2 = 7, Gruppo 3 = 15). Riepilogo: approvato 13, bozza 6, non esiste 23,
totale 42.
Prima di questo aggiornamento: 2026-10-09 — **FASE: CODICE – livello 1** dichiarata dal
proprietario: creata la base del progetto (`pyproject.toml`, `src/astrotwo/`,
`tests/`); verifiche del modulo 10 eseguite, aperte nel `10` le nuove D10-7
(calibrazione per associazione di stelle) e D10-8 (parti senza interfaccia in
§7), Gruppo 3. Aperte 18 (Gruppo 1 = 0, Gruppo 2 = 3, Gruppo 3 = 15).
Riepilogo invariato: approvato 13, bozza 5, non esiste 23, totale 41.
Prima di questo aggiornamento: 2026-10-09 — **livello 1 interamente approvato** (01, 02,
03, 10–19): decise D11-6, D13-7, D14-7, D14-8, D15-5 e il framework `pytest`;
approvati 11, 13, 14, 15. Aperte 16 (Gruppo 1 = 0, Gruppo 2 = 3, Gruppo 3 =
13). Riepilogo: approvato 13, bozza 5, non esiste 23, totale 41.
Prima di questo aggiornamento: 2026-10-09 — **approvati 01, 02, 03, 10, 12, 16, 17, 18,
19**; moduli 11–17 completati con gli esiti di AP5 e 10 con H25; **11, 13, 14,
15 in bozza** per le nuove decisioni del Gruppo 2 D11-6, D13-7, D14-7, D14-8,
D15-5 (più D13-8 nel Gruppo 3). Aperte 20 (Gruppo 1 = 0, Gruppo 2 = 8, Gruppo
3 = 12). Riepilogo: approvato 9, bozza 9, non esiste 23, totale 41.
Prima di questo aggiornamento: 2026-10-09 — **checklist del livello 1 applicata:** 30
decisioni del Gruppo 2 chiuse nei file di origine; A2/A6/A9 con orientamento,
bloccanti solo per `60`/`40`; D19-3 esteso al `15`; nuove A10 e D10-6 (Gruppo
3); `CLAUDE.md` con la fase codice per livello. Aperte 14 (Gruppo 1 = 0,
Gruppo 2 = 3, Gruppo 3 = 11). Approvazione di 01, 02, 03 e 10–19 **non
eseguita** (moduli 11–17 da completare con gli esiti di AP5). Stati
invariati: bozza 18, non esiste 23, totale 41.
Prima di questo aggiornamento: 2026-10-09 — applicate le decisioni del proprietario del
2026-10-08: D19-3 (campo `body` obbligatorio in `12`, `13`, `14`, `16`), D19-2
(PDS nel 19, PDS4 obbligatorio; resta D19-2b), D19-4 (errore di default,
forzabile con opzione esplicita), DC7 confermata con la funzione
`convert_pixel_convention` nel `10`; `CLAUDE.md` aggiornato. Aperte 42 (Gruppo
1 = 0, Gruppo 2 = 33, Gruppo 3 = 9). Stati invariati: bozza 18, non esiste 23,
totale 41.
Prima di questo aggiornamento: 2026-10-08 — **scritti `18-core-calcolatrici.md` e
`19-core-dati-planetari.md`** (stato `bozza`): nucleo 10–19 tutto in bozza;
nuove decisioni aperte D18-1…D18-6 e D19-1…D19-7 (aperte 44: Gruppo 1 = 2,
Gruppo 2 = 33, Gruppo 3 = 9); "Usato da" aggiornato nei moduli 10–14, 16, 17.
Riepilogo: bozza 18, non esiste 23, totale 41.
Prima di questo aggiornamento: 2026-10-08 — **decisioni del proprietario sugli esiti
di AP5:** AM1 per H21 accettata → registrato `19-core-dati-planetari.md`
(livello 1, `non esiste`); `01` §8 obiettivo minimo di prestazioni (1 milione
di sorgenti con 1 GB di RAM); `10` D10-4 precisata (8 proiezioni del manuale);
`02` nuova DC7 (convenzione dei pixel); `03` H17 (SED nel 20), H19 (API Python
nel 24 + SAMP nel 14), H21 (→ 19), H25 (→ DC7). Aperte 31 (Gruppo 1 = 0,
Gruppo 2 = 24, Gruppo 3 = 7). Riepilogo: bozza 16, non esiste 25, totale 41.
Prima di questo aggiornamento: 2026-10-08 — **lettura AP5 completata** (sezioni
5.9–8 del manuale di Aladin, ed. giugno 2022) e integrata in
`03-parita-aladin.md`: note su 20 righe, correzioni D12/E3/F4, nuove righe
H20–H27 (86 righe in tutto); **nuova proposta AM1: H21, dati planetari**
(nessun file creato); aperte 32 (Gruppo 1 = 1, Gruppo 2 = 24, Gruppo 3 = 7).
Stati invariati: bozza 16, non esiste 24, totale 40.
Prima di questo aggiornamento: 2026-10-08 — numeri di sezione del manuale di
Aladin riportati all'ed. giugno 2022 in `03-parita-aladin.md` e
`panoramica.md` (A13 5.19, D12 6.6, H17 5.10, H19 7.4; H18 con fonte ed.
febbraio 2021, sezione assente nel 2022); AP5 = "AP5 decisa; lettura delle
sezioni 5.9–8 (ed. giugno 2022) ancora da fare"; **AP3 decisa** (Aladin Lite
escluso dalla parità); smistamento dei gruppi confermato; aperte 31 (Gruppo 2
= 24, Gruppo 3 = 7). Stati invariati: bozza 16, non esiste 24, totale 40.
Prima di questo aggiornamento: 2026-10-08 — **decisioni del proprietario sui punti
aperti della manutenzione** (nessun file nuovo, stati invariati): **AP6 decisa**
(edizione di riferimento del manuale di Aladin = giugno 2022, la più recente
ufficiale dopo verifica sul sito del CDS); edizione indicata accanto ai numeri
di sezione del manuale, con "numerazione da verificare" dove l'ed. giugno 2022
differisce; `decisioni-aperte.md` completato con AP1–AP4, DC1 (parte aperta),
DC3, DC4 (aperte 32: Gruppo 2 = 25, Gruppo 3 = 7); AP5 scritta ovunque come
"AP5 decisa; lettura delle sezioni 5.7.3–8 ancora da fare"; `03` T3/T4 su
10–18; D14-6 rinominata; calcolatrici nel nucleo di `panoramica.md` §3; refusi
in `panoramica.md` e `03`. Riepilogo: bozza 16, non esiste 24, totale 40.
Prima di questo aggiornamento: 2026-10-08 — **manutenzione delle specifiche**
(nessun file nuovo, stati invariati): `AGENTS.md` sostituito da `CLAUDE.md`
(file rimosso dalla radice, riferimenti aggiornati); intervalli nucleo 10–18 e
interfaccia 40–45 in `01-architettura.md` e `panoramica.md`; riferimento AP5
uniformato a 5.7.3–8; refusi in `01` e `02`; nuova decisione aperta **AP6**
(edizione di riferimento del manuale di Aladin) in `03-parita-aladin.md` e
`decisioni-aperte.md` (aperte 26). Riepilogo: bozza 16, non esiste 24,
totale 40.
Prima di questo aggiornamento: 2026-10-04 — creato `riassunto.md` (bozza): il
progetto in 5 righe (cos'è, struttura a 4 livelli, regole d'oro, stato,
prossimi passi). Riepilogo: bozza 16, non esiste 24, totale 40.
Prima di questo aggiornamento: 2026-10-04 — **esito parziale di AP5 e correzioni
alla parità** (`03-parita-aladin.md`): fonte = manuale utente Aladin Desktop
**edizione febbraio 2021**, lette **sezioni 1–5.7.2 e l'indice completo**; AP5
resta **aperta** per i dettagli delle sezioni **5.7.3–8**, l'esistenza di tutte
le funzioni è verificata dall'indice. **D12 corretta:** in Aladin l'estrazione
di sorgenti esiste (sezione 6.5) **tramite il programma esterno SExtractor** →
riga tornata nella sezione D come `verificata` (AstroTwo: estrazione **nativa**
nel modulo 20, senza programmi esterni, libreria da decidere); la sezione
"funzioni extra" è ora senza righe. Aggiunte **H17** (strumento Exam, 5.9),
**H18** (avvio tramite URL, 7.2), **H19** (interfacce VOApp/VOObserver, 7.5)
con "dettagli da leggere" e modulo proposto; note su **A13** (stampa, 5.18),
**B11** (mosaici e sequenze animate con blink), **E4** (spettri mostrati nel
modulo 21), **F4** (risoluzione della fotometria su HiPS). In
`01-architettura.md` §8 nuovo requisito non funzionale: **obiettivi di
prestazioni almeno pari ad Aladin** (righe di catalogo, dimensione di immagini
e cubi; sezione 8.3 del manuale, da leggere) da definire in
`61-strategia-test.md`. Voce di indice di
`24-analisi-pipeline-riproducibili.md`: in Aladin la cronologia dei comandi
registra anche le azioni fatte con il mouse come comandi di script; AstroTwo
adotta lo stesso principio (ogni azione dell'interfaccia = un comando
registrato). Aggiornati `panoramica.md` e i registri. Stati invariati: bozza 15,
non esiste 24, totale 39.
Prima di questo aggiornamento: **22 decisioni del proprietario
(Gruppo 1 di `decisioni-aperte.md`) passate da aperte a prese:** `A1`
(PySide6, rendering OpenGL da specificare in 41), `A5` (interfaccia a
capacità, provider cloud + endpoint compatibile OpenAI), `AP5` (sezioni
5.7.3–8 [indicate in origine come 5.9–8] del manuale di Aladin da leggere prima dei gruppi successivi),
`D10-2`/`D13-2` (epoca dai metadati, mai assunta; epoca di visualizzazione =
epoca dell'immagine se nota, altrimenti J2000; epoca sempre nel risultato;
cataloghi con propria epoca di riferimento), `D10-3` (cache nomi in tabella
SQLite separata), `D10-4` (proiezioni = Aladin da verificare con AP5, TAN/AIT,
un test per proiezione), `D11-1` (tipo nativo in memoria, float64 nei
calcoli, float32 solo display → DC6), `D11-3` (cache su disco 5 GB di
default, configurabile), `D12-5`/`D16-5` (HEALPix nel 16, tile nel 12),
`D13-1` (grammatica `search` alla Aladin), `D13-5` (operazioni non
distruttive), `D13-6` (DataLink: colonna 13, risoluzione 14), `D14-1`
(`pyvo` TAP/DataLink, `astropy.samp` da valutare), `D14-2` (hub SAMP attivo o
proprio; tabelle/selezioni/puntamenti), `D16-1` (`mocpy`), `D16-2` (MOC in
cache FITS IVOA), `D16-3` (JD interno, ISO 8601 in UI/file, scala sempre
dichiarata → DC1), `D17-2` (geometria 17 / rendering 41), `D17-3` (tag nella
sessione del 24), `D17-4` (fotometria F4 nel 20). Aggiornati `01`, `02`
(DC1/DC2/DC6), `03`, `10`–`14`, `16`, `17`, `decisioni-aperte.md`
(Gruppo 1 vuoto; aperte 25) e `panoramica.md`. Stati invariati: bozza 15,
non esiste 24, totale 39.
Prima di questo aggiornamento: creato `decisioni-aperte.md`: tutte
le 47 decisioni ancora aperte raccolte in un unico file e smistate in tre
gruppi (Gruppo 1 = 22 bloccanti per altri moduli, Gruppo 2 = 20 bloccanti
solo per l'approvazione del modulo, Gruppo 3 = 5 rimandabili al codice);
fonti: §13 di `10`–`17`, `01-architettura.md` §5, `03-parita-aladin.md` §6;
escluse le chiuse D12-2 e D17-1; linkato da `panoramica.md` §4 e §6;
riepilogo: bozza 15, non esiste 24, totale 39.
Prima di questo aggiornamento: **AM1 decisa:** accettate le proposte
H2 e H4, registrati `18-core-calcolatrici.md` (livello 1, dipende da `10`,
`11`) e `45-ui-viste-multiple.md` (interfaccia, dipende da `41`, `40`) con
stato `non esiste`; righe H2/H4 di `03-parita-aladin.md` puntate ai nuovi
moduli; riepilogo: bozza 14, non esiste 24, totale 38.
Prima di questo aggiornamento: **decisione del proprietario (P11):**
la parità con Aladin è il minimo, non il traguardo; AstroTwo include tutte le
funzioni di `03-parita-aladin.md`. Righe C3, F2, G3, E4 →
`inclusa (decisione del proprietario)`; funzioni descritte per intero in
`12-core-hips.md` (C3), `17-core-misure.md` (F2), `14-core-protocolli-vo.md`
(G3 SAMP, E4 SSA); descrizioni aggiornate sotto; stati invariati.
Prima di questo aggiornamento: scritto il **gruppo nucleo**:
`10-core-coordinate-wcs.md`, `11-core-immagini-fits.md`, `12-core-hips.md`,
`13-core-cataloghi.md`, `14-core-protocolli-vo.md`, `15-core-crossmatch.md`,
`16-core-moc.md`, `17-core-misure.md` (tutti `bozza`); decisioni aperte
D12-1…D17-6 nei rispettivi file; stati aggiornati anche in `panoramica.md`.
Prima di questo aggiornamento: `03-parita-aladin.md` con l'esito della verifica
documentale (manuale utente Aladin Desktop ed. giugno 2022 sezioni 1–5.8,
manuale script v12.0, FAQ): 58 righe in A–G, 16 funzioni
nuove in sezione H, 1 funzione extra, 4 righe `non trovata` (ora incluse),
nuova decisione AP5 (sezioni 5.7.3–8 [indicate in origine come 5.9–8] ancora da leggere); due proposte di nuovo
modulo in AM1 (`45-ui-viste-multiple.md`, `18-core-calcolatrici.md`).
Prima ancora: decisioni A3 (struttura `src/astrotwo/` +
`tests/`), A4 (Python 3.12, `pyproject.toml`, `uv`) e A7 (cache SQLite/file con
limite e provenienza); orientamento provvisorio A1 (PySide6) e A5 (provider IA);
rimandate A8 e AP1. Elenco completo: `panoramica.md` §5–§6 e
`01-architettura.md` §4–§5.

Dove si trovano le decisioni:

| Etichette | File |
|---|---|
| `A1`–`A9` | `01-architettura.md` |
| `AP1`–`AP6` | `03-parita-aladin.md` |
| `AM1`, `P1`–`P10` | `panoramica.md` |
| `DC1`–`DC7` | `02-convenzioni.md` |
| `CA1`–`CA4` | `04-cache.md` |

## File generali

| File | Descrizione | Stato |
|---|---|---|
| `CLAUDE.md` | Regole di lavoro del progetto, sostituisce il vecchio `AGENTS.md` (si trova nella cartella radice, non in `mdfiles/`) | — |
| `TEMPLATE-modulo.md` | Modello obbligatorio con le 14 sezioni per ogni file di modulo | bozza |
| `panoramica.md` | Riassunto di tutto il progetto: livelli, tabella moduli, decisioni, prossimi passi | bozza |
| `riassunto.md` | Il progetto in 5 righe: cos'è, struttura, regole d'oro, stato, prossimi passi | bozza |
| `INDICE.md` | Questo elenco | bozza |
| `01-architettura.md` | Architettura generale, scelte tecniche e motivazioni; decisioni `A1`–`A11` (prese, aperte, rimandate; A11 decisa il 2026-10-17: GPL-3.0-or-later) | approvato |
| `02-convenzioni.md` | Convenzioni di documentazione, nomi, unità, coordinate, versioni, test | approvato |
| `03-parita-aladin.md` | Funzioni di Aladin e modulo di AstroTwo che le copre; esito della verifica documentale (colonne Copertura e Note, sezioni A–H, "funzioni extra" vuota); AP5 decisa; lettura delle sezioni 5.9–8 (ed. giugno 2022) completata il 2026-10-08 (prima lette 1–5.8 dell'ed. giugno 2022; esito parziale: ed. febbraio 2021, sezioni 1–5.7.2 + indice); AP6 decisa: edizione di riferimento del manuale = giugno 2022; AP3 decisa: Aladin Lite escluso dalla parità; 86 righe (H20–H27 dalla lettura AP5; H21 → `19-core-dati-planetari.md`) | approvato |
| `04-cache.md` | Cache A7 condivisa: `~/Library/Caches/AstroTwo/`, SQLite + file, limite 5 GB, timeout dichiarati, origine e data di ogni dato; usata da 10–14, 16, 18 e 19 (AM1 accettata il 2026-10-09; timeout 10 s / 60 s, un solo limite, nessuna cache propria nei moduli, codice in `src/astrotwo/core/cache.py`) | approvato |
| `05-comandi-sessione.md` | Registro dei comandi e sessione (livello 1, file generale come il 04; AM1 accettata il 2026-10-15; codice previsto in `src/astrotwo/core/commands.py`): comandi con nome, versione, parametri tipizzati con unità, descrizioni EN/IT, risultato strutturato, indicatori; sessione JSON senza pixel, riapertura = riesecuzione con stop se lo SHA di un file è cambiato; schema JSON per il 32; `run_command` del 18 come adattatore; D05-1 e D05-2 decise (impronta dei risultati di rete nella sessione), D05-3 rimandata; dal 2026-10-16 `requested_by`, indicatore `confirm`, comandi di sola lettura per l'assistente e blocco facoltativo `conversations`; dal 2026-10-17 tipo `record` (D05-4) e **codice scritto** | approvato |
| `decisioni-aperte.md` | Decisioni aperte (16: Gruppo 1 = 0, Gruppo 2 = 0, Gruppo 3 = 16, aggiornate il 2026-11-11, sprint D10a; in §0 lo smistamento per la 1.0) e, in §3, gli esiti delle 22 decisioni prese il 2026-10-04 | bozza |

## Nucleo (livello 1)

| File | Descrizione | Stato |
|---|---|---|
| `10-core-coordinate-wcs.md` | Coordinate celesti, WCS, sistemi e epoche di riferimento | approvato |
| `11-core-immagini-fits.md` | Lettura, gestione e visualizzazione di immagini FITS | approvato |
| `12-core-hips.md` | Servizio HiPS per immagini all-sky, incluso aggiungere un HiPS da ID/URL (C3) (codice scritto in 5 parti il 2026-10-12, `src/astrotwo/core/hips.py`; D12-6, D12-7, D12-8 decise; ripiego sui mirror dello sprint 10b, D12-9 e D12-10 decise il 2026-10-31; fermo H10 SkyView, rinviato) | approvato |
| `13-core-cataloghi.md` | Cataloghi e tabelle: caricamento, plottaggio, filtri; tabella assente da `TAP_SCHEMA` → `CATALOG_UNKNOWN` con l'elenco delle tabelle che cominciano con l'identificativo (D32-1 (b)); colonne candidate nel messaggio di `NO_COORD_COLUMNS` (D13-21 (a)), decise il 2026-10-23 | approvato |
| `14-core-protocolli-vo.md` | Protocolli Virtual Observatory: VOTable, cone search, TAP/ADQL, esportazione, elenco dei server e registro VO, DataLink, SIA/SIA2, SAMP (G3), spettri SSA (E4), puntatori Simbad/VizieR | approvato |
| `15-core-crossmatch.md` | Incrocio tra cataloghi (cross-match); dal 2026-11-05 (sprint B2, D15-10) incrocio per posizione nell'interfaccia e per l'IA con `catalog.crossmatch` del `05` | approvato |
| `16-core-moc.md` | Mappe di copertura MOC (codice scritto in 5 parti il 2026-10-11, `src/astrotwo/core/moc.py`; D16-6 e D16-7 decise e scritte il 2026-10-12) | approvato |
| `17-core-misure.md` | Misure angolari: distanza, position angle, strumenti di misura (codice completo, `src/astrotwo/core/measures.py`; `distance_to` con D17-8 e D17-9 il 2026-10-13: tutte le forme, testo escluso) | approvato |
| `18-core-calcolatrici.md` | Calcolatrici: algebrica, unità, pixel, coordinate, tempo (livello 1; origine H4 di `03-parita-aladin.md`; codice P1–P5 scritto il 2026-10-12/13, `src/astrotwo/core/calculators.py`; completo il 2026-10-13 con D18-7, UT1 con le tabelle IERS incluse) | approvato |
| `19-core-dati-planetari.md` | Dati planetari: superfici, cataloghi e coperture planetarie, sistemi di riferimento planetari (livello 1; origine H21 di `03-parita-aladin.md`, AM1 accettata il 2026-10-08; codice P0–P4 scritto il 2026-10-13, `src/astrotwo/core/planetary_data.py`; PDS4 anche da URL (D19-9); PDS3 non ancora supportato, D19-8 rimandata) | approvato |

## Analisi (livello 2)

| File | Descrizione | Stato |
|---|---|---|
| `20-analisi-fotometria.md` | Fotometria; **dal 2026-11-07 (sprint C1) solo la parte SED**: punti fotometrici da Gaia DR3, 2MASS, AllWISE, SIMBAD e SED di VizieR, conversione in flusso solo con punti zero ufficiali (Gaia (E)DR3, 2MASS, WISE), grafico; apertura e PSF, calibrazione ed estrazione da specificare (D20-8); **approvato per la sola parte SED il 2026-11-07** (D25-12); **sprint C3: parte SED in codice** (`src/astrotwo/analysis/photometry.py`); **sprint C6: D20-9 (3) cambiata dal proprietario (D43-9): limiti superiori come frecce ovunque** | approvato (parte SED) |
| `21-analisi-spettroscopia.md` | Analisi degli spettri: lettura, dereddening, misure di linea | non esiste |
| `22-analisi-curve-di-luce.md` | Curve di luce: fasi, detrending, periodogrammi | non esiste |
| `23-analisi-cubi-di-dati.md` | Cubi di dati: estrazione spettri, maschere, moment maps | non esiste |
| `24-analisi-pipeline-riproducibili.md` | Pipeline riproducibili, registro e riesecuzione delle operazioni. In Aladin la cronologia dei comandi registra anche le azioni fatte con il mouse come comandi di script; **AstroTwo adotta lo stesso principio: ogni azione dell'interfaccia = un comando registrato** (dal 2026-10-15 registro dei comandi e sessione nel `05-comandi-sessione.md`, livello 1; il 24 costruirà pipeline e scripting sopra il 05) | non esiste |
| `25-analisi-profilo-oggetto.md` | **Profilo di un oggetto in un minuto** (Fase C, sprint C1 del 2026-11-07, AM1 proposta, D25-1): identità SIMBAD, miniature HiPS, astrometria Gaia DR3, distanza con metodo dichiarato, SED dal `20`, pianeti dal NASA Exoplanet Archive; comando registrato `object.profile`; interfaccia proposta; **approvato il 2026-11-07** (AM1 accettata, D25-1…D25-12 decise); sprint C2: motore (identità, identificativi, astrometria, distanza) e `object.profile` in `src/astrotwo/analysis/object_profile.py`; sprint C3: sezione fotometria, pianeti esclusi dai candidati (D25-13 decisa); sprint C4: sezioni in parallelo, tempi massimi, Annulla, Immagini e Pianeti (D25-14, D25-15, D25-18 decise); sprint C5 (2026-11-08): D25-16 e D25-17 decise, Pianeti subito per `hostname` senza attendere Gaia (§3.14), interfaccia nel `43`; D25-19 confermata il 2026-11-08; **sprint C6: esportazione (`object.export`: ECSV dei valori con provenienza, PDF, PNG della SED, VOTable dei punti), punti SED come catalogo, `object.send_sed` (SAMP), §3.15, `profile_export.py`**; D25-20 da confermare | approvato |

## IA (livello 3)

| File | Descrizione | Stato |
|---|---|---|
| `30-ia-adattatore-provider.md` | Adattatore per i provider IA (v1): profili senza chiave, SDK `anthropic` e `openai` con endpoint configurabile, capacità, `list_models`, `stream_turn` con eventi normalizzati, `AI_NO_TOOLS`, tempi 10/60/30 s, `RequestRecord`; dal 2026-10-22 `tool_choice` (`auto`/`none`) | approvato |
| `31-ia-chiavi-portachiavi.md` | Chiavi API nel Portachiavi di macOS (v1): `keyring` con il solo backend macOS forzato, nessun ripiego, `SecretKey` mascherato | approvato |
| `32-ia-registro-strumenti.md` | Registro degli strumenti (v1): elenco esplicito di comandi del `05`, nomi tradotti, validazione del `05`, stessa coda con `requested_by = ai`, conferme, risultati ≤ 50 righe e 20 kB; testi esterni marcati come dati; codice dello sprint 6a (2026-10-22); fonte una volta in testa in `catalog.rows` (2026-10-22); `valid_tools` nell'errore `TOOL_NOT_EXPOSED`; D32-1 decisa e D32-2 rinviata (2026-10-23); dal 2026-11-08 (C6b) `object__profile` (25 strumenti) e riassunto del profilo §3.7bis | approvato |
| `33-ia-query-adql.md` | Costruzione, validazione ed esecuzione di query ADQL (**rimandato** il 2026-10-16; nella v1 `catalog.search`) | non esiste |
| `34-ia-verifica-risultati.md` | Verifica dei numeri delle risposte (v1): estrazione di tutti i numeri, elenco chiuso delle eccezioni, confronto alla precisione scritta, evidenziazione, modalità rigorosa; nessuna istruzione letta dai risultati; codice dello sprint 6b (2026-10-22) | approvato |
| `35-ia-assistente-chat.md` | Assistente conversazionale (v1): ciclo degli strumenti, regole di sistema R1–R9, limiti (10 comandi, 5 minuti), token e prezzo facoltativo, privacy, sessione, sicurezza contro le istruzioni nei testi esterni; codice dello sprint 6c (2026-10-22); scelte minori confermate e ultima richiesta con `tool_choice = none` (2026-10-22) | approvato |

## Interfaccia

| File | Descrizione | Stato |
|---|---|---|
| `40-ui-finestra-principale.md` | Finestra principale (v1): menu, barra di stato, campo "Vai a", preferenze essenziali, pannelli Comandi e Messaggi, coda dei comandi in un thread di lavoro con avanzamento e Annulla, spazio per il 44; A9 decisa (inglese con `tr()`, italiano nostro, punto decimale sempre); D40-1 decisa, D40-2 rimandata, D40-3 aperta (Gruppo 3); **linee guida visive** (§3.11) per tutte le interfacce; mockup in `mdfiles/mockup/`; dal 2026-10-16 pannello dell'assistente (44) nella v1, colonna "chi" nella cronologia, preferenze dell'assistente; **codice scritto il 2026-10-17** (`ui/main_window.py`, T1–T14), con le correzioni dell'aspetto della parte 3b (icone Lucide, stati vuoti); D40-4 decisa il 2026-10-17 (⌃⌘N) | approvato |
| `41-ui-visualizzatore-cielo.md` | Visualizzatore del cielo (v1): immagine FITS, sfondo HiPS, cataloghi, MOC, griglia, coordinate sotto il mouse, distanza, puntatore Simbad, livelli minimi, PNG con crediti (sprint 4h), cambio di base in un passo, test di prestazione; geometria da `make_view_wcs` (10) e tile dal 12 (P6); OpenGL dietro un'interfaccia di disegno nostra; obiettivi di prestazione P1–P7; D10-9, D11-8 e D41-1…D41-4 decise (Mac di riferimento da compilare); modalità notte rossa nel disegno; dal 2026-10-16 nord e barra di scala (A7) con `compass_and_scale_bar` del 10; **sprint 4a scritto il 2026-10-17** (`ui/sky_viewer.py`, `ui/sky_renderer_gl.py`: sfondo HiPS a colori, zoom e spostamento) | approvato |
| `42-ui-pannello-cataloghi.md` | Pannello cataloghi (v1 minima): tabella in sola lettura con ordinamento, selezione sincronizzata con la vista, vista del record; colonne di posizione e moto proprio; dal 2026-10-16 posizioni con `format_coordinates` del 10 e magnitudini a 3 decimali; dal 2026-11-06 (sprint B3) dialoghi Cone search… e Query ADQL… (§3.8) | approvato |
| `mockup/finestra-principale.html`, `mockup/finestra-principale-notte.html`, `mockup/finestra-principale-ia.html` | Mockup statici della finestra principale (tema scuro, modalità notte rossa, pannello dell'assistente), valori fittizi; solo immagine di riferimento per il 40 §3.11 e il 44, non codice dell'app né file di specifica (non contati nel riepilogo) | — |
| `43-ui-profili.md` | Finestra **Profili** del profilo di un oggetto (sprint C5, D25-7, 2026-11-08; **codice C5a scritto su istruzione del proprietario**, `src/astrotwo/ui/profiles.py`; prende il posto del «pannello analisi» generico che non esisteva): finestra non modale con una scheda per profilo, aperture (menu Data, «Vai a», cielo, puntatore SIMBAD, tabella con riconoscimento degli identificativi), scheletro e stati delle sezioni, arrivo progressivo, «Riprova questa sezione», miniature con i crediti (testo di STScI per DSS), grafico della SED del 20, riquadro della provenienza di ogni numero; **sprint C6: «Esporta…» (ECSV, PDF, PNG della SED), «Carica i punti SED come catalogo», «Invia con SAMP»** (§3.10, comandi del 25 §3.15); decisioni D43-1…D43-10 **decise** il 2026-11-08 (D43-9: frecce ovunque); **approvato dal proprietario il 2026-11-08** | approvato |
| `44-ui-pannello-ia.md` | Pannello dell'assistente (v1): a destra, 380–420 pt; messaggi, schede dei comandi e di conferma, numeri verificati ed evidenziati, token, "Cosa è stato inviato", impostazioni con la chiave tramite il `31`, consenso al primo uso; mockup `mockup/finestra-principale-ia.html`; codice dello sprint 7a (2026-10-22, `ui/ai_panel.py`) e 7b (2026-10-23: numeri evidenziati, latenza, prove) | approvato |
| `45-ui-viste-multiple.md` | Viste multiple 2/4/9/16 con sincronizzazione, blocco e miniature (interfaccia; origine H2 di `03-parita-aladin.md`; dipende da `41`, `40`) | non esiste |

## Funzioni avanzate (livello 4)

| File | Descrizione | Stato |
|---|---|---|
| `50-avanzate-transienti.md` | Caccia e monitoraggio di transienti | non esiste |
| `51-avanzate-multi-messaggero.md` | Integrazione di dati multi-messaggero (ad es. neutrini, onde gravitazionali, FRB) | non esiste |
| `52-avanzate-collaborazione.md` | Collaborazione e condivisione tra utenti | non esiste |
| `53-avanzate-vista-3d.md` | Vista 3D dello spazio stellare | non esiste |

## Distribuzione e test

| File | Descrizione | Stato |
|---|---|---|
| `60-distribuzione-dmg.md` | Costruzione, firma, notarizzazione e consegna del `.dmg`; **requisiti di licenza registrati il 2026-10-17 in `01` §6.1** (finestra Licenze, Qt sostituibile e non modificato, sorgente di PySide6/Qt, nessun divieto di reverse engineering, note PSF e Qt, crediti nelle immagini esportate, verifica del marchio); **bundle identifier `dev.pages.astrotwo`** (decisione del proprietario del 2026-10-16, `01` §6); **vincolo (2026-10-09): WCSLIB, incluso in astropy, è LGPL-3** — obblighi di distribuzione da rispettare nel `.dmg`; **vincolo (2026-10-15): PySide6 e Qt sono LGPL-3** (interfaccia), stessi obblighi; **dal 2026-10-13 il `.dmg` deve includere `THIRD_PARTY_LICENSES`** (avvisi di tutte le dipendenze, compresi QD/LBNL, NAIF, LGPL-3 con la GPL-3 per riferimento; testo di `pims` da recuperare) — **creato il 2026-10-25 (sprint 60a):** parte A `AstroTwo.app` con PyInstaller (A2), firma ad hoc senza notarizzazione (A6), Python di uv, finestra Licenze; parte B `.dmg` da completare (60b) — **approvato il 2026-10-25**; app costruita e verificata (V1–V9), D60-4 aperta | approvato |
| `61-strategia-test.md` | Strategia dei test: unitari, integrazione, confronto con riferimenti; qui vanno definiti gli obiettivi di prestazioni **almeno pari ad Aladin** (righe di catalogo, dimensione di immagini e cubi — §8 di `01-architettura.md`) | non esiste |
| `62-megatest-1-0.md` | Megatest a mano prima della 1.0 (sprint D2, Fase D): prove brevi con risultato atteso per avvio, atlante, FITS, cataloghi, incrocio, cone search e ADQL, MOC, SAMP con TOPCAT, profili, esportazioni (anche in inglese), assistente locale e con chiave, sessioni, lingue, servizi giù e mirror; D62-1 approvata il 2026-11-10 (prove D6–D8 aggiunte); dal 2026-11-11 (sprint D6) prove K1–K3 del `.dmg` e megatest sull'app installata dal `.dmg` candidato; dal 2026-11-12 (sprint D12) prove automatiche fatte (`docs/megatest-runs/1.0.0.md`), D62-2…D62-8 decise; **approvato dal proprietario il 2026-11-15**: megatest superato sul build 9, che è la 1.0.0 (sprint D15a) | approvato |
| `63-checklist-rilascio.md` | Checklist di ogni rilascio (sprint D5c): 17 passi nell'ordine con chi e comando (versione, `uv lock`, suite, build, firma, `.dmg`, megatest, tag, release, Zenodo e DOI, sito con «Sostieni AstroTwo»); D63-1 e D63-2 decise il 2026-11-11; `date-released` = data del commit della versione; **approvato dal proprietario il 2026-11-11** | approvato |
| `64-cosa-manca-1-0.md` | Rapporto «cosa manca alla 1.0» (sprint D7, 2026-11-11; aggiornato fino allo sprint D11, con la verifica delle unità): per i passi 1–9 della `63` stato, cosa manca e chi (Claude Code o Guido); prerequisiti P1–P5; numero di test dei commit del D5 | bozza |
| `65-windows-linux.md` | AstroTwo su Windows e Linux (sprint W1–W3, decisioni del proprietario del 2026-11-16 e del 2026-12-16: un solo codice Python, pacchetti con GitHub Actions, prove a mano in UTM nel W4, Mac 1.0 invariato): 34 punti di portabilità con file, riga, gravità e correzione; correzioni del W1, W2 e W3 (fine riga e UTF-8, SAMP, chiavi, cartelle, OpenGL, scorciatoie, Astropy su Windows, FITS, cache); workflow dei test su tre sistemi e dei pacchetti; licenze complete con inventario delle librerie native; niente mani (D65-12); `D65-6`, `D65-13`, `D65-15` aperte | bozza |

## Riepilogo

| Stato | Quanti |
|---|---|
| bozza | 7 |
| in revisione | 0 |
| approvato | 30 |
| non esiste | 11 |
| **Totale file in `mdfiles/`** | **48** |
