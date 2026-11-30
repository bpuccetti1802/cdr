# -*- coding: utf-8 -*-
"""v0.6 del processo di numerazione comunale, dal FILE REALE della v0.5 (27/11/2026).

Fonte nuova: «Sorgenti Documentali/SERVIZI numeratore.md», la descrizione dei servizi che gli
sviluppatori hanno realizzato. Che cosa cambia rispetto alla v0.5:
  - il servizio si chiama be-ansc-numerazione-comunale; contesto /numerazione-comunale,
    gruppi /api/v1/numeratore e /api/v1/numerazione;
  - le operazioni sono sette: lo stacco diretto (POST /numeratore, usato dalla validazione,
    non registra nulla) e sei della prenotazione (richiesta, ricerca, riepilogo, utilizza,
    scarta, ritorna-disponibile);
  - PUT /utilizza porta l'identificativo nazionale (obbligatorio); Scartato non è finale;
    GET /riepilogo dà le serie dell'anno precedente e del corrente con i buchi;
  - la riga dell'anno NON si crea alla prima richiesta (404): si crea a mano;
  - PUT restituiscono 200 senza corpo; ricerca con page/size/sortBy/sortDirection;
  - tabelle come negli script di collaudo: MATR_USR, PG_ATTO, DT_INSERIMENTO/DT_AGGIORNAMENTO.

    /Library/Developer/CommandLineTools/usr/bin/python3 strumenti/proc_num_v0_6.py
"""
import os
import sys

import docx
from docx.text.paragraph import Paragraph

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import docx_comune as D               # noqa: E402
import numerazione_servizi as NS      # noqa: E402

BASE = os.path.dirname(QUI)
SRC = os.path.join(BASE, 'PROCESSO_Numerazione-Comunale_SIPO-ANSC_v0.5.docx')
OUT = os.path.join(BASE, 'PROCESSO_Numerazione-Comunale_SIPO-ANSC_v0.6.docx')
IMG = os.path.join(QUI, 'img')
OP = 'OP-79 dell’analisi'
OP6 = 'OP-106 dell’analisi'
SERV = NS.SERVIZIO


def _paragrafi(doc):
    yield from doc.paragraphs
    for t in doc.tables:
        if 'sintesi dei cambiamenti' in t.rows[0].cells[-1].text.lower():
            continue                     # la Storia cita per mestiere i nomi superati
        for r in t.rows:
            for c in r.cells:
                yield from c.paragraphs


def par(doc, inizio):
    trovati = [p for p in doc.paragraphs if p.text.strip().startswith(inizio)]
    if len(trovati) != 1:
        raise SystemExit(f'«{inizio[:60]}»: attesi 1 paragrafo, trovati {len(trovati)}')
    return trovati[0]


def riscrivi(p, testo, testa=None):
    """Riscrive un paragrafo; con `testa` il primo run è in grassetto (voce con lead-in)."""
    assert not D.ha_commenti(p._p)
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    if testa:
        p.add_run(testa).bold = True
    p.add_run(testo)


def dopo(p, testo, testa=None):
    """Nuovo paragrafo dopo p, con lo stesso stile e la stessa numerazione."""
    np = D.riga_dopo(None, p, 'x')
    riscrivi(np, testo, testa)
    return np


def tabella(doc, *intest):
    return D.trova_tabella(doc, *intest)


def riga(t, inizio):
    trovate = [r for r in t.rows if r.cells[0].text.strip().startswith(inizio)]
    if len(trovate) != 1:
        raise SystemExit(f'riga «{inizio}»: trovate {len(trovate)}')
    return trovate[0]


def sost_ovunque(doc, vecchio, nuovo):
    n = 0
    for p in _paragrafi(doc):
        if vecchio in p.text:
            for r in p.runs:
                if vecchio in r.text:
                    r.text = r.text.replace(vecchio, nuovo)
                    break
            else:
                D.testo_di(p, p.text.replace(vecchio, nuovo))
            n += 1
    return n


