# -*- coding: utf-8 -*-
"""v3.66 dell'analisi, dal FILE REALE della v3.65 (27/11/2026).

Richiesta dell'utente: rivedere il § «La tracciabilità dell'atto» (13.3.3), la cui figura citava
ANSC_ANA_UC (confluita in ANSC_CFG_UC), rifare il diagramma in PowerPoint e cercare le altre
incongruenze sulle tabelle rispetto agli script di collaudo [R25]
(Sorgenti Documentali/COLLAUDO - DDL e DML.zip, identico alla cartella DDL Roma/).

Esito del controllo:
  · le tabelle descrittive «Colonna | Tipo» coincidono con gli script (17 su 17);
  · le incongruenze stanno nelle FIGURE e nella PROSA:
      - figura 13.3.3 (ANSC_ANA_UC, ANSC_DIZ_*, ANSC_CFG_OPERAZIONE, ANSC_CFG_REGOLA,
        ANSC_STATO_ATTO.ID_VERSIONE) e figura 13.2 (CAMPO_SIPO, regole, copertura e mutua
        esclusione) → rifatte in PowerPoint (diagrammi_versionamento_pptx.py);
      - figura 6.1 (TXT_EVENTO, ANSC_CFG_FORMULA, be-numeratore-comunale con DATI_ATTO_ESTERNO)
        e figura 8.8 (ANSC_TEMPLATE, ANSC_CFG_FORMULA, ANSC_USR, origine delle righe) →
        rigenerate (diagrammi_flusso.py, diagrammi_catena.py);
      - wireframe «Campi, allegati e formule» → scheda Soggetti (diagrammi_backoffice.py);
      - prosa: filtro su ID_VERSIONE «per ogni lettura», «semi» del versionamento, ciclo di
        recepimento con le regole, tracciabilità, PC-8, COD_DECODIFICA_ANSC, ANSC_DIZ_*,
        SOGGETTI_USECASE con chiave esterna, OP-32/33/34/35/65/69, impatti FE e DB
        (ATTO_NUMERO_ANSC, NUM_COMUNALE_ANSC, INCARICATO_SESSO), back-office (formule, origine).

    /Library/Developer/CommandLineTools/usr/bin/python3 strumenti/v3_66_coerenza_tabelle.py
"""
import os
import sys

import docx
from docx.oxml.ns import qn
from PIL import Image

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import docx_comune as D               # noqa: E402

BASE = os.path.dirname(QUI)
SRC = os.path.join(BASE, 'ANALISI_Integrazione-ANSC_v3.65.docx')
OUT = os.path.join(BASE, 'ANALISI_Integrazione-ANSC_v3.66.docx')
DATA = '27/11/2026'
IMG = os.path.join(QUI, 'img')
FATTI = []


def par(doc, inizio):
    trovati = [p for p in doc.paragraphs if p.text.strip().startswith(inizio)]
    if len(trovati) != 1:
        raise SystemExit(f'«{inizio[:60]}»: attesi 1 paragrafo, trovati {len(trovati)}')
    return trovati[0]


def riscrivi(doc, inizio, testo):
    p = par(doc, inizio)
    assert not D.ha_commenti(p._p), p.text[:60]
    D.testo_di(p, testo)
    FATTI.append('riscritto: ' + inizio[:50])


def sost(doc, vecchio, nuovo, attese=1):
    D.sostituisci(doc, vecchio, nuovo, attese=attese, fatti=FATTI)


def figura(doc, inizio_didascalia, png):
    """Sostituisce il PNG e riporta l'altezza alla proporzione della figura nuova."""
    ps = doc.paragraphs
    for i, p in enumerate(ps):
        if p.text.strip().startswith(inizio_didascalia):
            D.sostituisci_immagine(doc, inizio_didascalia, png)
            w, h = Image.open(png).size
            el = ps[i - 1]._p
            for ext in el.iter(qn('wp:extent')):
                cx = int(ext.get('cx'))
                ext.set('cy', str(int(cx * h / w)))
            for ext in el.iter(qn('a:ext')):
                if ext.get('cx'):
                    cx = int(ext.get('cx'))
                    ext.set('cy', str(int(cx * h / w)))
            FATTI.append('figura: ' + os.path.basename(png))
            return
    raise SystemExit('didascalia non trovata: ' + inizio_didascalia)


