# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Natura del workspace

**Questo NON è un codebase**: è un workspace per la **redazione di documentazione tecnica di
analisi** per il Dipartimento Trasformazione Digitale di Roma Capitale (progetti IT per la
Pubblica Amministrazione — es. Area Stato Civile, Patente a Crediti, integrazione SIPO-ANSC).
Non ci sono build/lint/test. Il "prodotto" sono documenti `.docx`/`.xlsx`. Lingua: **italiano**.

## Ruolo delle tre cartelle (distinti, non intercambiabili)

- **`Template documentale/`** — **STANDARD NORMATIVO**. I file qui (a partire da
  `template_DAD_roma-capitale.docx`) definiscono struttura, stili, sezioni obbligatorie, tono e
  formato che ogni documento finale DEVE rispettare. È la *forma* da seguire, non contenuto da
  copiare. Contiene anche esempi compilati (`INL-DAD - Decurtazioni Patente a Crediti`,
  `PLO02 Integrazione SIPO-ANSC`) e un template Excel (`INL- PdT - SAC2-027.xlsm`).
- **`Sorgenti Documentali/`** — **BASE DI EVIDENZA**. Documenti (docx, pdf, tabelle) e sorgenti
  applicative (codice, config, docker-compose) da cui ricavare i contenuti. Ogni affermazione
  tecnica del documento finale deve poter essere ricondotta a una di queste sorgenti. La cartella
  **cresce nel tempo**: nuovi file possono arrivare in qualsiasi momento.
- **`Documenti finali/`** — **OUTPUT VERSIONATO**. Qui si salvano i documenti prodotti, con
  versione nel nome (es. `DAD_<cliente>_v0.1.docx`). **Mai sovrascrivere** una versione
  precedente: si crea una nuova versione.

## Come leggere/scrivere i file (comandi utili)

Sono disponibili `python-docx` (1.2.0), `openpyxl` (3.1.5), **`PyYAML`** e **`Pillow` (PIL, 11.3.0 arm64)** —
⚠️ **ma controllalo prima di cominciare**: il 13/10/2026 mancavano su tutti e tre gli interpreti della
macchina (`import docx` → `ModuleNotFoundError`), e nessun generatore parte senza
(`python3 -m pip install --user python-docx openpyxl pillow pyyaml`). ⚠️ Per **leggere** un `.docx`
basta comunque la libreria standard — `zipfile` + `xml.etree` su `word/document.xml`, stili italiani
`Titolo1`/`Titolo2`, figure = occorrenze di `<pic:pic`, commenti = `<w:comment ` in `word/comments.xml`
(non `<w:comments`, che è la radice) — e tanto basta per contare capitoli, tabelle, figure e punti
aperti senza installare nulla. I
`.docx`/`.xlsx` sono binari zip: non modificarli con Edit/sed — usa Python. **`python3` è arm64
(3.9, `/usr/bin/python3`)**: la wheel di Pillow deve essere arm64. Se `from PIL import Image` desse
`incompatible architecture (x86_64)`, reinstallare la wheel giusta con
`/usr/bin/python3 -m pip install --user --force-reinstall --no-cache-dir pillow` (già fatto una
volta in questa sessione). Con Pillow **si generano diagrammi/immagini reali** (non solo tabelle o
ASCII) e si inseriscono nel `.docx` via `run.add_picture(png, width=Inches(...))`. Niente
matplotlib/graphviz. Utile poter **leggere il PNG generato con lo strumento immagini** per
verificarne la resa prima di inserirlo (fatto per il flow diagram §3.2 dell'analisi ANSC).

```bash
# Testo grezzo veloce da un .docx
unzip -p "file.docx" word/document.xml | sed 's/<[^>]*>/ /g' | tr -s ' '

# Ossatura strutturata (heading + stili + tabelle)
python3 -c "import docx; d=docx.Document('file.docx'); [print(p.style.name, p.text) for p in d.paragraphs if p.text.strip()]"
```

Note pratiche apprese su questo workspace:
- Lo stile paragrafo per gli elenchi in `template_DAD_roma-capitale.docx` è **`List Paragraph`**
  (non esiste `List Bullet`). Attenzione: clonando un paragrafo con `copy.deepcopy(p._p)` si eredita
  lo stile di origine — **reimposta sempre `np.style`** dopo l'inserimento, altrimenti righe di
  contenuto finiscono come `Heading` e inquinano il TOC.
- Il TOC del template è un campo Word: si aggiorna aprendo il file in Word (F9), non da script.
- ⚠️ **Per sapere se una versione ha perso commenti, confronta autore + testo, NON gli `w:id`**: gli
  identificativi di `word/comments.xml` vengono **rinumerati** a ogni salvataggio, quindi un diff per id
  dichiara «persi» anche i commenti che ci sono ancora (ci sono cascato l'08/10). Il conteggio che i
  generatori stampano («commenti di Word conservati: 22 → 16») è un **conteggio, non un guardiano**:
  `ha_commenti()` protegge le righe che gli si passano, non il documento intero. Un calo può essere
  legittimo — i 6 dell'analisi il 07/10 e i 4 del back-office li ha chiusi l'utente in Word — ma va
  accertato, non dedotto.
- Un file `~$*.docx` nella cartella indica che il documento è **aperto in Word** → non
  sovrascrivibile finché non viene chiuso.
- Nel tracciamento `.xlsx`, aggiungendo una riga con `openpyxl` lo stile **non** si eredita: copiare
  `font`/`border`/`fill`/`alignment` dalla riga precedente con `copy()`. Aggiornare sempre anche il
  foglio `Legenda` (totale voci e conteggi per stato/priorità), che non si ricalcola da solo.
- ⚠️ **`SPEC_API_Integrazione-ANSC_*.docx` NON si edita a mano**: è un **artefatto generato** dai
  contratti OpenAPI. Per modificarlo si toccano i `.yaml` e si riesegue
  `/usr/bin/python3 "Documenti finali/genera-spec-api.py"` dalla root del workspace. Vale la regola
  dello standard API: «il manuale di riferimento non si redige: si genera». È l'unica eccezione al
  principio «si modifica il file reale».
- 🔁 **RILETTURA DI COERENZA (fatta il 28/08 sulla v3.8 → v3.9)**: `verifica-conteggi.py` copre i
  **numeri dichiarati** e i riferimenti pendenti, **non** la coerenza redazionale. Controlli aggiuntivi
  che hanno prodotto risultati e che conviene rifare: (a) **DDL ↔ tabelle «Colonna | Tipo | Note»**
  (mancavano i campi tecnici in 5 tabelle su 9 e 2 colonne di `ANSC_NOTIFICA`); (b) **rimandi a
  capitoli per titolo** — ⚠️ **l'utente rinomina i capitoli editando il .docx**, e i rimandi nel testo
  restano al vecchio nome (è successo con «Le due superfici» → «SIPO vs la web app ANSC»);
  (c) **grafie oscillanti** (`back-office`/`backoffice`/`BackOffice`); (d) **termini superati**
  (`outbox`, `worker`, `dead-letter`, `casistica`, `COD_CASISTICA`, `ANSC_UC`, `ANSC_REGOLA`) —
  attenzione ai falsi positivi: molte occorrenze sono negazioni volute («non un worker automatico»);
  (e) **difetti descritti al presente ma già corretti** nella stessa versione; (f) caporali e parentesi
  sbilanciate **escludendo i paragrafi in Courier New**, altrimenti il DDL sommerge il risultato.
  Script: `revisione.py` (ogni sostituzione dichiara le occorrenze attese e si ferma se non
  tornano) — **perso con la ripulitura dello scratchpad**; la primitiva sopravvive come
  `sostituisci(..., attese=n)` in `Documenti finali/strumenti/docx_comune.py`.
- ✅ **PRIMA DI CONSEGNARE UNA NUOVA VERSIONE di un `.docx`, esegui il controllo dei conteggi**:
  ```bash
  /usr/bin/python3 "Documenti finali/verifica-conteggi.py" "Documenti finali/<file>.docx"
  ```
  Esce **1** se trova discordanze. Verifica tre cose: (a) i **numeri scritti in prosa** contro le
  tabelle vere (flussi, unità di deployment, concentratori, componenti nuovi, open point, requisiti,
  operazioni, categorie, capitoli) e contro il **repository ANSC** (file di decodifica, identificativi
  distinti, righe); (b) i **riferimenti pendenti** — ogni `OP-nn`/`RF-n`/`RNF-n` citato deve esistere
  nella tabella che lo definisce, ogni `PC-n` deve avere il suo paragrafo, ogni `[Rn]` deve stare in
  Riferimenti (è il controllo che avrebbe intercettato il duplicato OP-27); (c) heading anomali e
  righe di tabella vuote. **I numeri in prosa non si aggiornano da soli quando si aggiunge una riga a
  una tabella: è la classe di errore più frequente su questi documenti** (è costata le versioni
  v2.6→v2.8, e un dato sbagliato nella v2.9). Aggiungere una regola = una riga nella lista `REGOLE` in testa allo script.
  Nota: la tabella «Storia del Documento» è **esclusa** di proposito, perché cita per mestiere le
  formulazioni superate. ⚠️ In python-docx `document.tables` **restituisce un oggetto `Table` nuovo a
  ogni accesso**: per escludere una tabella confronta `t._tbl`, non l'oggetto (`t is not x` è sempre
  vero e non esclude nulla).
- ⚠️ **GLI SCRIPT NON VANNO NELLO SCRATCHPAD — stanno in `Documenti finali/strumenti/`.** Lo
  scratchpad è **di sessione e viene ripulito**: il 03/09/2026 la ripulitura ha fatto perdere *tutti*
  i generatori (diagrammi, capitoli, revisione). Documenti e immagini incorporate erano al sicuro,
  gli script no. Da allora esistono due moduli durevoli, da usare e da estendere invece di
  riscrivere le stesse primitive:
  - **`strumenti/diagrammi_comune.py`** — disegno PIL: palette `C` (grigio/blu/rosso/giallo/verde/
    viola come coppie bordo/fondo), `INK`/`MUTED`/`ARROW`, font Arial da
    `/System/Library/Fonts/Supplemental`; `tela()` (titolo+sottotitolo già impaginati), `box`,
    `scheda` (usata dagli ERD), `pila`, `rombo`, `banda`, `percorso`/`linea`/`freccia`, `legenda`,
    `avvolgi`. ⚠️ Le stringhe di testo visualizzato usano il **doppio apice**, così l'apostrofo
    tipografico ’ (U+2019) non rompe il sorgente.
  - **`strumenti/docx_comune.py`** — python-docx: `h()` (heading per livello+testo), `indice_di`,
    `trova_tabella`, `tabella_colonne`, `para`/`voce`/`ddl`/`tabella`/`immagine`, `clona_riga`,
    `sostituisci(attese=)`, **`sostituisci_immagine(didascalia, png)`** (riscrive il blob senza
    rigenerare il .docx), `storia`, `riepilogo`.
  Ogni versione ha il suo script `strumenti/v3_NN_*.py`, che importa i due moduli.
- ⚠️ **WORKBOOK GRANDI: `openpyxl.Workbook(write_only=True)`, altrimenti il processo viene ucciso.**
  In modalità ordinaria openpyxl tiene ogni cella in memoria come oggetto: la mappatura di nascite e
  morti fa ~26.000 righe × 30 colonne e il generatore è stato ucciso **due volte** per esaurimento
  memoria prima di arrivare al salvataggio (03-04/09/2026). In streaming il picco scende da GB a
  **215 MB**. `foglio()` in `strumenti/workbook_mappatura.py` è ora **bimodale** e va usata così.
  ⚠️ In write_only larghezze di colonna, `freeze_panes` e altezza della riga 1 vanno impostati
  **prima del primo `append`** (openpyxl chiude lì la testata del foglio e le ignorerebbe), mentre
  `auto_filter.ref` si scrive alla fine ma va calcolato contando le righe, perché `ws.max_row` non
  esiste; le celle si stilano creandole con `WriteOnlyCell(ws, value=...)`, non tornando indietro.
  ⚠️ Concausa da controllare quando la memoria manca: l'estensione Oracle Java di VS Code tiene un
  processo `java` da **5,2 GB** sul priming build dei 139 `pom.xml` (`ps -Ao rss,comm -r | sort -rn`).
- Scrivendo YAML a mano, attenzione agli **scalari in linea non quotati che contengono `,` o `: `**
  (dentro `{ ... }` o dopo `chiave:`): rompono il parsing. Correttore riusabile: `fix_yaml.py`
  (quota descrizioni in linea, scalari a blocco e voci `- { codice: ... }`) — **perso** con lo
  scratchpad, da riscrivere in `strumenti/` se riserve.
- ⚠️ **`grep` DALLA RADICE DEL REPOSITORY NON VEDE I SORGENTI APPLICATIVI.** Il `grep` di questa
  sessione è ugrep con `--ignore-files`, che rispetta il `.gitignore` — e il `.gitignore` esclude
  `/common/`, `/front-end/`, `/back-end/`, `/sipo-root/`, `/cross/`, `/ansc/`, `/anpr-9.2.9/`. Quindi
  `grep -r "x" .` dà **zero risultati** sul codice e sembra che la cosa non esista. **Passare sempre i
  percorsi espliciti** (`grep -rn "x" common back-end front-end`) oppure `command grep`. Ci ho perso
  due giri il 13/10/2026.
- ⚠️ **I PDF del committente non sono greppabili**: font con sottoinsiemi e stringhe esadecimali (il
  manuale IAM ha 14 CMap `ToUnicode`). `poppler` **è stato installato il 13/10/2026** (`pdftotext`,
  `pdftoppm`), ma per non dipenderne c'è **`strumenti/estrai_pdf.py`**: usa `pdftotext -layout` se c'è e
  altrimenti decodifica i CMap da sé, **con la sola libreria standard**. `--cerca TERMINE` riporta il
  numero di pagina in entrambe le modalità. ⚠️ Dentro: l'ordine degli oggetti PDF **non è** l'ordine
  delle pagine (va risolto l'albero `/Root → /Pages → /Kids`), i CMap **non sono compressi** mentre i
  contenuti sì, e una mappa `codice → carattere` **unica per documento non funziona** (67 codici in
  conflitto fra i font del manuale IAM: `iv-portal-groups` diventa `iQ-porPMl-groups`) — va tenuta
  **per font**.
- I `.docx`/`.xlsx` **binari non sono raggiungibili da `grep`**: per cercare un termine in tutto il
  workspace serve estrarre l'XML dallo zip (attenzione: `sed` fallisce con *illegal byte sequence*
  su questi file — usare Python). Nel codice Java, valutare anche l'accesso via **reflection**
  (`getMethod("getXxx")`), che sfugge alla ricerca del nome di campo.

## Stato attuale del lavoro

**FOCUS CORRENTE — riparti da qui**: analisi/progettazione della nuova componente **SIPO → ANSC**
(scrittura degli atti su ANSC). Documento di lavoro: **`Documenti finali/ANALISI_Integrazione-ANSC_v3.68.docx`**
— **base corrente, si modifica IL FILE REALE via python-docx** (NON rigenerare da script: contiene edit
manuali e **23 commenti** di Word da preservare, 23 ancore; alla v3.64 verificati sul file: **33 capitoli, 152 tabelle, 52 figure, OP fino a OP-105** senza buchi, riferimenti [R1]…[R25]). ⚠️ **I documenti di dettaglio correnti NON si elencano qui: li dichiara la tabella dei Riferimenti del documento**, [R14]…[R25], ciascuna riga con la versione corrente — alla v3.64 back-office v0.11, atti a testo libero v0.7, WORKFLOW v0.6, gemellari v1.0, annullamento e rettifiche v0.4, certificazioni v0.8, recupero dalla web app v0.3, OpenTelemetry v0.4, numerazione v0.5, identificativi verso ANPR v0.5, script della base dati [R25]. ⚠️ **Git (25/11/2026)**: `main` allineato a `origin/main` sul commit `78ca34e`. ⚠️ **Il lavoro si svolge su DUE MACCHINE e l’altra è il master**: prima di toccare qualsiasi cosa `git pull` — il 25/11 sono arrivate di là quattro versioni dell’analisi, nove delle gemellari e **l’aggiornamento di questo file**, che quindi non va riscritto a memoria ma riletto. I `~$*` di Word sono ignorati; i `~$*` di Word sono ignorati. Word **risalva** i .docx appena aperti: dopo un commit possono ricomparire come modificati senza modifiche di contenuto. Dalla v3.22: catalogo delle logiche (`TIPO_DOMINIO` +
`VALORI_DOMINIO`, da NON confondere con i dizionari), `ANSC_CFG_SEZIONE`, `ANSC_XREF` eliminata (OP-25
chiuso), cap. 6 = «Il flusso operativo», punto di attenzione sui documenti e sulla firma (OP-57/58/59).
Dalla v3.23: **quattro fasi** con condizione di uscita (UC identificato → documenti → validazione →
firma, dopo la quale l’atto è bloccato in SIPO), **`COD_FASE` accanto a `STATO`**, `NUM_COMUNALE` e
`COD_ORIGINE_UC` sullo store, testata del modello evento (idTipoEvento = prima cifra dell’UC),
**`ALLEGATI_USECASE`** di Side al posto di `ANSC_CFG_ALLEGATO` (OP-50 bloccante, OP-60/61).
Dalla v3.24-3.25: ricerca e **lettura per chiave** sui dizionari (`cercaValori`,
`leggiValoreDizionario`; `ansc-dizionari-v1.yaml` a 8 operazioni; `nm_dominio` nella chiave, perché 2
identificativi su 143 coprono due tabelle) e
ALLEGATI_USECASE che richiama l’UC **per valore** (l’ERD dichiarava una FK inesistente); OP-62 = i
contratti sono ancora alla nomenclatura «operazioni/casistica».
Dalla v3.26: il catalogo delle logiche è `TIPO_LOGICHE_DI_SCELTA`/`LOGICHE_DI_SCELTA` (OP-56
chiuso), con il **dominio 3 = logica dei campi**; nuova `RICONCILIAZ_DIZIONARI` (OP-59 chiuso);
`CHIAVE_ANTI_DUPLICATO` eliminata → **OP-63**. Dalla v3.27: back-office riallineato (UC ambiguo
scelto dall'operatore, 11 categorie, COD_FASE nei filtri), **comandi anche da CLI**, raccordo
riconciliazione ↔ tabelle `CONF_*` di SIPO (OP-64); wireframe in `strumenti/diagrammi_backoffice.py`.
Dalla v3.29: «documenti extra» → **atti a testo libero** (`fg_testo_libero`), **aggancio**
di un atto formato sulla web app (R005 all'avvio della stesura) e **stacco del numero comunale**
(OP-66). Script `strumenti/v3_2*_*.py`. Dalla v3.32: `ALLEGATO` passa da `ANSC_USR` a **`MATR_USR`**, nomi di vincolo entro i 30 byte di Oracle. Dalla v3.33: nuova **`ANSC_CFG_DOMINIO_SIPO`** (dove vive in SIPO un dominio di decodifica ANSC, popolata a mano, senza pagina di back-office). Dalla v3.34: `RICONCILIAZ_DIZIONARI` **senza `CONDIZIONE`** (traduzione dipendente dal contesto = una riga per contesto). Dalla v3.35 (`strumenti/v3_35_soggetti.py`): **`SOGGETTI_USECASE`** da Side (soggetti per UC con `fg_dichiarante`/`fg_comparente`/`fg_firmatario` — ⚠️ i ruoli **non sono nel mapping ANSC**: 374 file, 7 colonne, 226 nomi di sezione, nessun ruolo → si compilano), stesse scelte di ALLEGATI_USECASE ma **senza** richiamo alle logiche (la presenza sta già in `ANSC_CFG_SEZIONE` → sovrapposizione dichiarata); ⚠️ **le API di Milano per gestirla NON sono fra le sorgenti** (la tabella non è citata in nessun documento CdMI SIDe) e non se ne propongono → **OP-69**; nuovo **[R12]** = strutture e documenti di processo di Side. Tolti dal DDL di ALLEGATI_USECASE un indice duplicato e due COMMENT orfani. ⚠️ **Prossimo passo già individuato**: il documento Side sugli allegati v1.5 dichiara i valori di `ty_presenza` (O/F/C001…C004) e `ty_configurazione` (BASE / D.LIB.M.01) → chiude in buona parte **OP-61**. Dalla v3.36 (`strumenti/v3_36_allegati.py` + `strumenti/immagini_side.py`): ⚠️ **INDIRIZZO DEL COMMITTENTE (10/10/2026): per i documenti si ADOTTA il processo di Side — logica, filosofia, tabelle, maschere — con i soli aggiustamenti adattivi, dichiarati in una tabella con la ragione.** La sezione «Punto di attenzione: i documenti e la loro firma» è diventata **«La gestione dei documenti: il processo di Side adottato in SIPO»** (presenza O/F/C001…C004 e forme BASE/D.LIB.M.01; sei stati = 0 locale + ANSC_08; R001 upload/verifica/dettaglio, **nessuna cancellazione in R001** → OP-70; attestazione di conformità con R010/R007; riuso delle interfacce sui componenti della libreria [R13]; 3 schermate Side con il **nome dell'operatore coperto**). Verificati sul corpus: ANSC_08 stato 5 = «In elaborazione» (Side 2023 diceva «Altro»); ANSC_09 998 «Allegato generico», 999 «Processo verbale»; ANSC_10 = PDF/JPG/TIF/P7M; ⚠️ **ANSC_78 ha 3 valori, il 4 «presenza figlio» su cui Side costruisce C004 non è più pubblicato**; `flagAttConformita` boolean in R007/R010 vs `flagInclusoAttConformita` string nel modello evento. **Tolta `ALLEGATI_USECASE.fg_incluso_att_conformita`** (era nostra: in Side la scelta è dell'ufficiale atto per atto, su ALLEGATO) → OP-50 ridotto, **OP-61 chiuso**, nuovi OP-70 (cancellazione dopo l'invio), OP-71 (`fg_testo_libero` vs tipo 998), OP-72 (codice delle maschere di Side). ⚠️ **Da riallineare nel DISEGNO_Back-Office v0.7**: la pagina allegati legge ancora il contrassegno dalla configurazione. OP fino a **OP-72**. Dalla v3.37 (`strumenti/v3_37_soggetti_csv.py`): riportato **`Sorgenti Documentali/Tabella SOGGETTI_USECASE.csv`** = l'esportazione della tabella COMPILATA da Milano (⚠️ è dei SOGGETTI, non degli allegati): **1.167 righe, 278 UC** (nascita 174/206 · morte 13/26 · matrimonio 27/45 · unione civile 17/31 · cittadinanza 47/65 in vigore), 0 chiavi duplicate, **11413030 assente dal catalogo**; ⚠️ **il nome del blocco del modello evento sta in `ty_soggetto` (941/1.167 righe), NON in `cd_soggetto`** (codici di Side: PADRE, INT_NAS…) → raccordo con `ANSC_CFG_SEZIONE.OGGETTO_ANSC`; `ty_presenza` = O 687 · C 399 (senza numero) · F 52 + **CSTCIV 24 · FO 4 · C02 1 non documentati**; **60 codici `ty_configurazione`** = maschere di Side senza definizione; note con i riallineamenti alle versioni ANSC 1.27…1.48. OP-69 ridotto; [R14] = disegno back-office v0.8. ⚠️ `verifica-conteggi`: la frase «una proprietà di primo livello» fa scattare la regola delle 111 proprietà (legge «una»=1) — scrivere «la radice di un blocco».
Dalla v3.38 (`strumenti/v3_38_numerazione.py`): ⚠️ **NUMERAZIONE COMUNALE EREDITATA DA SIDE** (tabelle `PRENOTAZIONE_ATTI` + `DATI_ATTO_ESTERNO`, stati 1 Disponibile · 2 Utilizzato · 3 Scartato · 4 Evento acquisito) con l'aggiustamento del committente: **una SEQUENCE per anno** → `SEQ_NUM_COMUNALE_<registro>_<anno>` (START 1, MAXVALUE 99999, NOCACHE ORDER NOCYCLE), create il 1° dicembre per l'anno dopo da `JOB_CREA_SEQ_NUM_COMUNALE` → `PRC_CREA_SEQ_NUM_COMUNALE`. ⚠️ **Per REGISTRO e anno, non solo per anno**: `numeroatto` è maxLength 5 (model_evento, R005, nota ANSC) e Roma forma 144.285 atti/anno > 99.999; è anche la chiave di Side. ⚠️ **Una sequence non garantisce né contiguità dei blocchi (gemelli) né assenza di buchi** → stacchi serializzati con `LOCK TABLE DATI_ATTO_ESTERNO IN EXCLUSIVE MODE`, registrazione nella stessa transazione, buchi mostrati dal back-office. Adattamenti: TUTTI i numeri (anche percorso ordinario) passano da DATI_ATTO_ESTERNO; `ty_evento`+`nr_anno_atto` ripetuti su DATI_ATTO_ESTERNO per l'UK della serie; `id_evento`→`id_atto_sipo`. SIPO numera la vecchia serie con `PKG_PRATICA.get_temp_numatto(area, anno, parte, serie, esponente)` (corpo non fra le sorgenti; esiste anche `getNextATTONascitaGemello`). OP-44 e OP-47 **chiusi**, OP-60 ridotto, **OP-73** (registro confermato da Sogei? anno a cavallo d'anno? privilegio CREATE SEQUENCE). ⚠️ **Il back-office (pagina «Numerazione comunale», BO-3/BO-4) va ancora riallineato** alle due pagine di Side (Richiesta + Ricerca).
Dalla v3.39 (`strumenti/v3_39_servizio_numerazione.py`): ⚠️ **MICROSERVIZIO DEDICATO `num-ansc-sipo`** (deciso con l'utente 11/10) = **4ª unità di deployment nuova** (non è un concentratore: non parla con ANSC, nessuna credenziale); **lo stacco sta nel microservizio, non in PL/SQL** (descritto passo per passo con l'SQL). Contratto **`ansc-numerazione-v1.yaml`** (10 op.: creaPrenotazione · elenca/leggiPrenotazione · elenca/crea/leggiSerie · elenca/crea/leggi/aggiornaNumero) → **SPEC_API v0.2** (57 operazioni: i dizionari erano già a 8, la v0.1 ne contava 6); `genera-spec-api.py` ora scrive la v0.2. ⚠️ **Corretto il percorso «SIPO non disponibile»**: registrare a posteriori un numero senza far avanzare la sequence faceva fallire lo stacco successivo sull'UK della serie → `creaNumero` fa avanzare la sequence fino al numero (NOCACHE ⇒ `ALL_SEQUENCES.LAST_NUMBER` = prossimo valore) o colma un buco. DDL completata (CHECK registro/anno, COMMENT, indice, grant a `<UTENZA_NUM>` segnaposto → OP-73 d). ⚠️ La tabella d'inventario dell'App. B ha ora **4 colonne** (+ Ruoli). Dalla v3.40 (`strumenti/v3_40_identificativi_soggetto.py`): nuova **`ANSC_SOGGETTO_IDENTIFICATIVI`** (una riga per `MATR_USR.SOGGETTO.ID_SOGGETTO`, per valore; `ID_ANSC_SOGGETTO`, esiti di ricerca e di scrittura ANPR, `ID_AUDIT` per valore). ⚠️ **ATOMICITÀ DEL DATO (decisione utente)**: i due codici ANPR NON si duplicano — stanno già su **`ANAG_USR.SOGGETTO.ID_SCHEDA_ANPR`** (NUMBER(15)) e **`.ID_UNICO_NAZIONALE`**, scritti dai canali ANPR → R005 scrive su due tabelle e su ANAG_USR **solo se vuoto** (diverso = DISCORDANTE, segnalato, non sovrascritto). ⚠️ Nomi ANSC: **`idANPR` = identificativo UNICO nazionale**, `idsoggettoanpr`/`idAnpr` = scheda, `id`/`idAnscSoggetto` = soggetto ANSC. Legame stato civile→anagrafe = `CODICE_INDIVIDUALE` (`SoggettoMatrRepository.java:78`). Prima scrittura del componente su ANAG_USR (grant UPDATE di colonna a `<UTENZA_CONCENTRATORE>`). **OP-74** (riga di MATR_USR.SOGGETTO per persona o per atto? non residenti senza riga anagrafica? permessi). ⚠️ Il back-office (riepilogo soggetti, discordanze) NON è ancora riallineato.
Dalla v3.41 (`strumenti/v3_41_numerazione.py` + `v3_41_contratto_numerazione.py`): ⚠️ **ASSUNTO DELL'UTENTE (15/10/2026): numero comunale di SEI cifre e NESSUN registro** → una sola `SEQ_NUM_COMUNALE_<anno>` (MAXVALUE 999999), `ty_evento` tolto da PRENOTAZIONE_ATTI (adattamento dichiarato) e da DATI_ATTO_ESTERNO, UK `(nr_anno_atto, nr_atto_comunale)`, `NUMBER(6)`; contratto `ansc-numerazione-v1.yaml` 1.1.0 senza `{codRegistro}` → **SPEC_API v0.3** (40 codici di errore). ⚠️ **Le fonti ANSC dicono 5 caratteri** (`model_evento.yaml:149`, `R005:543` maxLength 5; Changelog «ammessi massimo 5 caratteri»): dichiarato [DA VERIFICARE] + OP-73 (a). Corretto il refuso nella DECODIFICA virtuale di `ANSC_CFG_DOMINIO_SIPO` (l'utente ha tolto `CAMPO_SIPO`; `DECODIFICA` resta chiave di RICONCILIAZ_DIZIONARI, verifica **solo applicativa**, nessuna FK). ⚠️ Da riallineare: back-office v0.10 (pagine della numerazione con registro) e il racconto della riconciliazione («terna dominio, tabella e campo»). Dalla v3.42 (`strumenti/v3_42_workflow.py`): nel cap. «Il processo di gestione dei dati ANSC in SIPO», dopo la tabella del workflow, il **diagramma funzionale con i cambi di stato** (pagine SIPO · servizio · stato ANSC_11 · stato SIPO). ⚠️ **È in POWERPOINT, modificabile dall'utente**: `strumenti/img/workflow_ansc_sipo.pptx` generato da `strumenti/diagramma_workflow_pptx.py` (forme e connettori nativi, python-pptx 1.0.2 installato il 15/10). Il PNG nel .docx è l'**esportazione di PowerPoint** (AppleScript `save … as save as PDF`, poi `qlmanage -t -s 2400`; pdftoppm NON c'è) → se l'utente modifica il .pptx il PNG va riesportato e sostituito con `sostituisci_immagine`. Nuova sorgente `Sorgenti Documentali/Mappatura_Tipologiche_SIPO_ANSC_v2.xlsx` = abbinamenti `TABELLA_SIPO.ANSC_nn` (228) + ~3.366 valori: è il popolamento di DOMINIO_SIPO/RICONCILIAZ_DIZIONARI.
Dalla v3.43 (`strumenti/v3_43_evento.py`, dalla v3.42 rivista a mano dall'utente): ⚠️ **IL PROCESSO DEL CAP. «Il processo di gestione dei dati ANSC in SIPO» (figura PowerPoint) È IL RIFERIMENTO** — gli altri capitoli vi si allineano: R005 nella pagina di DETTAGLIO, prima dell'UC (Riepilogo); numero comunale all'Anteprima, prima di R009; attestazione di conformità (R007, 11 FIRMATO PER CONFORMITÀ) fra dichiarante e USC; non ritorno = firma USC («Definisci», SIPO 2 DEFINITO), dati vincolati già dalla firma del dichiarante [DA VERIFICARE]. Il §3.2 conserva il flusso base UFFICIALE ANSC (R001→R005) e dichiara lo scostamento. Rigenerate `diagrammi_flusso.py` (12 passi) e `diagrammi_erd.py` (terza riga operativa). ⚠️ **Lo stato 0 (utente)** = applicativo, per ANSC coincide con 1 BOZZA: atto con idAnsc i cui dati sono cambiati dopo la validazione → `BOZZA_APPLICATIVA` nel CHECK di STATO. ⚠️ **v3.44 (`strumenti/v3_44_tabella_unica.py`, decisione utente): UNA SOLA TABELLA PER L'ATTO, `ANSC_STATO_ATTO`.** La v3.43 aveva creato `ANSC_EVENTO` 1:1 accanto: eliminata, NON reintrodurla. In ANSC_STATO_ATTO (§5.2.1, ora «l’atto in ANSC: stato, modello evento e ripresa», con due Heading 4) entrano le 8 colonne della testata del modello evento che mancavano (da `ansc/docs/Caratteristiche_servizi/Tracciato-Evento.xlsx`, ModelEvento righe 2-33: 16 campi in colonna, 11 derivati, 2 nel JSON, 3 deprecati), `TXT_EVENTO` (il modello intero, ex TXT_PAYLOAD), `TXT_HASH_VALIDATO`, `DATA_VALIDAZIONE` e la ripresa (`COD_PAGINA_RIPRESA`, `FLG_SOSPESO`…, `NUM_REVISIONE`); è la «evento» di Side → `forzatura_validazione.id_evento` richiama `ANSC_STATO_ATTO.ID_STATO_ATTO`. Nuova fase di audit `FIRMA_CONFORMITA`. **OP-75** (campo di rivalidazione id/idAnsc, operazioni da aggiungere ad `ansc-v1.yaml`, chi riprende, DDL di `firmatari` incoerente: FK su id_evento ma colonna id_atto_sipo, PK solo id_soggetto), **OP-76** (5 punti del processo: dove R001, credenziali di firma accanto all'Anteprima, significato di «Definisci», token facoltativo vs R005 obbligatoria, R005 per tutti o solo intestatario). 23 commenti di Word.
⚠️ **v3.44 RIVISTA A MANO dall'utente (22-23/10)** — dizionari SIPO separati dai dizionari ANSC, `comunicaz_anagrafica_usecase`, capitolo notifiche di Side, «Atti a Testo Libero», 26 commenti. Rilettura: `strumenti/revisione_v3_44.py` → `REVISIONE_ANALISI-ANSC_v3.44_v0.1.xlsx` (65 rilievi) e `revisione_v3_44_b.py` → **v0.2** (stato dei rilievi + 66…70). ⚠️ Un «sostituisci tutto» di «atti.» (per togliere lo schema `atti.` di Side) aveva troncato 19 frasi: i dump che uniscono i `w:t` perdono anche i `<w:tab/>` (falsi «spazi mancanti» nelle DDL).
**v3.45 (`strumenti/v3_45_numeratore_forzatura.py`, 23/10)**: ripristinato «atti.» in 16 punti; ⚠️ **NUMERAZIONE: NIENTE PIÙ SEQUENCE** — la serie è **`NUMERATORE_COMUNALE`** (struttura di MILANO, «soddisfa i requisiti di Roma», NON rinominarne le colonne: `id_anno_documento` PK, `pg_atto` NUMBER(6) = ultimo numero staccato, `dt_inserimento`, `dt_aggiornamento`, `nr_ordinamento` non usata), una riga per anno creata alla prima richiesta, gestita SOLO da `num-ansc-sipo`; stacco = `SELECT … FOR UPDATE` sulla riga dell'anno → una transazione fallita non lascia buchi; registrazione a posteriori = porta il numeratore al numero. ERD rigenerato (`diagrammi_erd.py`). **I GRANT non servono alla documentazione** (decisione utente). ⚠️ **FORZATURA**: solo l'ufficiale dello stato civile, chiesta prima che ANSC risponda, codice registrato in `forzatura_validazione` a operazione avvenuta con l'identificativo dell'ufficiale (`cd_ope_ins_dt` varchar(40)); **OP-21 chiuso**; nel passo «VALIDA» una nota: la funzione arriverà «nelle prossime release del documento». Le FK di `firmatari` puntano ancora ad `atti.evento`/`atti.soggetto` (DDL di Side, OP-75).
**v3.46 (`strumenti/v3_46_uc_ddl_oracle.py`, 23/10, decisioni utente)**: ⚠️ **`ANSC_ANA_UC` NON ESISTE PIÙ** — confluita in **`ANSC_CFG_UC`** (+ `COD_MOTORE`, `DESC_UC_ANSC`, `COD_FAMIGLIA`, `ID_TIPO_CONTENUTO`; `ID_MODELLO_ATTO`/`ID_CONF_TIPO_ATTO` facoltativi = UC del catalogo non ancora raggiunto; UK `(ID_VERSIONE, COD_UC_ANSC, ID_CONF_TIPO_ATTO, ID_MODELLO_ATTO)`). La riga è per UC **e per Modello** → `ANSC_CFG_SEZIONE` e `ANSC_CFG_FORMULA` richiamano l'UC **per valore** (`COD_UC_ANSC` + `ID_VERSIONE`, niente più `ID_UC`), come ALLEGATI_/SOGGETTI_USECASE; **il catalogo entra nella baseline** (prima ne restava fuori). `ANSC_CFG_CAMPO` ha `ID_VERSIONE` + `COD_UC_ANSC` con **FK composta** verso `UK_ANSC_CFG_SEZIONE_CAMPO (ID_SEZIONE, ID_VERSIONE, COD_UC_ANSC)`. **`ANSC_CFG_VERSIONE.COD_VERSIONE` tolto** (nessun uso). `comunicaz_anagrafica_usecase` (358 righe in `INSERT … SELECT … FROM DUAL UNION ALL`; `ty_sorgente_data_decorrenza` facoltativa perché '' = NULL in Oracle), `forzatura_validazione` e **`firmatari` (PK `(id_atto_sipo, id_soggetto)`, nessuna FK fuori schema, OP-75 (d) chiuso)** in sintassi Oracle in ANSC_USR. **La tabella `evento` di Side («Ansc-evento») è tolta: l'atto ha UNA tabella, `ANSC_STATO_ATTO`**; confronto colonna per colonna con il ModelEvento in `CONFRONTO_evento-ANSC_STATO_ATTO_v0.1.xlsx` (`strumenti/confronto_evento_stato_atto.py`). Rigenerati ERD e `catena_configurazione.png` (`diagrammi_catena.py`). ⚠️ Da riallineare: back-office (pagina «Catalogo UC» e le FK su ID_UC) e il ponte/importazione che parlavano di ANSC_ANA_UC.
**v3.47 (`strumenti/v3_47_stato_atto.py`)**: ⚠️ **regola dell'utente: di ANSC_STATO_ATTO, per la parte ModelEvento, solo i 16 campi che la tabella «La testata del modello evento» registra in colonna, niente deprecati** (verificato: è già così; OPERATORE è il nostro operatore, non il campo deprecato). Allineati ID_TIPO_EVENTO/ID_TIPO_CONTENUTO (codici ANSC_01/02, 10 car.) e NUM_COMUNALE VARCHAR2(6). **v3.48 (`strumenti/v3_48_quattro_fasi.py`)**: «Le quattro fasi» riscritta sulle PAGINE del cap. 14 — A dati anagrafici e dettaglio (R005 obbligatoria per l'intestatario, il risultato no) · B Riepilogo (UC, firmatari, documenti R001, verifica locale) · C Anteprima e «VALIDA» · D firme, «Definisci» (SIPO 2), «Chiudi», R014 — e regola del **ritorno ai dati** (stato 0, nuova validazione dello STESSO atto; dopo le firme dei dichiaranti solo se tutti possono rifirmare; se cambia l'UC: R011 e atto nuovo, DA VERIFICARE). **L'UC si determina nel Riepilogo (fase B)**, non più in fase A. Tabella dei passi a 13, `diagrammi_flusso.py` rigenerato. **v3.49 (`strumenti/v3_49_open_point.py`)**: OP fino a **OP-78** — **OP-77** incoerenza del §«Il passo VALIDA» con il ritorno ai dati (la risolve l'utente, NON toccarla) · **OP-78** quale UC valga prima del Riepilogo per l'intestatario e UC non determinabile → atto a testo libero (modalità non ancora scelta). L'utente ha chiesto di soprassedere su entrambi.
**v3.50 (dell'utente, 25/10)**: nuova **`ANSC_TEMPLATE`** (interrogazioni per UC) + `ANSC_CFG_UC.COD_QUERY_UC` e `ID_TIPO_ATTO`; tolta `ANSC_CFG_SEZIONE`. **v3.51 (`strumenti/v3_51_sezione_template.py`)**: ⚠️ **LA SEZIONE NON È PIÙ UNA TABELLA** (troppo onerosa da gestire, decisione utente) → su `ANSC_CFG_CAMPO` resta `SEZIONE_FE_ANSC` **solo descrittiva**, UK `(ID_VERSIONE, COD_UC_ANSC, OGGETTO_ANSC, CAMPO_ANSC)`, FK diretta alla baseline; il **dominio 2** delle logiche ora è la **condizione di presenza di un documento** (unico uso: `ALLEGATI_USECASE.cd_logica`). ⚠️ **`COD_QUERY_UC` ≠ `COD_LOGICA_DI_SCELTA`** (decisione utente, restano entrambe): la logica decide se l'UC si applica, la query è quella da usare per l'UC (dove si esegua: DA VERIFICARE). `ANSC_TEMPLATE` è in baseline (`ID_VERSIONE`, UK `(ID_VERSIONE, COD_QUERY_UC)`), `ID_UC_CFG` tolta; FK `ANSC_CFG_UC (ID_VERSIONE, COD_QUERY_UC)` → template con **ALTER TABLE** dopo la CREATE del template. Il §3.3.2 «otto passi» (residuo della PROCEDURA) riscritto sulle **quattro fasi**. Figure rigenerate: ERD, catena, `bo_config_campi.png` (`diagrammi_backoffice.config_campi`). ⚠️ Commento di Claudia su `ANSC_CFG_UC` chiede una CREATE con SOLE colonne ID_TIPO_ATTO, COD_LOGICA_DI_SCELTA, STATO, COD_UC_ANSC, COD_QUERY_UC, NUM_PRIORITA, ID_VERSIONE + tecniche: non ancora applicato (chiesto all'utente). Il DISEGNO_Back-Office v0.10 ha ancora la scheda «Sezioni».
**v3.52 (dell'utente, 27/10)**: DDL riviste in riunione con gli sviluppatori. **v3.53 (`strumenti/v3_53_ddl_sviluppatori.py`)** — decisioni dell'utente: ⚠️ **`TIPO_LOGICHE_DI_SCELTA` e `LOGICHE_DI_SCELTA` DEPRECATE e tolte dal documento** (niente più catalogo delle logiche né domini 1/2/3): `ANSC_CFG_UC.LOGICA_DI_SCELTA` e `ALLEGATI_USECASE.cd_logica` sono **codici liberi senza FK**, li valuta il codice applicativo; ⚠️ **`ANSC_CFG_UC` non ha più il Modello** (né MASCHERA_UI, SERIE, DESCRIZIONE, ID_TIPO_DOCUMENTO, ID_TIPO_EVENTO): il tipo atto si lega all'UC con **`ID_TIPO_ATTO`**, UK `(ID_VERSIONE, COD_UC_ANSC, ID_TIPO_ATTO)`; ⚠️ **`ANSC_CFG_CAMPO`**: niente SCHEMA/TABELLA/CAMPO_SIPO, sezione, business logic, default, messaggio, note; **`ALIAS_CAMPO_SIPO` popolato a mano**, `OBBLIGATORIETA_EVENTO` [DA VERIFICARE, si decide in analisi], `OPERATIVO` 0/1, `ID_DECODIFICA_ANSC` rimessa; **niente FK né UK, di proposito**; ⚠️ **`ANSC_STATO_ATTO` riallineata e meccanismi TOLTI dal testo** (decisione utente): impronta `TXT_HASH_VALIDATO`, sospensione (`FLG_SOSPESO`… → «redazione interrotta»), `TIPO_ESITO`, **baseline sull'atto (`ID_VERSIONE`)**, `ID_UFFICIALE` (worklist per municipio), `ID_EVENTO_ANSC`, `ID_OPERAZIONE_ANSC`; nuove `ID_STATO`/`STATO` (codice e descrizione ANSC_11), `NUMERO_ATTO` (ex NUM_COMUNALE), `ID_ATTO_CARTACEO`, `ID_MOTIVO_RECUPERO` (portata a VARCHAR2(3) per il 101 di ANSC_96), `COD_MOTIVO_RECUPERO` = descrizioneMotivoRecupero, `TS_/ORA_/MINUTO_DECORRENZA`, `ID_VERSIONE_ANSC`, `TS_FORMAZIONE`, `TS_VALIDAZIONE` → testata: 17 campi in colonna, 6 derivati, 6 nel JSON, 3 deprecati. `NUMERATORE_COMUNALE.pg_atto` → **`num_atto`**. Corretti errori di sintassi delle DDL dell'utente; rigenerati ERD, flusso, catena, `bo_config_uc`/`bo_config_campi` (sistemata anche `ANSC_CFG_SEZIONE` rimasta nel flusso). ⚠️ Aperti e segnalati: tre nomi del servizio di numerazione (`be-numeratore-comunale`, `be-numerazione-comunale`, `num-ansc-sipo`) e API REST nuove (/richiesta…) vs le 10 operazioni di `ansc-numerazione-v1.yaml`; prefissi `TS_` accanto a `DATA_` [R5].
**v3.54 (`strumenti/v3_54_numeratore_ts.py`, 28/10, decisioni utente)**: ⚠️ il servizio della numerazione si chiama **`be-numeratore-comunale`** (via `num-ansc-sipo` e `be-numerazione-comunale`); ⚠️ le sue API sono **solo le quattro del servizio** su `/api/v1/numerazione-comunale` — `POST /richiesta` (creaRichiesta), `GET /ricerca` (cercaNumeri), `PUT /utilizza` (utilizzaNumero), `PUT /scarta` (scartaNumero), senza busta, ruoli non dichiarati; ciò che non coprono (registrazione a posteriori, stato 4, idAnsc sul numero, serie con i buchi, operatore reale = «admin») è **OP-79**; il riuso del numero dopo un deposito respinto spetta al chiamante (`NUMERO_ATTO`). ⚠️ **Prefisso temporale per tipo: `DATA_` = DATE, `TS_` = TIMESTAMP** (scostamento dichiarato da [R5]): `TS_INS`/`TS_UPD` ovunque, `ANSC_LOG_AUDIT.DATA`→`TS_REGISTRAZIONE`, `TS_RICERCA`, `TS_NOTIFICA`/`TS_ESITO`/`TS_SOLLECITO`, `TS_ATTIVAZIONE`, `NUMERATORE_COMUNALE.ts_inserimento`/`ts_aggiornamento`; le tabelle di Side restano `dt_`/`ts_`. **`ANSC_CFG_UC` senza vincolo di unicità** (controllo applicativo). **Le righe commentate delle DDL = colonne/vincoli tolti di proposito, per memoria** (dichiarato in testa all'App. A). OP-62 riformulato. Riallineati anche: **`ansc-numerazione-v1.yaml` 1.2.0** (4 op.) e **`ansc-v1.yaml` 1.1.0** (`strumenti/contratti_v0_4.py`: configurazione per casi-uso/tipo atto, CampoConfigurato come ANSC_CFG_CAMPO, supervisione per municipio) → **SPEC_API v0.4** (51 operazioni = 34+8+5+4, 28 codici di errore, 6 scostamenti); **DISEGNO_Back-Office v0.11** (`strumenti/bo_v0_11.py`, figure `pagine_bo_v6.py` → `img/bo_v0_11/`; 19 pagine, pagina delle logiche tolta, BO-33/34); **WORKFLOW v0.5** (`wf_v0_5.py`; SOSPENDI → INTERROMPI) e **PROCESSO numerazione v0.5** (`proc_num_v0_5.py`, NC-9). ⚠️ `sost()` in `v3_53_ddl_sviluppatori.py` usava `id(p._p)` per i già visti: gli id dei proxy lxml si riciclano → ora tiene l'elemento.
**v3.56 (`strumenti/v3_56_cancellazione.py`, 01/11, dalla v3.55 dell'utente con il cap. «Annullamento/Cancellazione Atto in lavorazione»)**: ⚠️ **R011 porta l'atto a 9 CANCELLATO, NON a 3 ANNULLATO** (il contratto non lo dice: ANSC_11 stato 9 dal 20/12/2023, changelog 1.23.0, flusso di Side) — corretto ovunque. ⚠️ **Tre vie diverse**: R011 prima della firma USC → 9 · rettifica di tipo annullamento (R013, UC «Annotazione per rettifica», ANSC_79 = 0) su atto formato → 3 [DA VERIFICARE] · annullamento per inefficacia, solo web app → 10, **disabilitato dalla 1.52.0 (04/06/2026)**; «solo duplicati, entro un mese» non ha fonte, tolto. 9 senza idAnsc = **uso locale** (come lo stato 0). Il capitolo ha ora esito di R011 (R005, mai seconda chiamata cieca) e ciò che R011 non sistema (allegati R001, link R012 `annulla-link`, numero comunale `PUT /scarta`). ⚠️ **Il diagramma `img/cancella_pratica.pptx` è dell'utente** (ritoccato in PowerPoint): si modifica, non si rigenera; la figura è `img/cancella_pratica/Diapositiva1.png`. ⚠️ Da AppleScript `save … as save as PNG` non scrive nulla: esportare in PDF e `qlmanage -t -s 1440`; riferirsi alla presentazione **per nome**, mai `active presentation` (l'utente ne ha altre aperte).
**v3.68 (`strumenti/v3_68_formula_integrazione.py`, 07/12/2026, dalla v3.67 RIVISTA dall'utente: «La formula di celebrazione» è ora il cap. 9 con il § 9.1 «Integrazione nella nuova versione di SIPO»)**: procedura attuale ricostruita dal codice — gestione atti → «Stampe e comunicazioni» (ammesso solo DEFINITO/SOSPESO/DEFINITO TEMPORANEO; ⚠️ **DEFINITO TEMPORANEO non è in CONF_STATO_PRATICA**: lo calcola `findStatoPraticaForDefinitoTemporaneo` = CONF_TIPO_ATTI_EXTEND.FLG_TEMPORANEO S + stato 1 + ATTO_MATRIMONIO_EXTEND CAN_FINALIZZA S, la pratica pronta per il rito) → elenco filtrato da CONF_TIPO_STAMPA.FLG_UI_ATTO_DEFINITO_TEMP → stampe **15/16/105/288** → POST /generaDocumento (TEMPLATE) → PDF; dopo il rito «Finalizza atto» (finalizzazioneAtto1 sala/ufficiale, 2 testimoni/data/ora, Conferma Atto). Due modalità: (1) la stampa com'è, nessuno sviluppo (condizione: il nuovo percorso deve continuare a scrivere CAN_FINALIZZA); (2) pulsante «FORMULA DI CELEBRAZIONE» in finalizzazioneAtto1/2 → finestra con il testo, dallo stesso Jasper esportato in HTML (`PdfGenerator.generaDocumentoHtmlByTemplate` esiste per l'atto; proposto POST /generaDocumentoHtml), STAMPA come riserva; proposta: entrambe. Figure PowerPoint `strumenti/diagramma_formula_celebrazione_pptx.py` → `img/formula_celebrazione/due_modalita.pptx`, `finestra.pptx` (testo vero del modello 848, nomi di fantasia). Didascalie del documento NON numerate («Figura — …»). 13 commenti conservati.
**v3.67 (`strumenti/v3_67_formula_celebrazione.py`, 03/12/2026)**: nel cap. «Costruzione del payload…», prima di «Gli allegati richiesti dall’UC», il § «La formula di celebrazione: matrimoni e unioni civili» = le stampe Jasper di SIPO con il testo letto durante il rito (848 civile, 849 in extremis, 827 unione civile, in `common/pdf-gen-sc/.../jasper_templates/`): solo nomi degli sposi/parti (827 dichiara i testimoni ma non li stampa), testo fisso nel modello, non è una formula ministeriale ANSC, compatibile con i testimoni acquisiti dopo la cerimonia; [DA VERIFICARE] pagina/pulsante che la lancia. ⚠️ I commenti di Word sono **13** (anche nella v3.66), non 22-23.
**v3.66 (`strumenti/v3_66_coerenza_tabelle.py`, 27/11, verifica delle tabelle sugli script [R25])**: le tabelle descrittive «Colonna | Tipo» coincidono già con gli script (17 su 17); le incongruenze stavano in FIGURE e PROSA. ⚠️ **Le due figure del cap. «Il versionamento della configurazione» sono ora in POWERPOINT, modificabili dall’utente**: `strumenti/diagrammi_versionamento_pptx.py` → `img/versionamento/baseline.pptx` (13.3.3) e `recepimento.pptx` (13.2), PNG con `qlmanage -t -s 2400` (le punte delle spezzate libere non si vedono nell’anteprima di qlmanage). Se l’utente le ritocca, diventano la fonte. Rigenerate `flusso_operativo.png` (stacco diretto, ANSC_PAYLOAD.TXT_PAYLOAD, niente ANSC_CFG_FORMULA), `catena_configurazione.png` (ANSC_CFG_TEMPLATE, SOGGETTI_USECASE, MATR_USR) e `bo_config_campi.png` (scheda Soggetti al posto di Formule). ⚠️ Fatti dagli script: ID_VERSIONE solo su ANSC_CFG_UC (senza FK), ALLEGATI_USECASE (PK+FK), SOGGETTI_USECASE (PK, **senza FK**), RICONCILIAZ_DIZIONARI (FK); la baseline dell’atto si ricava da TS_VALIDAZIONE contro ANSC_CFG_VERSIONE.TS_ATTIVAZIONE, che è **una per riga**: una riattivazione la sovrascrive (scritto in 13.3.3, OP-103). Nessuna tabella di configurazione porta COD_ORIGINE (OP-65). ATTO_NUMERO_ANSC e INCARICATO_SESSO non sono negli script; NUM_COMUNALE_ANSC sì, su MATR_USR.ATTO. OP-35 riscritto sulle colonne vere. ⚠️ La v3.65 risultava aperta in Word (`~$`) durante la generazione. I commenti di Word sono **22** (anche nella v3.65).
**v3.65 (`strumenti/v3_65_servizi_numeratore.py`, 27/11) + PROCESSO numerazione v0.6 (`strumenti/proc_num_v0_6.py`, schermate `schermate_numerazione_v0_6.py` → `img/pr6_*`)**: recepito `Sorgenti Documentali/SERVIZI numeratore.md` = [R26] dell'analisi, [R6] del processo (fonte degli sviluppatori). ⚠️ Il servizio si chiama **`be-ansc-numerazione-comunale`** (contesto `/numerazione-comunale`, porta 8086, schema MATR_USR, JWT RestSecurity, ruoli non dichiarati) e ha **SETTE operazioni**: **stacco diretto `POST /api/v1/numeratore`** (anno, quantita; **NON registra nulla**, lo usa la validazione: chiamanti ansc-costruzione-modello e ansc-soggetto) + `/api/v1/numerazione/` richiesta · ricerca (page/size/sortBy/sortDirection, niente anno né idRichiesta) · **riepilogo** (anno precedente e corrente: prossimoNumero, conteggi, buchi) · utilizza (**idAnsc obbligatorio**) · scarta · **ritorna-disponibile** (3→1, 409 se non scartato); PUT → 200 senza corpo; utilizza/scarta **non controllano lo stato di partenza**. ⚠️ **La riga dell'anno NON si crea alla prima richiesta** (creazione automatica disattivata → 404): senza la riga del nuovo anno dal 1° gennaio nessun atto si valida (OP-79 c, NC-12). ⚠️ **OP-106**: i numeri degli atti formati in SIPO (stacco diretto) non passano da DATI_ATTO_ESTERNO, contro il principio «serie verificabile in un luogo solo»; il riepilogo li conta come buchi. OP-79 riformulato; App. B con le sette operazioni (identificativi delle tre nuove «da assegnare»). ⚠️ **Da fare**: riallineare `ansc-numerazione-v1.yaml` (ancora 4 op. su `/api/v1/numerazione-comunale`) e rigenerare la SPEC_API (NC-10). Processo v0.6: tabelle come gli script di collaudo (MATR_USR, PG_ATTO, DT_*), NC-10…NC-12. 23 commenti dell'analisi conservati.
**v3.64 (`strumenti/v3_64_coerenza_cap5.py`, 24/11, dalla v3.63 RISALVATA dall'utente alle 17:59 con tre ritocchi nel cap. 5)**: verifica del cap. «Adeguamenti database» sugli script [R25] — colonne/tipi/chiavi/CHECK tornano, il TESTO no: numero comunale anche su `MATR_USR.ATTO.NUM_COMUNALE_ANSC` (OP-60 riformulato: tre sedi, quale fa fede e chi la scrive), FK verso ATTO assente su ATTO_NASCITA_EXTEND2/ATTO_UNIONE_EXTEND2/ATTO_DELEGA, redattoNellaCasaComunale 0/1, nota ID_USECASE senza formule/interrogazioni, righe CFG e dizionari dell'elenco (V_ANSC_DIZ_VALIDO non negli script), volume 8-30 KB. OP-102 (j)(k)(l). ⚠️ Per confrontare un capitolo con gli script non basta `verifica_ddl.py` (guarda solo le tabelle «Colonna | Tipo»): rileggere anche le frasi. 23 commenti.
**v3.63 (`strumenti/v3_63_ddl_collaudo.py`, 24/11, decisioni utente)**: ⚠️ **SU TUTTE LE TABELLE FANNO FEDE GLI SCRIPT DEGLI SVILUPPATORI** = [R25] «DDL Roma / COLLAUDO - DDL e DML» su Box (app.box.com/folder/433579156431), copia in `Sorgenti Documentali/DDL Roma/COLLAUDO - DDL e DML/` (dallo zip omonimo, fotografia del 24/11): il documento si ritocca, non gli script. ⚠️ **Le tabelle stanno, per ora, in MATR_USR** (non ANSC_USR; OP-104). ⚠️ **L'App. A NON contiene più DDL**: descrizione + tabella «Raggruppamento | Tabelle» (solo nomi). Le estensioni di SIPO `ATTO_{NASCITA,DECESSO,MATRIMONIO,UNIONE,CITTADINANZA,DIVORZIO}_EXTEND2`, `ATTO_DELEGA`, `ATTO_TESTO_FORMULATO` + ALTER (`ATTO.NUM_COMUNALE_ANSC`, `ID_ANPR` su COMUNE/PROVINCIA/CONF_STATO_ESTERO) sono descritte in «Adeguamenti database». Fatti degli script recepiti: il modello evento sta in **`ANSC_PAYLOAD.TXT_PAYLOAD`** (TXT_EVENTO non esiste), ANSC_STATO_ATTO ha PK ID_ATTO_SIPO; ANSC_CFG_UC ha PK `ID` e `ID_USECASE`; tabella `ANSC_CFG_TEMPLATE` (non ANSC_TEMPLATE) senza baseline; **ANSC_CFG_FORMULA non esiste** (OP-51 riformulato); ANSC_CFG_CAMPO con VALORE_DEFAULT e senza ID_VERSIONE; NUMERATORE_COMUNALE torna `pg_atto`/`dt_inserimento`/`dt_aggiornamento`; ANSC_SOGGETTO_IDENTIFICATIVI porta i due codici ANPR, dati anagrafici e ruoli; RICONCILIAZ_DIZIONARI con CONDIZIONE e senza UK; VALORE_DOMINIO PK senza nm_dominio. **OP-102** difetti degli script (CREATE senza parentesi, FK e trigger su `MATR_USR_ATTO(ID_STATO_ATTO)` inesistente, chiave di VALORE_DOMINIO, SOGGETTI_EVENTO senza chiave…), **OP-103** baseline solo in parte negli script (il cap. versionamento ha un paragrafo d'avviso), OP-104 schema, OP-105 tabelle dei documenti di dettaglio non ancora create. ERD rigenerato (`diagrammi_erd.py`, tre fasce operative). ⚠️ **LA CARTELLA `Sorgenti Documentali/DDL Roma/` NON È SU QUESTA MACCHINA E NON È NEL REPO** (verificato il 25/11/2026: non esiste su disco, `git ls-files` non la conosce, nessuna regola di `.gitignore` la esclude — sta solo sul PC master). Quindi la fonte che «fa fede su tutte le tabelle» qui **non è consultabile** e `verifica_ddl.py` non si può rieseguire: o si copia la cartella dal master, o la si riscarica da Box. È lo stesso infortunio di `anpr-9.2.9/` (AN-10), una fonte decisiva esistente in una sola copia locale. Confronto ripetibile: **`strumenti/verifica_ddl.py <cartella script> <analisi.docx> <rapporto.xlsx>`** (lettura tollerante alle parentesi sbilanciate) → `VERIFICA_DDL-Collaudo_ANALISI-v3.62_v0.1.xlsx` (3 fogli). **Esito, da non ricalcolare**: **35 tabelle negli script, 22 anche in App. A, nessuna solo in App. A**; le 13 in più sono le estensioni di SIPO e le tabelle preesistenti (`ATTO`, `COMUNE`, `PROVINCIA`, `CONF_STATO_ESTERO`, `ATTO_TESTO_FORMULATO`, `ATTO_DELEGA`, `SOGGETTI_EVENTO`, i sei `*_EXTEND2`). Su **427 colonne**: 263 uguali, 19 solo negli script, **13 di tipo diverso** (fra cui `COD_QUERY_UC` VARCHAR2(50) contro 20 su `ANSC_CFG_UC` e `ANSC_CFG_TEMPLATE`, `STATO` 100 contro 20 su `ANSC_STATO_ATTO`, `TY_SOGGETTO` 100 contro 30 su `FIRMATARI` e `SOGGETTI_USECASE`, `NR_ANNO_ATTO` NUMBER(4) contro 6 su `PRENOTAZIONE_ATTI`), 2 solo in App. A. ⚠️ I commenti di Word sono **23** (non 27: il numero ripetuto qui sotto era sbagliato), tutti ancorati; tolto il rimando orfano a PC-3, che verifica-conteggi segnalava già sulla v3.62. TOC da rigenerare (F9).
**v3.62 (`strumenti/v3_62_snellimento.py`, 24/11, richiesta utente)**: ⚠️ **la predisposizione dell'ambiente Kubernetes NON sta più nell'analisi: è oggetto di un manuale a parte** (non reintrodurla) — tolto il «duplice obiettivo» dal Contesto, RNF-6 rinvia al manuale, OP-07 «Piattaforma Kubernetes» chiuso, tolti i rimandi al capitolo sul deployment (che non esiste più) e a §5.3; Scopo snellito a tre paragrafi con rinvio a [R14]–[R24]; glossario ripulito (store di stato, registro di emergenza senza «art. 10», concentratore dei dizionari su DOMINIO_DECODIFICA/VALORE_DOMINIO, tolta «Regola»). 27 commenti. ⚠️ Le DDL/App. A/ERD indicate sotto come «v3.62» slittano alla **v3.63**.
**v3.61 (`strumenti/v3_61_documenti_dettaglio.py`, 24/11, decisioni utente)**: recepiti IN SINTESI CON RINVIO i documenti di dettaglio successivi alla v3.60 — [R18] gemellari v1.0 · [R19] annullamento/rettifiche v0.4 · [R16] testo libero v0.7 · [R20] certificazioni v0.8 · [R21] recupero web app v0.3 · [R22] OpenTelemetry v0.4 (⚠️ SOLO citato, nessuna struttura adottata) · [R23] PROCESSO numerazione v0.5 · [R24] STUDIO identificativi v0.5; R14 → back-office v0.11. Decisioni: annotazioni (ANSC_ANNOTAZIONE*) in **MATR_USR** con legame verso lo store dichiarato fra schemi; **/finalizzaAtto a DEFINISCI per l'atto cominciato in SIPO (UC di servizio), MAI all'acquisizione di un atto nato sulla web app** (scheda essenziale; completa solo per UC ordinari configurati) → OP-66 chiuso; R012 ammessa per i gemelli del caso 1. Nuovo cap. **«La certificazione degli atti formati in ANSC»** (prima della numerazione) + **PC-11** + **RF-23**; «Atti a Testo Libero» riscritto sulla strategia adottata (figura `testo_libero/strategia_adottata.png`); nuovo § «La rettifica tecnica e il riallineamento» e aggancio riscritto su due vie; § R009 parto plurimo riscritto sui due casi; nell'atto firmato «due percorsi» + § annotazioni rettificative art. 98/95; inventario «Uso nel disegno» = **36 operazioni, 15 servizi su 25**; OP-80…84 spostati nel registro; OP-31/66/84 chiusi; **OP-86…OP-101** nuovi; 3 categorie di eccezione. ⚠️ **NON ancora fatto (v3.62, con lo script DB che l'utente sta recuperando)**: App. A e tabelle descrittive (ANSC_SOGGETTO_ATTO, ANSC_ANNOTAZIONE*, ANSC_CERTIFICATO, COD_FASE/COD_PAGINA_RIPRESA/fasi di audit nuove, canale WEBAPP, stato WA), **difetto della DDL di ANSC_STATO_ATTO** (PK su ID_ATTO_SIPO chiamata PK_MATR_USR_ATTO, parentesi mancanti, manca TXT_EVENTO; FK di ANSC_LOG_AUDIT e forzatura_validazione su ID_STATO_ATTO inesistente = OT-16/GE-14), ERD; operazioni nuove in `ansc-v1.yaml` + SPEC. Sintesi del confronto: scratchpad di sessione `confronto/SINTESI_lacune.md` (volatile). 27 commenti preservati, TOC da rigenerare (F9).
**v3.60 (`strumenti/v3_60_allinea_validazione.py`, 08/11, richiesta utente)**: allineati alla pagina «Anteprima · Validazione» [R17] il primo paragrafo del § «Il passo «VALIDA»» (la pagina valida all'apertura; ritorno ai dati fino alla firma USC come in «Le quattro fasi»), la nota sulla forzatura (ora «La forzatura.») e il § «Il codice di forzatura»: ⚠️ **la forzatura è un SECONDO passaggio** — ANSC restituisce il forcingCode con le anomalie superabili, l'ufficiale ripete R009 con il codice (non più «prima che ANSC risponda», non più «prossima release»). OP-21 riformulato, **OP-77 chiuso**. Le incoerenze segnalate sotto per la v3.59 sono quindi risolte. ⚠️ Le tabelle «# | Tema | Questione | Stato» sono più d'una (c'è anche quella di OP-80…84): selezionare per contenuto.
**v3.59 (`strumenti/v3_59_anteprima_validazione.py`, 08/11, solo additivo, 27 ancore)**: nel § «Il passo «VALIDA»» dopo la nota sulla forzatura, la pagina «Anteprima · Validazione» in sintesi (R009 automatica all'apertura, modello evento per sezioni con check, esito nella forma della risposta ANSC, forzatura con pulsante e finestra, messaggio di esito) + figura `av2_2_ko_errori.png` + **[R17] = WORKFLOW v0.x** (corrente v0.6). Le incoerenze col testo dell'utente (pagina finale, forzatura «prima che ANSC risponda») sono state risolte nella v3.60.
**v3.58 (`strumenti/v3_58_rinvio_testo_libero.py`, 07/11)**: il cap. «Atti a Testo Libero» rinvia in testa al documento specifico `ANALISI_Atti-Testo-Libero_SIPO-ANSC_v0.x.docx` [R16] (corrente v0.5) e conserva l'impostazione iniziale; tolta l'affermazione «trascrizioni a testo libero interamente in SIPO». 27 ancore di commento.
**v3.57 (`strumenti/v3_57_casi_uso_servizio.py`, 07/11, interventi solo additivi, 27 ancore di commento)**: ⚠️ **COMUNICAZIONE ANSC sui casi d'uso di servizio** (`Sorgenti Documentali/Comunicazione_ANSC_Casi-uso-servizio_servizi-cooperativi.txt` = [R15], = voce «ID 120» del rilascio 1.33.0): **dal 09/09/2024 i 10 UC di servizio delle DICHIARAZIONI non sono disponibili tramite servizi cooperativi** (solo web app, con il motivo indicato dall'ufficiale); **restano cooperativi i 5 delle TRASCRIZIONI** (1399, 2299, 339999, 439999, 52999) e i 10 delle annotazioni, per la fase ibrida. Non generano annotazioni automatiche, non controllano i metadati, non predispongono le comunicazioni anagrafiche; ANSC suggerisce servizi di recupero degli atti fatti sulla web app (= l'aggancio). Conseguenze: il UC di servizio non è più il veicolo del rientro delle dichiarazioni dal gestionale (`motivoRecupero` nel mapping solo nei _999 e in UC di annotazione _998) → **OP-85**; parto plurimo con 11999999 da riverificare (OP-46). [R16] = `ANALISI_Atti-Testo-Libero_SIPO-ANSC_v0.4`. ⚠️ `verifica-conteggi.py`: `definiti()` ora unisce TUTTE le tabelle con l'intestazione del registro (la tabella OP-80…84 del cap. annullamento nascondeva il registro: 79 falsi KO). ⚠️ La testata di pagina dell'analisi scrive «Versione 3.xx», che `frontespizio()` non riconosce.
**DISEGNO_Back-Office_ANSC_v0.10** (`strumenti/bo_v0_10.py`, figure `strumenti/pagine_bo_v5.py`, **corrente**): riallineato alla v3.40 — nuova pagina **«Identificativi dei soggetti»** (area operativa, dopo «Allegati dell'atto», Figura 12): in testa i conteggi Discordante/Non numerico/Assente in anagrafe, elenco su `ANSC_SOGGETTO_IDENTIFICATIVI`, confronto ANAG_USR.SOGGETTO ↔ risposta R005 letta dall'audit; ⚠️ **in sola lettura, non scrive sull'anagrafe** (regola «solo se vuoto»); ⚠️ **la consultazione R005 con la scelta fra più risultati sta nel riepilogo dei soggetti di SIPO, NON nel back-office**. Dettaglio dell'atto con scheda **«Soggetti»** (`bo_atto.png` rigenerato da `pagine_bo_v5.atto`, che aggiunge la linguetta). **20 pagine** + postazioni, copertura a **21 tabelle** + ANAG_USR.SOGGETTO in lettura; figure 1…29; **BO-31** (il contratto `ansc-v1.yaml` non ha operazioni per la consultazione dei soggetti né per la pagina → da aggiungere e rigenerare la SPEC), **BO-32** (manca uno stato di «discordanza esaminata»). 2 commenti preservati.
**DISEGNO_Back-Office_ANSC_v0.9** (`strumenti/bo_v0_9.py`, figure `strumenti/pagine_bo_v4.py`): numerazione riallineata a Side e a `num-ansc-sipo` — **due pagine** «Numerazione comunale — richiesta» (stacco + **registrazione a posteriori** = `creaNumero`) e «— ricerca e consultazione» (in testa le **serie dell'anno con i buchi**, CREA SERIE solo amministratore); adattamenti a Side dichiarati (stati finali, idAnsc per «Utilizzato»; registrazione del numero effettivamente usato invece della richiesta che «coinciderà»); copertura a **20 tabelle**; **19 pagine** + postazioni; figure 1…28; BO-3/BO-4 chiusi, **BO-30**; [R11] = documento Side sulla numerazione. Verificata SOGGETTI_USECASE: c'era tutto tranne la riga di `mfe-configurazione` nella tabella delle unità di rilascio (corretta, e `bo_mfe.png` rigenerato con il servizio num-ansc-sipo). ⚠️ `pagine_bo.py` non rigenera più `bo_numerazione.png`. ⚠️ L'analisi del front-end v0.6 conta ancora diciassette pagine del back-office.
**DISEGNO_Back-Office_ANSC_v0.8** (`strumenti/bo_v0_8.py`, figure `strumenti/pagine_bo_v3.py`): «Allegati dell'atto» rifatta sul processo di Side (6 stati, INVIA/VERIFICA esclusivi, descrizione libera 998, attestazione in sola lettura); **nuove pagine «Allegati per caso d'uso», «Soggetti per caso d'uso», «Caricamento da file»** (formato = esportazione di Side ricavato dal CSV: intestazione coi nomi della DDL, virgola, doppi apici, vuoto=null; modalità «sostituisci per UC» predefinita o «aggiungi e aggiorna»; solo simulazione predefinita; i campi tecnici del file NON si riportano, si registra chi carica; il verbale in figura è calcolato dal CSV vero da `verbale_soggetti()`); scheda «Soggetti» nel dettaglio UC; 18 pagine + postazioni; 18 tabelle del modello coperte (ANSC_CFG_DOMINIO_SIPO «nessuna pagina, per decisione»); figure 1…27; BO-27 (valori soggetti non documentati), BO-28 (chi carica da file), BO-29 (formato/contenuto di ALLEGATI_USECASE da chiedere a Milano). ⚠️ I commenti di Word del back-office sono **2** (non 6). ⚠️ `pagine_bo.py` non rigenera più `bo_allegati.png`. Metodo: dopo ogni modifica il TOC
va rigenerato in Word (F9); ⚠️ `/usr/bin/python3` non parte (licenza Xcode): usare
`/Library/Developer/CommandLineTools/usr/bin/python3`.

**v2.0 = correzione di impianto sostanziale (NON reintrodurre il modello v1.0).** La v1.0 disegnava la
scrittura verso ANSC come **corsia asincrona non presidiata** (outbox→worker→backoff→DLQ→sweep), copiata
da ANPR. **È SBAGLIATO**: ANSC è presidiato. Tre motivi verificati sui sorgenti `ansc/docs/` (contratto
1.53.0): (a) **R009 non è un dry-run** — `/validazione/evento` deposita la bozza e restituisce `idAnsc`
(id nazionale); R011 `/evento/elimina` la cancella logicamente; (b) **la firma R007 richiede OTP per
singolo atto** (`ParametriFirma.inputFirma3`) → non automatizzabile; (c) la modalità **M2M** (Allegato 4
D.M. 18/10/2022) è solo per **letture/code** (es. scarico comunicazioni). **NON esiste** chiave di
idempotenza ANSC (`idOperazioneComune` = tracciamento), né batch, né caricamento del pregresso.
Modello corretto (**SIPO-centrico**, deciso con l'utente): l'operatore lavora nelle **maschere SIPO
esistenti**; ANSC è un **passo di finalizzazione** dell'atto (compila → definisci → R009 deposito bozza+idAnsc
→ R007 firma con OTP → atto formato), non un sottosistema attorno a cui riorganizzare il lavoro. La ex-worklist
è **declassata a "store di stato ANSC per atto"** (`ANSC_OUTBOX` = attributo dell'atto, non coda) + vista di
**supervisione**; il back-office è supervisione/eccezioni, non superficie di lavoro. Esiti indeterminati →
**riconciliazione R005/R011, mai retry cieco**; automazione solo su letture (R008/R021/R024/R901/R004/R005).
RF-9 = **pre-filtro** locale, non sostituto di R009.
**Flusso TOKEN OTP (deciso): NON esiste servizio di login.** L'USC genera l'OTP (4h) sulla **web app OTP di
ANSC** (smart card/SPID, dalla postazione, lato FE) → il **FE trasmette l'OTP al concentratore**, che lo
custodisce come risorsa di sessione (USC+postazione). **Il concentratore (BE) costruisce e firma il JWT Bearer
+ JWS Detached** con la **chiave privata del PKCS#12 del certificato server** (payload: sub, postazione, sede
ISTAT, OTP, x5c) e chiama ANSC. **Il FE non parla mai con ANSC né firma.** Acquisizione OTP **lazy** (alla prima
op. senza OTP valido); gestione di scadenza/invalidazione (timeout invalida l'OTP → rigenerazione da web app).
Concentratore `all-ansc-sipo` **rafforzato** (unico luogo dove risiedono PKCS#12 server + OTP di sessione +
registro postazioni; certificato server unico obbligato alla scala di Roma). Fonti: `ansc/docs/Note/SpecificheTecnicheServiziCooperativiJWT`
(OTP 4h, JWT Bearer RFC 6750, JWS Detached, x5c, postazione=CN cert, sede=ISTAT, firma RS256 con chiave privata PKCS#12).

Capitoli v2.0: 1. Scopo (+ «Modifiche rispetto alla v1.0») · 2. Premesse (RF-1…9, RNF; RNF-2 riscritto,
RNF-5 rimosso) · 3. **Vincoli imposti dal contratto ANSC** (NUOVO, 9 sottosezioni, tutto citato) ·
4. Architettura (flusso §3.2 presidiato) · 5. Deployment K8s · 6. Lift-and-shift + disamina · 7. Modello
dati (`ANSC_USR`: outbox→worklist/xref/audit + Configurazione) · 8. Mappatura payload · 9. **Modello di
esecuzione: percorso presidiato in SIPO e sessione OTP** (sostituisce il Worker; include sottosez.
«Il passo Finalizza», «Sessione OTP e token», «Errori in fase di formazione e logiche di recupero») ·
10. Decisioni (PC-1/2/3/5/7; PC-4/PC-6 rimossi) · 11. Sicurezza (+ certificati postazione/server) ·
12. Open Point (**22**) · 13. Back-office ridotto (**vista di supervisione** con wireframe, audit, config,
registro postazioni; niente cruscotto KPI/DLQ/sweep) · 14. Roadmap · App. A (DDL, senza colonne di
ritentativo/DLQ, + **esempio di popolamento Config del pilota**) · App. B (API, **ripulita dai residui
async v1.0**: deposita-bozza → 200 CONFERMATO+idAnsc / 200 KO RIFIUTATA, tracciabilità con timeline reale
R001→R005→R009→R006→R007). **Diagrammi §3.2 e
ciclo di vita: RIFATTI** fedeli alle figure ufficiali ANSC (Figura 4/5, decodifica ANSC_11), PIL arm64.

**Struttura v3.13 (24 capitoli)**: 1. Scopo · 2. Premesse (RF-1…**RF-12**, RNF-1…7) · 3. Vincoli contratto
ANSC · 4. Architettura · 5. Deployment K8s · 6. Porting K8s di SIPO · 7. Disamina difficoltà del porting ·
8. Modello dati · 9. Mappatura payload · **10. Le regole di determinazione e di controllo (NUOVO v3.0)** ·
11. Gestione dei dizionari ANSC (dalla v2.2) · **12. Il versionamento della configurazione (NUOVO v3.2)** ·
13. Modello di esecuzione · **14. Il flusso in ingresso: notifiche, comunicazioni e solleciti (NUOVO v3.3)** ·
**15. Le due superfici: SIPO e la web app ANSC (NUOVO v3.4)** ·
**16. Le funzioni offerte da ANSC (NUOVO v3.5, generato dai contratti)** ·
**17. Schede dei servizi ANSC per lo sviluppo (NUOVO v3.6, 23 sezioni di 2° livello)** ·
18. Decisioni (PC-1/2/3/5/7/8/9/**10**) · 19. Sicurezza · 20. Open Point · 21. Back-office · 22. Roadmap · App. A (DDL: operative, configurazione, **dizionari**) · **App. B (dalla v2.7 = INVENTARIO
delle 45 operazioni, generato dai contratti OpenAPI: convenzioni, contratti e governo, inventario per
componente, corrispondenza servizi ANSC, «che cosa è cambiato»)**. Stato doc **alla v3.13**: 24 cap., 126 tabelle, 20 immagini, 52 OP. ⚠️ **Alla v3.40 corrente:
24 capitoli, 136 tabelle, 34 figure, 74 OP, 17 commenti di Word** (alla **v3.64**: **33 capitoli**, 152 tabelle, 52 figure, 23 commenti, 105 OP — e dalla v3.62 i capitoli sul deployment Kubernetes e sul porting **non esistono più**: non reintrodurli) — e i titoli dei capitoli non sono
più quelli elencati qui sotto: fa fede il documento.
⚠️ **Concentratori = 2, unità di deployment nuove = 3** (i due concentratori + il **processo di
automazione**) + ricevitore notifiche (eventuale, OP-03) + broker (opzionale). La tab. «Componenti»
(§4.3) elenca i componenti **logici** e ha la colonna «Unità di deployment autonoma» che li distingue
dalle parti interne (gestore sessione OTP, client ANSC) e dallo store su Oracle; la tab. «Topologia»
(§5.1) elenca le sole **unità di deployment**. Dalla v2.8 le due tabelle sono riconciliate: non
contare i componenti da una sola delle due.
⚠️ **App. B NON contiene più i JSON di richiesta/risposta**: erano una seconda fonte che divergeva dai
contratti. Il dettaglio delle operazioni sta nei `.yaml` [R7] e in `SPEC_API_Integrazione-ANSC_v0.1.docx` [R8].
Le tabelle di inventario sono **generate** dai `.yaml` (script `aggiorna_v27.py`, **perso con lo
scratchpad**): se cambiano i contratti, vanno rigenerate — riscrivendo lo script in `strumenti/`, non
ricopiando a mano.

**Vista di supervisione (cap. Back-office)**: worklist delle **eccezioni** (atti non conclusi nel percorso
ordinario), NON superficie di lavoro (quella = maschere SIPO). Categorie = tassonomia errori: Da riprendere
(R005→R007), Indeterminati (R005→R011), Rifiutati validazione (correggi+rideposita), Bloccati allegato/soggetto,
Firma non riuscita. Dettaglio atto = stato reale R005 + timeline audit + **azioni contestuali determinate dallo
stato**. Wireframe PIL `bo_supervisione.png`. **Ripartizione firma/ruoli TAGLIATA → OP-22** (l'utente deve
chiedere all'organizzazione: deleghe di firma); categoria «Bloccati su soggetto» condizionata a **OP-20** (R018).

**Configurazione = risposta alla pre-verifica (RF-9, già nell'impianto)**: `ANSC_CFG_OPERAZIONE` (una riga
per atto = evento×operazione×casistica) + `ANSC_CFG_CAMPO` (`CAMPO_ANSC ↔ CAMPO_SIPO`, `FLG_OBBLIGATORIO`,
`COND_OBBLIGATORIETA`, `COD_DECODIFICA_ANSC`, `MESSAGGIO`). `/ansc/preverifica` legge CFG_CAMPO → errori
campo-per-campo. ANSC nel `model_evento` NON dichiara obbligatorietà (tutti opzionali): sta in R023/R009, la
config la materializza localmente. **Struttura c'è, manca il CONTENUTO = OP-14.** App. A ha ora un **esempio
di popolamento pilota** (morte/DICH_ABITAZIONE/Morte_001: INSERT operazione + 16 righe CFG_CAMPO; col.
ATTO_DECESSO verificate, SOGGETTO/dichiarante/sede indicative → OP-14). NB: **R002 = certificazione, NON
deposito** (il deposito è R009) — verificato negli OpenAPI, corretto ovunque nel doc.

**DIZIONARI ANSC — RF-10, secondo componente `dec-ansc-sipo` (cap. 10, dalla v2.2; separazione resa
esplicita ovunque nella v2.6).** ⚠️ **Il sistema è diviso in due parti, non confonderle**: la **parte
operativa** (`all-ansc-sipo`: pre-filtro RF-9, sessione OTP, orchestrazione R009→R007) e la **parte
dizionari** (`dec-ansc-sipo`: recupero delle decodifiche via **R901 su comando manuale**, mai schedulato,
e carico in `ANSC_DIZ_CATALOGO`/`_VALORE`/`_CARICAMENTO`). Il componente dizionari **non detiene il PKCS#12
e non costruisce token**: chiama R901 **per il tramite di `all-ansc-sipo`**, che resta l'unico luogo della
firma JWT/JWS. Tre motivi della separazione: ciclo di vita diverso (operazione lunga e rara vs sessione
sincrona presidiata), consumatori diversi (i dizionari servono a **tutto SIPO**), dominio di guasto diverso
(un aggiornamento fallito non deve impedire la formazione degli atti). **Fruizione da SIPO = base dati, non
API**: vista `V_ANSC_DIZ_VALIDO` (applica la validità temporale) raggiunta **per sinonimo con grant di sola
lettura**; gli endpoint `/ansc/v1/dizionari/*` servono back-office e diagnosi, NON le maschere. Scelta
motivata in **PC-8**, che ne dichiara anche la tensione con la critica al «DB come bus di integrazione»
del cap. 7. Il raccordo `ANSC_CFG_CAMPO.COD_DECODIFICA_ANSC` → catalogo è **per valore, senza FK, di
proposito** (una FK riunificherebbe i domini di guasto). I dizionari **non sostituiscono le `CONF_*`** e
**non portano comuni/province/stati/nazionalità** (titolarità ANPR, restano in `ANAG_USR` → la traduzione
degli stati passa sempre per `CONF_STATO_ESTERO.CODICE_ANPR`). RF-10 è **prerequisito di Fase 1** della
roadmap: senza dizionari in locale il pre-filtro RF-9 non funziona.

**SPECIFICA DELLE API DI TUTTI I POD (20/08/2026)** — metodologia: **`Documenti finali/Naming_convention_X_API_v1.00.docx`**
(scheda di operazione = **15 elementi obbligatori**, Tavola 9; vocabolario chiuso dei verbi, Tavole 7-8;
**«il manuale di riferimento non si redige: si genera»**, §6.1; il documento OpenAPI è la **fonte
autoritativa dei nomi**). Prodotti: **`ansc-v1.yaml`** (`all-ansc-sipo`, 34 op.), **`ansc-dizionari-v1.yaml`**
(`dec-ansc-sipo`, 6 op.), **`ansc-automazione-v1.yaml`** (processo di automazione, 5 op.) = **45 operazioni**;
**`SPEC_API_Integrazione-ANSC_v0.1.docx`** generato da **`genera-spec-api.py`**.
**Decisione di impianto: UN SOLO contesto `/ansc/v1` + UN contratto per pod.** Il percorso esprime il
**dominio**, non il modulo — principio di *opacità dell'implementazione* dello standard: «i nomi non
esprimono né il nome della tabella, né quello della classe, **né quello del modulo**». Il contratto invece
segue il deployable, perché con esso è versionato. Il **ricevitore notifiche non ha contratto**: realizza un
contratto di terzi (ANSC), fuori dal perimetro dello standard.
**Operazioni progettate ora perché MANCAVANO in App. B della v2.6**: **`firmaAtto`** (R006/R007 — mancava
proprio il passo che *forma* l'atto), allegati (`creaAllegato`/`elencaAllegati`/`leggiAllegato` = R001 +
attesa della scansione antivirus), **`PUT /ansc/v1/sessione`** (consegna dell'OTP dal FE al concentratore,
prevista dall'architettura ma senza interfaccia), `annullaAtto` (R011), `creaPostazione`, e l'intero pod di
automazione. **Correzioni di conformità**: `GET .../riconciliazione` → **`POST .../riconciliazioni`** (una
GET non può modificare lo stato, RFC 9110); rimossa `POST /back-office/atti/{id}/verifiche`, duplicato
funzionale della preverifica. **3 scostamenti dichiarati** (nome dei file di contratto, segmento di
raggruppamento `back-office`, sottorisorsa generica `azioni`) e **7 punti aperti PS-1…PS-7**; il più pesante
è **PS-1 = OP-23** (senza OTP per letture/code: è *condizione di esistenza* del pod di automazione).
**Lacuna dello standard rilevata applicandolo → PS-6**: il segmento `back-office` non è né contesto né
collezione e la regola di composizione dell'URI (§3.1) non lo contempla, pur essendo introdotto dal cap. 6
dello standard stesso.

**REGOLE E NOMENCLATURA UC/MODELLO (v3.0-3.1, 25/08/2026) — cap. 10, RF-11, PC-9.**
⚠️ **Nomenclatura vincolante**: **UC** = struttura di **ANSC** (codice numerico 11111000, codice motore
`Dic_Nasc_001`); **Modello** = struttura del **Comune di Roma** (`CONF_TIPO_ATTI.ID_MODELLO_ATTO`, con la
maschera in `MASCHERA_UI`). Rinominati `COD_CASISTICA`→**`ID_MODELLO_ATTO`** e
`COD_EVENTO_ANSC`→**`COD_UC_ANSC`**; «caso d'uso»→«UC». NON toccare «modello dati», «modello evento»,
«modello di esecuzione»: designano altro.
**Il problema**: la corrispondenza Modello→UC **NON è biunivoca**. Ricognizione nascite
(`Sorgenti Documentali/Nascite_ANSC_07.08.2026.xlsx`, 4 fogli = 4 cluster): **102 UC**, di cui **90 su 15
Modelli** (rapporto 6) e **12 senza Modello**. Es.: Modello 30 + tipo atto 1515 → `Dic_Nasc_001/002/003`
secondo **`FLG_NATO_MORTO`** e **`FLG_MORTO_PREDENUNCIA`** (entrambi `CHAR(1)` S/N, e ⚠️ **stanno sul
SOGGETTO, non sull'atto** → `AttoNascitaSoggettoModel`; da qui OP-31 sul parto plurimo).
**⚠️ SIPO HA GIÀ UN MOTORE DI REGOLE** (DBD §2.2.10-16): `CFG_RULEAPP_FORMULA`, `CFG_RULEGEN_FORMULA`,
**`CFG_MAP_RULECTL_MODELLO`** (associa rule↔Modello!), con `FLG_MANDATORY` (AND) / `FLG_AGGREGATE` (OR) e
`ID_RULE_GEN` documentato come **«RULE per sottocasistiche»**. Le sue rule sono però **script in
`SCRIPT_EXECUTION VARCHAR2(4000)`** e stanno in `MATR_USR`.
**Decisione PC-9**: si riusa la **semantica** (3 specie, MANDATORY/AGGREGATE, concatenamento) ma con
**condizioni dichiarative** `campo/operatore/valore` in `ANSC_USR` → nuove **`ANSC_CFG_REGOLA`** +
**`ANSC_CFG_REGOLA_CONDIZIONE`**. `ANSC_CFG_OPERAZIONE` guadagna **`ID_MODELLO_ATTO VARCHAR2(5)`**
(era `COD_CASISTICA VARCHAR2(30)`), **`ID_CONF_TIPO_ATTO`** e **`MASCHERA_UI`** — i tre campi
confermati dall'utente; la chiave di unicità resta per Modello, perché la riga è una per Modello e
la scelta fra i suoi UC spetta alle regole. Scartati: motore di mercato (le condizioni sono congiunzioni di uguaglianze:
nessuna inferenza) e riuso diretto delle `CFG_RULE*` (script non manutenibili dai funzionari → RF-11;
`MATR_USR` riunificherebbe i domini di guasto di PC-8). Prezzo accettato: **niente espressioni composte**
— AND implicito fra le condizioni, OR = due regole. Guadagno: la regola è **un dato**, quindi verificabile
per **copertura e mutua esclusione** (è ciò che avrebbe intercettato le 12 incoerenze → OP-33).
**La preverifica diventa a DUE FASI**: (1) regole di DETERMINAZIONE → sceglie l'UC; (2) campi obbligatori
dell'UC + regole di CONTROLLO. Le regole si valutano **nel concentratore**, non in PL/SQL (il DB come
luogo di logica è il rischio trasversale del cap. 7). Le GENERAZIONE calcolano i derivati alla costruzione
del payload. Governo: **funzionari del Comune** dal back-office (schermata «Regole» con copertura,
mutua esclusione e **simulazione** su atto reale), versionamento bozza→attivazione come la Configurazione.

**⚠️ QUALE STANDARD DB VALE — v1.01, NON v1.00 (verificato 25/08/2026).** I due documenti prescrivono
per il **modello fisico** regole **incompatibili**: v1.00 = `COD4_nome_SUFFISSO` (ANA/DAT/TYP/STO/CNF),
colonne `codice_tabella_nome`, PK `codice_tabella_PK`; **v1.01 = grammatica a prefissi**
`ANSC_[MARCATORE_]nome`, colonne `PREFISSO_RUOLO_nome`, PK `PK_nome_tabella`. Contro la v1.00 lo schema è
**non conforme su 11 tabelle su 11**. Vale la **v1.01** (`Documenti finali/Naming_convention_X_DB_v1.01.docx`,
citata come **[R5]**): non è una revisione minore — dichiara che «la v1.00 non trattava gli oggetti diversi
da tabelle, colonne, chiavi e indici» e **contiene un capitolo su `ANSC_USR`** (verifica condotta sulla v2.2
dell'analisi, allineamenti recepiti nella v2.3). ⚠️ Se il Comune imponesse la v1.00 non sarebbe una rinomina
ma un rifacimento: da decidere prima di procedere.
**Regole della v1.01 da applicare** — Tavola 1 marcatori di tipo: `(assente)`=dati operativi · `ANA`
anagrafica · `CFG` configurazione · `DIZ` dizionario · `STO` storico · `LOG` log. Tavola 2 prefissi di
colonna: `ID_ COD_ DESC_ FLG_ DATA_ NUM_ TXT_ UTENTE_` (assenti solo per stati/fasi/esiti). Tavola 3:
`PK_ FK_ UK_ CK_ IX_`. Tavola 4: `V_ MV_ SEQ_ TRG_ PKG_ PRC_ FNC_ JOB_ RL_`. **Chiave surrogata = `ID_` +
nome tabella SENZA prefisso di modulo E SENZA marcatore** (la Tavola 9 dichiara conforme `ID_AUDIT` per
`ANSC_LOG_AUDIT`) → `ID_OPERAZIONE`, `ID_CAMPO`, `ID_CATALOGO`, `ID_REGOLA`. Campi tecnici (Tavola 6):
`DATA_INS`/`DATA_UPD`/`UTENTE_INS`/`UTENTE_UPD` su operative e configurazione, log esentata.
**v3.1 = allineamento**: `ANSC_REGOLA`→**`ANSC_CFG_REGOLA`**, `ANSC_REGOLA_CONDIZIONE`→
**`ANSC_CFG_REGOLA_CONDIZIONE`**, `ANSC_UC`→**`ANSC_ANA_UC`** (mancava il marcatore); chiavi
`ID_CFG_OPERAZIONE`→`ID_OPERAZIONE` e `ID_CFG_CAMPO`→`ID_CAMPO`; prefissi `COD_CAMPO_DESTINAZIONE`,
`TXT_ESPRESSIONE`, `NUM_PRIORITA`; campi tecnici aggiunti a `ANSC_DIZ_VALORE` e `ANSC_DIZ_CARICAMENTO`.
⚠️ **NON rinominate** ~20 colonne preesistenti senza prefisso di ruolo (`DESCRIZIONE`, `MESSAGGIO`,
`VALORE`, `CAMPO_SIPO`, `MASCHERA_UI`, `SERVIZIO_ANSC`…): ricorrono su più tabelle e una rinomina parziale
peggiorerebbe la coerenza → **OP-35**, da fare in un solo intervento.

**⚠️ IL MODELLO DATI DELLA CONFIGURAZIONE È IN TRE MONDI (v3.0). Non agganciare i campi al Modello.**
`ANSC_CFG_OPERAZIONE` = **lato Comune**, una riga per Modello (evento, operazione, `ID_MODELLO_ATTO`,
`ID_CONF_TIPO_ATTO`, `MASCHERA_UI`) · `ANSC_CFG_REGOLA` = **il ponte** (Modello → UC secondo i dati) ·
**`ANSC_ANA_UC`** = **lato ANSC**, catalogo degli UC (codice, `COD_MOTORE`, descrizione, famiglia), e
**`ANSC_CFG_CAMPO` pende da `ANSC_ANA_UC`** (FK `ID_UC`, non più dall'operazione).
**Perché**: l'obbligatorietà è dichiarata **per UC** e differisce fra UC dello stesso Modello — verificato
su **15 Modelli su 15**, in media 4 insiemi distinti ciascuno (es. Modello 30 → 44/45/46 campi). ⚠️ **Correzione (06/09)**: `luogoFiliazione` è obbligatorio
in `Dic_Nasc_001` (nato vivo) **e in `Dic_Nasc_002` (nato morto)**, e NON in `Dic_Nasc_003` (nato vivo
e poi deceduto) — verificato riga per riga sul mapping. È l'**unico** campo che distingue i tre UC.
Agganciare i campi al Modello costringerebbe a scegliere un solo insieme e perdere gli altri.

**⚠️ ALLEGATI PER UC — `ANSC_CFG_ALLEGATO` (v3.11, 28/08/2026, cap. Mappatura, OP-50/51).**
**Il problema**: un Modello indirizza a UC diversi secondo i dati, e **ogni UC richiede allegati diversi**
→ l'elenco dei documenti dipende dall'**UC determinato**, non dal Modello.
⚠️ **QUASI TUTTO SI EREDITA DA ANSC, dallo STESSO file che già importiamo per i campi**: il tracciato del
mapping ha una sezione **«Allegati»** con le stesse colonne di obbligatorietà e condizione. Numeri
verificati: **346 UC su 374** dichiarano allegati · **1.569 righe** · **320 obbligatorie** · **499 con
condizione** · **125 descrizioni distinte** · dizionario dei tipi **ANSC_09 = 128 valori** (+ ANSC_08 stati,
ANSC_10 formati). ⚠️ **Le condizioni hanno la stessa grammatica delle regole** (`campo,operatore,valore`,
es. `evento.datiEventoCittadinanza.tipoDichiarante,=,3`) → **le valuta lo stesso motore, senza scrivere
nulla di nuovo**.
**Che cosa NON si eredita** (poco, ed è OP-50): il **raccordo descrizione→codice ANSC_09** — 119 su 125
combaciano **dopo aver normalizzato accenti, apostrofi tipografici e spazi**, ne restano **6** da raccordare
a mano una volta sola; e il **contrassegno di inclusione nell'attestazione di conformità**
(`flagInclusoAttConformita` in `ModelAllegatoRif`), che il mapping non dichiara ed è scelta del Comune.
**Tabella nuova `ANSC_CFG_ALLEGATO`**: pende dall'**UC** (FK `ID_UC`) e dalla **baseline** (FK
`ID_VERSIONE`), come `ANSC_CFG_CAMPO`; UK `(ID_VERSIONE, ID_UC, DESCRIZIONE)` — la chiave è la
**descrizione**, perché è così che il mapping li nomina. **Niente schermata nuova**: «Campi per UC» diventa
**«Campi e allegati per UC»** e la stessa importazione popola entrambe.
⚠️ **LACUNA ADIACENTE — LE FORMULE**: il mapping dichiara anche le **formule ministeriali** per UC
(**366 UC su 374, 233 formule distinte**, con una colonna di note sull'obbligatorietà) e **non le
configuriamo**. Le decodifiche ANSC_119/120 hanno **2 valori ciascuna** e **non sono** quel catalogo →
**OP-51**.

**⚠️ IL MODELLO EVENTO È LA SPINA DORSALE — cap. 9, §«Il modello evento» (v3.13, 03/09/2026).**
⚠️ **Equivoco da non ripetere: NON esiste una struttura di payload per UC.** `openapi/model_evento.yaml`
è **un solo albero**, radice unica `ModelEvento`, e vale per tutto lo stato civile. Cifre **verificate**
(non stimarle di nuovo): **90 schemi**, **3.734 righe**, **111 proprietà di primo livello** (57 scalari,
47 oggetti, 7 liste), **8.256 percorsi distinti** (espansione ricorsiva, liste contate una volta,
ricorsione troncata alla ripetizione di uno schema; **7.190** escludendo i rami `*ML`), **382 riferimenti
interni** (`ModelSoggetto` e `ModelAttoCollegato` **49 volte ciascuno**, `ModelEnteDichiarante` 31),
**38 schemi ML su 90**, **19 occorrenze di `deprecated: true`** (⚠️ 6 al primo livello; contarle con
`grep`, non con un parser che guardi solo `properties`: **2 sono annidate in `allOf`** — ci sono cascato).
**16 contratti su 25** lo referenziano, **10 lo usano intero** (R004/R005/R009/R010/R011/R013/R015/R016/
R017/R020); `ModelEventoRidotto` (27 proprietà) sta in R005.
**È un superset discriminato**: `idUsecase` sceglie il caso, la forma non cambia; **nessun `oneOf`, nessun
`discriminator`, nessun campo obbligatorio a livello di schema** → **chi valida deve conoscere l'UC**.
I 374 UC usano **2.958 percorsi distinti = 35,2 %** dell'albero (40,5 % senza i rami ML); per singolo UC
da **14 a 674**, mediana **154**.
**Conseguenza di disegno**: il payload **non si costruisce per UC**, si costruisce **una volta sull'albero**
e si riempie dalla configurazione → **un solo adattatore di mappatura**, non uno per famiglia. Ogni ramo
`if` per famiglia è configurazione mancata.

**⚠️ CONTROLLO DI RISOLVIBILITÀ MAPPING↔MODELLO (v3.13) → OP-52.** Risolvendo `Binding Object`+`Binding
Field` sull'albero: **2.958 percorsi distinti, 2.910 risolti, 48 no** (232 occorrenze, 55 UC; **nessuno
tocca la morte**, quindi il pilota è salvo). Due classi, e **solo la prima si risolve da sé**:
(a) **indice di lista omesso** — 4 percorsi, 157 occorrenze, tutti `evento.datiAnnotazione.*`, che nel
modello è una **lista** di `ModelDatiAnnotazione`: la normalizzazione degli indici li risolve;
(b) **divergenza vera** — 44 percorsi, 75 occorrenze: **37 sotto `datiEventoMatrimonio.regimePatrimoniale`**
(`ModelRegimePatrimoniale` ha 14 proprietà e **non ha `assistenteLegale`**), `formatoDataEvento`/
`idFormatoDataEvento` (⚠️ il **changelog 1.53.0 li dichiara aggiunti a `ModelMatrimonio` e non ci sono**),
`datiEventoUnioneCivile.appartenenzaCognomeComune`/`posizioneCognomeComune` (UnCiv_009),
`trascrizioneUnioneCivile.sessoPrima`/`sessoDopo` (Trascr_UnCiv_006),
`trascrizioneCittadinanza.altraCittadinanzaRiacquistata` (Citt_024).
⚠️ **Regola di disegno scritta nel documento: i riferimenti non risolti si RIPORTANO, non si scartano**
— scartarli in silenzio dà una configurazione che *sembra* completa.
⚠️ **E la colonna SIPO si RIPORTA dalla versione attiva** a ogni rigenerazione: è l'unico lavoro umano
accumulato e l'unica cosa che una reimportazione può distruggere.

**LE FONTI DELLA CONFIGURAZIONE (tabella in cap. 9, v3.13) — nessuna si redige, tutte si importano**:
`openapi/model_evento.yaml` (struttura) · `openapi/R001–R024, R901` (25 contratti → `SERVIZIO_ANSC`) ·
`Mapping_casi_uso/3_dec_use_case.csv` (ANSC_03 → `ANSC_ANA_UC`) · `Mapping_casi_uso/<famiglia>/<motore>.csv`
(**374 file, 67.674 righe, 7 colonne** → `ANSC_CFG_CAMPO` + `ANSC_CFG_ALLEGATO`) · `changelog_mapping.md`
(66 revisioni) · `Decodifiche/` (145 file → `ANSC_DIZ_*` **via R901**, i CSV sono il riscontro) ·
`Changelog.md` (194 rilasci) · **`CONF_TIPO_ATTI` di SIPO** (l'unica fonte del Comune → `ANSC_CFG_OPERAZIONE`).
**Il lavoro umano è dove le fonti tacciono, e sono tre cose**: completare la **colonna SIPO**, raccordare
le **6 descrizioni di allegato** senza tipo (OP-50), scrivere le **~374 regole** di determinazione.

**⚠️ ERD E CHIAVI (v3.10, 28/08/2026) — cap. Modello dati, §«Schema delle relazioni» e §«I legami con
SIPO»** (diagrammi PIL `erd_ansc_usr.png`, `erd_legami_sipo.png`; lo script `diagrammi_erd.py` è **perso con
lo scratchpad** — le sue primitive sono in `strumenti/diagrammi_comune.py`, `scheda()` in particolare).
⚠️ **L'ERD VA RIGENERATO A OGNI MODIFICA DEL MODELLO DATI**: è già successo due volte di lasciarlo
indietro (la v3.11 aggiungeva `ANSC_CFG_ALLEGATO` e la figura restava quella della v3.10 — se ne è
accorto l'utente). **Modello dati e diagramma sono una coppia, non due artefatti.** Per sostituire
l'immagine senza rigenerare il documento si riscrive il blob della parte
(`doc.part.related_parts[rId]._blob = open(png,'rb').read()`): è `sostituisci_immagine()` in
`strumenti/docx_comune.py`.
**FK dichiarate in ANSC_USR: 8** (dalla v3.11 anche `CFG_ALLEGATO.ID_UC` e `.ID_VERSIONE`) — — `LOG_AUDIT.ID_STATO_ATTO`→STATO_ATTO · `CFG_CAMPO.ID_UC`→ANA_UC ·
`CFG_CAMPO/CFG_OPERAZIONE/CFG_REGOLA.ID_VERSIONE`→CFG_VERSIONE · `CFG_REGOLA_CONDIZIONE.ID_REGOLA`→REGOLA ·
`DIZ_VALORE.ID_CATALOGO`→DIZ_CATALOGO. ⚠️ **Le due FK su CFG_OPERAZIONE e CFG_REGOLA sono state aggiunte
dalla v3.10**: disegnare l'ERD ha reso visibile che `ID_VERSIONE` era vincolata solo su CFG_CAMPO.
**TRE riferimenti PER VALORE, e ognuno ha la sua ragione — non sono dimenticanze**: (1)
`COD_DECODIFICA_ANSC`→DIZ_CATALOGO = non riunificare i domini di guasto (PC-8); (2) `COD_UC_ANSC` su
CFG_OPERAZIONE e CFG_REGOLA = si nomina il **codice pubblicato da ANSC**, non la riga locale, così la
configurazione può nominare un UC prima che il catalogo sia ricaricato; (3) **`ANSC_STATO_ATTO.ID_VERSIONE`
= timbro storico**, deve sopravvivere all'archiviazione delle baseline vecchie.
**Legami con SIPO: NESSUNA FK attraversa gli schemi.** Tre escono (`ID_ATTO_SIPO` · `ID_CONF_TIPO_ATTO`/
`ID_MODELLO_ATTO`/`MASCHERA_UI` verso `CONF_TIPO_ATTI` · `CAMPO_SIPO` come testo `TABELLA.COLONNA`), **uno
solo entra**: `V_ANSC_DIZ_VALIDO`, letta per sinonimo in sola lettura. Motivi: domini di guasto separati,
cicli di vita diversi, schemi in esercizio da non toccare.

**⚠️ EMERGENZA — DUE ISTITUTI DA NON CONFONDERE (v3.8, 28/08/2026, RF-15, OP-47/48/49).**
⚠️ **La parola «emergenza» NON compare in nessuna fonte ANSC** (guide, note, contratti, changelog,
decodifiche): il registro di emergenza è un **istituto dell'ordinamento**, non una funzione della
piattaforma. ⚠️ **La citazione «art. 10 del D.M.» delle versioni ≤3.7 NON è verificabile** (il testo del
D.M. non è fra le sorgenti; l'unico «art. 10» presente è del **DL 78/2015**, che istituisce l'ANSC) →
**rimossa ovunque**, sostituita da rinvio a **OP-49**.
**Ma ANSC HA un meccanismo di rientro, che il documento ignorava.** Tre campi del modello evento:
**`motivoRecupero`** (decodifica **ANSC_96**), `descrizioneMotivoRecupero`, **`idAttoCartaceo`** («id Atto
Cartaceo **registro temporaneo**», esempio `123 p1 sA-2025 999999`; aggiunto solo nel **1.41.0, giugno
2025**). ANSC_96 = **6 valori**: **1 Indisponibilità del sistema GESTIONALE** (⚠️ ANSC prevede il caso in
cui a essere giù siamo NOI → risponde a OP-42) · 2 Atto fuori casa comunale · **3 Caso d'uso non previsto
nel sistema centrale** (caso nuovo, si lega a OP-32 dal verso opposto) · 4 Indisponibilità del sistema
centrale · 5 **DISATTIVATO** (fine validità 31/12/1999 < inizio) · 101 ALTRO.
⚠️ **IL VEICOLO DEL RIENTRO È IL CASO D'USO DI SERVIZIO**: `motivoRecupero` è obbligatorio in **10 mapping
su 374**, e sono **esattamente i 10 casi d'uso di servizio** (`*_999*`, `Morte_999` compreso). Non è un
contenitore per casi strani: è il modo in cui ANSC accoglie un atto formato fuori percorso **obbligando a
dichiararne la ragione**.
**MODALITÀ DI EMERGENZA (modello Milano, riferito dall'utente e assunto nel documento)**: ogni atto può
essere messo **temporaneamente** in emergenza, riceve un **id locale** (nessun identificativo nazionale
consumato), le verifiche dipendenti da ANSC sono sospese (**compresa la ricerca del soggetto/comparenti**),
le **letture verso ANSC restano possibili**, **niente carta**. ⚠️ **UNA COSA NON È MAI ESEGUIBILE: la
chiusura/firma dell'atto** — è il vincolo che regge tutto: **in emergenza si PREPARA, non si FORMA**, quindi
non è un registro parallelo ma una minuta.
⚠️ **CORREZIONE FATTA AL MODELLO**: «saltare alcune verifiche» al rientro va spaccato in due. Le verifiche
**locali** si possono saltare (ANSC le rifà al deposito); **la ricerca del soggetto R005 NO**: senza
`idAnscSoggetto` gli automatismi non scattano e serve `/collegamento/evento`, che la nota ANSC definisce
«fortemente sconsigliato». **Al rientro R005 è obbligatoria.**
⚠️ **CHE COSA LA MODALITÀ NON RISOLVE: i TERMINI.** Se il fermo supera il termine, l'atto è tardivo comunque
→ scatta la **comunicazione alla procura** (ANSC_26 tipo 3). È lì che serve il registro di emergenza
dell'ordinamento. **Non confondere i due piani**: è un rilievo da verificazione delle prefetture.
**Store**: 4 colonne nuove su `ANSC_STATO_ATTO` (`FLG_EMERGENZA`, `ID_ATTO_EMERGENZA`,
`COD_MOTIVO_RECUPERO`, `DATA_INGRESSO_EMERGENZA`); **decima** categoria di eccezione «In emergenza da
rientrare». Diagramma PIL: `emergenza.png`. Aperti: **OP-47** numerazione comunale durante l'emergenza (lega
OP-44), **OP-48** termine massimo di permanenza (senza, l'archivio diventa un secondo registro), **OP-49**
base normativa.

**⚠️ PRENOTAZIONE IDANSC / PARTO PLURIMO — §R009 del cap. 16 (v3.7, 27/08/2026).**
⚠️ **`/prenota/evento` NON riserva numeri: CREA GLI ATTI.** La guida: «restituisce gli identificativi unici
nazionali … e **predispone gli atti** di ciascun gemello»; la risposta torna `listaIdEvento` **e**
`listaIdAnsc`. Dopo la chiamata esistono in ANSC **N atti in BOZZA**.
**Perché esiste** (non è la numerazione): `evento.datiDiNascita` porta **`attiGemelliPrec[]`** e
**`attiGemelliSucc[]`** = idAnsc dei fratelli. Il primo atto deve citare l'id del secondo e viceversa, e
ANSC non consente aggiornamenti → **dipendenza circolare**, che solo l'assegnazione anticipata spezza.
**Prassi degli altri comuni (detta dall'utente)**: si prenotano tanti atti quanti i gemelli, poi ciascuno
si **conferma** (compilazione → R009 validazione → firme) **oppure si CHIUDE**. ⚠️ **La chiusura non ha
un'operazione propria: si usa R011** (`/evento/elimina`) → ANNULLATO, e **l'identificativo resta consumato**.
**Sei vincoli operativi verificati**: (1) è il **caso d'uso di servizio `11999999`** → `Dic_Nasc_999.csv`,
e ⚠️ la guida dice «nessun dato obbligatorio salvo l'intestatario» ma il mapping ne dichiara **33** (contro
46 di `Dic_Nasc_001`), obbligatori **in quanto condizionati alla presenza della sezione**; (2) la **minuta
(`composizioneCompleta`) è obbligatoria**, con formule ministeriali 35/36/37 e **gli identificativi dei
gemelli scritti a mano** (errore → solo nota tecnica, quindi web app); (3) **firma dichiarante SOLO
cartacea** (R012 escluso); (4) **un gemello alla volta**, si passa al successivo dopo la propria firma →
trigemino = 3 finalizzazioni, la sessione OTP deve reggerle; (5) **numeri comunali in blocco e in anticipo**
→ aggrava OP-44; (6) ⚠️ **`progressivoGemello` e `numeroGemelli` NON compaiono in NESSUNO dei 374 mapping**
→ la configurazione importata non li avrà mai, li valorizza il concentratore.
**Effetti sul disegno**: N righe in `ANSC_STATO_ATTO` **subito dopo la prenotazione**, in stato **BOZZA**
(possibile perché la v3.4 ha esteso il dominio degli stati); la **chiusura riusa `annullaAtto`**; va
aggiunta al contratto la sola **prenotazione**. **OP-31 PARZIALMENTE RISOLTO** (verso ANSC = **un atto per
nato**); nuovo **OP-46** = `[DA VERIFICARE]` con quale campo la validazione riconosca la bozza prenotata
(`id` o `idAnsc`, entrambi «assegnati dal sistema») — sbagliare non dà errore, dà un **duplicato**.
⚠️ Storia instabile: `idContenitore` «per legare i gemelli» aggiunto nel 1.9.0 e **rimosso senza che il
changelog lo dichiari**; prenotazione corretta nel 1.23.0.

**⚠️ SCHEDE DEI SERVIZI PER LO SVILUPPO — cap. 17 (v3.6, 27/08/2026).** Una **sezione di 2° livello per
ciascuno dei 23 servizi** (esclusi **R022/R023 DMNM**, su indicazione dell'utente), struttura fissa:
spiegazione · tabella operazioni (percorso, che cosa fa, corpo, effetti) · **Prerequisiti** · **Modalità di
adozione** · **Trappole** · **Riferimenti** · **Uso nel disegno**. Fonte: `Caratteristiche_servizi/*.pdf`
(che sono il **rendering dei contratti**: stessa fonte del `.yaml`, non aggiungono nulla) + guide + note.
**Trappole che vale la pena non riscoprire** (tutte verificate): **ANSC_08 stato allegato = 5 valori, e
solo «Inserito» (3) consente di proseguire**; ⚠️ **`idModalitaInput` di R007: «in chiaro» NON sarà
accettato in produzione → usare base64 da subito**, il collaudo negli ambienti inferiori non lo fa emergere;
**R010 anteprima e R011 cancellazione richiedono l'INTERO ModelEvento**, non un identificativo; **R002
certificazione porta `parametriFirma`** → emettere un certificato consuma un OTP di firma; **R018 primo
schema: `properties` accanto ad `allOf` invece che dentro** → alcuni generatori di client la ignorano e
producono una richiesta vuota; **R024: gli schemi di risposta ripetono i campi della richiesta** (residuo
di copiatura, non fidarsi); **R016 rifiuto ≠ scarto in validazione** (lo stato RIFIUTATA non si valorizza
su un HTTP 400); R901 restituisce il contenuto **compresso** per default.
`[DA VERIFICARE]` in R006: se esista un termine per la firma USC dopo quella del dichiarante (il changelog
cita «2 ore», il contratto no).

**⚠️ LE FUNZIONI OFFERTE DA ANSC — cap. 16, inventario GENERATO dai contratti (v3.5, 27/08/2026).**
⚠️ **Non confondere due inventari**: **App. B = le NOSTRE 45 operazioni** (3 pod); **cap. 16 = le 57
operazioni di ANSC** su **25 contratti**. Sono conteggi diversi.
Le tabelle del cap. 16 sono **generate** dai `.yaml` (script `cap_api_ansc.py`, **perso**; dizionario
`CURATE` per la semantica in italiano): **alla revisione dei contratti si rigenerano**, non si ricopiano.
**Nove famiglie funzionali** (somma = 57): Deposito 9 · Firme 7 · Allegati 3 · Consultazione e anteprima 10
· Certificazione 6 · Adempimenti 10 · Ciclo di vita 4 · Canale sanitario DMNM 4 · Configurazione 4.
**Il disegno usa 10 servizi su 25.**
**Caratteristiche trasversali verificate**: **tutte POST**, comprese le letture · **ogni percorso porta
`{version}`** (nessuna eccezione) e **solo 2 operazioni** hanno anche `revision` in query (R005
intestatario, R008 getNotificheByEvento) · testata comune con `nomeApplicativo/versione/fornitore` ·
**nessuna idempotenza** · paginazione uniforme · **21 codici** in `Codici d'errore.xlsx` · **3 ambienti**
(produzione, preproduzione, **mock locale**) · **l'identità viene dal token, non dal corpo**.
**⚠️ R009 — approfondimento**: 3 operazioni (`/validazione/evento` deposita, `/collegamento/evento` è il
**recupero** del CASO 3, `/prenota/evento` per il parto plurimo e **richiede in ingresso i numeri
comunali** → lega OP-31 e OP-44). Il **modello evento** ha **111 proprietà di primo livello**, **48
blocchi**, **19 proprietà deprecate** (fra cui `operatore*`).
⚠️ **Il `forcingCode` è più pericoloso di quanto sembri**: permette di depositare un atto anomalo, **ma**
la nota ANSC dichiara che «per atti anomali il flusso non è stato ancora implementato» → l'atto entra in
ANSC e **il ciclo delle conferme (annotazioni + comunicazione anagrafica) non è previsto**. **OP-21 e OP-41
vanno letti insieme.**
**⚠️ IL DEPOSITO È UNA FAMIGLIA, NON UN SERVIZIO**: **7 operazioni su 6 servizi** portano un evento in ANSC
(R009 validazione, R013 ×2 rettifica/annotazione modificativa, R015 adozione internazionale, R016
provvedimento di rifiuto, R017 correzione di annotazione, R020 adozione multi intestatario). **Il
concentratore ne conosce UNA.** Basta per il pilota, non per il dominio → **OP-45**. È il **quinto**
elemento nuovo per famiglia, che il cap. Roadmap non elencava.

**⚠️ LE DUE SUPERFICI: SIPO E LA WEB APP ANSC — cap. 15, RF-14 (v3.4, 27/08/2026).**
**Visione del Comune (detta dall'utente): il sistema è SIPO-centrico, NON ANSC-centrico.** L'oracolo sono
le tabelle di SIPO; l'atto si registra in SIPO e **poi** si trasferisce ad ANSC via API. La web app ANSC
**copre tutti gli UC e sarebbe un'alternativa completa** al gestionale (l'adesione fa scegliere «web
application **oppure** gestionale comunale»): **Roma l'ha esclusa per ora** — è una scelta **organizzativa,
non tecnica**, e può cambiare.
⚠️ **MA SIPO NON È L'UNICO SCRITTORE VERSO ANSC.** Sei funzioni restano sulla web app comunque:
generazione OTP · **nota tecnica** · **annullamento per inefficacia** · certificati emissibili · allegati
errati · avvisi di sistema. **Le prime tre cambiano stato o contenuto di un atto senza passare da noi.**
**⚠️ DIFETTO CORRETTO NELLA v3.4 — gli stati erano 6 su 11.** `ANSC_11` dichiara **11 stati**; il vincolo
di `ANSC_STATO_ATTO` ne ammetteva **6** e **non poteva registrare `INEFFICACE`**, cioè l'esito di una delle
due funzioni solo-web-app. Mancavano anche `BOZZA`, `FIRMATO PER CONFORMITÀ`, `CANCELLATO`,
`GENERATO DA SISTEMA`, `APPROVATO` (le ultime due servono ora che gestiamo le annotazioni). Ora il CHECK ne
ammette **12** (gli 11 di ANSC + `IN_PREPARAZIONE`, che è nostro e non ha corrispondente). **Lo stato non è
un dato nostro: è una replica di un dato altrui e va accolto per intero.**
**⚠️ SESSIONE OTP: l'unità di verifica è l'AZIONE** (attività avviata da un comando di SIPO, qualunque
sequenza di chiamate ANSC richieda), non la chiamata né l'atto. OTP riusato finché valido. **Timer del
tempo residuo nelle maschere SIPO** (`GET /ansc/v1/sessione` restituisce già `dataScadenza` e
`numMinutiResidui`) + **soglia di guardia**: sotto un margine minimo configurabile (**proposta 15 min**) si
chiede un OTP nuovo *prima* di iniziare, per non rompersi a metà sequenza. ⚠️ Argomento da ricordare: per
la **formazione** la presenza è già provata **due volte** (OTP di sessione + OTP di firma remota Aruba, per
singola firma) → **non serve legare la sessione al singolo atto**; dove la sessione è l'**unica** prova è
nelle azioni dispositive **senza firma** (conferma/rifiuto notifica).
**Riconciliazione: SOLO SU RICHIESTA** (deciso con l'utente) + **adempimento organizzativo**: chi usa la web
app per nota tecnica o annullamento per inefficacia **riconcilia subito dopo** dal back-office. Prezzo
dichiarato: se salta il passo, il disallineamento resta invisibile. Appiglio diagnostico per le note
tecniche: `R005 /consultazione/ansc/evento/note/tecniche`.
**Web app a TUTTI gli USC che formano atti** (deciso): «vai sulla web app» è un'istruzione praticabile.
**Duplicazione del cruscotto = conseguenza ACCETTATA e motivata**, non omissione: la scrivania ANSC conosce
gli eventi, non le pratiche (niente atto SIPO, niente municipio, niente atti non ancora depositati).
Diagramma PIL: `sup_superfici.png`.

**⚠️ IL FLUSSO IN INGRESSO ANSC → COMUNE — cap. 14, RF-13, PC-10, `ANSC_NOTIFICA` (v3.3, 27/08/2026).**
⚠️ **CORREZIONE**: `ansc-automazione-v1.yaml` diceva «le notifiche allineano lo stato, non formano atti»,
effetti nulli. **È SBAGLIATO** (stessa famiglia dell'errore v1.0). La nota ufficiale
`ansc/docs/Note/Nota_Processo_Flusso_Conferma` dice l'opposto: **la conferma è un atto di volontà dell'USC**
che (a) collega l'annotazione all'atto primario e (b) **sblocca la comunicazione anagrafica**. Base normativa:
DM 18/10/2022 punto **B.5.1**.
**⚠️ IL CANCELLO ANAGRAFICO**: «la comunicazione anagrafica **non verrà inviata** all'ufficio anagrafe se
prima non verranno confermate **tutte** le notifiche da parte dei comuni coinvolti»; **un solo rifiuto** →
l'atto **non ha alcuna conseguenza anagrafica**. Una notifica pendente blocca un effetto giuridico **su
un'altra persona, in un altro comune**.
**⚠️ TRE situazioni di notifica, non due** (fonte `NotaProcessoAnnotazioniAndQuickCoopServiceFlow` §2.1.1):
① Roma detiene l'atto primario digitale → **proposta di annotazione**; ② Roma è comune di residenza →
**presa visione** (**non si trascrive più**); ③ **Roma ha formato l'atto e il primario è CARTACEO → ANSC
notifica a Roma STESSA**: conferma + scarico dell'annotazione (R005/R010) + **invio per PEC** al comune che
la stampa e la incolla. ⚠️ **③ è il caso ORDINARIO in adesione progressiva**, non il residuale.
**⚠️ R005 PRIMA DI R009 è obbligatorio**: senza `idAnscSoggetto` gli automatismi non scattano (CASO 3) e
serve `/collegamento/evento` (R009) come recupero — «fortemente sconsigliato» registrare senza.
**Limiti del contratto R008**: **nessuna conferma massiva** (una chiamata per notifica, corpo = solo
`idNotifica`); **nessun campo per la motivazione del rifiuto**; **l'identità è la sessione** (ANSC registra
`nomeusc/cognomeusc/codicefiscaleusc` dell'ufficiale autenticato; nel ModelEvento i campi `operatore*` sono
**DEPRECATI** con nota «vengono usati i dati dell'ufficiale autenticato»).
`getNotificheByEvento` + flag **`tuttiComuni`** = l'unico modo per sapere se gli **altri** comuni hanno
confermato le notifiche generate da un atto formato da Roma → seconda sezione della schermata.
**DECISIONI PRESE CON L'UTENTE (27/08)**: **PC-10 = le notifiche si lavorano nel NOSTRO back-office**
(R008 completo, in sessione OTP dell'USC), **conferma SINGOLA** (niente selezione multipla: darebbe
l'apparenza di un atto unico dove ce ne sono N → costo proporzionale al volume, **OP-38**);
**comunicazioni ad altri enti = FUORI PERIMETRO** (**OP-39**: serve l'interfaccia verso protocollo/PEC del
Comune; ci ricade anche l'invio PEC della situazione ③).
**Comunicazioni** = 7 tipi (ANSC_26: prefettura, comune di residenza, procura fuori tempo massimo, ISTAT,
ASL, INPS, procuratore); **R003 si interroga per singolo `idAnsc`, NON per intervallo di date**; restituisce
il PDF in **base64** con protocollo. **Solleciti** = R021 sola lettura, stati ANSC_124 (Da visionare/Gestita/
**Scaduto**): ⚠️ **il termine che determina «Scaduto» non è pubblicato → OP-40**.
⚠️ **«Per atti anomali il flusso non è stato ancora implementato»** — dichiarato **due volte** nella nota
ANSC → **OP-41** (si lega a OP-21 sul `forcingCode`).
Decodifiche: ANSC_101 genere (6 valori, **il flusso di conferma usa 1=Annotazione e 2=Trascrizione**),
ANSC_102 stato (DA APPROVARE/APPROVATO/RIFIUTATA/INEFFICACE), ANSC_105 canale (DIGITALE/PEC), ANSC_112
stato rifiuto, ANSC_124 sollecito, **ANSC_93 = notifiche ANAGRAFICHE SC01…SC18** (altro dominio, va
all'ufficio anagrafe). Diagrammi PIL: `not_situazioni.png`, `not_cancello.png`.

**⚠️ IL VERSIONAMENTO DELLA CONFIGURAZIONE — cap. 12, RF-12, nuova `ANSC_CFG_VERSIONE` (v3.2, 27/08/2026).**
**La configurazione NON è un carico iniziale, è un flusso.** Numeri verificati su `ansc/docs/` (16/10/2023 →
30/06/2026): **194 rilasci datati** (mediana **4 giorni**), di cui **66 toccano il mapping dei casi d'uso**
(≈ 22/anno, **una ogni 17 giorni**); UC modificati per revisione **mediana 11, media 42, max 301**; **11
revisioni su 65 hanno toccato >100 UC**; **355 UC su 374 toccati almeno una volta**; morte (pilota) **23 UC
su 25, 151 interventi**; **34 versioni** del modello evento (ANSC_100); **3 UC ritirati** in tutto.
⚠️ Verifica incrociata da ricordare: i 3 «casi uso rimossi» del changelog = le 3 righe di **ANSC_03 con
`DATAFINEVALIDITA` chiusa** → **ANSC non cancella un UC, gli chiude la validità**.
**Intercetto — 4 canali, nessuno basta da solo**: ① `R901 /config/decodifica/elenco` restituisce un campo
**`versione` PER CIASCUNA tabella** (era ignorato: è l'appiglio che rende l'intercetto una sola chiamata
leggera) — vede ANSC_03 e ANSC_100, **non** l'obbligatorietà; ② **`Mapping_casi_uso/changelog_mapping.md`**
= **il diff campo-per-campo GIÀ CALCOLATO da ANSC**, grammatica fissa (`## Casi uso aggiunti/rimossi/
modificati`, `### Modifiche per il caso uso <fam>/<UC>.csv`, `* Aggiunto '<path>' (riga:N)`) → **non
calcoliamo il diff, lo leggiamo**; è l'**unico** canale che veda l'obbligatorietà ed è **fuori perimetro**;
③ runtime (`50002 USECASE_NOT_FOUND`, `50001`, `400001`) = **intercetto tardivo**, il cittadino è già allo
sportello; ④ **Avvisi di sistema** della web app: **nessuna API** fra le 57 operazioni → presidio umano.
⚠️ **Nessun codice d'errore segnala una `idVersion` obsoleta** (21 codici in `Codici d'errore.xlsx`).
**VINCOLO scritto nel documento** (deciso con l'utente): il pod `dec-ansc-sipo` **deve raggiungere
github.com/italia/ansc** in HTTPS sola lettura → **OP-36**. Se negato, l'intercetto ridiventa umano: il
documento lo dice invece di nasconderlo.
**Soluzione = BASELINE VERSIONATA PER COPIA INTEGRALE** (stati **BOZZA / ATTIVA / STORICA**, una sola ATTIVA).
Principio: **si versiona ciò che il Comune decide** (`ANSC_CFG_OPERAZIONE`, `ANSC_CFG_CAMPO`,
`ANSC_CFG_REGOLA`+`_CONDIZIONE`) · **si replica con validità temporale ciò che ANSC dichiara**
(`ANSC_ANA_UC`, `ANSC_DIZ_*`). ⚠️ **Scartata la catena di delta**: risparmia spazio che non serve e rende
ricorsiva ogni lettura. La nuova versione **copia** la precedente (portandosi dietro il lavoro umano sui
`CAMPO_SIPO`) e applica **solo il delta** pubblicato.
⚠️ **Il versionamento era già presente a metà, non governato**: `ANSC_CFG_OPERAZIONE.COD_VERSIONE`,
`ANSC_CFG_REGOLA.COD_VERSIONE`, `ANSC_ANA_UC.COD_VERSIONE_MAPPING`, `ANSC_STATO_ATTO.COD_VERSIONE_CONFIG`
erano **quattro stringhe libere** e `ANSC_CFG_CAMPO` non ne aveva alcuna. La v3.2 aggiunge
**`ANSC_CFG_VERSIONE`** (governo) e trasforma le colonne in **`ID_VERSIONE` FK**; `ANSC_CFG_CAMPO` guadagna
`ID_VERSIONE` **nella chiave di unicità** (`ID_VERSIONE, ID_UC, CAMPO_ANSC`) — è ciò che fa coesistere le
versioni. Indice unico su funzione per «una sola ATTIVA». Il rollback è un **cambio di stato**.
**Ciclo**: sentinella → bozza (copia+delta) → **report d'impatto** (Modelli coinvolti · campi nuovi senza
`CAMPO_SIPO` · regole che perdono copertura · UC ritirati ancora referenziati) → il funzionario lavora
**solo i buchi** → controlli copertura/mutua esclusione → attivazione. **Chi attiva = USC**, schema
organizzativo del Comune → **OP-37** (stesso criterio di OP-22: forniamo la funzione, non le deleghe).
Il capitolo **risponde a OP-13** (come restare allineati); **OP-14** resta (contenuto iniziale).
Nuova categoria di eccezione **«Configurazione disallineata»** (9 in tutto) e schermata **«Versioni della
configurazione»** (14 in tutto). Diagrammi PIL: `ver_ciclo.png`, `ver_baseline.png`.

**VOLUMI DELLA CONFIGURAZIONE (decidono il disegno del back-office)** — nascite / intero dominio:
UC da catalogare **90 / 374** · righe di mappatura **16.934 / oltre 60.000** · campi obbligatori
**4.690 / 20.346** · **regole di determinazione ~90 / ~374**.
⚠️ Il confronto fra l'ultima riga e le altre È l'indicazione di disegno: **le regole si scrivono a mano**
(poche, 2-3 condizioni, è lì che serve il giudizio del funzionario), **i campi si importano** (20.346: chi
li immettesse a mano creerebbe divergenze dal mapping ufficiale). Perciò `importaCampi` **non è una
comodità ma il meccanismo principale di popolamento**, e la schermata dei campi è **superficie di
revisione** (completa il lato SIPO), non di immissione.
**Back-office — 13 schermate**: «Configurazione — operazioni»→**«Modelli»**; «campi»→**«Campi per
UC»**; nuova **«Catalogo UC»** (sola consultazione: è ciò che ANSC dichiara); «Dettaglio atto» mostra
**l'UC determinato + la regola che l'ha prodotto**; «Regole».
**Categorie di eccezione: da 6 a 8** — **«UC non determinato»** (nessuna regola scatta: può essere il dato
o una lacuna nelle regole) e **«UC ambiguo»** (più regole con esiti diversi: è **sempre** configurazione,
l'operatore non può sbloccarlo). Entrambe prevenibili dai controlli di copertura/mutua esclusione
all'attivazione della versione.

**Numeri decodifiche VERIFICATI su `ansc/docs/Decodifiche/` (usare questi, non stime)**: **145 file CSV**,
**143 identificativi distinti**, **1.376 righe di dato**. Tracciati: **140 standard**
(ID/DESCRIZIONE/DATAINIZIOVALIDITA/DATAFINEVALIDITA/ORDINAMENTO), 3 con solo ID+DESCRIZIONE, 1 con
`IDTIPOCONTENUTO` (casi d'uso), 1 con `CODICECONSOLATO` (consolati) → le 2 colonne extra stanno in un
attributo JSON. ⚠️ **Identificativi ripetuti**: `134` copre **due tabelle diverse**
(`dec_dichiarante_trascr_nascita`, `dec_dichiarante_trascr_postuma`) e `135` due file che differiscono per
un refuso; `model_evento.yaml` referenzia **ANSC_134 in modo condizionato al caso d'uso** (usecase 1351 e
1317). Perciò l'unicità del catalogo è su **`(COD_DECODIFICA_ANSC, NOME)`** e non sul solo codice,
altrimenti il carico completo violerebbe il vincolo. Risoluzione per caso d'uso = **OP-28**.

**⚠️ LA STRUTTURA DEI DATI DI R901 — verificata il 04/10/2026 su `ansc/docs/openapi/R901_config_decodifica.yaml`
(v1.5.0) + `base_servizi.yaml` + il corpus. NON rifare la verifica, e NON cercarla nel contratto: per metà
non c'è.** Entrambe le operazioni sono **POST** e portano `{version}` nel percorso.
**`/config/decodifica/elenco/{version}`** — richiesta: **solo l'involucro**, nessun parametro proprio.
Risposta: `elenco[]` di **`ModelSintesiDecodifica`**, **tre campi, tutti stringa**: `id` ("1", è l'ANSC_nn) ·
`descrizione` ("dec_tipo_evento") · **`versione`** ("1.4.0", la versione della singola tabella — è l'appiglio
dell'intercetto delle revisioni). `id`+`descrizione` compongono **esattamente** il nome del file nel
repository: `1_dec_tipo_evento.csv`.
**`/config/decodifica/dettaglio/{version}`** — richiesta: `idDecodifica` · `formato` (solo `'csv'`
documentato, default csv) · `compressione` ('true'/'false', **default `true`**). Risposta: `idDecodifica`,
`formato`, `compressione` e **`contenuto`: `type: string`, «Il contenuto binario, base64»**. ⚠️ **Il
contratto si ferma qui: la struttura dei dati NON è dichiarata.** Si ricava solo dal corpus — ed è la
ragione per cui non si trova.
**Involucro comune** (`base_servizi.yaml`): `AnscRequest` = `testataRichiesta` (idComune,
idOperazioneComune, dataOraRichiesta, nomeApplicativo, versioneApplicativo, fornitoreApplicativo) +
`datiPaginazione`; `AnscResponse` = `testataRisposta` (idComune, idOperazioneComune, idOperazione,
**idEsito**) + `datiPaginazione` + `errors[]`.
**Il CSV dentro `contenuto`**: separato da **virgola**, prima riga di intestazione, **tutti i campi fra
doppi apici**, date `YYYY-MM-DD HH:MM:SS.0`, fine validità aperta = `9999-12-31`. ⚠️ **Non è un tracciato,
sono quattro** (vedi il blocco precedente): chi assume cinque colonne **fallisce su 5 file su 145**.
⚠️ **Tre lacune da dichiarare a chi implementa**: (a) **l'algoritmo di compressione non è nominato in alcuna
fonte** — cercato `gzip|zip|deflate` ovunque, zero riscontri — e il default è `true`, quindi è il caso
ordinario, non l'eccezione; (b) **`id` non è una chiave**: 143 identificativi per 145 file, quindi chiedendo
il dettaglio di `134` o `135` **non è determinato quale file si ottenga** (è OP-28, ma sta a monte, nel
servizio, non solo nel nostro modello); (c) gli identificativi **non sono densi**: vanno da 1 a 183 con
**40 buchi**, quindi non si può iterare da 1 a N — l'elenco è l'unica via per sapere che cosa esiste.
⚠️ Il PDF in `Caratteristiche_servizi/` è il **rendering dello stesso contratto**: verificato estraendone il
testo, non aggiunge nulla. **Da riportare** nella pagina «Dizionari ANSC» del disegno e nel capitolo dei
dizionari dell'analisi, dove oggi il tracciato è citato ma non riportato per intero.

**Prossimi passi (Open Point, 74 voci nella v3.40)** — ⚠️ **prima di aggiungerne uno, contare le righe della tabella
OP nel .docx**: la numerazione è arrivata a OP-52 e non coincide più con quanto scritto qui in passato.
**OP-01 CHIUSO** (firma USC richiesta, per atto, OTP, non
automatizzabile — l'errore v1.0 nasce dall'aver progettato senza chiuderlo). **OP-14** mappatura
campo-per-campo SIPO↔ANSC + obbligatorietà (propedeutica a Configurazione/pre-verifica; primo estratto
già in App. A). Nuovi: **OP-15** utenza tecnica + certificato server Roma + ambiguità x5c/postazione
(chiarire con Sogei); **OP-16** registro postazioni scala Roma; **OP-17** rate/fair-use; **OP-18**
accreditamento software house (`nomeApplicativo`/`versioneApplicativo`/`fornitoreApplicativo` in testata);
**OP-19** semantica dell'esito KO di R009 (consuma idAnsc/persiste RIFIUTATA?); **OP-20** riconciliazione
soggetto R005/R018 nel pilota; **OP-21** uso del `forcingCode`; **OP-22** ripartizione responsabilità/firma
tra ruoli del back-office (deleghe di firma — l'utente deve chiedere all'organizzazione). OP-02/03 chiusi;
OP-12 riformulato (esiti indeterminati). **OP-19 CHIUSO sul contratto** (campo obbligatorio mancante →
HTTP 400 codice 400001, l'evento NON è creato e nessun idAnsc è consumato; lo stato RIFIUTATA nasce solo
dal provvedimento di rifiuto R016). Aggiunti dalla v2.1 in poi: **OP-23** perimetro ammesso della modalità
M2M — se letture e code (R004/R005/R008/R021/**R901**) siano eseguibili senza l'OTP del singolo operatore
(la nota JWT elenca `otp` senza dichiararlo opzionale e l'Allegato 4 non è nel repository) → **è il
presupposto dell'automazione e anche del comando dizionari**; **OP-24** volumi reali degli atti di morte;
**OP-25** ridondanza di `ANSC_XREF` rispetto allo store di stato (fondere o tenere); **OP-26** quali
maschere SIPO debbano leggere i dizionari ANSC invece delle `CONF_*`; **OP-27** completezza dell'elenco
degli errori di validazione; **OP-28** identificativi di decodifica ripetuti (ANSC_134/135); **OP-31**
parto plurimo (un atto o più atti: i flag stanno sul soggetto); **OP-32** i 12 UC senza Modello;
**OP-33** le 12 incoerenze fra codice UC e condizione nella ricognizione nascite; **OP-34** combinazioni
di campi discriminanti senza UC (controllo di copertura); **OP-29**
(Alta) colonne ANSC già presenti in `ANAG_USR.ATTO` — vedi il blocco seguente; **OP-30** (Alta)
individuazione dell'atto collegato in ANSC (108 casi d'uso su 374 lo richiedono) — **si lega a OP-29**:
per agganciare un atto già formato bisogna ritrovarlo, e SIPO non espone ricerca per identificativo
nazionale. **OP-29 e OP-30 vanno chiusi insieme.** Dalla v3.2: **OP-36** (Alta) accesso di rete del pod
dizionari a github.com/italia/ansc — è il **prerequisito** dell'intercetto automatico delle revisioni
(vedi il blocco sul versionamento); **OP-37** (Media) ripartizione fra USC della responsabilità di
attivare una baseline della configurazione. Dalla v3.3: **OP-38** (Alta) **volumi delle notifiche in
ingresso** — la conferma è per singola notifica, il presidio è proporzionale al volume e il volume alla
scala di Roma non è noto; **OP-39** (Media) automazione delle comunicazioni ai 7 enti (serve l'interfaccia
verso protocollo/PEC); **OP-40** (Media) **termine entro cui confermare una notifica** (lo stato «Scaduto»
esiste, la scadenza non è pubblicata); **OP-41** (Media) flusso di conferma per gli **atti anomali**, che
ANSC dichiara **non ancora implementato**. Dalla v3.4: **OP-42** (Media) continuità operativa quando
l'indisponibilità è **nostra** (ANSC su, SIPO giù) — oggi il documento copre solo il caso opposto;
**OP-43** (Media) comportamento della **nota tecnica** (`[DA VERIFICARE]`: ricompilazione integrale o soli
campi da correggere — l'utente lo chiede a chi gli ha mostrato l'applicazione); **OP-44** (Alta)
**allocazione del numero comunale in concorrenza** — è a carico del Comune (`evento.numeroatto`), nessun
servizio ANSC lo assegna, alla scala di Roma più operatori lavorano insieme e per il parto plurimo i
numeri vanno allocati **in blocco e in anticipo**. Dalla v3.5: **OP-45** (Media)
ricognizione di **quale servizio di deposito serva a ciascun caso d'uso** (sono 7 su 6 servizi, il
concentratore ne conosce 1). Dalla v3.11: **OP-50** (Media) raccordo delle **6 descrizioni di
allegato** senza corrispondenza in ANSC_09 + contrassegno dell'attestazione di conformità; **OP-51**
(Media) **formule ministeriali per UC** (366 UC, 233 formule) non configurate e senza catalogo pubblicato.
Dalla v3.13: **OP-52** (Media) i **44 percorsi del mapping assenti dal modello evento** (232 occorrenze,
55 UC di matrimonio/unione/cittadinanza/trascrizione): se il campo esiste manca dal contratto, se non
esiste il mapping è da correggere — da chiarire prima di configurare quelle famiglie. Dalla v3.7: **OP-46** (Media) meccanica del completamento di una **bozza prenotata**
(parto plurimo): con quale campo la validazione la riconosca — sbagliare produce un **duplicato**, non
un errore. Da provare in preproduzione. Dalla v3.8: **OP-47** (Alta) numerazione comunale degli atti
lavorati in **modalità di emergenza** (lega OP-44); **OP-48** (Alta) **termine massimo di permanenza in
emergenza** — senza, l'archivio temporaneo diventa un secondo registro; **OP-49** (Media) **base normativa
del registro di emergenza**, la citazione «art. 10 del D.M.» non era verificabile ed è stata rimossa.

**⚠️ SIPO CONOSCE GIÀ L'ID ATTO ANSC (verificato sul codice 21/08/2026 → OP-29). NON assumere che verso ANSC
non ci sia nulla.** `common/anagrafe-entities/.../entities/Atto.java` mappa su `ANAG_USR.ATTO` le colonne
**`ID_ATTO_ANSC`** (riga 161), **`ANNO_ANSC`** (164) e **`DATA_ANSC`** (180). Formato dell'identificativo
(da `common/anagrafe-entities/.../bl/AttoAnscBL.java` e `front-end/statocivile-web/.../utility/UtilityANSC.java`):
**`ANNO(4)-ProgrNazionale-ProgrComunale-CodIstatComune(6)`**, con anno **≥ 2023**.
`AttoAnscBL.creaAttoAnsc()` fa lo `split("-")` e distribuisce le quattro parti su `ANNO_ANSC`,
`NUMERO_NAZIONALE`, `NUMERO_COMUNALE` e `COMUNE`. **Due binari mutuamente esclusivi**:
`eliminaAttoStandard()` azzera NUMERO_ATTO/ANNO/PARTE/SERIE/TRASCRITTO/DATA_FORMAZIONE/COMUNE_ISCRIZIONE/
COMUNE_TRASCRIZIONE ↔ `eliminaAttoAnsc()` azzera le colonne ANSC.
**⚠️ Asimmetria fra i due ATTO**: l'`ATTO` di **stato civile** (`MATR_USR`, entity `AttoMatr`) **NON** porta
l'id ANSC del *proprio* atto — ha solo `ATTO_TRASCR_NUMERO_ANSC`/`_ANNO`/`_NUMEROATTO`/`_PARTE`/`_SERIE`,
cioè i riferimenti dell'atto **trascritto** perché formato altrove. L'id ANSC proprio sta sull'`ATTO` di
**anagrafe**: due schemi, due percorsi di scrittura. Da qui OP-29 (è lo stesso dato di
`ANSC_USR.ANSC_STATO_ATTO.ID_ANSC`? chi lo scrive quando l'atto lo forma il nuovo componente?).

**API DI RICERCA IN SIPO (verificato 21/08/2026 — NON riaprire)**: **per idANSC NON esistono.** Zero
`@Query`/`findBy` che filtrino su `ID_ATTO_ANSC`, `NUMERO_COMUNALE`, `NUMERO_NAZIONALE`, `ANNO_ANSC`,
`ATTO_TRASCR_NUMERO_ANSC` (cercato su tutto `back-end/` e `common/`). L'unico endpoint che tocca l'id è
**`POST /variazioniAnagrafiche/controlloIdAttoAnsc`** (`varana-be/.../SoggettoController.java:7003`) →
`AttoAnscBL.validaIdAttoAnsc()`: **valida il formato** (ritorna 0 oppure -1…-6), **non cerca**.
Per numero atto esiste **una sola** ricerca, strettissima: **`POST /findAttoByNumeroAtto`**
(`statocivile-be/.../UtilityController.java:6155`) → `AttoMatrRepository.getAttoByNumeroAndAnnoAndArea`,
query `NUMERO_ATTO + ANNO + AREA` **`and ID_STATO_PRATICA = 2 and c.TIPO_RITO = 'ART.12'`** → solo matrimoni
già definiti, e restituisce il solo `ID_ATTO`, non l'atto. **Nessuna ricerca di atti per PARTE/SERIE** (le
uniche query con parte/serie stanno su `V_ELENCO_PREPARATORIO_LEVA`, dominio diverso). Il dettaglio si
ottiene per chiave tecnica interna (`/getDettaglioAtto` con `idAtto`). **Conseguenza per il disegno**: se
serve ritrovare un atto dall'identificativo nazionale o dal numero comunale, l'API va costruita — non esiste.

**IL DOMINIO COMPLETO DEGLI ATTI (v2.9, cap. Roadmap — dati verificati su `ansc/docs/Mapping_casi_uso/`).**
Il pilota è la morte, ma l'obiettivo è coprire tutte le tipologie. **374 casi d'uso** in **7 famiglie**,
**48 blocchi distinti** del modello evento, **20.346 campi obbligatori** dichiarati:

| famiglia | casi d'uso | blocchi | intest. max | con evento collegato | campi obbl. |
|---|---:|---:|---:|---:|---:|
| morte (pilota) | 25 | 13 | 1 | 5/25 | 573 |
| nascita | 143 | 25 | 1 | 3/143 | 7.448 |
| riconoscimenti | 23 | 13 | 1 | 0/23 | 1.297 |
| matrimoni | 40 | 16 | 2 | 6/40 | 4.376 |
| unioni civili | 24 | 13 | 2 | 4/24 | 1.255 |
| cittadinanza | 64 | 20 | 1 | **62/64** | 2.456 |
| trascrizioni | 55 | 29 | 2 | **28/55** | 2.941 |

**Regge per tutte le famiglie** (verificato): contratto e servizi unici, percorso presidiato e sessione OTP,
store di stato e ciclo di vita, **tracciato del mapping identico** (stesse 7 colonne, radice unica `evento.`)
→ `ANSC_CFG_CAMPO` e `importaCampi` valgono tal quali, pre-filtro e dizionari già dimensionati sull'intero
dominio, 45 operazioni API nessuna delle quali specifica della morte.
**Quattro elementi nuovi per famiglia**: (1) adattatore di mappatura — 48 blocchi, il pilota ne esercita 13;
(2) **secondo intestatario** — **63** casi d'uso su 374 (33/40 matrimoni, 16/24 unioni, 14/55 trascrizioni)
⚠️ NON 119: le famiglie che *possono* averne due non lo usano in tutti i casi; (3) **soggetto costituito
dall'atto** (nascita: l'intestatario non ha identificativo preesistente nel mapping → la consultazione R005
riguarda i **genitori**, non il neonato); (4) **aggancio all'atto già formato** — 108/374 → OP-30.
Prossimità al pilota: riconoscimenti e nascita → matrimoni e unioni (2° intestatario) → cittadinanza e
trascrizioni (atto collegato).

Lavori precedenti (reverse-engineering, conclusi salvo aggiornamenti): **DAD Area Stato Civile** da
`template_DAD_roma-capitale.docx` sulla sorgente `B9DA959E80-05-008-05-002_v1.00.docx` (Disegno Base
Dati — 24 schemi, ~322 tabelle). La sorgente copre in modo forte solo la Sez.7 "Modello di dati"; il
resto è gap.

Le sorgenti non sono più solo documentali: la cartella include ora il **codice SIPO**
(`front-end/`, `back-end/`, `common/`, `sipo-root/`, `cross/`; **139 `pom.xml` in tutto il workspace** →
se lo apri in VS Code, disabilita l'estensione Oracle Java: fa un «priming build» per progetto), il
**repository ANSC** (`ansc/` — **145 tabelle** di decodifica in `ansc/docs/Decodifiche/`: i 291 file sono
145 csv + 145 xlsx + 1 md, **non 291 tabelle**; OpenAPI R001–R024 + R901 in `ansc/docs/openapi/`,
mapping ufficiale dei casi d'uso in `ansc/docs/Mapping_casi_uso/`)
la **ricognizione delle nascite** `Sorgenti Documentali/Nascite_ANSC_07.08.2026.xlsx` (4 fogli =
4 cluster; per foglio: blocco UC↔Modello alle righe 3..N con la condizione discriminante in col. J,
poi la mappatura dei campi dalla riga con «SIPO» in col. A; le colonne H/I/K/L/M **sono colonne reali
di `CONF_TIPO_ATTI`**)
l’**inventario dei batch del committente** `Sorgenti Documentali/RomaCapitale_AQ SIPO_D_Batch_F_1.0.docx` (arrivato il 25/11/2026: 61 tabelle, i batch a sistema raggruppati in cinque aree — STATO CIVILE, ANAGRAFE, ELETTORALE, SERVIZI COOPERATIVI, STATISTICA E CENSIMENTO; ⚠️ **da confrontare con i 6 `@Scheduled` trovati nel codice**: è la fonte che dice quali processi esistono in esercizio, dove il codice dice solo quali sono dichiarati) e la **documentazione ANPR** (`anpr-9.2.9/` — 41 tabelle di decodifica in `src/tab/tab_*.rst` con
titolo «Tabella NN – Nome», WSDL/XSD ufficiali in `src/wsdl/comuni/`, archivio comuni in
`src/archivi/`).

Prodotti in `Documenti finali/` (**versione corrente in grassetto**):
- **`DAD_Area-Stato-Civile_v0.3.docx`** — scheletro completo, Sez.7 popolata (7.1 schemi, 7.2
  dizionario `CONF_*`/`CFG_*`, 7.3 91 entità di dominio — escluse temp `GTT_*`/`TMP_*`,
  bonifica `BON_*`, log, deprecate). v0.3 aggiunge in coda a 7.2 il segnaposto sulla codifica
  degli stati esteri (DV-32). Versioni precedenti: v0.1, v0.2.
- **`DAD_Area-Stato-Civile_TRACCIAMENTO-DA-VERIFICARE_v0.8.xlsx`** — checklist dei segnaposto
  (sezione, cosa manca, sorgente attesa, priorità, stato): **37 voci (DV-01…DV-37)**, 34 «Da
  fornire» + 3 parziali; **26 Alta / 10 Media / 1 Bassa**. Il foglio `Legenda` riporta i conteggi e va
  tenuto allineato al foglio `DA VERIFICARE` (**ricalcolarli dalle righe, non a mano**).
  Versioni precedenti: v0.1 (30 voci), v0.2 (31), v0.3 (32 — DV-32), v0.4 (34 — DV-33/34),
  v0.5 (35 — DV-35), v0.6 (DV-35 → Alta), v0.7 (36 voci — DV-36 comuni cessati nelle tendine);
  **v0.8** aggiunge **DV-37** (chiamata REST con nome di servizio privo della barra iniziale, nel
  ramo del procuratore di `disableDifficoltaForNotDichiarante`).
- **`STUDIO_Client-ANPR_v0.4.docx`** — quadro esaustivo del client ANPR (funzioni, payload,
  utilizzo reale, anomalie A1–A6). v0.2 aggiunge il capitolo sul proxy REST; v0.3 quello sui
  **canali di ingresso** dei dati ANPR; v0.4 gli **esempi di invocazione** tratti dal codice.
  Precedenti: v0.1, v0.2, v0.3.
- `STUDIO_Decodifiche-ANSC_v0.3.docx` e `GAP_Decessi_SIPO-ANSC_v0.1.docx`/`.xlsx` — filoni
  paralleli (decodifiche ANSC; gap Decessi SIPO→ANSC).
- **`MAPPA_Decessi_Schermate-Servizi-Tabelle_v0.2.docx`** — reverse-engineering dell'area Decessi:
  schermata → servizio FE → endpoint BE → tabelle, con **vista invertita** tabella → schermate/servizi
  (v0.2). Ogni riga ha riferimenti `file:riga`. Precedente: v0.1 (senza vista invertita).
- **`MAPPA_Nascite_`**, **`MAPPA_Matrimoni_`** e **`MAPPA_Unioni-Civili_Schermate-Servizi-Tabelle_v0.1.docx`**
  — le altre tre aree, con lo **stesso impianto** della MAPPA Decessi (scopo e legenda, architettura
  di massima, `Repository → Entità → Tabella → Schema`, endpoint di back-end per controller,
  schermata → servizio, vista invertita). Ordine di grandezza: **nascite** 32 tabelle e ~90 endpoint
  su 20 controller di `nascita-be` (`GestioneAttoNascitaContoller` da solo ne ha 37) · **matrimoni**
  27 tabelle e ~175 endpoint su 18 controller di `matrim-be` · **unioni civili** 14 tabelle e 24
  endpoint su 5 controller di `unioni-be`. ⚠️ Non erano citate in questo file fino al 13/10/2026:
  **prima di rifare la ricognizione di un'area, controlla se la MAPPA esiste già**.
- **`ANALISI_Integrazione-ANSC_v3.40.docx`** (12/10/2026, **corrente**) — analisi tecnico-funzionale del **nuovo** componente per
  la scrittura SIPO→ANSC (progettuale, non reverse-engineering). **È la base di lavoro corrente**:
  si modifica **il file reale** via python-docx, NON rigenerandolo da script (si perderebbero le edit
  manuali dell'utente). Impianto, struttura e numeri sono descritti sopra, in «Stato attuale del lavoro».
  ⚠️ **Le versioni v0.1→v1.0 descrivono un impianto SBAGLIATO** — verifica sincrona + **scrittura
  asincrona** via outbox transazionale + worker, backoff, DLQ, sweep di riconciliazione, macchina a stati
  NEW→IN_PROGRESS→SENT→ACK, cruscotto KPI/dead-letter: **superate dalla v2.0, non riusarle come
  riferimento**, nemmeno per i wireframe del back-office (Cruscotto/Invii/Dead-letter non esistono più).
  Storico: v0.1→v0.4 (rigenerate da script), v1.0 (prima base editata a mano), **v2.0 = correzione
  d'impianto**, v2.1/v2.2 (rilettura critica + nuovo cap. dizionari), v2.3 (nomenclatura oggetti DB [R5]),
  v2.4 (nomenclatura API [R6]), v2.5, v2.6 (separazione operativo/dizionari, PC-8, OP-28),
  v2.7 (App. B = inventario delle 45 operazioni generato dai contratti OpenAPI; riferimenti R7/R8/R9;
  OP-29 sulle colonne ANSC preesistenti in `ANAG_USR.ATTO`), v2.8 (riconciliati elenco dei componenti e topologia; aggiunto il processo di automazione),
  v2.9 (paragrafo «Estensione a tutte le tipologie di atto» con i dati del dominio; OP-30),
  **v3.0 (corrente: nomenclatura UC/Modello; nuovo cap. 10 «Le regole di determinazione e di
  controllo»; RF-11; PC-9; `ANSC_REGOLA`+`ANSC_CFG_REGOLA_CONDIZIONE`; schermata «Regole» nel
  back-office; **`ANSC_UC`** con `ANSC_CFG_CAMPO` agganciata all'UC; back-office a
  13 schermate e 8 categorie di eccezione; OP-31…34),
  v3.1 (allineamento allo standard DB [R5] v1.01 — marcatori di tipo
  `ANSC_CFG_REGOLA`/`ANSC_CFG_REGOLA_CONDIZIONE`/`ANSC_ANA_UC`, chiavi surrogate uniformi,
  prefissi di ruolo, campi tecnici; OP-35),
  v3.2 (nuovo cap. 12 «Il versionamento della configurazione»; RF-12;
  `ANSC_CFG_VERSIONE` + colonne `ID_VERSIONE`; vincolo di rete verso il repository ANSC;
  9 categorie di eccezione e 14 schermate; R10 nei Riferimenti; OP-36/37),
  v3.3 (nuovo cap. 14 «Il flusso in ingresso: notifiche, comunicazioni e
  solleciti»; RF-13; PC-10; `ANSC_NOTIFICA`; schermata «Notifiche»; R11; OP-38…41),
  v3.4 (nuovo cap. 15 «Le due superfici: SIPO e la web app ANSC»; RF-14;
  dominio degli stati esteso da 6 a 12; sessione OTP per azione con timer e soglia di
  guardia; OP-42/43/44),
  v3.5 (nuovo cap. 16 «Le funzioni offerte da ANSC» — inventario delle 57
  operazioni GENERATO dai contratti, 9 famiglie, caratteristiche trasversali,
  approfondimento su R009; OP-45),
  v3.6 (nuovo cap. 17 «Schede dei servizi ANSC per lo sviluppo» — una sezione
  di 2° livello per ciascuno dei 23 servizi, esclusi i due DMNM: spiegazione, operazioni,
  prerequisiti, modalità di adozione, trappole, riferimenti),
  v3.7 (prenotazione degli identificativi per il parto plurimo — §R009 del cap. 16,
  scheda R009 del cap. 17, riga BOZZA fra le azioni per stato; OP-31 parzialmente risolto,
  OP-46),
  v3.8 (riscritto il trattamento dell'indisponibilità — modalità di emergenza vs
  registro di emergenza, meccanismo di rientro ANSC_96, RF-15, 4 colonne nello store,
  decima categoria di eccezione; OP-47/48/49),
  v3.9 (rilettura di coerenza — rimandi al capitolo rinominato, difetto degli
  stati portato al passato, nomenclatura Casistica/Evento ANSC, grafia «back-office»,
  tabelle delle colonne completate, convenzione UC/caso d'uso nel Glossario),
  v3.10 (due schemi ERD nel cap. Modello dati — schema ANSC_USR e legami con
  SIPO; motivati i 3 riferimenti per valore; aggiunte le 2 FK mancanti su `ID_VERSIONE`),
  v3.11 (allegati richiesti dall'UC — `ANSC_CFG_ALLEGATO`, importati dal mapping;
  schermata «Campi e allegati per UC»; OP-50/51),
  v3.12 (rigenerato l'ERD di §8.1, che era fermo alla v3.10 e non conteneva `ANSC_CFG_ALLEGATO`),
  v3.13 (revisione della parte di configurazione — il cap. 9 si apre con la definizione
  del **modello evento** e si chiude con le fonti, la catena completa Modello→payload e la procedura
  di revisione della mappatura; corrette in §8.4 le formulazioni «per operazione»; OP-52).
  ⚠️ **Dalla v3.14 in avanti lo storico non si ripete qui**: le versioni v3.14→v3.19 hanno un blocco
  dedicato sopra, e **v3.20→v3.40 sono raccontate in «Stato attuale del lavoro»**, che è l'unico
  posto da aggiornare quando esce una versione nuova. In sintesi: v3.22–3.29 fasi, logiche di scelta
  e atti a testo libero · v3.30–3.34 dizionari, `ALLEGATO` in `MATR_USR`, `ANSC_CFG_DOMINIO_SIPO` ·
  v3.35–3.37 `SOGGETTI_USECASE` e processo degli allegati adottato da Side · v3.38–3.39 numerazione
  comunale e microservizio `num-ansc-sipo` · **v3.40 (corrente)** `ANSC_SOGGETTO_IDENTIFICATIVI` e
  atomicità dei codici ANPR.
- **`MAPPATURA_Campi_ANSC-SIPO_v0.2.xlsx`** — l'inventario di **tutto** il dominio: 63.531 righe di
  mappatura, 374 UC, 4.620 percorsi del modello evento, più i fogli Allegati (1.569), Formule (2.200),
  Non risolti (i 44 di OP-52) e **Dizionario SIPO** (3.804 campi di maschera → colonna, di cui 3.724 non
  ancora collegati a un campo ANSC). ⚠️ **La v0.1 è superata**: era anteriore ai suoi stessi generatori e
  il lato SIPO si fermava all'**etichetta** di maschera. Dalla v0.2 il lato SIPO lo risolve il **ponte**
  (`ponte_ansc_sipo.arricchisci`), non più il raccordo per etichetta di `mappatura_sipo`.
- **`MAPPATURA_Nascite-Morte_SIPO-ANSC_v0.1.xlsx`** — lo scavo sulle due famiglie con codice disponibile:
  26.126 righe UC×campo, fino alla **colonna Oracle** con evidenza `file:riga`. Generatore
  `strumenti/workbook_nascite_morte.py`. È il contenuto di **OP-14**.
  ⚠️ **I due workbook sono complementari, non alternativi**: il primo è l'inventario del dominio (7
  famiglie), il secondo lo scavo sul pilota (2 famiglie, con allegati e formule esclusi). Condividono il
  motore, quindi i conti tornano fra loro: 10.442 righe risolte, 9.569 con colonna, 12.263 assenti in
  SIPO, 3.421 con l'intero soggetto assente.
  ⚠️ **Due terzi dei raccordi sono per «sinonimo»** (6.998 contro 3.444 «struttura»): il nome dichiarato
  differisce fra i due mondi. È il punto da controllare a campione prima di fidarsi della colonna.
- **`documenti elaborati intermedi/`** — cartella di lavoro sulla **configurazione**, distinta dai
  documenti consegnabili. Contiene il foglio compilato **a mano** `Dic_Nasc_001.xlsx` (12 colonne, 181
  righe; il foglio si chiama con l'**ID usecase** `11111000`), che è l'unica fonte del lavoro umano —
  colonna `Tabella/Campo SIPO`, regole di transcodifica, note — e `AREA_TIPO_ATTO_MODELLO.xlsx`.
  Prodotti generati: `Dic_Nasc_001_v0.2.xlsx` (`strumenti/completa_uc.py`: aggiunge le 26 righe delle
  sezioni assenti — Luogo Redazione 13, Formula 8, Allegati 5 — l'esito dell'obbligatorietà e le
  proposte automatiche in colonna separata) e **`MAPPATURA_UC_Nascite-Morti_v0.1.xlsx`**
  (`strumenti/uc_workbook.py`: un foglio per ciascuno dei 168 UC delle due famiglie + Legenda, Indice
  navigabile, «Da compilare», «Percorsi (tutti)», «Soggetti assenti») e **`Morte_001.xlsx`**
  (`strumenti/prepara_foglio_uc.py`: il foglio di lavoro del pilota nella forma di Dic_Nasc_001,
  già popolato con proposte, evidenze e istruzioni — 218 righe, di cui **80 «soggetto assente»**,
  cioè i comparenti, il coniuge, l'unito civilmente e il soggetto intervenuto, che la maschera dei
  decessi non raccoglie affatto).
  ⚠️ **IL LAVORO SI FA PER PERCORSO, NON PER UC.** I percorsi ANSC distinti delle due famiglie sono
  **869**. Stato (05/09/2026): **66 compilati a mano** su Dic_Nasc_001, che coprono **8.443
  occorrenze UC×campo** · 45 proposti dal ponte · 28 suggeriti dall'altra famiglia · **289 da
  compilare** · 441 «soggetto assente in SIPO» (blocchi che SIPO non ha).
  ⚠️ **Due regole di igiene scoperte innestando il foglio a mano, valgono per ogni propagazione**:
  (a) **una colonna SIPO è `TABELLA.COLONNA`**: nel foglio a mano quella cella ospita anche
  annotazioni (`flagDichiarante='false'`), che sono regole di calcolo, non sorgenti — propagarle
  come colonne crea dati falsi (erano **12 percorsi** su 78, per questo il conto è sceso a 66);
  (b) **il lavoro umano batte la proposta automatica**, anche quando viene da un'altra famiglia:
  su `evento.numeroatto` il compilatore ha scelto `ATTO.NUM_COMUNALE_ANSC` dove il codice propone
  `ATTO.NUMERO_ATTO`. Primitive `ben_formata()`/`normalizza()` in `strumenti/uc_famiglia.py`.
  ⚠️ Per la **morte non esiste alcun foglio compilato**: propagare da nascita a morte è ammesso solo se
  la tabella non è specifica (`SOGGETTO`, `ATTO` sì; `ATTO_NASCITA…` no).
- ⚠️ **`documenti elaborati intermedi/AREA_TIPO_ATTO_MODELLO.xlsx` — LA RICOGNIZIONE DEI TIPI ATTO DEL
  COMUNE, con la frequenza d'uso.** 435 righe, 11 colonne: `AREA` · `ID_CONF_TIPO_ATTO` ·
  `ID_MODELLO_ATTO` · descrizioni · `DICHIARANTE` · `Conteggio` · **`Frequenza`** · **`Usecase ANSC`**.
  Ripartizione: NASCITE 338 · CITTADINANZE 36 · MATRIMONI 29 · UNIONI 20 · DECESSI 12.
  ⚠️ **Solo 6 righe su 435 hanno l'UC ANSC dichiarato**, tutte decessi — la mappatura Modello→UC è
  appena iniziata. Frequenza: 24 Elevatissima · 4 Elevata · 24 Media · 109 Bassa · 274 vuota: è il
  criterio per «configurare prima gli UC più frequenti». ⚠️ **Due righe portano DUE UC**
  (`2212, 2213` e `2199, 2299`): è il caso in cui serve la condizione di applicabilità.
  Valori del pilota, da usare al posto del vecchio segnaposto `DICH_ABITAZIONE` (che non entrava nella
  colonna `VARCHAR2(5)`): **MORTE IN ABITAZIONE A ROMA = tipo atto 301, Modello `01`, UC `2101`**
  (Morte_001); MORTE IN OSPEDALE A ROMA = 303 / `03` / `2102`.
- ⚠️ **v3.19 (11/09/2026) — LE STRUTTURE EREDITATE DAL SISTEMA SIDE DI MILANO.** Fonti:
  `Sorgenti Documentali/DDL tabella allegato.txt` e `DDL tabelle domini ANSC.txt` (PostgreSQL).
  Decisioni dell'utente: **nomi as is** · **BLOB** con raccomandazione motivata per S3 · allegato
  legato alla **chiave dell'atto SIPO** · dizionari **sostituiti** · tutto in **ANSC_USR**.
  ⚠️ **`ALLEGATO` NON si sovrappone ad `ANSC_CFG_ALLEGATO`**: la prima è **operativa** (i documenti
  di un atto), la seconda è **configurazione** (quali documenti servono per un UC). Al modello
  mancava la prima. Porta due colonne che chiudono punti aperti: **`id_ansc_allegato`** (rende
  realizzabile **RF-17**) e **`fg_incluso_att_conformita`** (chiude parte di **OP-50**).
  ⚠️ Convenzione Side, diversa da [R5] e ora **compresente** nello schema: `ty_` tipo · `ds_`
  descrizione · `nm_` nome · `oj_` oggetto · `cd_` codice · `fg_` flag · `ts_` timestamp · `dt_` data ·
  `nr_` numero. ⚠️ Tipi da tradurre: `bigserial`→IDENTITY · `int8/int4`→NUMBER · `bytea`→BLOB ·
  `bpchar`→CHAR · `text`→CLOB. ⚠️ Unico scostamento: `id_evento`→**`id_atto_sipo`** (in Side punta a
  `atti.evento`, tabella che SIPO non ha).
  ⚠️ **DIFETTO DICHIARATO DEI DIZIONARI DI SIDE**: `dominio_decodifica` ha PK sul **solo
  `id_dominio`**, ma il corpus ANSC ha **145 file su 143 identificativi** — **ANSC_134**
  (`dec_dichiarante_trascr_nascita` + `_postuma`) e **ANSC_135** (due file che differiscono per un
  refuso) → **il carico completo viola la PK**. Correzione minima proposta: aggiungere `nm_dominio`
  alla chiave. ⚠️ Si perde anche lo **storico dei caricamenti** (`ANSC_DIZ_CARICAMENTO`): rinuncia
  dichiarata, non svista. ⚠️ **La vista `V_ANSC_DIZ_VALIDO` resta**: non viene da Side, è il contratto
  verso SIPO e vale quali che siano le tabelle sottostanti.
- ⚠️ **v3.17/v3.18 (11/09/2026) — RILETTURA DI COERENZA, e la lezione sui commenti.**
  La v3.17 (dell'utente e di una collega) riorganizzava i capitoli **senza rimuovere i vecchi**:
  «Costruzione del payload» (7) ≡ «Mappatura del payload» (11) per **45 paragrafi su 50**, e due
  capitoli con **lo stesso titolo** «Gestione dei dizionari ANSC» (8 e 12) per 29 su 31. Il cap. 9
  «Impatti FE» era uno stub che ripeteva il cap. 11. La v3.18 li elimina.
  ⚠️ **QUATTRO ANCORE DI COMMENTO ERANO AGGANCIATE AI CAPITOLI DA ELIMINARE.** Un commento vive in
  `word/comments.xml` ma **senza ancora nel testo Word non lo mostra più e sparisce**. Poiché i
  paragrafi commentati esistevano identici nei capitoli nuovi, le ancore si spostano lì:
  **`sposta_commenti()`** in `strumenti/docx_comune.py` (sposta `commentRangeStart`/`End` e il run con
  `commentReference`). ⚠️ `elimina()` in `v3_18_duplicati.py` **si interrompe** se un elemento da
  cancellare porta ancora un commento: è il controllo che impedisce la perdita silenziosa.
  **Refusi trovati**: «deco**dica**» (titolo di sezione) · «**ANAS**_CFG_CAMPO» · «**ANAS_CGF**_UC» ·
  «**consuntabili**» (RF-17) · spazio prima della virgola · riga vuota in coda ai requisiti.
  ⚠️ **I RIMANDI PER NUMERO DI CAPITOLO SI ROMPONO A OGNI RINUMERAZIONE**: eliminando due capitoli,
  sei rimandi puntavano a contenuti diversi pur restando «validi» (il numero esisteva). Convertiti in
  **rimandi per titolo**. Il controllo di `verifica-conteggi` non li intercetta: verificare a mano che
  il numero citato contenga davvero quell'argomento.
  **Due requisiti nuovi in v3.17**: **RF-16** (identificativo ANSC/ANPR) — ⚠️ riformulato, perché la
  stesura originale affermava che il modello lo preveda solo per gli intestatari mentre lo chiede in
  **92 punti dell'albero** (madre, padre, dichiarante, interprete, coniuge, ufficiale) **senza
  obbligarlo in nessuno**: è un impegno del Comune, non una proprietà del modello; **RF-17** (allegati
  consultabili da SIPO accedendo ad ANSC) — ⚠️ manca nel modello dati il posto dove registrare
  l'identificativo dell'allegato, senza il quale SIPO non sa che cosa rileggere.
  ⚠️ Attenzione: «**blocchi**» nel documento significa le **48 radici `evento.<blocco>`** — altro dal
  numero dei percorsi. Il verificatore ha intercettato proprio questa confusione in una frase scritta
  da me.
- ⚠️ **v3.15/v3.16 (08/09/2026) — SEMPLIFICAZIONE VOLUTA DAL CLIENTE. Il documento ha 20 capitoli
  (erano 24) e la configurazione **cinque tabelle** invece di nove.** La v3.15 è dell'utente, la v3.16
  è l'allineamento.
  ⚠️ **I 21 COMMENTI DI WORD VANNO PRESERVATI** («nelle successive versioni vorrei che rimanessero»),
  autori Claudia Lombardi e Bernardo Puccetti. **Il round-trip di python-docx li conserva**, ma
  `testo_di()` nella forma ingenua **li distrugge**: scrivere nel primo run e cancellare gli altri
  cancella anche i run che portano `commentReference`. In `strumenti/docx_comune.py` ci sono ora
  `ha_commenti()`, `testo_di()` protetta, `riscrivi_cella()` e **`riscrivi_sicura()`**, che non
  elimina mai una riga commentata. **Usare sempre queste**, non `riscrivi_tabella`.
  **Modello semplificato**: `ANSC_ANA_UC` (catalogo) · **`ANSC_CFG_UC`** con **`REGOLA_DI_SCELTA`
  VARCHAR2(2000)** — la condizione è *fusa* nella riga, `ANSC_CFG_UC_CONDIZIONE` non esiste più ·
  **`ANSC_CFG_CAMPO` a 19 colonne** (`SEZIONE_FE_ANSC`, `OGGETTO_ANSC`+`CAMPO_ANSC`,
  `TABELLA_SIPO`+`CAMPO_SIPO`, `DESC_COND_OBBLIGATORIETA`+`REGOLA_COND_OBBLIGATORIETA`,
  `DESCRIZIONE_BUSINESS_LOGIC`+`BUSINESS_LOGIC`, `ORDINAMENTO`, `VALORE_DEFAULT`, `NOTE`) ·
  `ANSC_CFG_ALLEGATO` · `ANSC_CFG_FORMULA` (⚠️ **da eliminare dopo confronto col cliente**, commento
  [26]: SIPO è già conforme all'uso delle regole per costruire i testi) · `ANSC_CFG_VERSIONE`.
  **Spariti** `ANSC_CFG_REGOLA` e `_CONDIZIONE`. ⚠️ Le tre colonne di regola contengono **codice
  eseguibile in forma di script**: il linguaggio (PL/SQL, SpEL, JavaScript) è **volutamente non
  deciso** — la scelta è del cliente.
  ⚠️ **`COD_UC_ANSC` NON è sempre a 8 cifre**: 11111000 per la nascita, **2101 per la morte**; nel
  catalogo ci sono codici di 4, 5, 6 e 8 cifre. La **notazione puntata `2.1.0.1` è solo redazionale**
  (la usano il RTI e `Integrazione_SIPO_ANSC.xlsx`) e **non va nel database**.
- ⚠️ **IL PAYLOAD INVIATO SI CONSERVA SULL'ATTO — `ANSC_STATO_ATTO.TXT_PAYLOAD`** (v3.16, proposta
  dell'utente per debug e audit). Il payload **c'era già** in `ANSC_LOG_AUDIT` (RICHIESTA/RISPOSTA,
  CLOB IS JSON) ma **per ogni chiamata**: trovare «che cosa abbiamo mandato per questo atto» richiedeva
  di filtrare l'audit per fase di deposito. ⚠️ **La ragione che lo rende necessario e non comodo: il
  payload NON è sempre ricostruibile.** Si potrebbe rigenerare da atto SIPO + configurazione, ma solo
  finché la configurazione non cambia — e il mapping ANSC è rivisto ~20 volte l'anno. Dopo
  l'attivazione di una nuova baseline la rigenerazione darebbe un payload diverso da quello
  depositato, mentre l'atto è già formato. Letto insieme a `ID_VERSIONE` (già sulla stessa riga) dice
  **che cosa** è stato inviato e **con quale configurazione**. Seconda ragione: l'audit conserva dati
  particolari e il documento ne prevede la minimizzazione — la copia sull'atto sopravvive alla purga.
  **Volume dichiarato**: **144.285 atti/anno** dalla ricognizione dei tipi atto (52.142 decessi ·
  42.239 nascite · 26.226 cittadinanze · 23.111 matrimoni · 567 unioni) → **1-4 GB/anno** secondo la
  dimensione media. Si conserva il payload **del deposito**, non di ogni tentativo.
- ⚠️ **NUOVE SORGENTI (08/09/2026) e il documento del RTI.**
  `Sorgenti Documentali/Integrazione_SIPO_ANSC.xlsx` = **il modello della configurazione in Excel**,
  4 fogli: `Conf_UC` · `Dett_UC` · `All_UC` · **`Riconc_decod`** (TRANSCODIFICA, ID_SIPO,
  DESCRIZIONE_SIPO, ID_ANSC, DESCRIZIONE_ANSC, CONDIZIONE) — ⚠️ **la corrispondenza dei VALORI fra
  SIPO e ANSC non ha una tabella nel nostro modello**: `ID_DECODIFICA_ANSC` dice quale dizionario,
  non come tradurre. Buco segnalato, non ancora colmato.
  ⚠️ **`UseCase_Morte (2).xlsx` CONTIENE DATI DI NASCITA**: solo il foglio `2101` è morte; `2102` e
  `2103` contengono gli UseCase `11111100` e `11111200`. E in entrambi i file il foglio `11111100`
  ha **3 righe di `11111200`**.
  **`AT_Dizionari_ANSC-SIPO_Modulo_Decessi_v.3.docx`** = analisi del RTI sul solo modulo decessi
  (7 UC, mapping per sezione, matrice Repository-Entità-Tabella-Schema, impatti FE con priorità).
  ⚠️ **Strategia OPPOSTA alla nostra sul punto centrale**: loro **modificano le tabelle di SIPO**
  (aggiungere `ATTO.NUM_COMUNALE_ANSC`, `ATTO.ATTO_NUMERO_ANSC`, `ATTO_DECESSO_AGENZIA.INCARICATO_SESSO`),
  noi schema dedicato additivo (RNF-7). **Il nostro documento è quello trainante** (deciso dall'utente).
  ⚠️ **`ATTO.NUM_COMUNALE_ANSC` NON ESISTE**: il foglio di lavoro e l'esempio la usano come sorgente
  di `evento.numeroatto`, ma su `ANAG_USR.ATTO` c'è `NUMERO_COMUNALE` (`Atto.java:175`) e non quella.
  È una colonna da creare, e va deciso su quale delle due tabelle `ATTO` (MATR_USR o ANAG_USR).
- ⚠️ **VERIFICA DI CONGRUENZA CAPP. 8-9-10 (06/09/2026) — che cosa ha trovato, da rifare a ogni
  revisione d'impianto.** Quattro controlli, tutti con esito:
  (a) **figura ↔ testo**: la figura di §9.7 (`catena_configurazione.png`) era ferma alla v3.13 —
  `ANSC_CFG_OPERAZIONE`/`ANSC_CFG_REGOLA`, «il lavoro umano non è riempire queste tabelle: tutto il
  resto si importa» (l'opposto della v3.14), niente `ANSC_CFG_FORMULA`, e **«8.293 percorsi» contro
  gli 8.256 del testo**. Rigenerata; ⚠️ «374 validi su 377» invece **è corretto**
  (`Decodifiche/3_dec_use_case.csv` ha 377 righe, 3 con validità chiusa).
  (b) **DDL ↔ tabelle descrittive**: 16 tabelle nel DDL, tutte citate nei capp. 8-10; ma **quattro
  esistevano SOLO come DDL** — `ANSC_CFG_REGOLA`, `ANSC_CFG_REGOLA_CONDIZIONE`, `ANSC_ANA_UC`,
  `ANSC_CFG_VERSIONE`. Le prime due erano un buco **aperto dalla v3.14 stessa** (sostituendo «La forma
  della regola» con «La forma della condizione»). Descritte le prime tre; `ANSC_CFG_VERSIONE` resta
  (sta nel cap. 12). Aggiunta `CHIAVE_ANTI_DUPLICATO`, che era nel DDL ma non nella tabella.
  (c) ⚠️ **il DDL contraddiceva PC-9 in modo ESEGUIBILE**: `CHECK (COD_TIPO_REGOLA IN
  ('DETERMINAZIONE','CONTROLLO','GENERAZIONE'))` con un vincolo che pretendeva `COD_UC_ANSC` per la
  determinazione. Corretto a `('CONTROLLO','GENERAZIONE')`. **È la specie peggiore di contraddizione:
  il database l'avrebbe imposta.**
  (d) **rimandi**: 8 per numero di capitolo e 7 per titolo, tutti risolti.
- ⚠️ **v3.14 (06/09/2026) — LA CONFIGURAZIONE È UN DATO DEL COMUNE, NON UN'IMPORTAZIONE.**
  Deciso dall'utente, capovolge il principio delle versioni precedenti («i campi si importano»,
  `importaCampi` come meccanismo principale di popolamento): **la scrivono i funzionari dal
  back-office, una tantum con revisioni rare**; l'importazione dal mapping prepara le righe in stato
  **PROPOSTO** e l'operatore conferma/modifica/inserisce. Da qui **`COD_ORIGINE`** su `ANSC_CFG_CAMPO`
  e `ANSC_CFG_ALLEGATO` (PROPOSTO/CONFERMATO/MODIFICATO/INSERITO): ⚠️ **la reimportazione riscrive le
  sole righe PROPOSTO**, per le altre produce un elenco di scostamenti.
  ⚠️ **`ANSC_CFG_OPERAZIONE` → `ANSC_CFG_UC`**: da una riga per Modello a **una riga per UC adottato**
  (chiave `ID_UC_CFG`, UK `COD_UC_ANSC + ID_VERSIONE`, nuove `NUM_PRIORITA` e `FLG_ATTIVO`). Il Modello
  diventa un attributo. Sparisce il doppio luogo in cui l'UC poteva essere dichiarato.
  ⚠️ **PC-9 RIVISTA — la determinazione dell'UC è una QUERY SQL sui dati di SIPO** (`ANSC_CFG_UC_CONDIZIONE`:
  `TXT_QUERY` CLOB + `DESCRIZIONE` obbligatoria + `COD_ORIGINE`), non più una terna campo/operatore/valore.
  Motivo dell'utente: **SIPO salva l'atto sul proprio DB prima di depositarlo in ANSC**, quindi il dato su
  cui decidere è già scritto; e SIPO non governa la scelta degli allegati mentre ANSC la fa dipendere
  dall'UC. ⚠️ **Prezzo dichiarato: copertura e mutua esclusione NON sono più dimostrabili** → al loro posto
  `NUM_PRIORITA` (il primo UC che risponde vince) e la **simulazione su atti reali**, che diventa il
  controllo principale. Il regime che risponde alla critica alle `CFG_RULE` di SIPO: sola lettura,
  descrizione obbligatoria, versionata nella baseline, in `ANSC_USR` e non in `MATR_USR`.
  ⚠️ **Restano dichiarative le regole di CONTROLLO e GENERAZIONE**: la revisione tocca la sola
  determinazione. Il cap. 10 si chiama ora **«La determinazione dell'UC e le regole di controllo»**.
  ⚠️ **Gli allegati sono una FUNZIONE MANCANTE, non configurazione**: verificato che l'area di stato civile
  di SIPO non gestisce alcun documento allegato (solo `AllegatoCri`/ANPR e il client SOAP
  `common/protocollo-ged` per la protocollazione) → servono **maschere nuove in SIPO** per il caricamento,
  uno storage fino al deposito, R001 e la scansione antivirus (ANSC_08: solo «Inserito» prosegue).
  ⚠️ **Perimetro: tutti i 374 UC**, configurando compiutamente prima i più frequenti (da qui `FLG_ATTIVO`).
  ⚠️ **`ID_MAPPER` RIMOSSA, al suo posto `ANSC_CFG_CAMPO.TXT_TRANSCODIFICA`** (06/09/2026, su rilievo
  dell'utente). `ID_MAPPER` era un residuo v2.x — un adattatore di codice per famiglia — e
  **contraddiceva il cap. 9** («il payload non si costruisce per caso d'uso: si costruisce una volta
  sola sull'albero»); il punto 6 della modalità operativa arrivava a promettere «un mapper per tipo di
  atto». ⚠️ Ma non era solo inutile: era **il sintomo di una colonna mancante**. Nel foglio a mano di
  Dic_Nasc_001 **53 righe su 181** portano una regola di transcodifica («estrarre YYYY-MM-DD dalla
  stringa», «usare ID_DICHIARANTE come chiave in CONF_DICHIARANTE_NASCITA», «estrarre dal CLOB») e
  `ANSC_CFG_CAMPO` non aveva dove metterle. ⚠️ **Scelta dichiarata: `TXT_TRANSCODIFICA` è una
  SPECIFICA IN LINGUA CORRENTE per chi sviluppa, non un'espressione eseguibile** — dove la provenienza
  è una ricerca su un altro schema (`dichiarante.idANPR` → cercare il soggetto in `ANAG_USR`) nessuna
  stringa la esegue, e il documento lo dice invece di prometterlo. Ripulite **6 frasi** che
  promettevano un mapper per famiglia (zero occorrenze residue).
  ⚠️ **LE FORMULE SONO CONFIGURATE — `ANSC_CFG_FORMULA` (v3.14)**: sono **diciture prestabilite** che
  l'USC può inserire nell'atto, e la scelta si fa **in configurazione per UC**, non davanti al singolo
  atto. Numeri verificati: **2.200 righe «Formula», 366 UC su 374, 233 formule distinte**, da 1 a 22 per
  UC (**mediana 7**), **629 obbligatorie / 1.571 facoltative**. ⚠️ Per le formule le colonne «Note
  obbligatorietà formule» e «Condizioni obbligatorietà» del mapping sono **vuote su tutte e 2.200 le
  righe**: dichiara solo codice e obbligatorietà. Struttura: `ID_UC` (FK, come CFG_CAMPO/ALLEGATO),
  `COD_FORMULA` («197», «41-bis», «121-septies»), `TXT_FORMULA`, **`FLG_OBBLIGATORIA`** (lo dice ANSC)
  vs **`FLG_ADOTTATA`** (lo sceglie il Comune), `CAMPO_ANSC`, `NUM_ORDINE`, `COD_ORIGINE`.
  ⚠️ **ANSC_119/120 = `dec_tipo_formula_secretato`/`_non_secretato`**: contengono NUMERI di formula
  (122, 122-bis / 123, 124), non i testi → **OP-51 si riduce a: chi trascrive i 233 testi dalla
  normativa**. ⚠️ **Sei formule hanno un campo di testo libero nel modello evento** (147-ter,
  121-septies, 121-septies.1, 193, 140-bis, 122-bis.2): per quelle la configurazione deve dire anche
  DOVE scrivere il contenuto, altrimenti la formula si sceglie e resta vuota.
  Script: `strumenti/v3_14_{configurazione,regole,allineamento,ddl,backoffice,coerenza,formule,chiusura}.py`
  (in quest'ordine, dalla copia della v3.13);
  **`strumenti/diagrammi_erd.py` riscritto** (era perso) e ERD rigenerato; nuova primitiva
  `sostituisci_sezione()` in `docx_comune.py`.
- ⚠️ **IL CODICE UC È UNA TUPLA DI SCELTE, NON UN IDENTIFICATIVO OPACO** (verificato sui filmati della
  web app di preproduzione, 06/09/2026 — `Sorgenti Documentali/Registrazione schermo *.mov`).
  L'URL della web app si costruisce **cifra per cifra** mentre l'operatore risponde alle domande:
  `/ansc/1/evento/111xxxxx` → `11111xxx` → `11111000`, e il titolo della pagina lo scrive in chiaro:
  **`[1.1.1.1.1.0.0.0] Dichiarazione entro i 10 giorni – resa dal padre`**. Le posizioni osservate:
  1 registro (Nascita) · 2 tipo evento (Dichiarazioni rese all'USC) · 3 quale dichiarazione (Filiazione
  nel matrimonio) · 4 termine (entro 10 giorni) · 5 **dichiarante** · 6 **stato del soggetto**
  (0 vivo · 1 nato morto · 2 nato vivo e poi deceduto → sono `Dic_Nasc_001/002/003`).
  ⚠️ **DUE MECCANISMI DISTINTI, da non confondere nel disegno**: (a) alcune scelte **compongono l'UC** —
  il procuratore del padre porta la 5ª cifra da 1 a 4, cioè `11111000`→`11114000`, che è
  **Dic_Nasc_001 → Dic_Nasc_008**, un altro caso d'uso; (b) altre scelte **non cambiano l'UC** ma
  attivano una **sezione**: l'interprete lascia l'UC `11114000` e aggiunge «Soggetto intervenuto».
  La determinazione del nostro concentratore deve replicare (a); le condizioni di sezione sono (b).
- ⚠️ **LA MASCHERA ANSC MOSTRA 4 SEZIONI SU 11 DEL MAPPING.** Per `Dic_Nasc_001` la web app chiede solo
  Madre, Padre, Soggetto, Allegati. Le altre **non si chiedono perché ANSC le ricava dal contesto**
  (Ufficiale dello Stato Civile = l'USC autenticato, Formazione atto = data/ora, Luogo Redazione = la
  casa comunale) o **le compone** (Formula). Conseguenza per il concentratore: quei campi li valorizza
  lui da SIPO e dalla sessione, non l'operatore. ⚠️ La **Composizione** (il testo dell'atto) la **genera
  ANSC** e cambia con l'UC: con il procuratore compare «come procuratore speciale di, secondo quanto
  risulta da, documento che, munito del mio visto, inserisco nel volume degli allegati…».
- ⚠️ **«Obbligatorio» = L'ASTERISCO DELLA MASCHERA ANSC — la mia obiezione del 04/09 era sbagliata.**
  Nella web app il Padre ha «Cognome:» **senza** asterisco e «Nome *:» **con** asterisco, esattamente
  come il mapping (`padre.cognome` NO, `padre.nome` SI). Il ragionamento «il cognome della madre non
  può essere facoltativo» è di buon senso ma **smentito dall'evidenza**. Lettura rivista delle due
  colonne: **`Obbligatorio` = compilazione richiesta** (asterisco, e differisce fra UC: `luogoFiliazione`
  SI in 001/002, NO in 003); **`Condizioni obbligatorieta' = «obbligatoria»` = il campo fa parte
  dell'UC**, cioè appartiene al payload, non che vada compilato. ⚠️ Resta un'interpretazione: la
  semantica ufficiale non è pubblicata.
- ⚠️ **L'OBBLIGATORIETÀ NEL MAPPING ANSC È DICHIARATA IN DUE COLONNE CHE SI CONTRADDICONO** (04/09/2026).
  `Obbligatorio` e `Condizioni obbligatorieta'` divergono in **23.111 righe su 67.300 (34 %)**: 22.371
  con `NO` + condizione «obbligatoria», 740 con `SI` + «opzionale». ⚠️ **Il numero «20.346 campi
  obbligatori» citato ovunque nel documento è la sola colonna `Obbligatorio = SI`.** La prova che
  decide: in `Dic_Nasc_001` sezione Madre tutte e 33 le righe hanno condizione «obbligatoria» mentre
  `Obbligatorio` dice SI solo per 10 — e fra i NO c'è **`cognome`**, con `nome` a SI. Regola adottata:
  **governa la condizione** («obbligatoria»→S, «opzionale»→N, espressione→condizionata con la stessa
  grammatica `campo,operatore,valore` di regole e allegati, quindi **stesso motore**), `Obbligatorio`
  vale solo dove la condizione tace. Su Morte_001: 38 campi con la vecchia lettura, **85** con questa.
  ⚠️ La semantica ufficiale **non è pubblicata in nessuna fonte ANSC**: da chiedere a Sogei (open point).
  ⚠️ Nei CSV c'è una **riga di intestazione ripetuta per file** (374 in tutto): 67.674 righe = 67.300 di dato.
- **`ANALISI_Front-End-Angular_v0.6.docx`** (04/10/2026, **corrente**) — impostazione del front-end Angular 18 sulla
  libreria condivisa `fsha_mf-shared-library-main/` (micro-frontend, shell che condivide la libreria,
  **caricamento differito oggi non adottato → RF-FE-11/OP-FE-12**). ⚠️ **Nessun riferimento a Keycloak**
  (non confermato: l'autenticazione è rinviata all'impianto di sicurezza e profilazione, OP-FE-11).
  v0.1/v0.2 generate da `strumenti/genera_frontend_angular.py`; **dalla v0.3 si modifica il file reale**
  (`strumenti/fe_v0_3.py`). Figure: `strumenti/diagrammi_frontend.py img`.
  **v0.5** (`strumenti/fe_v0_5.py`): certificati di postazione assegnati al remote **mfOperation**,
  testata e piè di pagina sul nuovo `Footer cdr.jpeg`, sottocapitolo sulla **deroga del menu da ConfigMap**.
  **v0.6** (`strumenti/fe_v0_6.py`): ⚠️ la mappa delle schermate copriva **undici** voci con il back-office
  ridotto a tre righe aggregate; ora porta l'inventario delle **diciassette pagine** del back-office con i
  loro componenti di libreria. Corretti i conteggi («venticinque schermate», «cinque funzioni da
  costruire») e l'elenco dei micro-frontend, che non comprendeva mfOperation. 16 punti aperti.
- **`DISEGNO_Back-Office_ANSC_v0.10.docx`** (12/10/2026, **corrente**) — il disegno del back-office pagina
  per pagina: **20 pagine** + postazioni, ciascuna con wireframe, scopo, **tabelle sottese** e **campi,
  colonne e azioni**. **12 capitoli, 61 tabelle, 30 figure, 2 commenti di Word** e **32 punti aperti
  (BO-1…BO-32)**; copertura di **21 tabelle** del modello + `ANAG_USR.SOGGETTO` in lettura. Capitoli
  propri: la cornice
  (testata e piè di pagina), **«Il codice di sessione verso ANSC»** (dalla v0.7), il **registro delle
  pagine e del menu** (4 tabelle `ANSC_CFG_APPLICAZIONE`/
  `_PAGINA`/`_PAGINA_ABILITAZ`/`_TEMA`), la copertura del modello dati, le indicazioni per Kubernetes.
  ⚠️ **I commenti di Word sono 2, non 6**: quattro sono stati chiusi lavorando sul file.
  Wireframe: `strumenti/wireframe_bo.py` (primitive) + `pagine_bo.py`, `pagine_bo_v2.py`,
  **`pagine_bo_v3.py`** (allegati, soggetti e caricamento da file, v0.8), **`pagine_bo_v4.py`**
  (numerazione, v0.9), **`pagine_bo_v5.py`** (identificativi dei soggetti, v0.10); ogni versione ha il
  suo `strumenti/bo_v0_N.py`. ⚠️ **`pagine_bo.py` non rigenera più `bo_allegati.png` né
  `bo_numerazione.png`**: le figure di quelle pagine vengono dai moduli nuovi. Il merito delle versioni
  v0.8→v0.10 (processo degli allegati di Side, le due pagine della numerazione, la pagina degli
  identificativi dei soggetti) è in «Stato attuale del lavoro».
  ⚠️ **Figure e piè di pagina sono una coppia**: la v0.6 ha dovuto risostituire **tutte e 18 le figure**,
  rimaste al piè di pagina a tre colonne dopo che la primitiva era stata riscritta — rigenerare i PNG non
  aggiorna il `.docx`, serve riscriverne il blob. ⚠️ Si legge insieme all'analisi del front-end: qui le
  pagine, lì i componenti ([R2] ↔ [F8]).
- ⚠️ **Le versioni v0.1…v0.4 del WORKFLOW sono state ELIMINATE dal repo** il 25/11/2026 (restano la v0.5 e la v0.6, corrente): i blocchi qui sotto le descrivono per memoria delle decisioni, ma i file non ci sono più.
- **`WORKFLOW_Interfacce-SIPO-ANSC_v0.1.docx`** (21/10/2026, `strumenti/genera_workflow_interfacce.py`,
  dal template DAD come la PROCEDURA): le interfacce del workflow SIPO-ANSC **pagina per pagina** — un
  capitolo per ciascuno dei 10 punti di `img/workflow_ansc_sipo.pptx` (letto a ogni esecuzione: testi per
  posizione, figura resa con `qlmanage -t -s 2400`), con pagine di SIPO, servizi ANSC chiamati, tabelle SIPO
  (dal codice: statocivile-web/-be, nascita-web/-be; le schermate del cap. 13 sono di una NASCITA) e
  dell'integrazione, stati SIPO/ANSC in ingresso e in uscita, transizioni, testo e immagini del cap. 13
  dell'analisi v3.44 (letti dal .docx) e schermate di Side del 13.1. Diagramma a stati
  `strumenti/diagrammi_workflow_stati.py` (stato = coppia SIPO·ANSC). 14 punti aperti WF-1…WF-14.
  ⚠️ Il .pptx è stato modificato dall'utente DOPO la v3.44 (15:47): la firma USC ha ora il pulsante
  «Chiudi» e il servizio R014; il PNG nell'analisi v3.44 è quello vecchio.
  **v0.2 (21/10/2026, `strumenti/wf_v0_2.py`, corrente)**: ⚠️ parte dalla v0.1 **RIVISTA A MANO
  dall'utente** — si modifica il file reale, `genera_workflow_interfacce.py` NON va più rieseguito.
  Solo le **pagine nuove** (Validazione, Firme dei dichiaranti, Conformità, Firma dell'USC): capitolo
  «Le pagine nuove: parti e comportamento comuni» (testata dell'atto, linguette, pulsanti comuni;
  diagramma sessione/esito da accertare/sospensione/ELIMINA EVENTO) + per pagina **ipotesi di
  schermata in stile SIPO** (`strumenti/schermate_sipo_wf.py`: palette `#8c0029` e font dal CSS di
  statocivile-web, impianto dalle schermate in `Sorgenti Documentali/Immagini sipo/`, Arial Narrow al
  posto di Titillium) e **diagramma a stati della pagina** con tabella Da/Evento/A/Effetti
  (`strumenti/diagrammi_pagine_wf.py`). ⚠️ **Decisioni dell'utente**: dopo le firme dei dichiaranti
  si segue Side (che vieta il ritorno alla bozza) MA il ritorno ai dati è consentito se TUTTI i
  firmatari possono firmare di nuovo (conferma firmatario per firmatario, finestra «Riaprire i dati»),
  altrimenti inibito → resta ELIMINA EVENTO; **WF-10**: la nuova validazione riconosce l'atto dal
  **numero comunale** associato all'atto (non dall'ID_ATTO di SIPO). Conformità: formula
  dell'attestazione dalla guida operativa ANSC §6.8 (il PDF lo genera ANSC con R010), preselezione
  proposta senza i P7M. WF-15…WF-21, [R6] documento Side conformità, [R7] guida ANSC, [R8] stile SIPO.
  18 capitoli, 64 tabelle, 36 immagini.
  **v0.3 (21/10/2026, `strumenti/wf_v0_3.py`, corrente)**: ⚠️ **l'utente NON vuole le pagine nuove a
  linguette** («si perde la transizione») → **schermate separate** di SIPO: ogni schermata si apre con
  un **banner verde di arrivo** (da dove si viene, che cosa è cambiato: numero comunale, idAnsc, stato
  ANSC); sezione «Il percorso fra le schermate» (figura `img/wf3_percorso.png` con le miniature in
  sequenza, comando/servizio/stato sulle frecce, salti tratteggiati + tabella dei passaggi); schermata
  nuova **«Esito della chiusura»** dopo CHIUDI. Figure: `schermate_sipo_wf.disegna_v3()` (prefisso
  `wf3_`; `disegna_tutte()` rigenera ancora quelle a linguette della v0.2). 18 capitoli, 65 tabelle,
  38 immagini.
- **`WORKFLOW_Interfacce-SIPO-ANSC_v0.6.docx`** (08/11/2026, `strumenti/wf_v0_6.py`, dalla v0.5 sul file reale): cap. «Anteprima · Validazione» con la NUOVA ipotesi di pagina voluta dall'utente — atto a sinistra; a destra il modello evento ad accordion per sezioni del mapping dell'UC con check (verde/rosso/arancione) e l'esito nella forma di AnscResponse (idOperazione, forcingCode, errors/warnings/infos con code/severity/text); **R009 automatica all'apertura** (niente pulsante VALIDA nella pagina); **forzatura = pulsante FORZA LA VALIDAZIONE + finestra «Attenzione!»** (spunto: schermata di Side, PROSEGUI ACCETTANDO LE ANOMALIE / TORNA ALLA COMPILAZIONE); esito positivo = messaggio + PROSEGUI. Figure `strumenti/schermate_anteprima_validazione_v2.py` → `img/anteprima_validazione/v2/av2_1…4` (la prima stesura, superata, è `schermate_anteprima_validazione.py`); diagramma `diagrammi_pagine_wf.validazione_v6()` → `wf_sd_validazione_v6.png`; transizioni riscritte. Assunti dichiarati: elenco e code delle anomalie superabili, percorso del campo nel text. La riga vuota della tabella 20 c'era già nella v0.5.
- **`PROCESSO_Numerazione-Comunale_SIPO-ANSC_v0.1.docx`** e
  **`PROCESSO_Attestato-Conformita_SIPO-ANSC_v0.1.docx`** (22/10/2026,
  `strumenti/genera_processi_side.py`, figure `strumenti/schermate_processi_side.py`): i due
  documenti di processo di Side (numerazione comunale v1.0, attestato di conformità v1.1)
  **adattati a Roma**, con la STRUTTURA del documento di Milano (attori, servizi/processo e scenari,
  pagine, sviluppo propedeutico o casi di prova) + un capitolo «Che cosa cambia rispetto a Side»
  + punti aperti NC-1…NC-8 / AC-1…AC-6. Dal template DAD. ⚠️ **Due stili di schermata**: la
  numerazione sta nel **back-office** → cornice Roma Capitale (`wireframe_bo`), una mattonella
  «Numerazione comunale» con due voci, **senza registro** (serie unica per anno, sei cifre, v3.41),
  finestra «Segna come utilizzato» che chiede l'idAnsc; la conformità sta nel **percorso SIPO** →
  stile SIPO (`schermate_sipo_wf`), schermata separata con banner di arrivo, tre stati (iniziale /
  anteprima / nessuno). ⚠️ Conformità: preselezione = **tutti** (analisi; flag NULL = selezionato),
  l'esclusione dei P7M resta solo come AC-3; le operazioni del concentratore per R010/R007
  **mancano in `ansc-v1.yaml`** (AC-1). Le tabelle di R007/R010/ModelAllegatoRif si leggono dai
  contratti ANSC, quella del servizio da `ansc-numerazione-v1.yaml`. Il disegno del back-office v0.10
  va ancora riallineato (NC-7).
- **`ANALISI_Identita-Profilazione-IAM_v0.13.docx`** (20/10/2026, **corrente**,
  `strumenti/v0_13_iam_schema.py`): ⚠️ **ARRIVATE LE DDL VERE di management**
  (`Sorgenti Documentali/management-schema.sql` = [F14], solo struttura, nessun dato), lette da
  **`strumenti/schema_management.leggi()`** — base unica per tabelle del documento e DDL Oracle
  (`DDL_Profili-Oracle_v0.2.sql`). Il capitolo delle strutture dati è riscritto sullo schema e
  **non contiene più nulla di dedotto dalla JPA** (la JPA resta solo come riscontro, tabella
  delle differenze). Fatti: **24 tabelle** = 7 nucleo + 10 altre + **2 senza classe**
  (`applicazione_padre`, doppione delle colonne padre di applicazione; `utente_profilo_per_applicazione`)
  + **5 copie di lavoro senza chiavi** (utente_10032026, utente_ante_sostituzione_cf, utente_prod
  con le colonne di password e CF; marco_vav, uten_prof_produzione) → non si migrano, DS-14, PI-42;
  `v_str_organizzativa` è una **TABELLA** con PK; **23 FK, 5 unicità, 0 CHECK**; tracciatura su 9
  tabelle (la mappa `AbstractPostgresEntity`, libreria non fra le sorgenti); lunghezze diverse
  (cd_applicazione 15, ds_abilitazione 100, ds_password 100 vs 260 della classe); **8 sequenze**:
  manca ente_id_ente_seq, e la classe chiede `nodoStruttura_id_nodo_seq` mentre esiste
  `nodo_struttura_id_nodo_seq` → creazione nodo probabilmente rotta (PI-44). Le FK c'erano già:
  MA-05 corretto (la cancellazione di un'abilitazione usata è rifiutata dal DB). DDL Oracle
  fedele: nomi di vincolo con prefissi e nome originale a fianco, nessun vincolo aggiunto salvo il
  CHECK del booleano; indici sulle FK come raccomandazione Oracle. PI-39 chiuso, PI-42…44.
- **`ANALISI_Identita-Profilazione-IAM_v0.12.docx`** (20/10/2026,
  `strumenti/v0_12_iam_sequenza.py`, dalla v0.11 salvata dall'utente alle 09:14): diagramma di
  sequenza del login nelle applicazioni nuove (`diagrammi_iam.sequenza_login()` →
  `img/iam_sequenza_login.png`, Figura 7, frammento «alt» per l'utente non censito); figure
  seguenti rinumerate (modello dati = 8, dominio dei profili = 9).
- **`ANALISI_Identita-Profilazione-IAM_v0.11.docx`** (20/10/2026,
  `strumenti/v0_11_iam_vecchio_tobe.py`, dalla v0.10 **rivista a mano** dall'utente, che ha
  spostato «Punti aperti» in coda): ⚠️ **il cap. «Scelte effettuate per il TO BE» vale per il
  SOLO mondo nuovo** (Angular, back-office ANSC). Al posto di «Un solo impianto…» e «Perché non
  si comincia dalla libreria» (bocciati dall'utente: confliggevano col «lasciare com'è»): «Portare
  il nuovo login sui front-end Thymeleaf: che cosa significherebbe» (perimetro misurato: 35 FE
  tutti su CommonWeb, 1.680 template, 614 controller, 628 classi/4.781 getRuoloBe, 4.829
  getRuoli().get(0), 50 BE avviabili di cui 45 con RestSecurity, 3.360 @PreAuthorize in 42
  moduli; interventi per strato; prove) e «Perché conviene lasciare il vecchio ambiente com'è».
  ⚠️ **NIENTE stime in giorni/uomo** (decisione utente: dipendono dalle risorse) — tolte anche
  quelle di [F10]. ⚠️ **IL BFF È FUORI DAL TO BE** («non digerito»): la piattaforma consegna il
  token in cookie HttpOnly `Bearer` e il service mesh lo inoltra come `Authorization: Bearer`
  (`AuthenticationFilter.java:125` del mesh) → sottocapitolo «Il token nel browser: tre
  requisiti» (niente token nel corpo, niente localStorage, anti-CSRF); il BFF resta in Parte II
  come variante non adottata; PI-19/20/21 chiusi, PI-29 riformulato. Tolte le sequenze A/B e
  «Che cosa cambia rispetto a oggi»; Figura 6 = `diagrammi_iam.mse_nuovo()` →
  `img/iam_mse_nuovo.png`. Il cap. integrazione «Il vecchio ambiente» è ridotto a rimando.
  ⚠️ Resta da valutare con l'utente il cap. dei ruoli, che propone modifiche ad ANAG_USR.
- **`ANALISI_Identita-Profilazione-IAM_v0.10.docx`** (20/10/2026,
  `strumenti/v0_10_iam_strutture.py`; figura `diagrammi_iam.dominio()` → `img/iam_dominio.png`):
  nuovo cap. 12 «Le strutture dati del servizio di profilazione». ⚠️ **NON C'È DDL di
  management** (nessuno script SQL, nessuna migrazione, schema non generato dal codice): le
  strutture sono **estratte dalla mappatura JPA** (17 classi = 16 tabelle + la vista
  `v_str_organizzativa`), e il documento lo dichiara → **PI-39** (chiedere `pg_dump --schema-only`).
  auth e service mesh **non hanno tabelle**: leggono management dalle API interne. Una sola
  specifica `TABELLE` nello script genera sia le tabelle del documento sia la **DDL per ORACLE**
  (anche come file a parte `Documenti finali/DDL_Profili-Oracle_v0.1.sql`, rigenerato dallo
  script): nomi di tabelle/colonne **as is** (il servizio li usa così), vincoli con prefissi
  PK_/UK_/FK_/CK_/IX_ entro 30 byte, **21 FK** (15 dai join, 4 proposte, 2 dedotte dal nome),
  3 UK proposte (username, CF, terna dell'abilitazione), CHECK solo dove il codice confronta
  valori (S/N, G/P, 0/1); proprietario `PROFILI_OWN` NO AUTHENTICATION, utenza `PROFILI_APP`
  con ruolo e sinonimi privati (codice invariato), tablespace cifrato, Unified Auditing — nomi
  proposti → **PI-40**; chi decide Oracle per una piattaforma condivisa → **PI-41**. ⚠️ Con le FK
  le cancellazioni «a riga singola» di abilitazione/applicazione/menu/ambito/struttura/
  visibilità (`*Domain.java`) verranno **rifiutate** se l'oggetto è usato: cambio di
  comportamento dichiarato. Raccomandazioni **DS-01…DS-13** per il «dominio dei profili» a
  parte (PDB dedicato raccomandato, schema dedicato minimo; nessun collegamento con
  MATR_USR/ANAG_USR/ANSC_USR). 12 capitoli, 66 tabelle, 9 immagini.
- **`ANALISI_Identita-Profilazione-IAM_v0.9.docx`** (15/10/2026,
  `strumenti/v0_9_iam_vecchio.py`): ⚠️ **INDIRIZZO DELL'UTENTE: per il vecchio ambiente (35 FE
  Thymeleaf, 44 BE, ANAG_USR, AnagrafeWeb, header di portale) si lascia TUTTO COM'È**; la
  piattaforma MSE si adotta solo per il mondo nuovo (Angular, back-office ANSC). Sottocapitolo «Il
  vecchio ambiente: lasciarlo com’è» dopo i rischi del cap. integrazione; riallineate la risposta
  (c) dell'Executive summary e la proposta A/B; tolti tutti i «⚠️» anche dalle tabelle (zero nel
  documento). ⚠️ Il cap. «Scelte effettuate per il TO BE» descrive ancora il passaggio dei 35 FE
  alla piattaforma (sequenze A/B, token in sessione): da riallineare se l'utente lo chiede.
- **`ANALISI_Identita-Profilazione-IAM_v0.8.docx`** (15/10/2026,
  `strumenti/v0_8_iam_interfaccia.py`): parte dalla **v0.7 rivista a mano dall'utente** (tolti «⚠️»
  e formule «dalla versione 0.7», cap. 6 → «Scelte effettuate per il TO BE»: vedi la memoria sullo
  stile) e aggiunge nel cap. dell'integrazione «L’interfaccia di amministrazione» (dichiarata da
  [F12] §6.2, codice assente → PI-36 riformulato; serve; per SIPO sola lettura in A, unico punto di
  gestione da estendere in B) e «Le credenziali: che cosa si aggiunge» (persone: no, restano in
  IAM; registro utenti: sì, terzo con ruolo distinto; segreti tecnici: tre famiglie in transizione)
  + un rischio + PI-38. ⚠️ `D.h()` confronta per INIZIO del titolo: «I rischi» trovava prima «I
  rischi dell’intervento» → usare `esatto=True` quando un titolo è prefisso di un altro.
  ⚠️ `v0_7_iam_mse.py` NON va più rieseguito: genererebbe la v0.7 senza
  le modifiche dell'utente.
- **`ANALISI_Identita-Profilazione-IAM_v0.7.docx`** (15/10/2026,
  `strumenti/v0_7_iam_mse.py`; figure `diagrammi_iam.mse()` → `img/iam_mse.png` e
  `diagrammi_iam.management()` → `img/iam_management.png`). **LA STRADA È CAMBIATA: sipo-auth e
  sipo-profili NON si costruiscono, si ADOTTA la piattaforma MSE** dell'area Entrate e Sportelli
  Unici ([F12] = `Sorgenti Documentali/Interventi_Innovazione_Progettazione_Architettura_v1.1.docx`):
  **roma-capitale-auth (L2)**, IAM (L3), **roma-capitale-management (L4)**, service mesh. Codice
  letto ([F13]) nelle cartelle `serv_roma-capitale-{auth,management,service-mesh}-main/` in radice.
  La libreria Angular `fsha_mf-shared-library-main` È il modulo comune MSE: `/msAuth/.../loginIAM`
  = l'operazione di accesso di auth (vuole `cd_ambito`+`cd_applicazione`) → PI-17 e PI-22 chiusi.
  Il committente ha chiesto di **valutare L4** con tre domande → quattro capitoli nuovi in coda
  (8 «Il servizio di profilazione della piattaforma» · 9 manutenzione = **MA-01…MA-18, 6 alte** ·
  10 miglioramenti = **MI-01…MI-12** + sicurezza in 5 misure, **sicurezza con rilievo ma NON
  centrale** (indicazione dell'utente) · 11 integrazione con la gestione AS-IS: modalità A (SIPO
  fonte, piattaforma legge) come transizione, B (piattaforma fonte, R_UTENTI_RUOLI proiezione) come
  approdo, C (doppia gestione) esclusa; 10 rischi). Cap. 6 riscritto nella sezione della soluzione;
  «token SIPO» resta il NOME del token che la piattaforma emette per SIPO. PI-31…PI-37.
  **11 capitoli, 51 tabelle, 8 immagini, 0 commenti.**
  ⚠️ **Fatti di codice che reggono la valutazione** (non ricercarli di nuovo): modello reale di
  management = 17 entità, più ricco dell'ERD di [F12] (profilo per applicazione con
  `cd_ruolo_profilo`; `ty_auth` G/P con applicazione padre; `utente_per_profilo.id_nodo` →
  `nodo_struttura` → `visibilita` tabella/colonna/valore — **ma nessuna operazione scrive
  `id_nodo`** e la visibilità restituita all'operatore è sempre vuota); gestione = CRUD a
  **sostituzione integrale** delle assegnazioni, cancellazioni fisiche, **zero @Secured/@PreAuthorize**;
  ricerca utente per CF dal 04/03/2026; token 480 min in cookie HttpOnly, ridotto in Redis oltre
  soglia; **il refresh rimette le abilitazioni del token vecchio** (`LoginDomain.java:759`) e il
  mesh riemette il token a 100 s dalla scadenza → **la revoca non ha effetto**; `/api/internal/**`
  pubblici in auth e management. ⚠️ **`management/.../application.properties` contiene credenziali
  in chiaro (DB, Redis, chiave privata JWT, righe 11/33/74)**: non riportarle MAI; le cartelle non
  sono in `.gitignore` e l'utente ha detto di lasciarle così — non committarle senza chiedere.
  ⚠️ **Vedere le pagine di un .docx**: Word via AppleScript — `open` NON restituisce il documento e
  `active document` è quello dell'utente: cercare `document i` per nome, poi `save as … file format
  format PDF` e `close … saving no`; per rasterizzare pagine qualsiasi (qlmanage fa solo la prima,
  swift non parte per la licenza Xcode) **JXA**: `osascript -l JavaScript` con `ObjC.import('PDFKit')`,
  `page.thumbnailOfSizeForBox(...)` → TIFF → `sips -s format png`. Nelle tabelle con nomi di classe
  lunghi Word allarga la colonna: spazio di larghezza nulla dopo i punti + `w:tblLayout fixed`.
- **`ANALISI_Identita-Profilazione-IAM_v0.6.docx`** (13/10/2026) — il documento unico su
  identità, profilazione e IAM, che accorpa l'AS-IS e le due analisi del committente. Il TO-BE è una
  **scala di soluzioni S0…S4** dalla più conservativa alla più coerente, con dentro S3 la variante del
  **BFF**. ⚠️ **S0 non è un'alternativa: è il pavimento** — nessuna delle altre chiude i servizi che oggi
  rispondono senza gettone. **6 capitoli, 25 tabelle, 7 figure, 23 punti aperti (PI-01…PI-23)**. Script
  `strumenti/genera_identita_iam.py`,
  `v0_2_iam_soluzioni.py`, `v0_3_iam_bff.py`, **`v0_4_iam_scelte.py`**; figure
  `strumenti/diagrammi_iam.py img`.
  **v0.4** = verifica di congruenza con la cartella **`Sorgenti Documentali/Interazione IAM/`**
  (manuale di integrazione applicativa IAM, `sso-provider-communication.pdf`, manuale operativo
  RDE_COEC, `Analisi_Incrociata_IAM_Profilazione.txt`, `Processo_Autenticazione_sipo-auth.txt`) +
  nuovo **cap. 6 «Scelte effettuate»** (10 sottocapitoli), che recepisce in termini operativi il
  processo dettato dal committente: **`sipo-auth` è il solo punto di autenticazione di SIPO** — parla
  con IAM in OIDC, emette il **token SIPO**, espone il **JWKS** con cui i back-end ne verificano la
  firma e fa da **BFF per la shell Angular**; nuovo **`sipo-profili`** (estensione di AnagrafeBE,
  raggiungibile solo da sipo-auth) per ruoli/aree/funzionalità a partire dal codice fiscale; i **35
  front-end Java si configurano, non si riscrivono** (LOGIN_USER in sessione resta, il token accanto e
  **mai nel browser**); il **portale resta reverse proxy ma non inietta più l'identità** (solo
  `x-real-ip` e `x-client-sn-sipo`). ⚠️ **`profiloBe` nel token esiste per non toccare le
  `@PreAuthorize`**, che ragionano su **un ruolo solo**: nel solo StatoCivileBE sono **393**; la lista
  completa dei ruoli viaggia accanto. ⚠️ **Il vocabolario dell'autorizzazione non coincide**: i
  back-end decidono su un ruolo, la libreria Angular su `user.abilitazioni`, e **il token SIPO non
  porta le abilitazioni** — senza, il menu del back-office ANSC (che poggia su
  `ANSC_CFG_PAGINA_ABILITAZ`) non ha su che cosa filtrare. **Due sequenze di adozione**: A = la
  libreria diventa client OIDC (35 rilasci, ~55-75 gg/uomo) · B = sipo-auth fa da proxy davanti ai
  front-end (nessuna modifica ai FE, ~35-50 gg/uomo) — ⚠️ **la B senza una NetworkPolicy che impedisca
  di raggiungere i front-end scavalcando sipo-auth non è sicura e non va adottata**.
  ⚠️ **Verifiche fatte sulle fonti, non riprese dalle analisi del fornitore** (sono quelle che hanno
  cambiato il testo): «management» **non è un servizio di IAM** — le 57 occorrenze nel manuale sono il
  titolo del documento stesso (Identity and Access **Management**) → **PI-05 chiuso**; `iv_pg_*` /
  `iv_dg_*` / `iv_ass_*` **non esistono** (0 occorrenze: persona giuridica e delega stanno solo negli
  header `IV-PG-*` e `IV-DG-*`, «abbr. assistito» non compare mai) — il committente ha chiesto di
  descrivere comunque la fase 3 in forma affermativa, quindi il rilievo **resta nei punti aperti, non
  nel corpo**; in OIDC **non esiste alcun claim di gruppo o ruolo** (`iv-portal-groups` è solo header);
  `getRuoloBe()` nei front-end = **4.781** occorrenze; AnprClient = **59 dichiarazioni nei pom su 41
  moduli di back-end** (non «trenta»); `msAuth` esiste nella libreria Angular
  (`AuthenticationIAMGuard`) **non nel manuale IAM**, e nella libreria non è richiamato da nessuno.
  ⚠️ **v0.5 (`strumenti/v0_5_iam_ruoli.py`) — IL CAPITOLO SUI RUOLI. Verificato sul manuale [F4]
  (Ed. 16 del 23/06/2025): IAM porta GRUPPI, non ruoli applicativi.** In modalità header la Tabella 2
  ha **`iv-portal-groups`** = «elenco dei gruppi LDAP», usabili «**macroscopicamente**» per dire se
  l'utente è abilitato a una funzione o a un'applicazione; in **OIDC gli scope pubblicati sono due e
  non contengono i gruppi** (`profile` = iv_user/iv_nome/iv_cognome/iv_codfis/iv_email ·
  `tipo_utente` = iv_tipoutente). ⚠️ **PI-06 CHIUSO in positivo**: «il codice fiscale dell'utente
  viene **garantito** nella variabile `iv-codfis`» — decisione dell'utente: **si prende dall'header**.
  ⚠️ **In OIDC il `sub` di un dipendente NON è il CF**: è `nome.cognome`; il CF è il claim
  `iv_codfis`. ⚠️ **`sysgroup` non è in Tabella 2** (SIPO dipende da un header non documentato → in
  OIDC diventa `iv_tipoutente`). ⚠️ Esiste **`ws.comune.roma.it`** per back-end e SPA, con le stesse
  header-variables purché il client inoltri i cookie (§3.1.1) — alternativa a OIDC per l'Angular.
  ⚠️ **Formato di `iv-portal-groups`**: gruppi separati da **virgola**, componenti del DN da
  **backslash-virgola** — uno `split(",")` ingenuo dà **8 pezzi invece di 2**: serve `(?<!\\),`.
  **ARGOMENTO CHE DECIDE**: i gruppi potrebbero sostituire al massimo l'**appartenenza**, mai la
  **capacità** — nessun gruppo LDAP saprà mai che un ruolo può usare una funzionalità di un'area,
  quindi il livello nuovo serve **in ogni scenario**.
  **Meccanismo proposto**: nuova **`CONF_RUOLO_FUNZIONALITA`** (ruolo × area × funzionalità,
  `FLG_PREDEFINITA`) in **ANAG_USR** — ⚠️ con la convenzione del **vecchio** mondo, non [R5]: la
  nomenclatura la detta lo schema che ospita; `R_UTENTI_RUOLI` diventa una **proiezione** e guadagna
  **`COD_ORIGINE`** (DERIVATA/AGGIUNTA/RIMOSSA, stessa primitiva di `ANSC_CFG_CAMPO`) +
  **`FLG_PRINCIPALE`**. ⚠️ **Il contratto a runtime NON cambia**: i 35 FE e le 3.360 `@PreAuthorize`
  restano intatti, il ruolo diventa unità di **amministrazione** e la riga per utente resta unità di
  **esecuzione**. Matrice iniziale **ricavata dai dati** con una query di scoperta e soglie
  **10 %/90 %** (deciso dall'utente; la banda centrale la decide il funzionario) + **report di
  differenza** prima di cambiare regime. ⚠️ **`getRuoli().get(0)` ricorre 4.829 volte** e gli ID dei
  ruoli esistenti vanno da 1 a 8: i ruoli nuovi prendono **ID alto**, e un `ORDER BY FLG_PRINCIPALE`
  rende deterministici quei 4.829 punti **senza toccarne nessuno**. `isMultiProfilo` è dichiarato e
  **mai usato**. ⚠️ **PI-27 APERTO di proposito**: una matrice di capacità o due (entrambe riportate
  per esteso, su richiesta dell'utente). Nuovi **PI-24…PI-28**; la duplicazione del jar è già RI-28.
  ⚠️ **v0.6 (`strumenti/v0_6_iam_armonia.py`) — IL CAPITOLO 6 RIVISTO SU TRE PUNTI** chiesti
  dall'utente: (a) l'impianto deve valere **per entrambe le generazioni di front-end** (35 Thymeleaf
  da ritoccare + Angular nuovo), con confronto voce per voce e **quattro esclusioni motivate** — due
  emittenti di token, gettone nel browser, OIDC FE per FE, modalità header sulle chiamate che fa il
  **browser**; (b) il **token nelle intestazioni tratta per tratta**; (c) **l'armonizzazione col BFF**.
  ⚠️ **IL FATTO CHE RENDE L'INTERVENTO PROPORZIONATO**: `Authorization: Bearer` è **già**
  l'intestazione di oggi — cambiano **chi firma** (HMAC comune → RS256 di sipo-auth) e **che cosa c'è
  dentro** (utenza tecnica → persona), non il trasporto: è per questo che le 4.781 chiamate non si
  toccano. Il token SIPO verso i FE in sequenza B viaggia in **`X-Sipo-Token`**, ⚠️ **mai in una
  `iv-*`** (quelle sono dell'Access Manager e il perimetro le riscrive).
  **Cinque regole di igiene**: il perimetro **cancella** `iv-*` e `X-Sipo-Token` in arrivo dal client ·
  i FE accettano traffico solo dal perimetro · niente token in query string (finisce nei log) · niente
  cookie leggibile da script · nome di intestazione riservato.
  ⚠️ **VINCOLO DI DIMENSIONE, e revisione di una mia raccomandazione**: il manuale chiede di ridurre
  le variabili di intestazione «a quelle strettamente indispensabili» **per limitarne la dimensione**;
  un token è 1-2 KB, con `abilitazioni[]` inline cresce con le righe di `R_UTENTI_RUOLI` dell'utente, e
  oltre gli **8 KB** tipici il proxy rompe **tutte** le chiamate di quella persona. Quindi **dove stanno
  le abilitazioni si decide su una MISURA, non su un principio** (misurare l'utente con più righe);
  se sono molte, nel token restano ruoli+profilo e le abilitazioni si leggono una volta da `/identita`.
  ⚠️ **L'IDEA CHE ARMONIZZA I DUE MONDI**: **il mondo Thymeleaf è già un BFF per costruzione** — la
  pagina la compone il server, il gettone sta nella sessione, il browser ha solo `JSESSIONID`.
  Armonizzare non è rendere il vecchio simile al nuovo: è **dare al nuovo la proprietà che il vecchio
  ha già**, enunciata come vincolo verificabile — *il gettone non attraversa mai il browser*. Due
  conseguenze: i 35 FE **non hanno bisogno di un BFF** (gli manca solo che il token nella sessione ci
  sia), e **la sequenza B è il BFF applicato al vecchio** (sipo-auth davanti ai FE fa per loro il
  mestiere del BFF) — le due sequenze non sono una per mondo.
  **Otto buone pratiche del BFF**, e la terza è quella che si dimentica: ⚠️ **il BFF INTRODUCE il
  problema CSRF** (con l'autorizzazione in un cookie il browser la allega anche a richieste partite da
  un altro sito; col token in intestazione non esisteva) → **PI-29**. Più: uno per **shell** non per
  micro-frontend · cookie `Secure`/`HttpOnly`/`SameSite=Lax` · inoltro dei **soli percorsi dichiarati**
  (non un proxy generico) · sessione fuori dalla memoria · manifesto dei remote dalla stessa origine ·
  sonda di prontezza indipendente da IAM · interfaccia commutabile header→OIDC. ⚠️ **Il BFF non è il
  posto della logica applicativa**: appena traduce payload o aggrega è un secondo back-end non
  dichiarato. Nuovo **PI-30** = se i BE di SIPO possano stare sul dominio che l'ente dedica a back-end
  e SPA (stesse variabili di intestazione, purché il client inoltri i cookie): se sì, **il mondo nuovo
  può partire in modalità header** senza attendere OIDC. 30 punti aperti.
  ⚠️ Rimosse **due intestazioni vuote** che producevano due righe bianche nell'indice (l'indice si
  genera dagli stili, non dal testo). Nuova primitiva **`docx_comune.frontespizio()`**: la versione non
  sta solo nella Storia — il template la ripete nel riquadro di testa e nella testata di pagina, dove
  era rimasta indietro di due versioni.
- **`Documenti finali/verifica-header-iam/`** — la pagina di diagnosi da innestare in un FE Thymeleaf
  per sapere che cosa IAM manda **davvero** (il manuale la suggerisce in §3.2):
  `VerificaHeaderIamController.java` + `verificaHeaderIam.html` + `README.md`. Spenta per difetto
  (`@ConditionalOnProperty`: senza la property il bean non esiste), valori **mascherati** salvo
  `?completo=1`, `Authorization`/`Cookie` mai stampati, ogni apertura a WARN. Confronta header e
  sessione e mostra i ruoli **nell'ordine vero**, segnalando il primo. ⚠️ **Non compilata**: su questa
  macchina non c'è un JRE (`java_home` non trova nulla); verificata a parte la sola logica dello
  split dei gruppi.
- **`ASIS_Autenticazione-Profilazione_SIPO_v0.2.docx`** — la ricognizione dello stato di fatto:
  ⚠️ **due sicurezze che convivono**, quella delle **persone** debole (SIPO non autentica, si fida di
  header di portale, permesso per utente e non per ruolo) e quella delle **macchine** matura
  (PKI/keystore/SAML nel client ANPR, registro postazioni). 12 punti aperti + 21 rilievi.
- **`PROCEDURA_Formazione-Atto_SIPO-ANSC_v0.1.docx`** (10/09/2026) — il percorso dell'operatore in
  **otto passi**, dal menu di SIPO all'atto firmato, generato da `strumenti/genera_formazione_atto.py`
  **a partire dal template DAD** (svuotamento del corpo dopo l'elemento 29, come `genera-spec-api.py`).
  Figura `strumenti/diagrammi_formazione.py` → `img/formazione_atto.png`: due corsie (SIPO / ANSC),
  gli otto passi numerati, il ramo tratteggiato di chi non acquisisce il token, la linea del **punto
  di non ritorno**. Ogni passo ha una tabella «In sintesi» (che cosa serve · che cosa produce · se
  manca). ⚠️ **Due nodi che il documento mette in evidenza e che sono decisioni dell'ufficio, non
  tecniche**: (a) il **passo 2 è facoltativo ma si paga al passo 7** — senza token niente R005, senza
  identificativo del soggetto il deposito richiede il collegamento manuale «fortemente sconsigliato»;
  (b) ⚠️ **il passo 8 CONTRADDICE LA PRASSI DI ROMA**: oggi un atto si corregge **fino alla
  mezzanotte**, con ANSC la finestra si chiude all'avvio della firma. Tre strade tabellate: allineare
  la prassi · ritardare la firma a fine giornata · distinguere per tipo di errore. Chiude con le
  **quattro funzioni oggi mancanti** (maschere di caricamento documenti, campi solo-ANSC, consegna
  del codice di sessione con tempo residuo, stato ANSC nelle maschere di ricerca e dettaglio).
- **`SPEC_API_Integrazione-ANSC_v0.2.docx`** + **`ansc-v1.yaml`**, **`ansc-dizionari-v1.yaml`**,
  **`ansc-automazione-v1.yaml`**, **`ansc-numerazione-v1.yaml`**, **`genera-spec-api.py`** — specifica
  delle API di tutti i pod secondo
  `Naming_convention_X_API_v1.00.docx`. **I `.yaml` sono la fonte autoritativa**; il `.docx` (10 cap.,
  262 tabelle) è **generato** e non va editato a mano. ⚠️ **Dalla v0.2 le operazioni sono 57 su quattro
  contratti** (`ansc-v1` 34 · `ansc-dizionari-v1` **8** · `ansc-automazione-v1` 5 ·
  **`ansc-numerazione-v1` 10**, il contratto di `num-ansc-sipo` della v3.39): le «45 operazioni»
  citate altrove in questo file sono il conto della v0.1, che fra l'altro contava 6 operazioni dei
  dizionari quando il contratto ne aveva già 8.
  Copre le schede di operazione complete, i modelli di dati per pod, l'elenco unico dei codici di errore, la
  lista di controllo di conformità, gli interventi di allineamento rispetto alla v2.6 e i punti aperti
  PS-1…PS-7. Cfr. il blocco «SPECIFICA DELLE API DI TUTTI I POD» in «Stato attuale del lavoro».
- **`STUDIO_Identificativi-ANSC-verso-ANPR_v0.5.docx`** (**corrente**; v0.1→v0.4 superate, è
  [R24] dell’analisi). ⚠️ **La v0.5 è la v0.4 ALLEGGERITA E MANDATA IN REVISIONE**, non una
  stesura nuova: 7 capitoli (erano 9), 10 tabelle, 1 figura, **3 commenti di Word da
  preservare**; tolti i capitoli «Il client ANPR di SIPO: com’è fatto e in che stato è» e
  «Punti aperti» → **AN-01…AN-09 non sono più nel documento** (restano gli interventi I1…I6 e
  il loro ordine), e la Storia **non ha la riga della v0.5**. Il resto del blocco qui sotto,
  scritto sulla v0.4, vale ancora: i capitoli rimasti sono gli stessi.
  ⚠️ **RILIEVO DEL REVISORE, da sciogliere prima di riusare il racconto della catena**: i tre
  commenti sono di un referente del fornitore (FABIO SCOTTO DI SANTOLO) e dicono tutti la stessa
  cosa — «questo servizio non è presente in produzione, dovrebbe essere stato dismesso dopo che
  è terminata la migrazione da AGGIOR, attualmente quella logica si trova nel servizio
  `all-anpr-sipo`». Tocca il punto in cui il documento fa partire i tre batch da
  `ClientSuperNetVA.recuperaInfoAnagrafica` su **AGGIOR**: se quel servizio è dismesso, la
  sorgente dei dati del batch non è quella e **gli interventi I1/I2/I3 vanno riformulati**
  (restano nel concentratore, ma la provenienza del dato cambia). Da chiudere con lui, non per
  deduzione.
  ⚠️ **IL FILE CONSEGNATO È STATO RIVISTO A MANO DALL'UTENTE (01/11) e committato: si modifica IL FILE
  REALE, NON si rigenera da `strumenti/idansc_v0_4.py`** — lo script produrrebbe la mia stesura e
  perderebbe le sue modifiche. Che cosa ha cambiato: cap. 2 «La risposta, in breve» → **«Si può
  registrare l'Id dell'atto ANSC su ANPR?»**, **eliminato il capitolo «Da dove viene oggi
  l'identificativo dell'atto»** (i suoi contenuti — `AttoAnscBL.creaAttoAnsc` chiamata solo dalle
  maschere, asimmetria fra i due `ATTO` — restano in AN-01 e nel blocco qui sotto), «Come è fatta la
  catena» → «Come sono fatti i processi», «Tre **difetti**» → «Tre **issue**».
  **Stato del file consegnato: 9 capitoli, 13 tabelle, 1 figura, 0 commenti, 9 punti aperti
  AN-01…AN-09, interventi I1…I6.**
  ⚠️ **PERIMETRO RISTRETTO DALL'UTENTE (30/10): SOLO L'IDENTIFICATIVO DELL'ATTO.** «È il soggetto
  che non interessa» → tolto il capitolo sulla Predisposizione Anagrafica e ogni occorrenza della
  parola «soggetto» (zero nel documento). **Non reintrodurre la metà sul soggetto.**
  **LA RISPOSTA: sì, l'id dell'atto ANSC si può passare, e per i decessi funziona già.**
  `tipoAttoANSC` (`tipoDato.xsd:2129`, ns `http://sogei.it/ANPR/tipoDato`) = 7 campi, **4 obbligatori**:
  `idANSC`, `comuneRegistrazione`, `anno`, **`numeroComunale`** (⚠️ la forma ANSC **non** sostituisce la
  numerazione comunale) + `ufficioMunicipio`/`dataFormazioneAtto`/`trascritto`. `tipoAttoANPR` è un
  **`xs:choice`** fra `atto` e `attoANSC`, e negli schemi di operazione i due elementi sono **gemelli
  affiancati** (`attoEvento`+`attoEventoANPR`, `attoNascita`+`attoNascitaANPR`) → l'adozione è
  **additiva e reversibile, un'operazione alla volta**.
  ⚠️ **QUATTRO punti del client la trattano (non due, come diceva la v0.3)**, commutando su
  `getIdAttoAnsc() != null` **per reflection**: `Richiesta5008XmlGenerator:118` e `:357` (atto di nascita
  in mutazione), `:1036` (evento morte), `Richiesta2001XmlGenerator:172`, **`AnprUtilities:297` e `:352`**
  (blocco `tipoDatiEvento`, usato anche dallo scioglimento di unione). La funzione è
  `AnprUtilities.generateTipoAttoANPR:435`; fa `object.getAtto()` e poi `getIdAttoAnsc()` sull'`Atto` JPA
  **che quel metodo ce l'ha** → nessun errore di reflection, torna solo sempre null.
  ⚠️ **LA COMMUTAZIONE LEGGE CINQUE COLONNE, NON UNA** (il dettaglio che si sbaglia più facilmente):
  `ID_ATTO_ANSC`→`idANSC` · **`ID_COMUNE`** (`Atto.java:169`, **terza colonna di comune**, distinta da
  iscrizione/trascrizione) →`comuneRegistrazione` · `ANNO_ANSC`→`anno` · `NUMERO_COMUNALE`→`numeroComunale`
  · `DATA_ANSC`→`dataFormazioneAtto`. `NUMERO_NAZIONALE` **non** viene letto. Valorizzare il solo
  `ID_ATTO_ANSC` dà un payload **invalido**. Le sei colonne sono un blocco: `AttoAnscBL.creaAttoAnsc` le
  scrive insieme, `eliminaAttoAnsc` le azzera insieme.
  **STATO PER OPERAZIONE — tre livelli distinti (schema del client / classe Java / codice)**:
  5008 nascita · 5008 evento morte · 2001 · `tipoDatiEvento` = **sì/sì/sì, funziona oggi** ·
  **A001/A002 AIRE** = slot **sì** (`A000aire.xsd:46` e `:112`) ma **manca il campo in
  `RichiestaA001.java`** → rigenerare la classe + estendere il generatore · **1001/1002 iscrizione** =
  slot **assente nel client**, presente in 9.2.9 → riallineare lo schema, poi rigenerare, poi estendere ·
  2000/3000/P000 = nessuno slot in entrambi gli alberi.
  ⚠️⚠️ **DUE AFFERMAZIONI DELLA v0.3 SONO SBAGLIATE — non ripeterle** (AN-11/AN-12 riscritti):
  (a) **gli schemi imbarcati nel client NON sono «anteriori ad ANSC»**: `tipoDato.xsd` del modulo e
  quello di 9.2.9 concordano su **ogni** nome ANSC (`tipoAttoANSC` 4 e 4, `idANSC` 1 e 1,
  `idSchedaSoggettoANPR` 2 e 2) e divergono per **due soli complexType**, `tipoDatiPoligamia` e
  `tipoPoligamie`; **lo scostamento reale è UNO: 3 slot in `1000iscrizione.xsd`** (0 contro 3), e i
  restanti **7 schemi di operazione su 8 sono allineati** (4000estrazione 5/5, 5000mutazione 2/2,
  6001 1/1, A000aire 2/2, gli altri 0/0). (b) «gli XSD non descrivono il Java» è vero **ma va nei DUE
  sensi**: per `tipoAttoANSC` ci sono entrambi, per `attoNascitaANPR` dell'AIRE c'è l'XSD e **manca il
  Java**. È questo il fatto da dichiarare a chi rigenera, non «gli schemi sono vecchi».
  **I PROCESSI SCHEDULATI — 6 toccano ANPR, solo 3 portano atti** (solo `@Scheduled`, nessun
  pianificatore esterno): `int-be/BatchModController:38` **23:00** alimenta la coda (non chiama ANPR) ·
  `all-nas-be/AllineamentoNasciteBL:34`, `all-dec-be/AllineamentoDecCittBL:32`,
  `all-matr-be/AllineamentoMatrimonioBL:29` tutti e tre alle **05:00** · `prog-be/AnprManager` 01:00
  (elettorale, zero «atto») · `cri-on-anpr-be/RecuperaPraticheCriAnpr` 04/11/17 (P001/P002/P003 +
  3002, zero «atto») → **gli ultimi due non sono pertinenti**.
  ⚠️ **I TRE BATCH NON CHIAMANO ANPR: chiamano `all-anpr-sipo`.** Sequenza: `/getListaCodiciEvento` (coda
  NOTEVE di INASAIA, porta 9393) → `ClientSuperNetVA.recuperaInfoAnagrafica(codiceIndividuale)` su
  **AGGIOR** → `RequestAnprSipo` (persona+codiceIndividuale+tipoEvento+codiceFamiglia) → endpoint del
  concentratore (`/allineamentoNascita`, `/allineamentoDecesso`, `/allineamentoVedovanza`,
  `/allineamentoCittadinanza`, `/matrimonio`, `/rettificaMatrimonio`, `/cessazioneMatrimonio`…). Le
  operazioni ANPR le sceglie il concentratore: nascita → **1001/1002/A001/A002/A006** per
  l'iscrizione (`AllineamentoNascitaAnpr:204-229`, secondo AIRE+motivo+idSchedaAnpr) e **5008** per la
  mutazione (`:108`); dec/citt → **2001, 2003, 2011, 5001, 5008**; matrimoni → **5008, 5012, 5013**.
  ⚠️ **DOVE SI ROMPE LA CATENA — CINQUE STRATI, il difetto è nel 3° e il 4° spiega perché**:
  (1) il batch passa dati **di AGGIOR**, che non ha il campo · (2) gli endpoint scelgono bene
  l'operazione · (3) **`common/Convert.java` — `generateAtto:1033`, `attoConverter:177`,
  `generateAttoDaAggior:1250` non valorizzano le colonne ANSC**; nel modulo la sigla ANSC non compare mai ·
  (4) **le strutture di trasporto non portano il campo**: `EstremiAttodiStatoCivile` = 7 campi
  (comuneRegistrazione, tipoRegistrazione, anno, numero, parte, serie, esponente), `dtoSC/AttoVO` = 9
  (idComuneIscrizione/Trascrizione, numeroAtto, anno, parte, serie, trascritto, idTipoAtto, esponente) ·
  (5) il client è pronto e **non va modificato**.
  ⚠️ **DUE CONVERTITORI DISTINTI, non confonderli**: **`Convert.java`** = percorso dei **batch**
  (sorgente AGGIOR) · **`ConvertSC.java`** = percorso **in linea** dello stato civile (sorgente `AttoVO`
  di SIPO, `generateAtto:655`, `generateAttoCittadinanza:694`). ⚠️ `ConvertSC.generateAtto` valorizza
  `comuneIscrizione`/`comuneTrascrizione` e **non** `comune`: anche lì il comune di registrazione
  resterebbe vuoto.
  **GLI INTERVENTI (I1…I6) e l'ordine**: **I1/I2/I3 nel concentratore** (leggere l'atto di
  `ANAG_USR.ATTO` e valorizzare le 5 colonne in `Convert`) → **sblocca i tre batch in una volta**,
  perché condividono il convertitore, e **decessi+matrimoni finiscono qui** senza toccare il client
  (1° gradino, è anche la famiglia del pilota) · **I4** AIRE: rigenerare `RichiestaA001/A002` +
  estendere i 3 generatori · **I5** iscrizione: riallineare `1000iscrizione.xsd` + rigenerare + estendere ·
  **I6** percorso in linea (`AttoVO` + `ConvertSC`). ⚠️ **Decisione d'impianto dichiarata: arricchisce il
  CONCENTRATORE, non il batch** (ha già la base dati e i repository; i batch dialogano per servizi) —
  l'alternativa è in documento con il suo pregio. ⚠️ **Finché I5 non è fatto la nascita è mista**:
  forma ANSC in mutazione, forma classica in iscrizione.
  **AN-01 è il prerequisito di tutto**: oggi `AttoAnscBL.creaAttoAnsc` è chiamata **solo dalle maschere**
  (`varana-be/SoggettoController:1827,2864`, `MatrimonioController:342,695,750,1080,2272`), nessun processo
  automatico → se per gli atti dei batch quelle colonne sono vuote, gli interventi non hanno dato da
  trasportare. AN-02 con quale criterio ritrovare l'atto dall'evento (SIPO non ha ricerca per id nazionale
  né per numero comunale) · AN-03 quale numero comunale · AN-04 comportamento di ANPR in esercizio ·
  AN-05 versione di schema in esercizio · AN-06 sorgente di verità degli schemi · AN-07 atti trascritti ·
  AN-08 se allineare anche il percorso in linea · AN-09 regola per l'identificativo incompleto.
  ⚠️ **D1 è bloccante per il collaudo**: `AnprClient.java:78` cabla l'ambiente a TEST e da lì dipende il
  keystore di firma (`RequestHandler.java:44`) → **da sciogliere prima di scrivere codice** (= DV-33).
  ⚠️ **APICI INVERSI: `docx_comune.segmenta` conosce solo `**`** e lascia passare gli apici inversi
  letterali → nella **v0.3 ne sono finiti 128 nel documento consegnato**. `idansc_v0_4.py` ha `pezzi_di()`
  che rende `` `così` `` in Courier New; ⚠️ e la **testa di `voce()` va passata dallo stesso interprete**,
  altrimenti ne restano (ci sono ricascato: 12). ⚠️ **`D.storia()` non interpreta `**`**: niente asterischi
  nelle sintesi della Storia. Utile in chiusura: contare nel .docx le occorrenze dei termini vietati, gli
  apici inversi, i `**` residui e i caratteri combinanti (accenti decomposti).
- **`ANALISI_Atti-Testo-Libero_SIPO-ANSC_v0.1.docx`** (07/11/2026, `strumenti/genera_testo_libero.py`, dal template
  DAD): atti a testo libero e atti senza UC determinabile, dal cap. «Atti a Testo Libero» della v3.56. ⚠️ In ANSC
  si chiamano **casi d'uso di servizio** (Guida cap. 7; 25 in ANSC_03: 10 atti, 5 trascrizioni, 10 annotazioni;
  reggono su `composizioneCompleta` + `motivoRecupero`=3). ⚠️ **Changelog 1.33.0: «Disabilitazione casi d'uso di
  servizio lato servizi cooperativi (ID 120)» è L'UNICA FONTE e NON dice che il deposito R009 sia escluso** (errore
  della v0.1, corretto nella **v0.2**, `strumenti/testo_libero_v0_2.py`, dalla v0.1 RIVISTA A MANO: non rieseguire
  `genera_testo_libero.py`). Contro: 1.46.2 corregge il 52999 con sigla [SC/WA]; `/prenota/evento` crea atti
  11999999; 1.34.0 aggiunge al modello `flagCertificatoSemplice`/`flagEstrattoPerRiassunto`. Il passaggio dalla
  web app è una scelta prudente. **v0.3** (`strumenti/testo_libero_v0_3.py`, rilievo utente sul §5.4): il terzo
  percorso (tutto in SIPO, R009 con UC di servizio + `composizioneCompleta`) è il PERCORSO DI RIFERIMENTO, da
  provare in preproduzione (TL-02); le due strategie della web app sono il RIPIEGO. ⚠️ **v0.4 SUPERA la v0.3** (`testo_libero_v0_4.py`, comunicazione ANSC [A6]): **DICHIARAZIONI → web app** (Gestione 2 percorso unico, Gestione 1 come deviazione); **TRASCRIZIONI → terzo percorso tutto in SIPO**, transitorio (fase ibrida). TL-11 = automatismi che il UC di servizio non produce. Schermate del percorso «Riepilogo senza UC → WebApp» (passi 1-6 dettati dall'utente: messaggio, CONFERMA inibito, DATI PER ANSC, anteprima col numero comunale, COPIA TESTO, attesa dell'idAnsc): `strumenti/schermate_testo_libero.py` → `img/testo_libero/tl_1…tl_3*.png` + `tl_sequenza.png`, ritoccando tre schermate REALI di SIPO copiate in `Sorgenti Documentali/Immagini sipo/sipo_*.png`. Dal 07/11 (2ª richiesta): pagina 2 con il NUMERO COMUNALE in alto; la pagina di attesa è sostituita dal RECUPERO via R005 — `strumenti/schermate_recupero_ansc.py` → tl_3 «Atti del giorno» (R005 /consultazione/ansc/evento con dataDa/dataA, idComuneRegistrazione = **8165 = ROMA nell'archivio comuni ANPR** (l'esempio 2780 del contratto è Cesena), idTipoEvento; ⚠️ **R005 NON ha un criterio di stato**: «stato 5 FIRMATO DA USC» si filtra in SIPO), tl_4 «Ricerca puntuale» (idAnsc / idComunale+date · soggetto/sintetico), tl_5 riepilogo (idAnsc, UC, intestatari), tl_6 conferma, `tl_flusso_recupero.png` (flusso logico). **v0.5** (`strumenti/testo_libero_v0_5.py`, dalla v0.4 RIVISTA A MANO dall'utente alle 15:01: §5.4 rinominato «La trascrizione formata interamente in SIPO non è possibile», tolta la tabella dei passi, inserita la comunicazione ANSC in un riquadro) = nuovo cap. 5 «Le pagine di SIPO: dal Riepilogo senza UC al recupero dell’atto» (figure 2-8), R005 soggetto/sintetico fra i servizi, TL-12 (numero comunale diverso). ⚠️ Restano dal ritocco dell'utente: rinvio del cap. 7 al paragrafo «Il terzo percorso» (non c'è più), riga R009 e riga «Configurazione dei tipi atto» che danno le trascrizioni in SIPO, titolo del §6.4 in contrasto con il suo primo paragrafo.
  **v0.7** (`strumenti/testo_libero_v0_7.py`, 13/11/2026, **corrente**, dal FILE REALE della v0.6
  ristrutturata dall'utente; 2 commenti preservati): ⚠️ **STRATEGIA ADOTTATA = SINTESI delle due
  gestioni** (cap. 4 «La strategia adottata»): compilazione e testo in SIPO (dalla G1), numero
  comunale staccato da SIPO prima della WebApp (dalla G2), ritorno con **DEFINISCI** = aggancio
  all'atto ANSC + /finalizzaAtto (2 DEFINITO), **nessuna importazione**; stato store
  **WA · ATTESA WEBAPP** (non più «YY · SOSPESO»), atto SIPO resta 1 IN LAVORAZIONE. Vale anche per
  il tipo atto a testo libero (dalla pagina del testo libero a DATI PER ANSC) e per le
  **trascrizioni** (niente più «terzo percorso» tutto in SIPO). **Secondo punto di accesso** (§5.2):
  atto formato interamente sulla WebApp, numero staccato prima dal back-office o con POST
  /richiesta ([R3] = PROCESSO_Numerazione v0.5), pagina «Recupero Atto ANSC» con colonna «In SIPO»
  e **ACQUISISCI** (crea l'atto SIPO già 2 DEFINITO). Figure: `diagramma_strategia_pptx.py` →
  `DIAGRAMMI_Atti-Non-Gestiti-SIPO-ANSC_v0.3.pptx` (PNG via `qlmanage` →
  `img/testo_libero/strategia_adottata.png`), `diagrammi_testo_libero.py` (flussi §5.1/§5.2),
  `schermate_tl_acquisizione.py` (tl_7…tl_10; tl_3…tl_6 non più usate). TL-01/TL-04 chiusi,
  TL-13 (livello di acquisizione per UC ordinari, cfr. [R4] recupero) e TL-14 (menu/chi usa la
  pagina). ⚠️ Nella v0.6 il cap. «Considerazioni» era finito DENTRO la cella del riquadro della
  comunicazione ANSC (titoli Heading in una tabella): tolto, il riquadro è tornato nel §2.3.
  SIPO ha già `MATR_USR.ATTO.FLG_ATTO_TESTOLIBERO` + `ATTO_TESTO_LIBERO`. R005 cerca l'evento anche per
  `idComunale`. Proposta: Gestione 2 percorso unico, Gestione 1 come deviazione; terzo percorso tutto in SIPO
  se ANSC lo consente. TL-01…TL-10. Figura = `DIAGRAMMI_Atti-Non-Gestiti-SIPO-ANSC_v0.2.pptx` (nomi v3.54)
  resa con `qlmanage` → `img/testo_libero/strategie.png` (l'export PDF di PowerPoint andava in timeout).
- **`ANALISI_Annullamento-Cancellazione-Rettifiche_SIPO-ANSC_v0.1.docx`** (08/11/2026,
  `strumenti/genera_annullamento_rettifiche.py`, figura `strumenti/diagrammi_annullamento.py` →
  `img/annullamento/mappa_azioni.png`, più 3 figure riprese dalla v3.58 in `img/annullamento/v358_*.png`):
  cancellazione pratica, annullamento atto, rettifica — oggi in SIPO, in ANSC, dove inserirsi. ⚠️ Fatti di
  codice: **un solo servizio** `statocivile-be POST /cancellaAnnullaAtto` (`AnnullamentoCancellazioneAttoController:74`,
  non transazionale): `operazione` ANNULLAMENTO→`pkg_pratica.annullaATTO` · CANCELLAZIONE→`cancellaATTO`
  (pulsante commentato) · ANNULLAMENTOPRATICA→`annullaPRATICA` (il «Cancella pratica» delle 6 aree), poi
  `ATTO_EXTEND.ID_USER_CANCELLA` e ANPR (nascite 1013 · decessi 2011 su 2001 · matrimoni/unioni 5012 su 5008 ·
  cittadinanze niente). `CONF_STATO_PRATICA`: 1 IN LAVORAZIONE · 2 DEFINITO · 3 SOSPESO · 4 ANNULLATO · 5 CANCELLATO
  · 6 INSERITO · 7 RINUNCIA. Rettifica = riapertura entro le **23:59:59 del giorno di DATA_PRATICA**
  (`/checkAttoScansionato`, `/updLavorazioneRettifica`, `FLG_RETTIFICA_INCORSO`). ⚠️ Il corpo di `PKG_PRATICA` non è
  fra le sorgenti (versione 2020 nella storia git di sipo-root `ce41f65`: annullaATTO/cancellaATTO solo stati 1 e 6)
  → AR-01. Innesto: R011 dentro `/cancellaAnnullaAtto` PRIMA della procedura; annullamento atto formato = fase 1
  web app + riallineamento R005, fase 2 R013 da SIPO; rettifica nascosta per atti ANSC stato 5. AR-01…AR-09.
  **v0.2** (`strumenti/annullamento_v0_2.py`, dalla v0.1 RIVISTA A MANO dall'utente: NON rieseguire
  `genera_annullamento_rettifiche.py`): **rettifiche tecniche** di un atto firmato e chiuso — nota tecnica
  verificata sulla Guida servizi di ausilio § 3.5 (solo web app, solo comune che ha redatto l'atto, stato
  FIRMATO DA USC, nessuna annotazione modificativa successiva; §§ 3.5.1-3.5.4 dati errati/mancanti/eccedenti/
  annotazioni contestuali; firma NON descritta; NOTATECNICARETTIFICA (ANSC_79=3) non spiegata; nessuna notifica:
  si scopre solo con R005 note tecniche per `idEvento` interno) + altri servizi «Altri servizi» (allegati errati
  § 3.4…). Flusso SIPO: «RETTIFICA TECNICA» al posto di «RETTIFICA ATTO» → pagina di avvio → web app →
  «RIALLINEA DA ANSC» (R005 evento + note tecniche, confronto con `TXT_EVENTO` depositato, ritorno alle colonne
  via `ANSC_CFG_CAMPO.ALIAS_CAMPO_SIPO`) → aggiornamento senza riaprire l'atto. Figure `diagrammi_annullamento.py`
  (`nota_tecnica_webapp.png`, `rettifica_tecnica_flusso.png`). AR-10…AR-13.
  ⚠️ Word non esporta in PDF via AppleScript quando ci sono altri documenti aperti (timeout -1712).
  **v0.3** (`strumenti/annullamento_v0_3.py`, 10/11/2026, **corrente**, sul file reale della
  v0.2): nuovo cap. **«Le annotazioni rettificative: errore materiale (art. 98) e rettifica
  (art. 95)»** prima di «Dove e come inserirsi» (decisione utente: sta QUI, non nell'analisi
  degli atti a testo libero; art. 98 al centro, art. 95 insieme, modificativa e R017 come
  confronto; proposta SIPO in due fasi; atti cartacei inclusi). Fatti: R013 1.4.0, due
  operazioni senza operationId, risposta senza idEvento/idAnsc/forcingCode propri; **10 UC** (2 per
  registro) con **mapping identici byte per byte** in nascita/morte/matrimonio/unione
  (cittadinanza +13 facoltativi); art. 98 = formula 888, correzione in `composizioneCompleta`,
  14 campi/13 obbligatori, nessun ente; art. 95 = formula 190, `dettaglioRettifica`, 21/18;
  **nessun dato anagrafico nei mapping**: la correzione strutturata è `eventoModificato` (atto
  intero corretto), `idTipoRettifica` = 1 solo da nota di processo ed esempio; competenza =
  comune di formazione (guida §9.2.1); firma solo USC con R007. **Atti cartacei**: «Annotazione
  modificativa su atto cartaceo» (1.33.0, ID 95), UC `*_998_4`/`Dic_Nasc_998_5`, formula 998
  testo libero, `evento.eventoCollegato` con gli estremi, servizio non dichiarato. Proposta:
  `creaAnnotazioneRettificativa` + tabella delle annotazioni in ANSC_USR (ANSC_STATO_ATTO è
  chiave sull'atto). Figura `strumenti/diagrammi_rettificative.py` →
  `img/annullamento/errore_materiale_flusso.png` (Figura 5; le successive rinumerate 6, 7).
  AR-14…AR-21.
  **v0.4** (`strumenti/annullamento_v0_4.py`, 14/11/2026, **corrente**, dal FILE REALE della v0.3
  arricchita a mano dall'utente con il cap. «Annotazioni - Il flusso in SIPO – Punti di
  intervento»: non rieseguire `annullamento_v0_3.py`). ⚠️ **Decisioni utente (14/11)**:
  (a) annullamento e annotazioni rettificative con **DUE PERCORSI ENTRAMBI DISPONIBILI** —
  **A** web app + «RIALLINEA DA ANSC», **B** formazione da SIPO con R013 (non più «fase 1 / fase
  2»); verificato su ANSC: guida §9.2.1 (web app), R013 cooperativo con idTipoRettifica 0
  (changelog 1.15.0, 1.21.0, 1.43.0 [SC]), firma USC delle rettifiche SC 1.32.2→1.37.0; gli UC
  2341/14630000/… non sono UC di servizio (la disattivazione ID 120 non li tocca); (b) le tabelle
  nuove **`ANSC_ANNOTAZIONE` + `ANSC_ANNOTAZIONE_CORREZIONE` stanno in MATR_USR** «per rapidità,
  tappandoci il naso» → FK verso `ANNOTAZIONE_ATTO.ID` e `ANSC_STATO_ATTO.ID_ATTO_SIPO`, colonna
  **`COD_CANALE`** (SIPO | WEBAPP), **AR-25** = riallineare con l'analisi v3.60 che tiene
  `ANSC_USR`. ERD in PowerPoint `strumenti/img/annullamento/erd_annotazioni_matr_usr.pptx`
  (`diagramma_annotazioni_erd_pptx.py`; PNG via `qlmanage`); schermate delle pagine in
  `strumenti/schermate_ricerca_idansc.py` (ricerca A/B, elenco, dettaglio, annullamento R013,
  proposta art. 98). ⚠️ **La competenza è del COMUNE di formazione, non dello stesso USC** (il
  testo dell'utente chiedeva di confrontare le persone: corretto). Tolti i doppioni del capitolo
  sulle rettificative e riordinato (pagine e DDL ora sotto «La proposta per SIPO» → «Percorso
  B»); vecchia tabella `ID_ANNOTAZIONE_RETT` in ANSC_USR sostituita; DDL resa eseguibile;
  18 figure tutte con didascalia; nomi/codici di persone e nome dell'operatore coperti nelle
  schermate di sipotest. ⚠️ «Per regola diciamo…» NON è un paragrafo doppio: è una **casella di
  testo** (Word la salva due volte, `wps` + fallback VML) — e il paragrafo che la contiene ha
  testo proprio che un'estrazione per regex `<w:p>…</w:p>` perde. AR-07/16/21 riformulati,
  AR-22…AR-26. 8 capitoli, 32 tabelle, 17 immagini, nessun commento.
- **`Roma Capitale_Modello Dati_Stato Civile_Integrazione SIPO-ANSC_v0.1.docx`** (12/12/2026,
  `strumenti/modello_dati_sipo.py`, dal modello dati del Modulo Apparentamenti in
  `Sorgenti Documentali/Immagini sipo/` usato come traccia: frontespizio, stili e tabelle-prototipo
  copiati, corpo ricostruito). Fonte: **`Sorgenti Documentali/Database/`** (zip degli script di
  MATR_USR: TABELLE - CREAZIONE, VISTE - CREAZIONE/AGGIORNAMENTI, TRIGGER, DML - INSERT/UPDATE),
  letti DIRETTAMENTE dagli zip da **`strumenti/schema_matr_ansc.py`** (`leggi()`, `righe_dml()`,
  lettore tollerante che annota le anomalie) + gli ALTER e gli indici che stanno solo in
  `DDL Roma/COLLAUDO - DDL e DML/`. Decisioni dell'utente: scheda informativa a segnaposto, perimetro
  = tutto (31 tabelle + le 2 LOGICHE senza DDL + 4 colonne ALTER + 2 viste nuove + 16 modificate +
  trigger), viste modificate senza annotazione elencate senza dettaglio, capitolo DPIA con le parti
  da decidere col DPO fra quadre. Figure = 6 schemi ER in POWERPOINT modificabile
  (`strumenti/diagrammi_modello_dati_pptx.py` → `img/modello_dati/schema_00N.pptx` + PNG qlmanage).
  Rilievi principali sugli script: ANSC_CFG_UC senza parentesi di chiusura; trigger su MATR_USR_ATTO
  inesistente; V_ANSC_DIZ_VALIDO su VALORE_DOMINIO.NM_DOMINIO inesistente; ANSC_CFG_CAMPO e
  SOGGETTI_EVENTO senza PK; sequenze SEQ_ANSC_CFG_CAMPO e SEQ_ID_ATTO_TESTO_FORMULATO non create,
  ISEQ$$ di sistema; PK di ANSC_STATO_ATTO chiamata PK_MATR_USR_ATTO; LOG_AUDIT.ID_STATO_ATTO.
  ⚠️ Il .docx ha `updateFields` attivo (sommario e indice figure si ricompilano all'apertura): Word
  chiede conferma e **blocca l'automazione AppleScript** (export PDF in timeout).
- **`INDICE_Consegna-Finale_SIPO-ANSC_v0.1.docx`** (13/12/2026, `strumenti/genera_indice_consegna.py` dal template DAD): indice della CONSEGNA FINALE chiesta per mail (Box `ANSC/100- Consegna Finale`, 8 deliverable: Specifiche funzionali, Documentazione dati, Disegno di dettaglio = l'utente · Piano di test = Claudia · Codice sorgente, Lista oggetti software, Manuale di gestione = Fabio · Documentazione utente = Claudio; la parte DPO del modello dati si omette). Versioni e date si LEGGONO dai file (Storia; `info.version` per i .yaml): se un documento cambia versione si aggiorna l'elenco nello script e si riesegue. Capitolo «La forma di distribuzione delle parti tecniche»: tag annotato `consegna-finale-1.0`, `git archive` per repository (`<repo>_<tag>_<commit7>.zip`), quattro gruppi (componenti nuovi · moduli SIPO modificati con MODIFICHE_<modulo>.txt e .patch · base dati in sequenza `NNN_<tipo>_<oggetto>.sql` con ripristino e `000_installa.sql` · configurazione e rilascio), LEGGIMI, ELENCO_ARCHIVI.xlsx, SHA256SUMS.txt, segreti a segnaposto, lista oggetti dal tag; controlli C1…C6, azioni A1…A7, punti CF-1…CF-6.
- **`SPECIFICHE_Funzionali_SIPO-ANSC_v0.1.docx`** (13/12/2026, `strumenti/genera_specifiche_funzionali.py`, figure in `strumenti/img/specifiche/` estratte dall'analisi v3.68): deliverable «Specifiche funzionali» della consegna finale, documento UNICO e AUTONOMO (decisione utente) dal template DAD con le sole sezioni funzionali — contesto e perimetro, stati su tre piani, stakeholder e accessi, **17 funzioni F1…F17** (scheda: scopo, attori, flusso, regole, figure, requisiti, punti aperti), Product Backlog con **53 requisiti SF-nn** (I liv. area, II funzione, III requisito, origine RF-n o documento), RNF-1…RNF-9, capitolo «Classi di rischio» COPIATO dal template, registro ridotto ai punti aperti funzionali (sigle d'origine), appendice di corrispondenza. ⚠️ Decisioni utente sui conflitti fra fonti: **validazione dal pulsante VALIDA** (non automatica all'apertura, come dicevano analisi e WORKFLOW) · ricerca degli atti firmati = **voce «Certificati ANSC» del menu Municipi** · atto recuperato dalla WebApp = **scheda essenziale** · classe di rischio e priorità PROPOSTE. Rilevato: RF-3/4/5/8 dell'analisi usano ancora «Verifica»/«Finalizza» e il pilota sulla sola morte.
- **`INDICE_Consegna-Finale_SIPO-ANSC_v0.2.docx`** (`strumenti/indice_consegna_v0_2.py`, dal FILE REALE della v0.1 ritoccata dall'utente — non rieseguire `genera_indice_consegna.py`): capitolo «La forma di distribuzione delle parti tecniche» semplificato (richiesta utente: solo CHE COSA e IN QUALE FORMA, niente comandi né controlli).
- **`ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC_v0.1.docx`** (28/11/2026, `strumenti/genera_ricerca_atti_ansc.py`
  dal template DAD; schermate `strumenti/schermate_ricerche_ansc.py` → `img/ricerche_ansc/ric_*.png`;
  diagramma in POWERPOINT modificabile `strumenti/diagramma_ricerche_ansc_pptx.py` →
  `img/ricerche_ansc/logica_ricerca.pptx` + `.pptx.png` via qlmanage): adeguamento di TUTTE le pagine di
  ricerca di stato civile agli elementi ANSC, dal cap. 5 dell'analisi annullamento v0.4. ⚠️ **Decisioni
  utente**: perimetro = tutte le pagine con le linguette (22: P1-P12 atti/pratiche, P13 sette selettori
  di soggetti, P14 agenda, P15 modelli D.4); IdAnsc = **campo aggiuntivo** (non la casella su Numero
  Atto); identificativi del soggetto (idSoggettoAnsc, scheda ANPR, unico nazionale) in un blocco «tipo
  + valore + ruolo» negli Estremi anagrafici; **prima SIPO, poi ANSC** (CERCA IN ANSC dopo una ricerca
  vuota per identificativo, cercaEventiAnsc → R005 sintetico, con OTP). Principio: l'identificativo si
  **risolve** nella chiave che il ramo di oggi usa (ID_ATTO o CODICE_INDIVIDUALE di MATR_USR.SOGGETTO),
  risolutore comune in `common`, stato ANSC letto per pagina da ANSC_STATO_ATTO. Fatti: nessun
  frammento/endpoint comune fra le pagine; NUMESTESO_ATTO colonna virtuale, riordinata solo da
  nascite/decessi; nessun indice su ANSC_STATO_ATTO.ID_ANSC negli script; `validaIdAttoAnsc` vuole la
  data di formazione (-6). Separazioni/divorzi SONO casi d'uso ANSC del registro matrimonio (341000…);
  pubblicazioni, bassotti, agenda no. RA-01…RA-13. ⚠️ La cartella `Sorgenti Documentali/DDL Roma/`
  ora C'È su questa macchina.
  **v0.2** (`strumenti/ricerca_atti_v0_2.py`, 03/12/2026, **corrente**, dal file reale della v0.1): ⚠️ **DUE MODALITÀ DI RICERCA** (decisione dell'utente con i colleghi): **1 = pratiche in lavorazione** = le pagine dei registri (Thymeleaf), ripresa SEMPRE dal punto in cui il lavoro si è fermato (S-18: COD_PAGINA_RIPRESA / segnalibro SIPO, rilettura R005 se c'è idAnsc, lo stato ANSC prevale); atto firmato o chiuso (5, 3, 9, 10, 6, 7, 8) → solo VISUALIZZA IN ANSC, OGNI azione di modifica inibita anche nel back-end (S-17); **2 = atti firmati in ANSC** (certificazioni, pratiche chiuse) = pagina NUOVA dal menu iniziale di SIPO (proposta: menu «Stato Civile»), in **Angular, non Thymeleaf**, solo funzioni ANSC (cercaEventiAnsc R005 sintetico, leggiEventoAnsc R005 evento), sola lettura, filtro stato 5 applicato da SIPO; la stessa visualizzazione si apre dalla modalità 1. Assorbe la ricerca della pagina «Certificati ANSC» di [R3]. Nuovo cap. «Le due modalità di ricerca» (Figura 1 `due_modalita.pptx`, modificabile) e cap. «La ricerca degli atti firmati in ANSC» (`schermate_ricerca_atti_firmati.py` → `raf_*`, cornice wireframe_bo); RA-14 (da dove partono le correzioni di un atto firmato), RA-15 (OTP alla ripresa), RA-16 (menu e rapporto con Certificati ANSC), RA-17 (accesso Thymeleaf→Angular), RA-18 (documento dell'atto firmato senza consumare una firma).
  **v0.3** (`strumenti/ricerca_atti_v0_3.py`, 04/12/2026, dal file reale della v0.2 RITOCCATA dall'utente: ⚠️ **tolti i capitoli «Difetti incontrati», «Punti aperti» e «Ordine di realizzazione»** → niente nuovi RA-nn, le questioni vanno come [DA VERIFICARE]; nel testo restano rimandi a RA-03…RA-18 senza tabella che li definisca). Nel § «La ricerca» del cap. «La ricerca degli atti firmati in ANSC» la sezione (Heading 3) «Le azioni della pagina»: tabella «# | Azione | Che cosa fa | Note per gli sviluppatori», A1…A9 (linguette, criteri, CERCA, PULISCI, filtro stato, paginazione, «vedi», TORNA ALLA RICERCA, OTP in testata). Fatti dal contratto R005: CriteriRicercaEventoSintetico/CriteriRicercaSoggetto **senza campi obbligatori** (il minimo lo impone SIPO), risposta ModelEventoRidotto (stato ANSC_11, flagsecretato, intestatari sposo 0/sposa 1), 403 = permesso SCCPA, 400 = token, paginazione di ANSC (numRecordTotali conta tutti gli stati → il filtro locale sullo stato rende le pagine irregolari), ordine dei risultati non dichiarato.
  **v0.4** (`strumenti/ricerca_atti_v0_4.py`, 07/12/2026, **corrente**, dal file reale della v0.3): in «Le logiche applicative», prima di «La consultazione di ANSC», la sezione «Il flusso della ricerca: oggi e domani» (modalità 1, esempio nascite): diagrammi PowerPoint modificabili `strumenti/diagrammi_ricerca_asis_tobe_pptx.py` → `img/ricerche_ansc/flusso_asis.pptx` (Figura 6) e `flusso_tobe.pptx` (Figura 7), figure successive rinumerate 8-10; interrogazioni Q1 idAnsc→ANSC_STATO_ATTO · Q2 soggetto qualsiasi ruolo→ANSC_SOGGETTO_IDENTIFICATIVI · Q3 scheda/unico intestatario→ANAG_USR.SOGGETTO.CODICE_INDIVIDUALE · Q4 idSoggettoAnsc→ID_SOGGETTO_SIPO→MATR_USR.SOGGETTO · ramo per ID_ATTO (per le nascite esiste già `AttoNascitaRepository.getAttoNascitaById`) · Q5 stato ANSC una volta per pagina dopo perform(). ⚠️ Fatti degli script: **nessun indice su ANSC_STATO_ATTO.ID_ANSC**, ANSC_SOGGETTO_IDENTIFICATIVI indicizzata solo su ID_ANSC_SOGGETTO, senza schema dichiarato e **senza CODICE_INDIVIDUALE** (il testo dell'utente nel cap. «Gli identificativi e dove stanno» dice ANAG_USR e codice individuale: segnalato come [DA VERIFICARE], non toccato). AS-IS: `cercaAttiNascita` switch su tabRicerca, pagina fissa di 10, codice individuale = due query unite in memoria (`getCombinedAttoNascitaByCodInd`).
- **`PROPOSTA_Osservabilita-OpenTelemetry_v0.1.docx`** (09/11/2026, `strumenti/genera_otel.py`,
  wireframe `strumenti/wireframe_otel.py` → `img/otel_bo_errori.png`, `otel_bo_traccia.png`) —
  proposta di adottare **OpenTelemetry** per diagnosi e supporto. 14 capitoli, 23 tabelle, 9 punti
  aperti OT-01…OT-09. Nasce da un rilievo dell'utente: `ANSC_LOG_AUDIT` è troppo semplice per il
  debugging. **Quattro scelte decise con l'utente**: perimetro = i 4 pod nuovi + i BE della catena
  dell'atto + i front-end (Angular **e** Thymeleaf); OTel **affianca** l'audit (probatorio) e non lo
  sostituisce; Oracle è preferenza e non vincolo; il front-end si tratta in entrambi i mondi.
  ⚠️ **NUMERI DELLO STATO DI FATTO, verificati — non rifare la conta**: **39 `logBack.xml`** (⚠️ con
  la **B maiuscola**: `find -name "logback*.xml"` non li trova) ma **solo 11 moduli li dichiarano**
  con `logging.config` → **negli altri 28 il file NON viene caricato**, girano con la configurazione
  predefinita di Spring Boot (è **OT-07**: finché resta così, modificarli non ha effetto) ·
  **78 ConsoleAppender, 2 FileAppender, 2 SyslogAppender** · **0 campi MDC (`%X{...}`)** in tutti i
  pattern · **0 moduli con `spring-boot-starter-actuator`** (nessun endpoint di salute o metriche) ·
  `logstash-logback-encoder` **7.4 in 9 pom** ma usato da **una sola** configurazione,
  `common/profilazione-utente` · `logging.file=c:/temp/my-log/app.log` (percorso Windows) in 7-8
  moduli e `logging.level.com.zaxxer.hikari=TRACE` in altri 7 · ⚠️ **`all-anpr-sipo` non ha alcun
  file di configurazione del log.**
  ⚠️ **I QUATTRO LIMITI DI `ANSC_LOG_AUDIT`** (9 colonne: ID_AUDIT, ID_STATO_ATTO, FASE, RICHIESTA,
  RISPOSTA, ESITO, DURATA_MS, OPERATORE, TS_REGISTRAZIONE): nessun identificativo di correlazione ·
  nessun componente che ha scritto la riga · nessuna severità · **la FK verso `ANSC_STATO_ATTO` lega
  ogni riga a un atto**, quindi dizionari, numerazione, notifiche, baseline, back-office e front-end
  non hanno dove essere registrati. Il quarto non si risolve allargando la tabella (è quel legame a
  darle valore probatorio): si risolve con **`ANSC_LOG_EVENTO`** accanto, partizionata per giorno,
  senza FK, con gli identificativi per valore.
  ⚠️ **CORRELAZIONE SU TRE LIVELLI** — una traccia vive secondi, un atto settimane: (1) **tecnico**
  `trace_id`/`span_id` con `traceparent` W3C; (2) **di dominio**, i **TRE PIANI indicati
  dall'utente**, che sono colonne distinte e non una chiave unica polimorfa — **1 atto/pratica**
  (`ID_ATTO_SIPO`, `ID_ANSC`, `NUMERO_ATTO`, `COD_MUNICIPIO`, ufficiale, data) · **2 allegati**
  (`ID_ALLEGATO`, `ID_ANSC_ALLEGATO`) ⚠️ **è il piano che rompe il modello a chiave unica: un
  allegato esiste PRIMA di appartenere a un atto** · **3 intestatari e soggetti**
  (`ID_SOGGETTO_SIPO`, `ID_ANSC_SOGGETTO`, `ID_SCHEDA_ANPR`, `ID_UNICO_NAZIONALE`); ⚠️ dentro ogni
  piano gli identificativi **si riempiono per gradi** (il numero comunale all'anteprima, l'idAnsc al
  deposito) → ogni evento porta quelli noti, tutti facoltativi; (3) **esterno**.
  ⚠️ **SUL LIVELLO ESTERNO IL MECCANISMO ESISTE GIÀ E NESSUNO LO USA**: `idOperazioneComune` viaggia
  nella richiesta **e torna nella risposta** sia in ANSC (`testataRisposta`) sia in **ANPR**
  (`tipoTestataRisposta`), e accanto il servizio restituisce il proprio (`idOperazione` /
  `idOperazioneANPR`). Vincoli verificati: **ANSC `type: string` SENZA maxLength** (la traccia entra
  com'è, 32 car.) · **ANPR `tipoIdOperazioneComune` alfanumerico max 30** → base 36 di 128 bit = **25
  caratteri**, entra. Oggi SIPO lo compone con `AnprUtilities.generateIdOperazioneComune` =
  `servizio+anno+sequenza`, e **`null` se il chiamante non lo passa**. ⚠️ **`XMLGenerator.java:32`
  che lo mette a `"1"` è in `src/test/java`: NON è il percorso vivo** (ci sono quasi cascato).
  ⚠️ **ORACLE: non esiste un exporter OpenTelemetry per Oracle** — cercato, nessun componente pronto
  scrive su DB relazionale: serve un collector con uno **scarico su misura**. Il documento lo dichiara
  invece di prometterlo, e raccomanda di **strumentare subito e decidere la destinazione dopo** (è il
  senso della separazione codice/collector). Proposti **6 livelli** (TRACE…FATAL con severità OTel
  1-24, regola: *il livello dichiara chi deve guardarlo e quando*, non la gravità) e **7 origini**
  (`FE BE DB ANSC ANPR INFRA CONF`, regola: *l'origine dice a quale gruppo compete*, non dove
  l'errore è comparso). **OT-01 è il punto che viene prima di tutti**: la versione di Oracle in
  esercizio (indizi contraddittori — `ojdbc8` sta su 12c+, ma 2 moduli dichiarano `Oracle10gDialect`).
  **v0.2** (`strumenti/otel_v0_2_api.py`): capitolo «Le interfacce» (libreria in processo, OTLP,
  `creaEventi` solo per il browser, 5 letture su `be-osservabilita` `/api/v1/osservabilita`).
  ⚠️ L'utente ha poi scritto a mano nella v0.2 le risposte: **OT-01 = Oracle 12 · OT-02 = nel
  cluster non c'è nulla, si fa ex novo · OT-05 = la telemetria del browser non esce dalla rete ·
  OT-07 = i 28 logBack.xml restano come sono**; e la tabella aveva perso OT-10…12.
  **v0.3** (`strumenti/otel_v0_3.py`, 10/11/2026, **corrente**, dal FILE REALE della v0.2 — non
  rieseguire gli script precedenti): 17 capitoli, 45 tabelle, OT-01…OT-15. Nuovi: sezione
  «Con che cosa si arricchisce un evento» (automatico/sviluppatore/mai, vocabolario chiuso degli
  attributi, `Registro.corrente().atto(…)` una volta per richiesta); cap. **«Guida all’uso»**
  (dieci regole, punti obbligati, esempio `DepositoService`, così no/così sì, codice evento
  `ORIGINE-AREA-FATTO`, verifiche); cap. **«Il catalogo dei codici di errore»** (6 tabelle per
  area dai 21 codici ANSC + `x-codici-errore` dei contratti + infrastruttura) e tabella
  **`ANSC_CFG_CODICE_EVENTO`** (chiave = codice, scostamento da [R5]); sezione **«Nella
  transizione»** con figura `strumenti/diagrammi_otel.py` → `img/otel_transizione.png`:
  ⚠️ **lo scarico verso Oracle è `be-osservabilita` che riceve OTLP/HTTP dal collector**
  (collector standard, non una distribuzione propria); nuova **`ANSC_LOG_SPAN`** (mancava:
  `leggiTraccia` restituiva span che nessuna tabella teneva), senza PK di proposito.
  ⚠️ **Oracle 12: `TS_EVENTO`/`TS_INIZIO` sono `TIMESTAMP` in UTC**, perché la chiave di un
  partizionamento per intervallo non ammette il fuso; Partitioning e IS JSON da verificare (OT-14).
  OT-05 «dettaglio visibile» → **OT-13**; OT-15 = chi cura il catalogo.
  **v0.4** (`strumenti/otel_v0_4.py`, 10/11/2026, **corrente**, dalla v0.3 RIVISTA A MANO
  dall'utente — titoli «Perché OT in un’architettura a microservizi», «Gestire i log del
  front-end»; non rieseguire `otel_v0_3.py`): diagramma ER `diagrammi_otel.erd()` →
  `img/otel_erd.png` (Figura 4) in «Le tabelle sottese e i loro legami» + tabella dei legami.
  Una sola FK (audit → stato atto), il resto per valore (anche perché una FK fra tabelle
  partizionate per giorno impedirebbe il DROP PARTITION). ⚠️ **OT-16 = difetto dell'analisi
  v3.60**: `ANSC_STATO_ATTO` ha PK `ID_ATTO_SIPO` e non ha più `ID_STATO_ATTO`, ma la FK di
  `ANSC_LOG_AUDIT` e la tabella descrittiva la richiamano ancora.
- **`ANALISI_Certificazioni-Stato-Civile_SIPO-ANSC_v0.1.docx`** (10/11/2026,
  `strumenti/genera_certificazioni.py` dal template DAD, figura
  `strumenti/diagrammi_certificazioni.py` → `img/certificazioni/instradamento.png`).
  **Decisioni dell'utente**: solo certificazioni di STATO CIVILE (non i certificati di
  postazione di `screen-app-certificati.docx`); **atto con identificativo ANSC → si emette da
  ANSC** (instradamento per atto); fuori perimetro ufficio certificati (`cert-web`/`cert-be`,
  ANAG_USR, ANPR 6001), portale online, R024; **i difetti del codice SIPO trovati sono un tema
  separato** (controllo `CONTROLLO_ESTRATTO` ignorato a `FormularioServiceImpl:208`,
  `/scaricaAttoScansionato` e `/generaEstrattoDaFormulario` senza @PreAuthorize,
  `CERTIFICAZIONE_SOSPESA` applicata solo in cert-be, F2 «Ricerca soggetto estratti» che attende
  `FileWrapper` e non registra, switch senza break in `AttiScansionatiController:270`).
  ⚠️ **Fatti**: R002 (1.49.0) `/certificato` + `/certificato-semplice` (permesso SCCSE, 1.51.0);
  `idTipoCertificato` 1 semplice · 2 riassunto · 3 copia integrale **senza decodifica**;
  **`parametriFirma` (firma remota USC con OTP) SOLO per 2 e 3** — il semplice esce con sigillo
  del Ministero + QR (1.17.0, QR 6 mesi dalla 1.38.0) → **corregge [R1]** che diceva «ogni
  certificato consuma un OTP di firma» e «la certificazione resta in SIPO»; R019 plurilingue
  (ANSC_114, 4 tipi, firma non dichiarata); ANSC_113 uso (6), ANSC_115 non richiamata; bollo
  assente in ANSC. SIPO: estratti da `PKG_ESTRATTI` (corpo assente), plurilingue 884/851/872-874,
  copia conforme in `ATTO_SCANSIONATO.DOCUMENTO_CONFORME`, registro `ESTRATTI_DOWNLOAD_LOG`,
  **nessuna firma digitale, nessun riferimento ANSC**. Proposta: 6 operazioni nuove del
  concentratore (da aggiungere ad `ansc-v1.yaml`) e tabella `ANSC_CERTIFICATO`. CE-01…CE-14.
  **v0.3** (`strumenti/certificazioni_v0_3.py`, 11/11/2026, **corrente**, dalla v0.2 RIVISTA A
  MANO dall'utente — cap. «L’attuale processo di richiesta dei certificati» con schermate di
  CertificatiWeb; non rieseguire `genera_certificazioni.py`): ⚠️ **PERIMETRO ALLARGATO**: l'area
  «Stato Civile» dell'UFFICIO CERTIFICATI (cert-web/cert-be) è dentro, fuori solo l'area
  «Anagrafici». Fatti: area = `ANAG_USR.CONF_CERTIFICATO.FLG_ANAG_SC='S'`
  (ConfCertificatoController:28-70); 3/5/6/25 da ANPR 6001 (`R_CONF_CERT_ANPR`) o in locale se
  la persona non è in ANPR; 18/44/63/15/13/32-35/7/9 in locale (Jasper 17
  «Certificato_semplice»); ⚠️ **estratti 17, 19-24, 26 e copie 27-31 sono in catalogo ma NON si
  producono** («non ancora gestito», cert-be CertificatiController:765-767); il certificato è
  legato alla PERSONA (atto collegato in ANAG_USR), e `DocCertificatoSempliceComuneRoma:133,153`
  stampa già `ID_ATTO_ANSC` se manca il numero; «Stampa» = lista certificati della pratica,
  l'anteprima è il pulsante di riga, «Aggiungi» chiama ANPR 6001 in emissione.
  ⚠️ **R002**: la risposta è un PDF/A base64 + `idCertificato` + `datavalidita`, NESSUN dato
  strutturato; NESSUNA anteprima del certificato fra i servizi cooperativi (la web app ce l'ha;
  R010 è l'anteprima dell'atto) → ogni chiamata è un'emissione; `{version}` = major ANSC «1»;
  prima di R002 si chiama **R005 `/consultazione/ansc/evento/sintetico/1`** (permesso SCCPA)
  per `id`→idEvento, `intestatari[].id`, stato, flag dei tipi emissibili; codici d'errore
  406001/406002 OTP, 406004 firma; esempio del contratto `tipoFile '3'` = TIF (CE-19).
  Nuovo cap. «R002 in dettaglio» (figura `diagrammi_certificazioni.sequenza_r002()`), CE-15…CE-19.
  Schermate dell'utente ricomposte (una era flottante dietro il testo, una deformata) e con nome e
  CF coperti: `img/certificazioni/sportello_*.png`.
  **v0.4-v0.6** (`certificazioni_v0_4/5/6.py`, ciascuna dal file reale della precedente):
  flusso intestatario → atto in cert-be (Figura 5), «Come innestare la ricerca ANSC» (passi
  1-6, `leggiEventoAnsc`/`cercaEventiAnsc`), «La gestione della risposta di R002». La v0.6 è
  stata ritoccata dall'utente («Come intervenire per permettere la visualizzazione…»).
  **v0.7** (`strumenti/certificazioni_v0_7.py`, 11/11/2026, **corrente**): nuovo cap.
  **«Certificati ANSC: la ricerca dell’atto»** = funzione nuova di SIPO, voce di PRIMO livello
  del menu principale, che cerca l'atto in ANSC come la web app (SOLO la ricerca: il rilascio
  arriverà con la seconda registrazione dell'utente). Fonte: `Sorgenti Documentali/Ricerca atto
  per Certificazione.mov` [A13] (fotogrammi con `ffmpeg`, che c'è). ⚠️ Fatti: la ricerca della
  web app è NAZIONALE (atti di Cedrasco, Venezia… visti da Roma); «ID Atto» della web app = 8
  cifre, NON l'idAnsc lungo (CE-28); R005 non ha criteri per stato/provincia → filtri locali;
  R005 soggetto/sintetico restituisce subito gli eventi (la web app passa dai soggetti).
  ⚠️ **Menu di SIPO**: le voci della barra sono blocchi `<li>` SCRITTI in
  `common/commo-web/.../fragments/header.html` con gli id delle aree (Municipi = 1,7,9,10,11,13,15,
  righe 74-98); le voci interne = `CONF_AREE_TEMATICHE`/`CONF_FUNZIONALITA`. Figure:
  `strumenti/schermate_certificati_ansc.py` (ritagli del filmato con nome coperto + ipotesi SIPO
  `cansc_*.png`), `diagrammi_certificazioni.ricerca_certificati_ansc()`; figure 9-16. CE-02 in
  parte risolto (D.M. 18/10/2022 [A14]), CE-28…CE-33, [S5] header.html.
  **v0.8** (`strumenti/certificazioni_v0_8.py`, **corrente**, decisioni dell'utente): la voce
  «Certificati ANSC» è la **TERZA dell'area «Certificati» del menu Municipi** (sotto «Gestione
  certificati» e «Nuovo certificato a sportello»; screenshot in `Sorgenti Documentali/Immagini
  sipo/menu principale/`) → solo una riga di CONF_FUNZIONALITA, header.html NON cambia; niente
  voce «Certificati rilasciati». Le schermate SIPO hanno la barra vera (senza voce nuova); le
  schermate ANSC NON devono mostrare né citare «Recupero evento in bozza» (riquadri coperti).
- **`ANALISI_Recupero-Atti-WebApp_SIPO-ANSC_v0.1.docx`** (10/11/2026,
  `strumenti/genera_recupero_webapp.py` dal template DAD, figure `strumenti/diagrammi_recupero.py`
  → `img/recupero/livelli.png`, `dopo.png`): atti formati sulla web app con numero staccato in
  SIPO. **Quattro livelli di presenza** L0 numero · L1 riferimento (store con canale WEBAPP +
  colonne ANSC di ANAG_USR.ATTO) · L2 scheda essenziale (MATR_USR.ATTO + area + intestatari +
  testo) · L3 importazione completa; proposta L1 per tutti, L2 come regola, L3 solo UC ordinari.
  ⚠️ Fatti: **ANSC non avvisa, non ha recupero, non registra il canale** (nomeApplicativo solo in
  testata della richiesta) → SIPO deve registrarlo; R005 senza criterio di stato, `idComunale`
  «codificato ANPR_03» (ambiguo), `dataDa/dataA` senza dire quale data; R010 vuole l'intero
  ModelEvento; **la web app suggerisce il proprio numero (1.18.4) e accetta 5 caratteri (1.20.0)
  vs 6 cifre della serie SIPO** (RW-02/RW-03); anagrafe = predisposizione ANSC via ANPR 4005, che
  SIPO non tratta → **per un atto recuperato SIPO non chiama ANPR**. SIPO: **nessun canale crea
  MATR_USR.ATTO dall'esterno**; `/finalizzaAtto` NON si riusa (rigenera PDF e rifà ANPR); le
  annotazioni di SIPO legano ANAG_USR↔MATR_USR **per estremi identici**; ricerche con join
  interne e serie/esponente in uguaglianza. Corpi PKG_PRATICA e viste da chiedere al DBA. RW-01…RW-14.
  **v0.2** (`strumenti/recupero_v0_2.py`, dalla v0.1 RIVISTA A MANO dall'utente: tolto RW-13,
  RW-14 risolto = numero a «Scartato» dopo n giorni configurabili; non rieseguire
  `genera_recupero_webapp.py`): cap. «La pagina del back-office per il recupero» — elenco
  (numeri in attesa + ricerca R005 con abbinamento calcolato da SIPO: ABBINABILE · SENZA NUMERO
  SIPO · INCOERENTE · NON FIRMATO · ANNULLATO O CANCELLATO · GIÀ IN SIPO), aggancio (rilettura
  R005 all'apertura e alla conferma, livello L1/L2/L3), esito; stessa operazione `agganciaAtto`
  delle pagine SIPO di [R2]. Wireframe `strumenti/pagine_bo_recupero.py` → `img/recupero/bo_rec_*.png`
  (Figure 2-4). RW-15 (chi usa la pagina), RW-16 (be-numeratore-comunale non sa che un numero è
  per la web app). Il DISEGNO_Back-Office va allineato.
  **v0.3** (`strumenti/recupero_v0_3.py`, dal file reale della v0.2): rilievo utente — il
  pulsante dell'OTP sta nella TESTATA (barra di servizio, accanto all'utente): «OTP ANSC
  assente» rosso + RICHIEDI OTP · «valido · h min» verde + RINNOVA OTP · giallo sotto i 15 min;
  finestra del codice = Figura 2 (`pagine_bo_recupero.otp()` → `bo_rec_otp.png`), figure
  successive rinumerate. Il disegno del back-office mette ancora lo stato accanto al titolo.
- **`ANALISI_Nascite-Gemellari_SIPO-ANSC_v0.1.docx`** (17/11/2026, `strumenti/genera_nascite_gemellari.py`
  dal template DAD; figure = 6 SEGNAPOSTO grigi, chiesti dall'utente): parti plurimi con ciascun nato
  vivo / nato morto / nato vivo e poi deceduto. ⚠️ Fatti SIPO: tipo atto «gemelli» accanto a «un figlio»
  sullo STESSO Modello (1515/1429 → 30; maschera `attoNascitaTipo03`); 145 tipi atto gemellari su 338,
  774 atti su 42.239; **pratica unica** (`ATTO_NASCITA.N_TOT_GEMELLI`, `ATTO_NASCITA_SOGGETTO.POS_GEMELLO`)
  **divisa in N atti** da `PKG_PRATICA.CREA_ATTI_NASCITA_FIGLI` (`/performAttiPlurigemellari`), legati da
  **`ATTO.ID_LAVORAZIONE_PADRE`** (⚠️ quindi la catena NON è solo della cittadinanza); DEFINISCI GEMELLI
  = `/finalizzaAtto` per tutti in sequenza; flag per nato; il nato morto non va in ANPR, il «morto prima
  della denuncia» non ha effetti nel Java (iscritto come vivo, nessun atto di morte). ⚠️ Fatti ANSC: 108
  dichiarazioni in terne 0/1/2 (36+36+36; certificato medico, formule 41/40, luogoFiliazione);
  `partoGemellare`/`numeroGemelli`/`progressivoGemello`/`attiGemelliPrec|Succ` in NESSUN mapping;
  ANSC_107 = 1/2/3; R009 `/prenota/evento` (`numeroGemelliNatiVivi`, `listaNumeriComunali`, UN solo
  `idUsecase`); la guida fa completare con il caso di servizio, non più cooperativo dal 09/09/2024 → due
  percorsi: **A** tutto da SIPO (pulsante PRENOTA GEMELLI dopo la divisione, come Side) / **B** web app +
  DEFINISCI. Tabella `ANSC_USR.ATTI_GEMELLARI` ripresa da Side [M1] = «Processo di Gestione Numeri atti
  gemellari v1.4». GE-01…GE-12.
  **v0.2** (`strumenti/gemellari_v0_2.py`, 19/11/2026, **corrente**, dal FILE REALE della v0.1
  rivista dall'utente: figure 1-2 sono suoi screenshot, la 3 è «Errore nella divisione» — NON
  rieseguire `genera_nascite_gemellari.py`): ⚠️ **ANSC_STATO_ATTO = una riga per gemello** (chiave
  ID_ATTO_SIPO; il gemello 1 È l'atto della pratica, ID_LAVORAZIONE_PADRE vuoto, gli altri puntano a
  lui — AttoMatrRepository:139-145, RicercaController nascita-be:2687); righe 2…N inserite a PRENOTA
  GEMELLI; nuovo COD_FASE PRENOTATO e fase audit PRENOTAZIONE (GE-14); idAnsc abbinato per NUMERO
  comunale contenuto nell'idAnsc, non per ordine (GE-13). ATTI_GEMELLARI raggruppa per
  `id_lavorazione_padre` (UK con il progressivo), FK `id_atto_sipo` → ANSC_STATO_ATTO, tolto
  nr_atto_comunale. Figure PowerPoint modificabili `strumenti/diagrammi_gemellari_pptx.py` →
  `img/gemellari/gem_{panoramica,flusso_a,flusso_b,erd}.pptx` (PNG con `qlmanage`; i flussi riusano
  `diagrammi_matrimonio_pptx.genera`, che ha ora parametri facoltativi), schermate
  `schermate_gemellari.py`, figura web app = figure 38-40 della guida ANSC p. 41-42 (PDFKit/JXA).
  Restano segnaposto le figure 3 e 4 (schermate reali di SIPO).
  **v0.3** (`strumenti/gemellari_v0_3.py`, 20/11/2026, **corrente**, dal file reale della v0.2):
  nel § «Il completamento di ciascun atto» la sottosezione «Che cosa si può fare con i servizi
  cooperativi» — ⚠️ **prenotazione (R009 /prenota/evento) e firme (R006, R007) sì; completamento
  con il caso di servizio 11999999 NO dal 09/09/2024** (guida p. 43 + [A7]); vie non dichiarate
  (bozza con UC ordinario = payload di test 11111000, prenotazione con altro UC, nascite singole:
  scartata); `numeroGemelliNatiVivi` e il nato morto (GE-03). **Percorso B = il solo oggi
  interamente coerente con ANSC; A condizionato a GE-01** (aperture del cap. integrazione e GE-01
  riallineate).
  **v0.4** (`strumenti/gemellari_v0_4.py`, 21/11/2026, **corrente**, dal file reale della v0.3):
  ⚠️ **i percorsi A/B diventano CASI DECISI DAGLI UC DEI NATI** (issue pubbliche di italia/ansc,
  NON la 882/892 citate dall'utente: 882 = comunicazione sui casi di servizio, 892 = divorzio):
  **#571** (ANSC 31/01/2025: tramite SC la prenotazione porta l'UC SPECIFICO e le bozze si
  completano con quello; la web app usa sempre il caso di servizio), **#611** (numeroGemelliNatiVivi
  = TOTALE, nati morti compresi → GE-03 chiuso), **#3333/#3399** (10/06/2026: UC diversi → caso
  d'uso di servizio con la «tipologia di nascita» nei dati generali; correzioni con art. 98),
  **#3380** aperta senza risposta, #2299 (bozze prenotate senza composizione), #1858. **Caso 1**
  (stesso UC) tutto da SIPO; **caso 2** (UC diversi) web app — decisioni utente: pratica completa
  in SIPO, numeri in blocco dopo la divisione (pulsante DATI PER ANSC), UN recupero per l'intero
  parto (RECUPERA GEMELLI, R005 per numero comunale, esiti ABBINATO/NON TROVATO/NON FIRMATO/
  INCOERENTE), poi DEFINISCI GEMELLI, nessuna importazione. ⚠️ **Tabella nuova
  `ANSC_USR.ANSC_SOGGETTO_ATTO`, A PARTE da ATTI_GEMELLARI** (scelta utente): soggetto ↔ atto
  ANSC via FK su ANSC_STATO_ATTO (ID_ANSC non ripetuto), `ID_NASCITA_SOGGETTO` + `ID_SOGGETTO`,
  COD_RUOLO, ID_ANSC_SOGGETTO, COD_ORIGINE PRENOTAZIONE/RECUPERO/VALIDAZIONE, UK (atto, ruolo).
  ⚠️ Perché `ID_NASCITA_SOGGETTO`: **il nato ha una riga in MATR_USR.SOGGETTO solo DOPO
  l'iscrizione ANPR della /finalizzaAtto** (`AttoNasciteFlow:405-430`, clona dall'anagrafe e scrive
  ATTO_NASCITA.ID_SOGGETTO_DEFINITO / ATTO_NASCITA_SOGGETTO.ID_SOGGETTO_INTERESSATO). Figure
  `diagrammi_gemellari_v0_4_pptx.py` → `img/gemellari/gem4_*.pptx` (le gem_* della v0.2 restano),
  schermate `schermate_gemellari_v0_4.py` (gem4_dati_ansc, gem4_recupero). GE-15…GE-18, [A9]…[A12].
  **v0.5** (`strumenti/gemellari_v0_5.py`, 21/11/2026, **corrente**, dal file reale della v0.4).
  ⚠️ **Decisioni utente sul caso 1**: NIENTE più passo/pulsante PRENOTA GEMELLI (nella v0.4 il
  flusso lo mostrava due volte: numeri e R009 erano due righe dello stesso pulsante). Dopo la
  divisione: pagina **«Riepilogo gemelli»** con UC e **numero comunale PREVISTO, non riservato**
  (be-numeratore-comunale non ha una lettura del prossimo numero → GE-19); **un solo DEFINISCI** =
  stacco + R009 /prenota/evento, poi un gemello alla volta: documenti → Anteprima·Validazione
  (R009) → firma dichiarante (R006) → conformità (R007) → firma USC (R007) → **/finalizzaAtto del
  gemello SUBITO dopo la sua firma USC** (non tutti alla fine). Errori: esito certo → RIPROVA o
  SOSPENDI (codici ANSC 406001 OTP non valido, 406002 OTP scaduto, 406004 firma); esito incerto →
  R005. **Ripresa**: il riepilogo aperto su un parto avviato diventa pagina di ripresa (RIPRENDI):
  R005 per gemello, lo stato letto in ANSC prevale sullo store, nessun nuovo stacco né nuova
  prenotazione; **RINUNCIA AL PARTO** (R011 + PUT /scarta) solo finché nessun gemello è a 5.
  Figure `diagrammi_gemellari_v0_5_pptx.py` (gem5_flusso_1/_2, gem5_panoramica, gem5_ripresa; la
  panoramica della v0.4 ha ora il parametro `caso1`), schermate `schermate_gemellari_v0_5.py`
  (gem5_riepilogo, gem5_definisci, gem5_ripresa). Corretto «Passo del caso 1NSC», residuo della
  sostituzione «percorso A»→«caso 1» della v0.4 (⚠️ sostituire parole intere, non prefissi).
  GE-09 risolto in parte, GE-12 integrato, GE-19…GE-22. 28 tabelle, 15 didascalie di figura.
  ⚠️ La v0.5 è stata poi **RIVISTA A MANO dall'utente** (11:02): casella di testo «I record nella
  tabella vengono inseriti…» al posto della voce «Quando nasce la riga» (una casella: python-docx
  `p.text` la vede vuota, Word la salva due volte), «Nel caso 2» → «Nel caso di gemelli con stato
  eterogeneo», tolti «Punti da chiarire» e la colonna «Fonte» → NON rieseguire `gemellari_v0_5.py`.
  **v0.6** (`strumenti/gemellari_v0_6.py`, 21/11/2026, **corrente**, dal file reale della v0.5).
  ⚠️ **Decisione utente: ANSC_SOGGETTO_ATTO porta TUTTO** (denormalizzata di proposito, contro la
  mia proposta «ATTI_GEMELLARI + vista»): `ID_ANSC` e `ID_UC_ANSC` = **copie** di ANSC_STATO_ATTO
  (scritte solo dal concentratore nella stessa transazione dello store, confrontate alla ripresa;
  se la validazione cambia l'idAnsc → GE-02 si riallineano riga e fratelli adiacenti),
  `NUM_PROGRESSIVO_GEMELLO`, `ID_TIPO_NASCITA` (ANSC_107: 1 nato vivo · 2 nato morto · 3 nato vivo
  ma successivamente deceduto = `tipoNascitaSoggetto` del modello evento, controllato sulla
  decodifica e non con un CHECK), **`ID_ANSC_GEMELLO_PREC`/`_SUCC` = idAnsc del gemello ADIACENTE**
  (scelta utente; le liste attiGemelliPrec/Succ seguono la catena), CK che vieta i riferimenti
  senza progressivo, indice su ID_ANSC. Tipi come lo store v3.60 (ID_ANSC 50, ID_UC_ANSC 20).
  ATTI_GEMELLARI resta (struttura Side): posizione e UC coincidono per regola. ERD
  `diagrammi_gemellari_v0_6_pptx.py` → `gem6_erd` (la `erd()` della v0.4 ha ora `righe_sa`, `y_sa`).
  ⚠️ La v0.6 è stata **ritoccata a mano dall'utente** (11:35: «Sul DB ci dovrà essere una riga per
  gemello…», paragrafo sul costo del caso 2) → non rieseguire `gemellari_v0_6.py`.
  **v0.7** (`strumenti/gemellari_v0_7.py`, 21/11/2026, dal file reale della v0.6).
  ⚠️ **Decisione utente («strada 1»): ATTI_GEMELLARI (tabella di Side) NON SI CREA** — dopo la
  v0.6 ripeteva atto, posizione e UC di ANSC_SOGGETTO_ATTO. **ANSC_SOGGETTO_ATTO è l'unica tabella
  dei gemelli**: nuova `ID_LAVORAZIONE_PADRE` (= ID_ATTO del gemello 1; **FK verso
  ANSC_STATO_ATTO.ID_ATTO_SIPO del gemello 1**, la cui riga esiste dalla fase dei dati),
  `UK_ANSC_SOGG_ATTO_PARTO (ID_LAVORAZIONE_PADRE, NUM_PROGRESSIVO_GEMELLO)`, CK: parto e posizione
  insieme, PREC/SUCC solo con la posizione. Le altre colonne di Side: id_richiesta_prenotazione,
  cd_operatore, ts_operazione → ANSC_LOG_AUDIT (fase PRENOTAZIONE) e campi tecnici; nr_gemelli →
  conteggio delle righe del parto (SIPO: N_TOT_GEMELLI); fg_stesura_atto → stato 5 nello store
  (adattamenti dichiarati nella tabella «Scelta di Side | Per Roma | Ragione»). Nel caso 2 la riga
  nasce al recupero: prima il parto si riconosce in SIPO da ATTO.ID_LAVORAZIONE_PADRE.
  Interrogazione del parto su ANSC_SOGGETTO_ATTO (COD_RUOLO = 'INTESTATARIO'). Figure
  `diagrammi_gemellari_v0_7_pptx.py` (gem7_erd con FK come connettori dritti — ⚠️ `B.gomito` mette
  la punta sull'estremo inferiore indipendentemente dall'ordine dei punti, gem7_panoramica con il
  nuovo parametro `piede`, gem7_flusso_2, gem7_ripresa con `righe_parto`). 27 tabelle.
  **v0.8** (`strumenti/gemellari_v0_8.py`, 21/11/2026, dal file reale della v0.7).
  ⚠️ **Decisioni utente**: (a) [⚠️ SBAGLIATO, corretto nella v0.9] **caso 1: il testo dell'atto lo compone ANSC** (l'UC ordinario non ha
  `composizioneCompleta`: nella nascita 6 mapping su 289, i casi di servizio; `/prenota/evento` non
  porta testo) → SIPO lo **recupera da ANSC e lo riporta su SIPO**: R010 `/anteprima/evento` con
  `presaVisione` (senza filigrana, **solo per l'atto CONFERMATO**, altrimenti 400) dopo la
  validazione; alla definizione diventa `MATR_USR.ATTO_SCANSIONATO.DOCUMENTO`. ⚠️ `/finalizzaAtto`
  oggi rigenera il PDF dal formulario e lo scrive lì (InitFlow) → non deve sovrascriverlo (GE-24).
  Copia firmata = certificato copia integrale R002 con OTP (issue #418, GE-23). (b) **caso 2: PRATICA
  GUIDATA** come per gli atti a testo libero, un gemello alla volta (numero in grande, tipologia di
  nascita, testo SIPO con COPIA TESTO, promemoria non vincolante); in SIPO resta il PDF di SIPO
  (GE-25). (c) **FINESTRA DI RACCORDO dei numeri comunali** in entrambi i casi (schede per gemello:
  numero in grande, idAnsc con il numero evidenziato, esito): caso 1 dopo la prenotazione, caso 2
  prima della web app e dopo RECUPERA GEMELLI. (d) **sequenze delle schermate** dei due casi
  (tabella + figura a miniature in serpentina). Fatti di codice: SIPO compone il testo a richiesta
  (`PKG_FORMULARI.FORMULARIO_GENERA_MODELLO` → GTT_TMP_ATTO) e conserva solo il PDF in
  ATTO_SCANSIONATO (finalizzazione, `/generaPDFAttoFromFormularioGemelli` per gemello,
  `/generaAttoTemporaneo`); scorrimento gemelli già presente (`getNextATTONascitaGemello`,
  `checkPartoPlurimoAndGemSucc/Prec`). Figure `schermate_gemellari_v0_8.py` (gem8_c1_*, gem8_c2_*,
  gem8_seq_caso1/2) e `diagrammi_gemellari_v0_8_pptx.py` (gem8_flusso_1/2, gem8_panoramica;
  `G4.panoramica` ha ora il parametro `caso2`). GE-23…GE-26, [A13], [S6]. 29 tabelle, 23 didascalie.
  **v0.9** (`strumenti/gemellari_v0_9.py`, 21/11/2026, **corrente**, dal file reale della v0.8 rivista
  a mano dall'utente alle 16:07 — non rieseguire `gemellari_v0_8.py`). ⚠️ **IL TESTO DELL'ATTO DEI
  GEMELLI LO GENERA SIPO** (decisione utente). Fonte decisiva: **issue #2299** (ANSC, 25/11/2025):
  con la prenotazione da gestionale «gli atti in bozza vengono generati dal sistema senza la
  composizione»; «la composizione la trasmettete voi con il servizio di validazione successivo
  dell'atto» (errore R010 «Il campo evento.composizioneCompleta mancante» prima della validazione).
  Guida operativa p. 44: minuta completa con formule 35/36/37 e idAnsc dei gemelli. ⚠️ La guida
  p. 22/28 («composizione che si auto completa») vale per l'atto ORDINARIO sulla web app, NON per i
  gemelli prenotati: è da lì che la v0.8 aveva tratto la conclusione sbagliata. Ora: formulario SIPO
  (PKG_FORMULARI) → concentratore → `evento.composizioneCompleta` in R009; R010 rilegge (riscontro);
  /finalizzaAtto invariata (il PDF di SIPO ha lo stesso testo). GE-23 = composizione assente dal
  mapping degli UC ordinari ma chiesta da ANSC (Sogei); GE-24 = forma della composizione (parti del
  testo, marcatura di stampa); GE-26 = colonne da cui il formulario legge numero e idAnsc dei
  fratelli. Figure `schermate_gemellari_v0_9.py` (gem9_c1_gemello/_definito/_esito, gem9_seq_caso1),
  `diagrammi_gemellari_v0_9_pptx.py` (gem9_flusso_1, gem9_panoramica).
  **v1.0** (`strumenti/gemellari_v1_0.py`, 22/11/2026, **corrente**, dal file reale della v0.9): proposta della pagina unica ACCETTATA (`PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.4.pptx` — ⚠️ ritoccata a mano dall'utente, 12 slide: NON rieseguire `proposta_gemellari_pagina_v0_4_pptx.py` — + `DIMOSTRATORE_Pagina-Gemelli_SIPO-ANSC_v0.1.html`, un file vanilla JS con chiamate simulate). Il cap. «La modalità di integrazione» è un **manuale per lo sviluppatore**: P1 Riepilogo (documenti e firmatari per atto), P2 «Gemelli del parto», modali M1…M13; per ogni azione servizi, tabelle lette/scritte e stato dopo; transizioni ANSC_11 · COD_FASE · ID_STATO_PRATICA. ⚠️ Numeri e prenotazione alla divisione in ENTRAMBI i casi (caso 2 con 11999999, verificato dal Comune); testo in ANSC_SOGGETTO_ATTO.TXT_TESTO_ATTO; COD_FASE PRENOTATO/RECUPERATO. Trascrizioni da ospedale nel perimetro [M3]. GE-27…GE-31. Figure `diagrammi_gemellari_v1_0_pptx.py` → `img/gemellari/gem10_*`.
  **v1.1** (`strumenti/gemellari_v1_1.py`, 11/12/2026, **corrente**, dal file reale della v1.0) + **PROPOSTA v0.5** (`strumenti/proposta_gemellari_pagina_v0_5_pptx.py`, dalla v0.4 reale; 14 slide): ⚠️ **richiesta utente: riusare il workflow SIPO-ANSC standard; rivisti SOLO i gemelli in stato omogeneo (caso 1), il caso 2 (stato eterogeneo) resta com'è, da rivedere**. Decisioni: **divisione PRIMA del Riepilogo** (GE-27 chiuso: documenti e firmatari sull'atto del gemello); Riepilogo con una linguetta «GEMELLO k · nome» (solo Documenti + Firmatari), SALVA FIRMATARI per linguetta, CONFERMA inibita come nel WF standard; pagina «Gemelli del parto» con card piccole a 5 chip (Validato · Firme dichiaranti · Conformità · Firmato USC · Definito in SIPO), senza pulsanti, e a destra le pagine P3…P6 del WF standard (Anteprima · Validazione — aggiunta da me, la validazione parte all'apertura, GE-32 — Firme dei dichiaranti, Conformità, Firma USC); testata RECUPERA PRATICA · **DEFINISCI IN SIPO** (/finalizzaAtto degli atti a 5, modale M1 se non tutti firmati; la Firma USC NON definisce più) · CANCELLA PRATICA (solo senza atti a 5); RIEPILOGO NUMERI eliminato; M4…M7 e M9 non esistono più. [R5] = WORKFLOW. Figure `diagrammi_gemellari_v1_1_pptx.py` → `img/gemellari/gem11_*` (navigazione e stati in PowerPoint, schermate ritagliate dalla proposta v0.5). Il DIMOSTRATORE html è fermo alla v0.4 (superato: vedi la v0.2 più sotto).
  **PROPOSTA v0.6** (`strumenti/proposta_gemellari_pagina_v0_6_pptx.py`, 11/12/2026, dal file reale della v0.5 in cui l’utente ha rinominato la pagina **«Parto plurimo»**): ⚠️ a destra NON pagine inventate ma **le pagine di SIPO come sono oggi per gli altri UC** (esempio dell’utente: atto di morte UC 2102 su sipotest — Anteprima Atto con INDIETRO/**VALIDA**, Attestazione di conformità con documenti da attestare + GENERA ATTESTATO + anteprima PDF + credenziali Utente/Password/Codice OTP + TORNA ALLA COMPILAZIONE/CONTINUA/FIRMA, Firma dell’Ufficiale di Stato Civile con banner di esito, Comunicazione anagrafica + Data validità evento, credenziali, FIRMA → conferma «Attenzione!» SÌ/NO), in Arial Narrow e rosso SIPO; niente fila di chip delle pagine a destra; **niente RECUPERA PRATICA**; UC in un riquadro grande in testata. ⚠️ La validazione parte da **VALIDA**, non all’apertura (GE-32 dell’analisi v1.1 decade). La pagina Firme dei dichiaranti non è nell’esempio: resa nello stesso stile e marcata «da confermare» (l’utente produrrà esempi). L’analisi v1.1 NON è ancora riallineata alla v0.6. Rendering: l’export PDF di PowerPoint va in timeout → una pptx per slide + `qlmanage`.
  **PROPOSTA v0.7** (`strumenti/proposta_gemellari_pagina_v0_7_pptx.py`, 11/12/2026, dalla v0.6): **gemelli in STATO ETEROGENEO** con la stessa grafica del caso omogeneo ma senza andare oltre, perché gli atti si formano sulla **WebApp**: testata con riquadro «UC diversi · atti da formare sulla WebApp» (in ANSC caso di servizio 11999999), UC e tipologia di nascita su ogni card, tre chip (Da fare in WebApp · Recuperato da ANSC · Definito in SIPO); a destra la pagina SIPO **«Dati per la WebApp»** (ex modale: campi con tasto di copia, COPIA TESTO, STAMPA LA SCHEDA, APRI WEBAPP, RECUPERA DA ANSC) e, dopo il recupero, la pagina **«Recupero da ANSC»**. ⚠️ **Recupero semplificato: un passo solo** — R005 per idAnsc, controlli (numero comunale nell’idAnsc, stato 5, intestatario, tipologia), registrazione nello store; **niente confronto campo per campo, niente modale «Aggiorna SIPO», l’atto SIPO non si riscrive**; esiti RECUPERATO / NON FIRMATO / INCOERENTE / NON TROVATO / incerto. DEFINISCI IN SIPO e CANCELLA PRATICA come nel caso omogeneo; RIEPILOGO NUMERI eliminato. L’analisi v1.1 va riallineata alla v0.7 (entrambi i casi).
  **v1.2** (`strumenti/gemellari_v1_2.py`, 11/12/2026, **corrente**, dal file reale della v1.1; figure `strumenti/diagrammi_gemellari_v1_2_pptx.py` → `img/gemellari/gem12_*`: navigazione e stati dei due casi in PowerPoint, ritagli delle slide della proposta v0.7): analisi allineata alla **proposta v0.7, entrambi i casi**. Il cap. «La modalità di integrazione» è riscritto da «Le pagine da costruire» a «Quando qualcosa non va» (la sezione della divisione è conservata): pagine P1…P8 (P7 Dati per la WebApp, P8 Recupero da ANSC), modali solo M1, M2, M3, M8; **per ogni pulsante una tabella Pulsante | Quando è attivo | Che cosa deve fare, in ordine | Servizi e tabelle**. Modello evento citato come ANSC_PAYLOAD.TXT_PAYLOAD (non TXT_EVENTO); «web app» → «WebApp» nel testo. GE-32 chiuso (validazione da VALIDA); **GE-33** (dove conservare l’UC specifico del gemello nel caso 2, lo store porta 11999999), **GE-34** (correzioni fatte sulla WebApp non tornano in SIPO). Non rieseguire `gemellari_v1_2.py` se l’utente ritocca la v1.2. ⚠️ Il titolo della slide 1 della proposta v0.7 dice «Parti plurimo» (refuso nel pptx ritoccato dall’utente).
  **PROPOSTA v0.8/v0.9** (`strumenti/proposta_gemellari_pagina_v0_8_pptx.py`, `_v0_9_pptx.py`, 12/12/2026): ⚠️ **le linguette non sono piaciute** → la raccolta di documenti e firmatari per nato sta nella pagina reale **«Riepilogo Atto - Dichiarazione Nascita Figli Gemelli»**: Dati Atto in testa, avviso e CONFERMA (divisione + numeri + prenotazione), poi sotto i Dati Atto un **accordion «Riepilogo per nato»** (un pannello aperto alla volta, finestra «Modifiche non salvate», SALVA FIRMATARI per pannello, AVANTI → «Parto plurimo» quando tutti verdi, INDIETRO da «Parto plurimo» con i validati in sola lettura). La v0.9 aggiunge le slide 12-13 **«Come si aggiornano le card»**: la card è una lettura delle tabelle dell’integrazione, mai una chiamata ad ANSC; scrive solo il concentratore nella stessa transazione dell’esito (ANSC_STATO_ATTO ID_STATO/COD_FASE/ULTIMO_ERRORE/TS_UPD, FIRMATARI.CD_STATO_FIRMA, ALLEGATO, audit), ogni passo restituisce la riga aggiornata del gemello, controllo ottimistico su TS_UPD («stato cambiato»), **niente polling**; tabella delle chip e dei momenti di rilettura.
  **v1.3** (`strumenti/gemellari_v1_3.py`, 12/12/2026, **corrente**, dal file reale della v1.2; figure `diagrammi_gemellari_v1_3_pptx.py` → `img/gemellari/gem13_*`): allineata alla proposta v0.9 — § «Il Riepilogo Atto: la conferma e un pannello per nato» (prima/dopo la conferma, pulsanti) al posto del Riepilogo per gemello, nuovo § 3° livello «Come si aggiornano le card» in «Parto plurimo» (interrogazione del parto estesa con ULTIMO_ERRORE, TS_UPD, ID_STATO_PRATICA, conteggi di dichiaranti/firme/documenti; regole delle chip; tabella delle riletture; concorrenza), INDIETRO nella testata, [P1] → proposta v0.9, **GE-35** (valori di TY_SOGGETTO/CD_STATO_FIRMA, domini di Side 18/19, non fra le sorgenti). 52 tabelle, 24 didascalie, nessun commento.
  **DIMOSTRATORE v0.2** (`DIMOSTRATORE_Pagina-Gemelli_SIPO-ANSC_v0.2.html`, 12/12/2026, scritto a mano, vanilla JS, nessun generatore): rifatto sulla proposta v0.9 — Riepilogo Atto (prima/dopo la conferma, accordion, «Modifiche non salvate», AVANTI), «Parto plurimo» con card a chip e a destra le pagine SIPO del passo (omogeneo: Anteprima Atto/VALIDA, Firme dei dichiaranti email R012 o carta R006 + AGGIORNA STATO, Attestazione di conformità, Firma USC con «Attenzione!»; eterogeneo: Dati per la WebApp, Recupero da ANSC), DEFINISCI IN SIPO/CANCELLA PRATICA/INDIETRO. Riquadro «Come si aggiornano le card» con tre tabelle (tabelle dell’integrazione scritte dal concentratore · TS_UPD letto dalla pagina, «superata» se vecchia · stato in ANSC) e registro Da→A. Barra gialla con esiti (numeri, VALIDA, firma USC incerta, WebApp incoerente) ed eventi esterni (firma dall’email, altro operatore → «stato cambiato», firma sulla WebApp). Collaudato con Chrome headless (script di prova nello scratchpad, non conservato). ⚠️ La v1.3 dell’analisi, aperta in Word alla consegna, cita ancora in [P1] il dimostratore v0.1 «fermo alla v0.4»: correggere alla prossima versione (lo script v1_3 è già aggiornato).
  **PROPOSTA v0.10** (`strumenti/proposta_gemellari_pagina_v0_10_pptx.py`, 13/12/2026, dal file reale della v0.9; 17 slide): ⚠️ **richiesta utente: niente più «Riepilogo Atto» ad accordion** — alla fine dell’inserimento dei dati («Dichiarazione Nascita Figli Gemelli», bottoni INDIETRO · GESTIONE DOC. · AVANTI) **AVANTI apre la finestra «Conferma divisione»** (divisione + UC per nato + stacco dei numeri + R009 /prenota/evento + righe ANSC_STATO_ATTO/ANSC_SOGGETTO_ATTO) e si **atterra su «Parto plurimo» sul gemello 1**; il **Riepilogo del gemello** (dati del nato, Documenti, Firmatari, SALVA FIRMATARI, INDIETRO/AVANTI) è la **prima pagina di destra**, AVANTI → Anteprima Atto e il WF prosegue come al solito. Card del caso omogeneo a **sei chip** (Riepilogo davanti a Validato; le slide delle pagine di destra si rigenerano con le funzioni della v0.6 tramite `P5.colonna` incapsulata). Caso eterogeneo invariato. Assunti da confermare: numeri e prenotazione alla conferma; INDIETRO del Riepilogo = pagina dei dati; nel caso eterogeneo niente Riepilogo per gemello. L’analisi v1.3 e il DIMOSTRATORE v0.2 NON sono riallineati.
  **PROPOSTA v0.11** (`strumenti/proposta_gemellari_pagina_v0_11_pptx.py`, 13/12/2026, dalla v0.10; 18 slide): **decisioni utente sui tre assunti della v0.10: numeri e prenotazione alla conferma della divisione OK; INDIETRO del Riepilogo → pagina di inserimento dei dati OK; il Riepilogo per gemello c’è ANCHE nel caso eterogeneo** (slide 13: documenti e firmatari raccolti in SIPO, AVANTI → Dati per la WebApp). Card eterogenee a quattro chip su due righe (Riepilogo · Da fare in WebApp · Recuperato da ANSC · Definito in SIPO; `P7.card` sostituita), slide 14-16 rigenerate con le funzioni della v0.7, percorso aggiornato. Analisi (→ v1.4) e dimostratore ancora da riallineare.
  **PROPOSTA v0.12** (`strumenti/proposta_gemellari_pagina_v0_12_pptx.py`, 13/12/2026, dalla v0.11): solo la slide 3 — sfondo = la schermata vera `Sorgenti Documentali/Immagini sipo/Parto plurimo/Plurimo raccolta dati.png` (425×467 px, due nati), velata, con AVANTI evidenziato; la finestra di conferma resta sui 3 nati del resto della proposta.
  **PROPOSTA v0.13** (`strumenti/proposta_gemellari_pagina_v0_13_pptx.py`, 13/12/2026, dalla v0.12): tolta ANSC_SOGGETTO_ATTO dai testi delle slide 3, 12 e 15 (vista V_ANSC_PARTO_PLURIMO; alla divisione righe di ANSC_STATO_ATTO, ANSC_SOGGETTO_IDENTIFICATIVI e ALLEGATO). ⚠️ La slide 3 indica lo stacco con `POST /api/v1/numeratore`, l'analisi con `POST /richiesta`: incongruenza da sciogliere.
  **v1.4** (`strumenti/gemellari_v1_4.py`, 13/12/2026, **corrente**, dal file reale della v1.3; figure `diagrammi_gemellari_v1_4_pptx.py` → `img/gemellari/gem14_*`): ⚠️ **DECISIONE UTENTE: `ANSC_SOGGETTO_ATTO` NON SI CREA** (tolta ovunque, anche `TXT_TESTO_ATTO` e `NUM_PROGRESSIVO_GEMELLO`) → vista **`V_ANSC_PARTO_PLURIMO`** (MATR_USR.ATTO + ATTO_NASCITA_SOGGETTO con POS_GEMELLO + ANSC_STATO_ATTO; ID_PARTO = NVL(ID_LAVORAZIONE_PADRE, ID_ATTO), tipo nascita dai flag, LAG/LEAD di ID_ANSC per i gemelli adiacenti, COUNT = numero gemelli); testo dell'atto in `MATR_USR.ATTO_TESTO_FORMULATO`. ⚠️ **ALLA DIVISIONE nascono già le righe**: ANSC_STATO_ATTO per ogni gemello (gemello 1 aggiornato, 2…N inseriti), dopo R009 completate con ID_ANSC (abbinato per numero), 1 BOZZA, PRENOTATO, ripresa RIEPILOGO; insieme ANSC_PAYLOAD, **ANSC_SOGGETTO_IDENTIFICATIVI** (da SOGGETTI_USECASE dell'UC del gemello; genitori/dichiarante copiati dal gemello 1 senza nuova R005; nato senza ID_SOGGETTO_SIPO fino a DEFINISCI) e **ALLEGATO** (da ALLEGATI_USECASE, documenti O/C senza file); FIRMATARI la scrive SALVA FIRMATARI. Allineata alla proposta v0.13: modale **M10 «Conferma divisione»**, «Parto plurimo» sul gemello 1, § «Il Riepilogo del gemello» (prima pagina di destra in entrambi i casi), card a 6/4 chip, niente accordion né INDIETRO in testata. [DA VERIFICARE]: TS_RICERCA NOT NULL, ALLEGATO.CD_STATO iniziale, una sola riga del nato per atto dopo la divisione (GE-07), indici. 54 tabelle, 24 didascalie. Se l'utente la ritocca, non rieseguire `gemellari_v1_4.py`. Il DIMOSTRATORE v0.2 NON è riallineato.
- ⚠️ **I DUE FLUSSI DEL MATRIMONIO (05/11/2026)** — `strumenti/diagrammi_matrimonio_pptx.py` →
  `img/flusso_matr_diretta.pptx` e `flusso_matr_differito.pptx` (+ PNG). Modificabili in PowerPoint
  come il workflow: **se l'utente li ritocca diventano la fonte e non si rigenerano**. Cinque corsie,
  perché lo stato vive in tre posti: `ID_STATO_PRATICA` · `COD_FASE` dello store · `ANSC_11`.
  ⚠️ **VINCOLO DELL'UTENTE: i testimoni NON si acquisiscono in anticipo**, possono cambiare
  all'ultimo momento. E **ANSC li pretende al deposito**: `numeroTestimoni` è `Obbligatorio=SI` con
  condizione «obbligatoria» (cioè senza condizioni) e ogni testimone dichiarato ha **8 campi
  obbligatori** fra cui `flagFirmatario`; la condizione di sezione `numeroTestimoni,<,N` è di
  **ESCLUSIONE** (Testimone N non si applica se i testimoni sono meno di N). → **R009 non si può
  chiamare prima della cerimonia**, e l'unica scelta è *quando* chiamarlo dopo.
  ⚠️ **CORREZIONE D'IMPIANTO dell'utente**: l'obiettivo è **l'atto DIGITALE**, non un cartaceo da
  riportare su ANSC; il cartaceo è un «di cui». La prima stesura dei diagrammi faceva della carta
  l'atto e di ANSC la sua trascrizione — **capovolto**. Nel flusso A fino alla cerimonia si lavora
  solo in SIPO e **l'unica chiamata ad ANSC è R005 sugli intestatari, in sola lettura**.
  ⚠️ **IL DIFFERIMENTO NON È UNA VARIANTE ORGANIZZATIVA: CAMBIA L'UC.** Un atto formato fuori dal
  percorso rientra con `Matr_999_1/2`, `Matr_Riconc_999`, dove **`motivoRecupero` è
  `Obbligatorio=SI`**; e ANSC_96 ha 6 valori (1 indisp. gestionale · 2 fuori casa comunale · 3 UC non
  previsto · 4 indisp. sistema centrale · 5 validità chiusa · 101 ALTRO), **nessuno dei quali
  significa «differimento scelto»**. B va collocato come **percorso degradato = modalità di
  emergenza (RF-15)**, non promosso a ordinario.
  **FIRMATARI DEL MATRIMONIO (da `Sorgenti Documentali/Tabella SOGGETTI_USECASE.csv`)**: gli UC di
  celebrazione hanno **16-17 firmatari**, di cui **5-6 obbligatori** (OFFICIANTE, [SEGRCOM], SPOSO,
  SPOSA, **TESTIMONE1, TESTIMONE2**); testimoni 3-4 condizionati ma firmatari. Su 278 UC compilati,
  **solo 12 hanno testimoni firmatari: 7 matrimoni e 5 unioni civili**, zero altrove. Le trascrizioni
  (341000…350000) hanno 2 soli firmatari, gli sposi.
  ⚠️ **R006 NON È UNA FIRMA ELETTRONICA**: `/firmadichiarante/upload` carica un **file base64** (un
  allegato: ANSC_08/09/10) con **`listaFirmatari`** (`FirmatarioDTO`: nome, cognome, CF, sesso, data
  nascita) → **un caricamento per tutti**. **R012 invece è UNA CHIAMATA PER FIRMATARIO**
  (`emailDichiarante` singolare, `firmatario` un solo `ModelSoggetto`, risposta `idPresaVisione`) →
  **con 5-6 firmatari in sala non è praticabile**. Da qui: il foglio firmato in sala è un **allegato**
  dell'atto digitale, non l'atto. Da confermare se R006 sia richiamabile più volte sullo stesso atto.
  **SIPO OGGI**: `R_ATTI_TESTIMONI` è un puro raccordo (ID_ATTO + ID_TESTIMONE + ID_SOGGETTO),
  **nessuna firma, nessuna data, nessun flag**; i testimoni si inseriscono in
  **`finalizzazioneAtto2.html`** (`TestimoneController.insertTestimoni`, `saveAll`). ⚠️ In **tutto**
  SIPO la firma è modellata in 2 soli punti: `SOGGETTO_INTERPRETE.FLG_NO_FIRMA`/`MOTIVO_NO_FIRMA` e
  `ATTO_TESTO_LIBERO.FIRMA`. `ATTO_MATRIMONIO` ha `DATA_CELEBRAZIONE` **e** `DATA_FORMAZIONE`, ma
  ⚠️ **`DATA_FORMAZIONE` non è MAI scritta**: verso ANPR la data di formazione è
  `ATTO.DATA_DEFINIZIONE_ATTO` (`ImplFlow:1562,1997,2122`), valorizzata a `new Date()` da
  `/finalizzaAtto`. Unico vincolo fra le due date: `CreazioneAtto2Parte2Validator:538` rifiuta
  `dataAtto` **precedente** a `dataMatrimonio`. La catena `ID_LAVORAZIONE_PADRE`/`STEP_LAVORAZIONE`
  esiste ma è della **cittadinanza**, non dei matrimoni. `composizioneCompleta` è obbligatorio in
  **46 UC** su tutte e 7 le famiglie; per i matrimoni in `Matr_018` e in **tutti i casi di servizio**
  — cioè serve al flusso B, non al flusso A.
- ⚠️ **COME SIPO GENERA L'ANTEPRIMA E L'ATTO (verificato 06/11/2026). NON è un'immagine: è un PDF
  con testo vero.** `AnteprimaAttoController` (`statocivile-be`) → `PdfGenerator` di
  `common/pdf-gen-sc` → **JasperReports + iText**. ⚠️ **Il template NON sta nei sorgenti**: arriva dal
  blob della tabella Oracle `TEMPLATE` (`TemplateMatrim.template`, `byte[]`), scelto per area e
  modello via `CONF_TIPO_MODELLO_ATTO`; nei sorgenti ci sono però le copie in
  `common/pdf-gen-sc/PdfGen/src/main/resources/jasper_templates/` (300+ fra `.jrxml` e `.jasper`;
  il più recente è `Spalla/2023_Spalla_Dx_A4.jrxml`). Il data source `JRPdfGenDataSource` risolve i
  campi **per reflection** (`get<NomeCampo>()` su `AttoModel`, che estende `PdfModel` — **i campi
  immagine stanno nella classe padre**).
  ⚠️ **Perché sembra un'immagine**: il template ha **22 `<textField>` e 2 sole `<image>`**, entrambe
  **a pagina intera** e alternative su `FlgAnteprima`: `atto.png` = la **filigrana diagonale
  «ANTEPRIMA»** (800×600) e `blankBackground.png` = il **foglio bianco A4** (794×1123, cioè **96 dpi**
  stirato su tutta la pagina: sgrana e dà l'aria di una scansione). Il testo sopra è vettoriale, con
  `markup="html"`. Anteprima e atto definitivo **sono lo stesso PDF**: cambia solo lo sfondo.
  ⚠️ Per gli **estratti** invece l'immagine è davvero il modulo: `extraict_nascita/decessi/matrimoni.png`
  sono scansioni in grigio del prestampato, e i template si sdoppiano in `…ConFoglioBianco` /
  `…ConFoglioPrestampato`.
  ⚠️ **IL TESTO DELL'ATTO È GIÀ UN DATO, non serve estrarlo dal PDF**: `/generaAnteprimaAtto`
  **restituisce l'`AttoModel` in JSON**. Catena: `PKG_FORMULARI.FORMULARIO_GENERA_MODELLO` (stored
  procedure) → scrive in **`GTT_TMP_ATTO`** e torna `ID_GENERAZIONE` → si rilegge dalla vista
  **`V_GTT_TMP_ATTO_A4`** (`INTESTAZIONE · OCCHIO · CORPO · PIEDIPAGINA · ANNOTAZIONE_A4`) →
  `AttoModel`. ⚠️ **`GTT_TMP_ATTO` è una GLOBAL TEMPORARY TABLE: il testo NON è conservato**, è
  ricomposto a richiesta — quindi «esportare il testo di un atto vecchio» significa **rigenerarlo con
  il formulario di oggi**, che può essere cambiato (stesso argomento di `TXT_EVENTO`: se il testo
  conta, va conservato). ⚠️ L'anteprima passa `IN_OPT1="ANTEPRIMA=1;"`, che **salta l'inserimento
  delle annotazioni contestuali e automatiche** su `ANNOTAZIONE_ATTO`: anteprima e generazione
  definitiva **non hanno gli stessi effetti**. ⚠️ `/definisciAtto` genera **solo il PDF**; a cambiare
  stato (1→2) e a scrivere `DATA_DEFINIZIONE_ATTO` è `/finalizzaAtto`.
- **`verifica-conteggi.py`** — controllo di coerenza da eseguire **prima di consegnare** ogni nuova
  versione di un `.docx` (vedi il dettaglio in «Come leggere/scrivere i file»). **40 regole**, di cui 31
  verificate direttamente sulle sorgenti ANSC (decodifiche, mapping dei casi d'uso, **changelog dei
  rilasci** dalla v3.2, **contratti OpenAPI** dalla v3.5). Collaudato
  all'indietro: segnala «due componenti nuovi» su v2.6 e v2.7 e tace sulla v2.8. **Ha già trovato un
  errore reale in stesura**: «119 casi d'uso con due intestatari» invece di 63 (avevo sommato tutti i
  casi delle famiglie che *possono* averne due, non quelli che li usano).
- `Naming_convention_X_API_v1.00.docx` e `Naming_convention_X_DB_v1.01.docx` — **standard aziendali**
  (nomenclatura e specifica delle API; nomenclatura dei modelli dati). Sono metodologia da applicare, non
  contenuto da copiare: il DB standard [R5] governa i nomi di tabelle/colonne/vincoli di `ANSC_USR`, l'API
  standard [R6] governa percorsi, campi, artefatti del contratto e stesura delle schede di operazione.

Voci di tracciamento aperte sull'integrazione ANPR: **DV-32** (`CODICE_ANPR` popolamento/semantica),
**DV-33** (ambiente client forzato a TEST), **DV-34** (nessun allineamento delle decodifiche),
**DV-35** (credenziali di modulo versionate), **DV-36** (comuni cessati nelle tendine).

Analisi consolidata sugli **stati esteri** (rilevante per l'integrazione SIPO→ANSC):
- Il catalogo è la tabella Oracle `ANAG_USR.CONF_STATO_ESTERO`, **fuori dal Disegno Base Dati**
  (che la referenzia solo come FK): il DBD copre lo Stato Civile, la tabella sta in Anagrafe.
- Chiave di raccordo: colonna **`CODICE_ANPR`** → codice dello stato dell'archivio **ANPR_02**.
  Conversione lato server in `common/anpr-client/.../AnprUtilities.java` (righe 127 e 282,
  `setCodiceStato` ← `getCodiceAnpr`), via **reflection** (invisibile alle ricerche testuali).
- Le due entity JPA della stessa tabella **divergono**: `common/anagrafe-entities` non mappa
  `CODICE_CATASTALE`, `sipo-elezioni/elett-entities-elezioni` sì.
- Il front-end usa **solo `idStatoEstero`** (551 occorrenze di `.idStatoEstero}` nei template
  Thymeleaf, 0 di `.codiceAnpr}`): stato e località estera sono select codificate, mai testo libero.
  `ID_STATO_ESTERO = '1'` (ITALIA) è **hardcoded in 728 condizioni** di vista → non rinumerare.
- **ANSC non espone alcuna decodifica degli stati**: la titolarità del dato è di ANPR (tracciato
  come DV-32). La tabella è `anpr-9.2.9/src/tab/tab_stati_esteri.rst` («Tabella 02»): per Angola
  `ID=5` ma `CODISTAT/CODMIN=402`, `CODAT=Z302` → **ANPR_02 è nomenclatura ANSC**, in ANPR non esiste.
- `CODICE_ANPR` è **letta ma mai scritta**: nessun `setCodiceAnpr(...)` applicativo, nessuno script la
  popola (in collaudo è NULL), ma `UtilityController.java:8762` filtra su `"998"` (= "NON ATTRIBUIBILE",
  `CODISTAT 998`) → in produzione risulta popolata **per una via non presente nel workspace**.

Analisi consolidata sull'**integrazione ANPR** (rif. `STUDIO_Client-ANPR_v0.2.docx`):
- Unico confine con ANPR: `common/anpr-client/AnprClient` (690 classi), metodo
  `AnprClient.callAnprClient(requestParams, additionalParams, wsName, em)` (`client/AnprClient.java:60`).
  Protocollo **SOAP**; l'XML è costruito a mano dai 32 `xmlRequestGenerator/Richiesta<N>XmlGenerator`.
- **37 operazioni** dichiarate in `config/WSTypeHandler.java` su 11 famiglie (1000 iscrizione, 2000
  cancellazione, 3000 consultazione, 4000 estrazione, 5000 mutazione, 6001, 7001, A000 AIRE, P000, S001,
  TESTCONN); **32 con generator**, **23 realmente invocate** (~178 call-site).
- **Due modalità di accesso**: (A) chiamata diretta al client (Anagrafe, AIRE, Cambi residenza,
  Certificati, Elettorale…); (B) **proxy REST interno** — Stato Civile/Annotazioni/Comunicazioni
  chiamano il dominio `allineamSC` (`http://anprsipo:9393` = modulo `back-end/all-anpr-sipo`), che
  espone **14 endpoint con suffisso `SC`** e traduce in SOAP. 29 call-site, 27 attivi.
  → Per questo le 9 classi `AnprBL` dei moduli di stato civile sono **mai invocate**: non è codice
  residuo, è la via diretta predisposta e mai usata.
- Asimmetria da ricordare: **i soggetti si allineano**, **le decodifiche no**. Il servizio
  **7001 `scarica_tabelle` non è implementato** e nessun job/`@Scheduled`/script aggiorna le `CONF_*`
  (DV-34). L'intera famiglia 4000 (estrazione) è inutilizzata; della 3000 si usa solo il 3002.
- **Canali di INGRESSO dei dati da ANPR** (solo soggetti — cfr. cap. omonimo dello STUDIO):
  1. **Pull 3002 con persistenza**: la risposta è salvata in locale via
     `SoggettoBL.salvaSoggettoAnpr()` (`common/anagrafe-entities/.../bl/SoggettoBL.java:360`) →
     scrive `Soggetto`/`Nascita`/`Matrimonio`/`FamigliaConvivenza`. Chiamanti: `cri-be`
     (`SoggettoController.java:1693,1716,2155`), `irrep-be:325`, `aire-be:1019`, `cre-be:562`.
     **La 3002 NON è una semplice verifica** (lo è solo in `elettorale-be:570`, controllo CF).
  2. **Push notifiche N000**: `not-anpr` è un **server** SOAP (payload cifrato PKCS12) che scrive in
     locale (`Notifica2011.java:113` `soggettoRepository.save`). **8 attive su 11**: disabilitate
     (case commentati in `GestoreNotificheNris.java`) 1001 (:38), A001 (:170), A002 (:192), A006 (:214).
  3. **Subentro** (DPCM 194/2014, `anpr-9.2.9/src/subentro/`): una tantum, **non ripetibile**, e va
     **dal Comune verso ANPR** (solo schede soggetto/famiglia/convivenza). S001 non implementato lato
     client; `cross/anpr-generate-xml` e `cross/anprvalidator` sono i tool offline Sogei.
  → **Le tabelle di riferimento non hanno alcun canale**: caricate una tantum al subentro/migrazione.
  ANPR conosce il problema: la doc subentro tratta il «disallineamento della denominazione dei Comuni»
  e dice che «la correzione del nominativo dei Comuni potrà avvenire solo contestualmente al subentro».
  **Sintesi: dinamico sui soggetti, statico sui dati di riferimento.**
- Anomalie verificate: **ambiente hardcoded a TEST** (`AnprClient.java:78`; il pom si autodescrive
  «A Java **Test** Client») → il keystore di firma è sempre `TEST_Keystore.properties`
  (`RequestHandler.java:44`) — DV-33; **fall-through nello switch** (`WS7001`→XML `A001`,
  `WS5014`→`6001`, `WS5009`→`5010`, `WSS001`→null), latente perché quelle op. non sono invocate;
  credenziali di modulo versionate in `clientConfig.properties` (DV-35).
- I moduli `cross/anprvalidator` e `cross/anpr-generate-xml` sono **tool Sogei offline** (validazione
  XSD, generazione XML subentro): non fanno rete, non sono canali verso ANPR.
- **Falso allarme già smentito — non riaprirlo**: le chiamate al proxy passano letteralmente
  `"http://localhost:9393"` (51 punti), ma è un **ripiego inerte**: `RestClient.java:192-193` fa
  `url = urlProp.equals("local") ? url : urlProp` e **nessun profilo** vale `local` (i tre valorizzano
  `anprsipo-svil`/`anprsipo-test`/`anprsipo`). Vince sempre la config.
  Difetto **reale** invece: `catch` **vuoto** sulla chiamata di allineamento in
  `AttoNasciteFlow.java:402-404` → il fallimento verso ANPR è silenziato.

Come le **maschere** ottengono i dati di pertinenza ANPR (comuni, province, stati, località): **mai
da ANPR**, sempre dal DB locale Oracle (`DBSIPONW`, utenza `MATR_USR`, cfr. `application.properties`
dei BE). Catena tipo: vista Thymeleaf → utility FE → REST interno `/variazioniAnagrafiche/...` →
`Repository` JPA → tabella. Endpoint→tabella: `comuneByProvincia`→`COMUNE`, `getProvince`→`PROVINCIA`,
`statoEstero`→`CONF_STATO_ESTERO`, `getLocalitaByIdStatoEstero`→`LOCALITA`. Tendine **a cascata**
(`onchange` → `caricaComuni`/`caricaLocalitaEstere`), ogni passo è una query locale.
Attenzione (DV-36): `ComuneRepository` ha **tre varianti** della stessa ricerca —
`findComuniByProvincia` (nessun filtro → **include i cessati**), `findComuniByProvinciaAttivi`
(`AND c.dataCessazione IS NULL`), `findComuniByProvinciaNoRoma`. L'endpoint delle tendine usa la
**prima**; verificare sempre quale variante usa il controller prima di trarre conclusioni.

Analisi consolidata sull'**area Decessi** (rif. `MAPPA_Decessi_Schermate-Servizi-Tabelle_v0.2.docx`):
- Tre moduli: `front-end/decessi-web`, `back-end/decessi-be`, `common/decessi-entities`. Connessione
  come **`MATR_USR`** (schema Stato Civile, `DBSIPONW`); le tabelle anagrafiche (`COMUNE`, `LOCALITA`,
  `PROVINCIA`, `CONF_STATO_ESTERO`, `CONSOLATO_STATOCIVILE`, `STATUS_SOGGETTO_ANAG`) sono raggiunte per
  **sinonimo su `ANAG_USR`**. Nessuna entity dichiara `schema=` in `@Table`.
- **Backbone condiviso**: le 11 maschere `attoMorteTipo01…12` **estendono `AttoMorteTipo00Controller`**
  → stessi endpoint (`/findAttoDecessoData` load, `/saveAttoDecessoData` save) e stesse tabelle core.
  La variante di maschera è **guidata dal dato** (`CONF_TIPO_ATTI.mascheraUi`), non da programmi
  separati. Eccezioni FE: **Tipo04** (unica a creare l'atto via `/saveAtto` + SP
  `PKG_PRATICA.get_temp_numatto`) e **Tipo10** (unica con logica estero/consolato,
  `findConsolatiByIdStatoEstero`).
- Scritture core (`/saveAttoDecessoData`, `@Transactional`): `ATTO_DECESSO`, `ATTO`, `SOGGETTO`,
  `ATTO_DECESSO_AGENZIA`, `ATTO_DECESSO_ESTERO`, `ATTO_DECESSO_EXTEND`.
- **Routing dei servizi**: `decessi-be` fa load/save + decodifiche; ma annullamento pratica
  (`/cancellaAnnullaAtto`), tipo rito, parte/serie, stato pratica vanno a **`statocivile-be`**
  (dominio `DOMINIO_STATO_CIVILE`). Quindi la cancellazione effettiva NON è in decessi-be.
- **Casistica «a Roma» vs «fuori Roma» — diversificate** (rif. sorgente `Decessi_ANSC.xlsx`, un foglio
  per casistica): «a Roma» = **Dichiarazione** (atto originale, UC `2.1.0.x`, eventi ANSC
  `Morte_001…005`); «fuori Roma» = **Trascrizione** (atto formato altrove, UC `2.2.x`, eventi
  `Morte_009/011/015/020`). Il «fuori Roma» si sdoppia in altro comune vs estero; l'estero attiva la
  tabella dedicata `ATTO_DECESSO_ESTERO` (vuota per gli atti a Roma) ed è la maschera Tipo10.
  Diversificazione **funzionale/sul dato**, su **backbone tecnico unico**.
- Entità presenti ma **non usate** dai 4 controller core di decessi-be: `ATTO_SINTESI`,
  `ANNOTAZIONE_ATTO`/`ATTO_ANNOTAZIONE`, `RICHIESTE_RICEVUTE` (le annotazioni partono con redirect a
  `/creaAnnotazioniContestuali`, controller separato). `/eliminaAtto` è soft-delete ma il richiamo FE
  è commentato.

## Nota di riferimento (istruzione originale dell'utente)

METODO DI LAVORO:

1. Parti dal template target: leggi il .docx ed estraine l'ossatura (elenco
   sezioni, stili applicati, segnaposto, elementi obbligatori come TOC,
   intestazioni, tabelle standard). Genera l'output PARTENDO dal file .docx
   del template, così da preservare stili e formattazione — non ricostruire
   la struttura a mano.

2. Inventaria "Sorgenti Documentali/". Tratta anche il codice come evidenza
   (architettura, endpoint, configurazioni, dipendenze). Per ogni sezione del
   template individua quali sorgenti la alimentano e produci una MAPPA
   sezione → sorgenti. Segnala esplicitamente i buchi (sezioni senza
   copertura) e i conflitti tra sorgenti.

3. Redigi rispettando lo standard del template. Per ogni contenuto tecnico
   rilevante tieni traccia della sorgente da cui deriva.

4. Non inventare dati assenti dalle sorgenti. Dove manca informazione inserisci
   un segnaposto esplicito [DA VERIFICARE: ...] invece di colmare con ipotesi.

5. Salva in "Documenti finali/" come nuova versione.

PRIMA di generare il documento, mostrami: (a) l'ossatura estratta dal template,
(b) la mappa sezione → sorgenti con gap e conflitti, (c) un piano di stesura.
Attendi mio ok prima di produrre il .docx finale.

TARGET ATTUALE: un documento derivato da template_DAD_roma-capitale.docx,
costruito sulle sorgenti attualmente presenti in "Sorgenti Documentali/".