# ───────────────────────────────────────────────────────────── testa del documento
def testa(doc):
    for f in D.frontespizio(doc, '0.6', 'PROCESSO_Numerazione-Comunale_SIPO-ANSC_v0.6',
                            '27/11/2026') or []:
        print('  ', f)
    r = tabella(doc, '#', 'Documento', 'Che cosa se ne prende')
    D.riscrivi_cella(riga(r, '[R2]').cells[1],
                     'ANALISI_Integrazione-ANSC_v3.65.docx, «La numerazione comunale» e Open Point')
    D.riscrivi_cella(riga(r, '[R2]').cells[2],
                     'La serie per anno, le garanzie, le strutture ereditate, i percorsi, il '
                     'servizio della numerazione e lo stacco passo per passo; OP-79, le '
                     'operazioni che mancano al servizio, e OP-106, i numeri dello stacco '
                     'diretto che non si registrano.')
    D.riscrivi_cella(riga(r, '[R4]').cells[2],
                     'Il contratto progettato del servizio della numerazione, con quattro '
                     'operazioni e percorsi diversi da quelli realizzati [R6]: va riallineato '
                     '(NC-10).')
    D.clona_riga(r, ('[R6]', 'Sorgenti Documentali/SERVIZI numeratore.md',
                     'I servizi realizzati di be-ansc-numerazione-comunale: percorsi, '
                     'parametri, risposte, errori, stati, sicurezza e configurazione. È la fonte '
                     'del capitolo del servizio.'))
    D.clona_riga(r, ('[R7]', 'Sorgenti Documentali/DDL Roma/COLLAUDO - DDL e DML (script '
                     'DDL_NUMERATORE_COMUNALE, DDL_PRENOTAZIONE_ATTI, DDL_DATI_ATTO_ESTERNO)',
                     'La struttura delle tre tabelle, nello schema MATR_USR.'))

    g = tabella(doc, 'Termine', 'Significato')
    D.riscrivi_cella(riga(g, 'Serie').cells[1],
                     'I numeri di un anno: la riga dell’anno in NUMERATORE_COMUNALE, il cui '
                     'PG_ATTO è l’ultimo numero staccato.')
    D.riscrivi_cella(riga(g, 'Stacco').cells[1],
                     'Il prelievo di uno o più numeri dalla serie. Con la prenotazione i numeri '
                     'si registrano come Disponibili insieme alla richiesta che li ha prodotti; '
                     'con lo stacco diretto si restituiscono soltanto.')
    D.riscrivi_cella(riga(g, 'Buco').cells[1],
                     'Un numero non superiore all’ultimo staccato che non ha una riga in '
                     'DATI_ATTO_ESTERNO. La prenotazione non ne produce; li lasciano lo stacco '
                     'diretto, i cui numeri non si registrano, e una registrazione a posteriori '
                     'che scavalca la serie.')
    rr = riga(g, 'be-numeratore-comunale')
    D.riscrivi_cella(rr.cells[0], SERV)
    D.riscrivi_cella(rr.cells[1], 'Il servizio della numerazione: l’unico componente che '
                     'stacca numeri. Non parla con ANSC. Percorso di contesto '
                     '/numerazione-comunale.')
    D.clona_riga(g, ('Stacco diretto', 'Lo stacco di POST /numeratore: restituisce i numeri '
                     'senza registrarli. Lo usa la validazione di un evento.'))
    D.clona_riga(g, ('Prenotazione', 'Lo stacco di POST /richiesta: registra la richiesta e i '
                     'numeri, che poi si usano o si scartano.'))

    a = tabella(doc, 'Nome', 'Descrizione')
    D.riscrivi_cella(riga(a, 'Amministratore').cells[1],
                     'Consulta i numeri staccati e la situazione delle serie dell’anno '
                     'precedente e del corrente (GET /riepilogo). La riga di un anno nuovo non '
                     'ha un’operazione che la crei: oggi si crea a mano (' + OP + ').')
    D.riscrivi_cella(riga(a, 'Concentratore').cells[1],
                     'Stacca il numero di un atto formato in SIPO all’anteprima con lo stacco '
                     'diretto (POST /numeratore) e lo conserva sull’atto '
                     '(ANSC_STATO_ATTO.NUMERO_ATTO). Il numero non si registra in '
                     'DATI_ATTO_ESTERNO e non ha quindi stati (' + OP6 + '). Nel codice lo '
                     'stacco lo chiamano i moduli ansc-costruzione-modello e ansc-soggetto. '
                     'Agisce con il token dell’operatore.')
    rs = riga(a, 'Servizio della numerazione')
    D.riscrivi_cella(rs.cells[0], f'Servizio della numerazione ({SERV})')
    D.riscrivi_cella(rs.cells[1], 'Governa la serie: stacchi serializzati e cambi di stato. '
                     'Sette operazioni: lo stacco diretto e le sei della prenotazione (POST '
                     '/richiesta, GET /ricerca, GET /riepilogo, PUT /utilizza, PUT /scarta, PUT '
                     '/ritorna-disponibile).')