def figure(doc):
    figura(doc, 'Il flusso operativo nelle sue quattro fasi', os.path.join(IMG, 'flusso_operativo.png'))
    figura(doc, 'Dalla maschera SIPO al payload ANSC', os.path.join(IMG, 'catena_configurazione.png'))
    figura(doc, 'Il ciclo di recepimento: dai quattro canali',
           os.path.join(IMG, 'versionamento', 'recepimento.pptx.png'))
    figura(doc, 'La baseline: che cosa entra', os.path.join(IMG, 'versionamento', 'baseline.pptx.png'))
    figura(doc, 'Wireframe — Configurazione (Campi, allegati e formule per UC)',
           os.path.join(IMG, 'bo_config_campi.png'))


def versionamento(doc):
    riscrivi(doc, 'Il filtro sulla baseline non è un dettaglio',
             'Il filtro sulla baseline non è un dettaglio: senza di esso la stessa configurazione '
             'esiste in più versioni e la ricerca restituisce righe di revisioni diverse. Negli '
             'script portano ID_VERSIONE ANSC_CFG_UC, ALLEGATI_USECASE, SOGGETTI_USECASE e '
             'RICONCILIAZ_DIZIONARI, e su queste la lettura filtra la baseline attiva; '
             'ANSC_CFG_CAMPO e ANSC_CFG_TEMPLATE non la portano, e per loro il filtro oggi non è '
             'possibile (OP-103).')
    riscrivi(doc, 'Il modello dati conteneva già i semi',
             'Negli script la baseline è governata da ANSC_CFG_VERSIONE e richiamata da quattro '
             'tabelle con la colonna ID_VERSIONE: ANSC_CFG_UC, senza chiave esterna; '
             'ALLEGATI_USECASE e SOGGETTI_USECASE, dove sta nella chiave primaria e solo la prima '
             'dichiara la chiave esterna; RICONCILIAZ_DIZIONARI, con chiave esterna. Non la '
             'portano ANSC_CFG_CAMPO — proprio la tabella che cambia a ogni revisione —, '
             'ANSC_CFG_TEMPLATE, ANSC_CFG_DOMINIO_SIPO e COMUNICAZ_ANAGRAFICA_USECASE, e lo store '
             'di stato non ha alcuna colonna di baseline. L’ID_VERSIONE di DOMINIO_DECODIFICA è '
             'un’altra cosa: la versione della singola decodifica pubblicata da ANSC. Completare '
             'il versionamento o rinunciarvi è la decisione di OP-103.')
    riscrivi(doc, 'Lo store di stato non registra la baseline',
             'Lo store di stato non registra la baseline con cui l’atto è stato formato. Dell’atto '
             'restano il modello evento depositato (ANSC_PAYLOAD.TXT_PAYLOAD), la versione del '
             'modello evento usata (ANSC_STATO_ATTO.ID_VERSIONE_ANSC) e il momento della '
             'validazione (TS_VALIDAZIONE); la baseline in vigore in quel momento si ricava '
             'confrontandolo con ANSC_CFG_VERSIONE.TS_ATTIVAZIONE. La ricostruzione regge finché '
             'nessuna versione viene riattivata: la tabella conserva una sola data di attivazione '
             'per riga, e il ritorno a una versione precedente, previsto come semplice cambio di '
             'stato, la sovrascrive. Se la domanda «con quali regole è stato formato» deve avere '
             'risposta anche dopo un ritorno indietro, serve la baseline sull’atto o lo storico '
             'delle attivazioni (OP-103).')
    riscrivi(doc, 'La baseline: che cosa entra nell’insieme versionato',
             'La baseline negli script della base dati: che cosa ANSC dichiara e si replica, quali '
             'tabelle del Comune richiamano ANSC_CFG_VERSIONE e quali no, e come dall’atto formato '
             'si risale alla configurazione. Il diagramma è in PowerPoint e si può modificare.')
    riscrivi(doc, 'Il ciclo di recepimento: dai quattro canali',
             'Il ciclo di recepimento: dai quattro canali di intercetto alla messa in esercizio '
             'della nuova baseline. I canali 1, 2 e 3 alimentano il confronto automatico; il '
             'canale 4 resta un presidio umano. Il diagramma è in PowerPoint e si può modificare.')

    t = D.trova_tabella(doc, 'Passo', 'Attività', 'Chi')
    nuovi = {
        '3': 'Su comando, importaCampi crea una baseline in stato BOZZA: copia integrale della '
             'versione attiva, poi applicazione del solo differenziale. Negli script la copia '
             'riguarda le sole tabelle che portano ID_VERSIONE (OP-103).',
        '4': 'Il sistema produce il report d’impatto: quali tipi atto del Comune sono coinvolti, '
             'quali campi nuovi di ANSC_CFG_CAMPO non hanno ancora un alias SIPO '
             '(ALIAS_CAMPO_SIPO), quali UC nuovi non hanno una riga in ANSC_CFG_UC, quali UC '
             'ritirati sono ancora configurati.',
        '5': 'Il funzionario lavora le sole voci segnalate dal report. È qui che serve il '
             'giudizio: assegnare l’alias SIPO a un campo nuovo, aggiungere per un UC nuovo la '
             'riga di ANSC_CFG_UC con tipo atto, priorità e logica di scelta.',
        '6': 'Si esegue la simulazione su atti reali, che è il controllo principale della '
             'determinazione (PC-8), insieme alla verifica di completezza della mappatura. Se non '
             'passa, si torna al passo 5.',
    }
    for r in t.rows[1:]:
        k = r.cells[0].text.strip()
        if k in nuovi:
            assert not D.ha_commenti(r._tr)
            D.riscrivi_cella(r.cells[1], nuovi.pop(k))
    assert not nuovi, nuovi
    FATTI.append('ciclo di recepimento: passi 3-6')