# ───────────────────────────────────────────────────────────── scenari e percorsi
def scenari(doc):
    riscrivi(par(doc, 'Segno il numero come Utilizzato (PUT /utilizza)'),
             'Segno il numero come Utilizzato (PUT /utilizza), indicando l’identificativo '
             'nazionale che ANSC ha assegnato: lo stato passa da 1 Disponibile a 2 Utilizzato.')
    p = par(doc, 'Segno il numero come Scartato (PUT /scarta)')
    riscrivi(p, 'Segno il numero come Scartato (PUT /scarta), dopo una conferma: lo stato passa '
             'da 1 Disponibile a 3 Scartato.')
    dopo(p, 'Se l’ho scartato per errore, lo riporto a Disponibile (PUT /ritorna-disponibile): '
         'il numero perde il legame con l’atto di SIPO.')
    riscrivi(par(doc, 'Il numero, già Utilizzato, si lega'),
             'Il numero, già Utilizzato, si lega all’atto di SIPO e passa a 4 Evento acquisito, '
             'che è finale. È ciò che Side annuncia come «futuro allineamento». Nessuna '
             'operazione del servizio imposta lo stato 4: lo scenario attende un’operazione '
             '(' + OP + ').')
    riscrivi(par(doc, 'Leggo i numeri in tabella (GET /ricerca).'),
             'Leggo i numeri in tabella (GET /ricerca) e, in testa, la situazione delle serie '
             'dell’anno precedente e del corrente (GET /riepilogo).')
    riscrivi(par(doc, 'Sui numeri Disponibili posso cambiare lo stato.'),
             'Sui numeri Disponibili posso cambiare lo stato; un numero Scartato può tornare '
             'Disponibile.')

    riscrivi(par(doc, 'All’anteprima il concentratore stacca un numero'),
             'All’anteprima il concentratore stacca un numero con lo stacco diretto (POST '
             '/numeratore) e lo conserva sull’atto, in ANSC_STATO_ATTO.NUMERO_ATTO, senza che '
             'l’ufficiale apra il back-office.')
    riscrivi(par(doc, 'Se la validazione R009 riesce'),
             'Se la validazione R009 riesce, il numero entra nell’identificativo nazionale ed è '
             'registrato sull’atto. Lo stacco diretto non lo ha registrato nella serie: nessuna '
             'operazione lo segna come Utilizzato (' + OP6 + ').')
    riscrivi(par(doc, 'Se la validazione è respinta'),
             'Se la validazione è respinta, il numero resta all’atto e si riusa al tentativo '
             'successivo: il riuso lo garantisce il concentratore, che legge il numero dall’atto '
             'e non ne chiede un altro.')
    riscrivi(par(doc, 'Se l’atto è abbandonato prima del deposito'),
             'Se l’atto è abbandonato prima del deposito, il numero resta consumato senza '
             'traccia nella serie: lo stacco diretto non ha uno scarto.')
    riscrivi(par(doc, 'Le righe sono visibili nella pagina di ricerca'),
             'I numeri di questo scenario non compaiono nella pagina di ricerca, e il riepilogo '
             'li conta fra i buchi della serie (' + OP6 + ').')

    t = tabella(doc, 'Percorso', 'Chi chiama', 'Operazioni [R4]')
    D.riscrivi_cella(t.rows[0].cells[2], 'Operazioni [R6]')
    D.riscrivi_cella(riga(t, 'Atto formato in SIPO').cells[2],
                     'POST /numeratore all’anteprima, con il numero conservato sull’atto. Il '
                     'numero non si registra e non cambia stato: nessuna operazione lo segna come '
                     'Utilizzato o Scartato (' + OP6 + ').')
    D.riscrivi_cella(riga(t, 'Atto formato sulla web app').cells[2],
                     'POST /richiesta; PUT /utilizza con l’identificativo nazionale, oppure PUT '
                     '/scarta; PUT /ritorna-disponibile per annullare uno scarto. Lo stato 4 '
                     'Evento acquisito all’aggancio non ha un’operazione (' + OP + ').')
    D.riscrivi_cella(riga(t, 'Governo delle serie').cells[2],
                     'GET /ricerca e GET /riepilogo, che dà la situazione delle serie dell’anno '
                     'precedente e del corrente con i buchi. La riga di un anno nuovo non ha '
                     'un’operazione che la crei e si crea a mano (' + OP + ').')


# ───────────────────────────────────────────────────────────── pagine
def pagine(doc):
    p = par(doc, 'Spunta — Segna come utilizzato.')
    riscrivi(p, 'Solo su un numero Disponibile. Apre una finestra che chiede l’identificativo '
             'nazionale, obbligatorio, e l’atto di SIPO, facoltativo; chiama PUT /utilizza. Il '
             'servizio non controlla lo stato di partenza: il vincolo lo pone la pagina.',
             'Spunta — Segna come utilizzato. ')
    p = par(doc, 'Croce — Segna come scartato.')
    riscrivi(p, 'Solo su un numero Disponibile, dopo una conferma; chiama PUT /scarta. Lo '
             'scarto si annulla dalla pagina di ricerca.', 'Croce — Segna come scartato. ')
    D.sostituisci_immagine(doc, 'Numerazione comunale — richiesta.',
                           os.path.join(IMG, 'pr6_num_richiesta.png'))
    D.sostituisci_immagine(doc, 'La finestra «Segna come utilizzato».',
                           os.path.join(IMG, 'pr6_num_utilizzato.png'))
    D.sostituisci_immagine(doc, 'Numerazione comunale — ricerca e consultazione.',
                           os.path.join(IMG, 'pr6_num_ricerca.png'))

    riscrivi(par(doc, 'Quando l’operatore apre la pagina, le date sono quella del giorno'),
             'Quando l’operatore apre la pagina, le date sono quella del giorno e l’operatore è '
             'quello collegato; solo le due date sono obbligatorie, come in Side. Al posto del '
             'registro ci sono lo stato, il numero e l’atto di SIPO. I filtri sono quelli di GET '
             '/ricerca, che pagina i risultati e li ordina secondo la colonna scelta. In testa, '
             'la tabella delle serie dell’anno precedente e del corrente — prossimo numero, '
             'numeri per stato e buchi — è quella di GET /riepilogo. I numeri degli atti formati '
             'in SIPO non compaiono, perché lo stacco diretto non li registra (' + OP6 + ').')
    t = tabella(doc, 'Elemento', 'Che cosa fa', 'Operazione [R4]')
    D.riscrivi_cella(t.rows[0].cells[2], 'Operazione [R6]')
    D.riscrivi_cella(riga(t, 'CERCA').cells[1],
                     'I numeri secondo i filtri, paginati; prima la richiesta più recente, poi il '
                     'numero, oppure secondo la colonna scelta.')
    D.clona_riga(t, ('Freccia', 'Su un numero Scartato: lo riporta Disponibile e toglie il '
                     'legame con l’atto di SIPO.', 'PUT /ritorna-disponibile'))
    D.clona_riga(t, ('Le serie', 'L’anno precedente e il corrente: prossimo numero, numeri per '
                     'stato, buchi.', 'GET /riepilogo'))
    # «Le serie» va in testa, come nella pagina
    tr = t.rows[-1]._tr
    t.rows[1]._tr.addprevious(tr)