def configurazione(doc):
    sost(doc, 'sui campi che portano COD_DECODIFICA_ANSC', 'sui campi che portano ID_DECODIFICA_ANSC')
    sost(doc, 'sulle tabelle ANSC_DIZ_* al solo concentratore',
         'sulle tabelle DOMINIO_DECODIFICA e VALORE_DOMINIO al solo concentratore')
    sost(doc, 'nomi di origine; la baseline in chiave, con chiave esterna verso ANSC_CFG_VERSIONE;',
         'nomi di origine; la baseline in chiave — negli script senza la chiave esterna verso '
         'ANSC_CFG_VERSIONE che ALLEGATI_USECASE invece dichiara;')
    riscrivi(doc, 'Restano dichiarative, e configurate dall’operatore',
             'Negli script non ci sono tabelle di regole: la logica di scelta è un codice '
             '(ANSC_CFG_UC.LOGICA_DI_SCELTA), senza catalogo, che valuta il codice applicativo; '
             'l’obbligatorietà dei campi sta in ANSC_CFG_CAMPO.')
    sost(doc, 'Resta anche il prezzo: il linguaggio dell’espressione non è fissato dal presente '
              'documento.',
         'Resta anche il prezzo: ciò che ciascun codice di logica verifica sta nel codice '
         'applicativo, non in una tabella.')


def impatti(doc):
    sost(doc, 'L’informazione verrà letta dalla tabella ATTO.ATTO_NUMERO_ANSC',
         'L’informazione verrà letta da ANSC_STATO_ATTO.ID_ANSC: la colonna ATTO.ATTO_NUMERO_ANSC '
         'ipotizzata in origine non è negli script della base dati (vedi «Impatti sul Database»)')
    t = D.trova_tabella(doc, 'Oggetto DB', 'Tipo intervento', 'Descrizione impatto')
    for r in t.rows[1:]:
        o = r.cells[0].text.strip()
        if o == 'ATTO.NUM_COMUNALE_ANSC':
            D.riscrivi_cella(r.cells[0], 'MATR_USR.ATTO.NUM_COMUNALE_ANSC')
            D.riscrivi_cella(r.cells[2],
                             'Colonna NUM_COMUNALE_ANSC — VARCHAR2(6), numero dell’atto assegnato '
                             'dal Comune. Gli script la aggiungono a MATR_USR.ATTO (ALTER TABLE '
                             'ATTO), accanto ad ANSC_STATO_ATTO.NUMERO_ATTO: quale delle sedi faccia '
                             'fede è OP-60. Su ANAG_USR.ATTO resta NUMERO_COMUNALE, che è cosa '
                             'diversa.')
        elif o == 'ATTO.ATTO_NUMERO_ANSC':
            D.riscrivi_cella(r.cells[2],
                             'Proposta non recepita negli script della base dati: l’identificativo '
                             'dell’atto in ANSC sta in ANSC_STATO_ATTO.ID_ANSC e, sull’atto di '
                             'anagrafe, in ANAG_USR.ATTO.ID_ATTO_ANSC. Una terza colonna lo '
                             'duplicherebbe.')
        elif o == 'ATTO_DECESSO_AGENZIA.INCARICATO_SESSO':
            D.riscrivi_cella(r.cells[2],
                             'Aggiungere la colonna INCARICATO_SESSO — CHAR(1), sesso '
                             'dell’incaricato dell’agenzia, alla tabella ATTO_DECESSO_AGENZIA. Non '
                             'è negli script della base dati: ATTO_DECESSO_EXTEND2 porta altre '
                             'colonne.')
    FATTI.append('impatti sul database: tre righe')