# ───────────────────────────────────────────────────────────── tabelle
DDL = {
    'NUMERATORE_COMUNALE': [
        'CREATE TABLE MATR_USR.NUMERATORE_COMUNALE (',
        '  ID_ANNO_DOCUMENTO  NUMBER        NOT NULL PRIMARY KEY,',
        '  PG_ATTO            NUMBER(6,0)   NOT NULL,',
        '  DT_INSERIMENTO     TIMESTAMP(6),',
        '  DT_AGGIORNAMENTO   TIMESTAMP(6)',
        ');',
        'INSERT INTO MATR_USR.NUMERATORE_COMUNALE',
        '  (ID_ANNO_DOCUMENTO, PG_ATTO, DT_INSERIMENTO, DT_AGGIORNAMENTO)',
        '  VALUES (2026, 0, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);'],
    'PRENOTAZIONE_ATTI': [
        'CREATE TABLE MATR_USR.PRENOTAZIONE_ATTI (',
        '  -- colonna IDENTITY: lo script la riporta come DEFAULT sulla sequence di sistema',
        '  ID_PRENOTAZIONE_ATTI      NUMBER DEFAULT "MATR_USR"."ISEQ$$_518738".NEXTVAL NOT NULL,',
        '  NR_ANNO_ATTO              NUMBER(4,0)   NOT NULL,',
        '  NR_ID_ANSC_DA_PRENOTARE   NUMBER(3,0)   NOT NULL,',
        '  CD_OPERATORE_PRENOTAZIONE VARCHAR2(40)  NOT NULL,',
        '  TS_PRENOTAZIONE           TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL,',
        '  CONSTRAINT PRENOTAZIONE_ATTI_PK PRIMARY KEY (ID_PRENOTAZIONE_ATTI),',
        '  CONSTRAINT PRENOTAZIONE_ATTI_QTA_CK CHECK (NR_ID_ANSC_DA_PRENOTARE >= 1),',
        '  CONSTRAINT PRENOTAZIONE_ATTI_ANNO_CK CHECK (NR_ANNO_ATTO BETWEEN 2023 AND 9999)',
        ');',
        'CREATE INDEX IX_PRENOTAZIONE_ATTI_SERIE',
        '  ON MATR_USR.PRENOTAZIONE_ATTI (NR_ANNO_ATTO, TS_PRENOTAZIONE);'],
    'DATI_ATTO_ESTERNO': [
        'CREATE TABLE MATR_USR.DATI_ATTO_ESTERNO (',
        '  ID_PRENOTAZIONE_ATTI      NUMBER        NOT NULL,',
        '  NR_ATTO_COMUNALE          NUMBER(6,0)   NOT NULL,',
        '  NR_ANNO_ATTO              NUMBER(4,0)   NOT NULL,',
        '  CD_STATO_NUMERO_PRENOTATO CHAR(1) DEFAULT \'1\' NOT NULL,',
        '  ID_ANSC_COLLEGATO         VARCHAR2(50),',
        '  ID_ATTO_SIPO              NUMBER,',
        '  TS_ALLINEAMENTO_ANSC_SIDE TIMESTAMP,',
        '  CD_OPERATORE_ALLINEAMENTO VARCHAR2(40),',
        '  CONSTRAINT DATI_ATTO_ESTERNO_PK PRIMARY KEY (ID_PRENOTAZIONE_ATTI, NR_ATTO_COMUNALE),',
        '  CONSTRAINT DATI_ATTO_ESTERNO_SERIE_UK UNIQUE (NR_ANNO_ATTO, NR_ATTO_COMUNALE),',
        '  CONSTRAINT DATI_ATTO_ESTERNO_STATO_CK',
        '    CHECK (CD_STATO_NUMERO_PRENOTATO IN (\'1\',\'2\',\'3\',\'4\'))',
        ');',
        'CREATE INDEX IX_DATI_ATTO_ESTERNO_ATTO ON MATR_USR.DATI_ATTO_ESTERNO (ID_ATTO_SIPO);',
        'ALTER TABLE MATR_USR.DATI_ATTO_ESTERNO ADD CONSTRAINT DATI_ATTO_ESTERNO_PREN_FK',
        '  FOREIGN KEY (ID_PRENOTAZIONE_ATTI)',
        '  REFERENCES MATR_USR.PRENOTAZIONE_ATTI (ID_PRENOTAZIONE_ATTI);'],
}