def back_office(doc):
    sost(doc, 'configurazione dei casi d’uso e dei loro campi, allegati e formule con versionamento',
         'configurazione dei casi d’uso e dei loro campi, allegati e soggetti con versionamento')
    riscrivi(doc, 'Nelle schermate degli allegati e delle formule ogni riga mostra',
             'Negli script le righe di configurazione non portano il contrassegno di origine '
             '(OP-65): la distinzione fra righe proposte dall’importazione e righe esaminate '
             'dall’operatore non si può registrare, e le schermate non la mostrano finché la '
             'questione non è decisa. Le formule non hanno una tabella (OP-51).')
    sost(doc, 'apre campi, allegati e formule dell’UC.', 'apre campi, allegati e soggetti dell’UC.')
    sost(doc, 'Configurazione — Campi, allegati e formule per UC',
         'Configurazione — Campi, allegati e soggetti per UC')
    sost(doc, 'Precompila dal foglio (campi, allegati e formule insieme), esamina e conferma riga '
              'per riga,',
         'Precompila dal foglio (campi, allegati e soggetti insieme), esamina e conferma,')
    riscrivi(doc, 'Wireframe — Configurazione (Campi, allegati e formule per UC)',
             'Wireframe — Configurazione (Campi, allegati e soggetti per UC): tre schede per un '
             'solo UC, con l’alias SIPO di ciascun campo e il rimando alla riconciliazione dei '
             'valori. Le formule non hanno una tabella negli script (OP-51).')