def tabelle(doc):
    riscrivi(par(doc, 'Side chiede un gestore del numeratore'),
             'Side chiede un gestore del numeratore dell’id di richiesta e due tabelle. A Roma il '
             'numeratore è la colonna PG_ATTO della tabella NUMERATORE_COMUNALE, le tabelle '
             'PRENOTAZIONE_ATTI e DATI_ATTO_ESTERNO conservano, per velocizzare lo sviluppo, i '
             'nomi già usati in Side. Le tre tabelle stanno nello schema MATR_USR [R7].')
    t = tabella(doc, 'Campo', 'Tipo', 'Descrizione', 'Alimentazione')    # PRENOTAZIONE_ATTI
    D.riscrivi_cella(riga(t, 'cd_operatore_prenotazione').cells[3],
                     'Utenza collegata; oggi sempre «admin» (NC-6)')
    t = [x for x in doc.tables if len(x.rows) > 1 and x.rows[1].cells[0].text.strip() == 'id_prenotazione_atti'
         and any(r.cells[0].text.strip() == 'nr_atto_comunale' for r in x.rows)][0]
    D.riscrivi_cella(riga(t, 'nr_atto_comunale').cells[3],
                     'Da NUMERATORE_COMUNALE (PG_ATTO + 1)')
    D.riscrivi_cella(riga(t, 'cd_stato_numero_prenotato').cells[3],
                     'Alla creazione 1; PUT /utilizza, PUT /scarta, PUT /ritorna-disponibile')
    D.riscrivi_cella(riga(t, 'id_ansc_collegato').cells[3], 'PUT /utilizza, obbligatorio')
    D.riscrivi_cella(riga(t, 'id_atto_sipo').cells[3],
                     'PUT /utilizza; PUT /scarta, se indicato; lo toglie PUT /ritorna-disponibile')
    t = [x for x in doc.tables if len(x.rows) > 1 and x.rows[1].cells[0].text.strip() == 'id_anno_documento'][0]
    r = riga(t, 'id_anno_documento')
    D.riscrivi_cella(r.cells[1], 'NUMBER (PK)')
    D.riscrivi_cella(r.cells[3], 'A mano: il servizio non crea la riga e, se manca, risponde '
                     '404 (' + OP + ')')
    r = riga(t, 'num_atto')
    D.riscrivi_cella(r.cells[0], 'pg_atto')
    D.riscrivi_cella(r.cells[1], 'NUMBER(6,0)')
    D.riscrivi_cella(r.cells[2], 'L’ultimo numero staccato nell’anno; zero alla creazione')
    D.riscrivi_cella(r.cells[3], 'Lo stacco, diretto o con prenotazione')
    D.riscrivi_cella(riga(t, 'ts_inserimento').cells[0], 'dt_inserimento')
    r = riga(t, 'ts_aggiornamento')
    D.riscrivi_cella(r.cells[0], 'dt_aggiornamento')

    # capitolo delle DDL: si riscrive sugli script di collaudo
    lista = [('p', 'Le strutture sono quelle degli script della base dati di collaudo [R7], '
                   'nello schema MATR_USR. I vincoli di non nullità sono scritti in linea al '
                   'posto dei nomi che il database genera.')]
    for nome, righe in DDL.items():
        lista.append(('h', 1, nome))
        if nome == 'DATI_ATTO_ESTERNO':
            lista.append(('p', 'Questa tabella registra le informazioni relative agli atti '
                               'predisposti all’esterno di SIPO.'))
        lista.append(('mono', righe))
    NS.svuota_e_scrivi(doc, 'Le tabelle della Numerazione Comunale', 1,
                       'Le tabelle della Numerazione Comunale', lista,
                       tabella(doc, 'Termine', 'Significato'))


# ───────────────────────────────────────────────────────────── servizio, Side, punti aperti
def servizio(doc):
    modello = tabella(doc, 'Elemento', 'Valore')
    NS.svuota_e_scrivi(doc, 'Il servizio be-numeratore-comunale', 1,
                       f'Il servizio {SERV}', NS.blocchi('R6'), modello)


def side(doc):
    t = tabella(doc, 'Elemento', 'In Side', 'A Roma', 'Perché')
    r = riga(t, 'Quali numeri passano di qui')
    D.riscrivi_cella(r.cells[2], 'Nel disegno tutti, anche quelli degli atti formati in SIPO. '
                     'Il servizio registra però i soli numeri della prenotazione: quelli degli '
                     'atti formati in SIPO li stacca con lo stacco diretto, che non li registra '
                     '(' + OP6 + ').')
    D.riscrivi_cella(r.cells[3], 'Una serie verificabile in un luogo solo, con i buchi '
                     'spiegabili: il servizio non la realizza ancora per il percorso ordinario.')
    r = riga(t, 'Segna come utilizzato')
    D.riscrivi_cella(r.cells[2], 'Lega il numero all’identificativo nazionale, obbligatorio, e '
                     'all’atto di SIPO, se indicato. Uno scarto si annulla con PUT '
                     '/ritorna-disponibile; Evento acquisito è finale.')
    r = riga(t, 'Buchi della serie')
    D.riscrivi_cella(r.cells[2], 'La prenotazione non ne produce; li lasciano lo stacco diretto '
                     'e una registrazione a posteriori che scavalca la serie. GET /riepilogo li '
                     'conta per l’anno precedente e il corrente.')
    D.riscrivi_cella(r.cells[3], 'Una transazione fallita annulla anche l’avanzamento del '
                     'numeratore; i numeri dello stacco diretto, che non si registrano, '
                     'risultano buchi (' + OP6 + ').')

    riscrivi(par(doc, 'A Roma i pezzi ci sono già, e cambia il modo.'),
             'A Roma i pezzi ci sono già, e cambia il modo. L’identificativo nazionale si '
             'registra sul numero con PUT /utilizza; lo stato Evento acquisito attende '
             'un’operazione del servizio (' + OP + '); il modello evento intero sta su '
             'ANSC_PAYLOAD.TXT_PAYLOAD; la lettura dell’atto in ANSC è R005. Il batch non si '
             'adotta: la riconciliazione con ANSC si fa su richiesta, non a calendario, come '
             'stabilito nell’analisi [R2].')

    t = tabella(doc, '#', 'Questione', 'Rimando')
    D.riscrivi_cella(riga(t, 'NC-4').cells[1],
                     'L’utenza con cui il servizio della numerazione accede a '
                     'NUMERATORE_COMUNALE, PRENOTAZIONE_ATTI e DATI_ATTO_ESTERNO: il servizio la '
                     'riceve dalla variabile DB_USERNAME, il nome non è dichiarato.')
    D.riscrivi_cella(riga(t, 'NC-6').cells[1],
                     'Chi può cambiare lo stato di un numero staccato da un altro operatore: il '
                     'servizio autentica con il token ma non dichiara ruoli, e registra '
                     'l’autore della richiesta sempre come «admin».')
    D.riscrivi_cella(riga(t, 'NC-9').cells[1],
                     'Le operazioni che le sette del servizio non coprono: registrazione a '
                     'posteriori, stato 4 Evento acquisito, creazione della riga dell’anno, '
                     'controllo dello stato di partenza in PUT /utilizza e PUT /scarta, operatore '
                     'reale della richiesta.')
    D.clona_riga(t, ('NC-10', 'Il contratto ansc-numerazione-v1.yaml e la specifica delle API '
                     '[R4] descrivono quattro operazioni con percorsi che il servizio non usa: '
                     'vanno riallineati alle sette operazioni realizzate [R6].', 'OP-79'))
    D.clona_riga(t, ('NC-11', 'I numeri degli atti formati in SIPO si staccano con lo stacco '
                     'diretto e non si registrano: non hanno stato, non si vedono nella ricerca e '
                     'il riepilogo li conta fra i buchi. Va deciso se registrarli o ricostruire la '
                     'serie dagli atti.', 'OP-106'))
    D.clona_riga(t, ('NC-12', 'La riga dell’anno si crea a mano: se manca, dal 1° gennaio ogni '
                     'stacco risponde 404 e nessun atto si valida. Serve un’operazione, o un '
                     'processo pianificato, che la crei prima della fine dell’anno, e chi ne '
                     'risponde.', 'OP-79'))


def main():
    doc = docx.Document(SRC)
    testa(doc)
    scenari(doc)
    pagine(doc)
    tabelle(doc)
    servizio(doc)
    side(doc)
    n = sost_ovunque(doc, 'be-numeratore-comunale', SERV)
    print('   residui del nome vecchio sostituiti:', n)
    D.storia(doc, '27/11/2026', '0.6',
             'Riferimenti · Glossario · Attori · Scenari · Percorsi · Le due pagine · Tabelle · '
             f'Il servizio {SERV} · Che cosa cambia rispetto a Side · Punti aperti',
             'Allineato ai servizi realizzati dagli sviluppatori [R6]. Il servizio si chiama '
             f'{SERV} e le operazioni sono sette: lo stacco diretto, usato dalla validazione e '
             'senza registrazione, e le sei della prenotazione, con il riepilogo delle serie e il '
             'ritorno a Disponibile di un numero scartato. L’identificativo nazionale si registra '
             'con PUT /utilizza; la riga dell’anno si crea a mano. Scenario dell’atto formato in '
             'SIPO, pagine e schermate riallineati; tabelle come negli script di collaudo, in '
             'MATR_USR [R7]. NC-10, NC-11, NC-12.')
    doc.save(OUT)
    print('salvato', OUT, D.riepilogo(OUT))


if __name__ == '__main__':
    main()