def open_point(doc):
    sost(doc, 'nel secondo caso l’intervento precede la configurazione delle regole, perché senza '
              'Modello non esiste l’ambito a cui associarle.',
         'nel secondo caso l’intervento precede la configurazione in ANSC_CFG_UC, perché senza '
         'tipo atto non esiste la riga a cui associare l’UC.')
    sost(doc, 'la configurazione delle regole non può essere popolata finché la fonte non è '
              'coerente.',
         'le righe di ANSC_CFG_UC non possono essere popolate finché la fonte non è coerente.')
    sost(doc, 'Per il Modello 30 le regole coprono tre delle quattro combinazioni',
         'Per il Modello 30 le condizioni della ricognizione coprono tre delle quattro combinazioni')
    sost(doc, 'È il controllo di copertura descritto al capitolo sulle regole.',
         'Con la logica di scelta espressa da un codice la copertura non è dimostrabile sulla '
         'configurazione: la si accerta con la simulazione su atti reali (PC-8).')
    t = [x for x in doc.tables if [c.text for c in x.rows[0].cells][:2] == ['#', 'Tema']
         and len(x.rows) > 100][0]
    for r in t.rows:
        k = r.cells[0].text.strip()
        if k == 'OP-35':
            D.riscrivi_cella(r.cells[2],
                'Lo standard [R5] prescrive un prefisso di ruolo su ogni colonna, ammettendo '
                'l’assenza solo per stati, fasi ed esiti espressi da un sostantivo. Negli script '
                'diverse colonne delle tabelle del componente non lo portano pur non rientrando '
                'nell’esenzione: OGGETTO_ANSC, CAMPO_ANSC, ALIAS_CAMPO_SIPO, '
                'OBBLIGATORIETA_EVENTO, OPERATIVO, ORDINAMENTO e VALORE_DEFAULT su ANSC_CFG_CAMPO; '
                'QUERY_UC su ANSC_CFG_TEMPLATE; LOGICA_DI_SCELTA su ANSC_CFG_UC; DESCRIZIONE su '
                'ANSC_CFG_VERSIONE; RICHIESTA, RISPOSTA, OPERATORE e DURATA_MS su ANSC_LOG_AUDIT; '
                'NUMERO_ATTO e ULTIMO_ERRORE su ANSC_STATO_ATTO; SCHEMA_SIPO, TABELLA_SIPO, '
                'CAMPO_SIPO, DECODIFICA, VALORE_SIPO, VALORE_ANSC, DESCRIZIONE_SIPO, '
                'DESCRIZIONE_ANSC e CONDIZIONE su ANSC_CFG_DOMINIO_SIPO e RICONCILIAZ_DIZIONARI. '
                'ANSC_SOGGETTO_IDENTIFICATIVI affianca nomi alla maniera di Side (cd_, ty_, fg_, '
                'nm_, nr_) a nomi senza prefisso (NOME, COGNOME, SESSO, CODICE_FISCALE). Le tabelle '
                'ereditate da Side conservano per scelta la propria convenzione. La normalizzazione '
                'va decisa e applicata in un solo intervento, prima che lo schema entri in '
                'esercizio. Si noti che la Tavola 9 dello standard, esaminando questo stesso '
                'schema, aveva giudicato conforme il trattamento delle colonne: la questione è '
                'quindi di grado e va chiusa con chi governa lo standard.')
        elif k == 'OP-65':
            D.riscrivi_cella(r.cells[2],
                'Negli script nessuna tabella di configurazione porta il contrassegno di origine: '
                'ANSC_CFG_CAMPO l’ha perso, ANSC_CFG_UC non l’ha mai avuto, ALLEGATI_USECASE e '
                'SOGGETTI_USECASE non hanno la colonna, e sezioni e formule non hanno più una '
                'tabella. È il dato su cui poggia la regola per cui la reimportazione riscrive '
                'soltanto le righe non ancora esaminate: senza, la regola non è applicabile. Va '
                'deciso se ripristinarlo o se governare la reimportazione in altro modo.')
    sost(doc, 'L’asimmetria con sezioni, allegati e formule resta, e con essa la domanda',
         'Negli script nessuna tabella di configurazione porta la colonna: resta la domanda')
    sost(doc, 'Resta da decidere se la presenza di un soggetto la governi ty_presenza o la logica '
              'della sezione in ANSC_CFG_SEZIONE.',
         'La presenza di un soggetto la governa ty_presenza: ANSC_CFG_SEZIONE non esiste più e la '
         'configurazione dei campi non registra la sezione.')
    FATTI.append('OP-35 e OP-65 riscritti')


def main():
    doc = docx.Document(SRC)
    figure(doc)
    versionamento(doc)
    configurazione(doc)
    impatti(doc)
    back_office(doc)
    open_point(doc)
    for f in D.frontespizio(doc, '3.66', 'ANALISI_Integrazione-ANSC_v3.66', DATA) or []:
        print('  ', f)
    for s in doc.sections:
        for parte in (s.header, s.footer):
            for t in parte.tables:
                for r in t.rows:
                    for c in r.cells:
                        if c.text.strip() == 'Versione 3.65':
                            D.riscrivi_cella(c, 'Versione 3.66')
    D.storia(doc, DATA, '3.66',
             'Il flusso operativo · Costruzione del payload · Gestione dei dizionari ANSC · Impatti '
             'sul FE e sul Database · Il versionamento della configurazione · Decisioni · Sicurezza '
             '· Open Point · Back-office',
             'Verifica delle tabelle citate nel documento contro gli script della base dati [R25]. '
             'Le tabelle descrittive coincidono; le incongruenze erano in figure e prosa. Rifatte '
             'in PowerPoint le due figure del versionamento, ferme al modello della v3.2 '
             '(ANSC_ANA_UC, dizionari ANSC_DIZ_*, regole, baseline sull’atto); rigenerate le figure '
             'del flusso operativo e della catena della configurazione (TXT_EVENTO, '
             'ANSC_CFG_FORMULA, ANSC_TEMPLATE, schema) e il wireframe dei campi per UC. Riallineati '
             'il filtro sulla baseline, la tracciabilità dell’atto (limite della riattivazione), il '
             'ciclo di recepimento, PC-8, gli impatti sul database e OP-32, 33, 34, 35, 65 e 69.')
    doc.save(OUT)
    for f in FATTI:
        print('  ', f)
    print('salvato', OUT, D.riepilogo(OUT))


if __name__ == '__main__':
    main()
