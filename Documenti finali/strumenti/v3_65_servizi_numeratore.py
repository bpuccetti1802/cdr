# -*- coding: utf-8 -*-
"""v3.65 dell'analisi, dal FILE REALE della v3.64 (27/11/2026).

Recepisce «Sorgenti Documentali/SERVIZI numeratore.md» [R26], la descrizione dei servizi
realizzati per la numerazione comunale:
  - il servizio è be-ansc-numerazione-comunale (non più be-numeratore-comunale);
  - sette operazioni sotto /numerazione-comunale: lo stacco diretto POST /api/v1/numeratore
    (usato dalla validazione, NON registra i numeri) e le sei della prenotazione;
  - PUT /utilizza porta l'idAnsc (obbligatorio); Scartato non è finale (ritorna-disponibile);
    GET /riepilogo legge le serie dell'anno precedente e del corrente con i buchi;
  - la riga dell'anno NON si crea alla prima richiesta: se manca lo stacco risponde 404;
  - PUT con 200 senza corpo; ricerca con page/size/sortBy/sortDirection, senza anno e richiesta.
Conseguenze: OP-79 riformulato, OP-106 nuovo (i numeri del percorso ordinario non passano da
DATI_ATTO_ESTERNO, contro quanto il capitolo assumeva).

    /Library/Developer/CommandLineTools/usr/bin/python3 strumenti/v3_65_servizi_numeratore.py
"""
import os
import sys

import docx

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import docx_comune as D               # noqa: E402
import numerazione_servizi as NS      # noqa: E402

BASE = os.path.dirname(QUI)
SRC = os.path.join(BASE, 'ANALISI_Integrazione-ANSC_v3.64.docx')
OUT = os.path.join(BASE, 'ANALISI_Integrazione-ANSC_v3.65.docx')
DATA = '27/11/2026'
SERV = NS.SERVIZIO
VECCHIO = 'be-numeratore-comunale'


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
    assert not D.ha_commenti(p._p), p.text[:60]
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    if testa:
        p.add_run(testa).bold = True
    p.add_run(testo)


def cella(doc, inizio, col, testo, *intest):
    t = D.trova_tabella(doc, *intest) if intest else None
    tabelle = [t] if t is not None else doc.tables
    trovate = [r for tb in tabelle for r in tb.rows if r.cells[0].text.strip().startswith(inizio)]
    if len(trovate) != 1:
        raise SystemExit(f'riga «{inizio}»: trovate {len(trovate)}')
    D.riscrivi_cella(trovate[0].cells[col], testo)
    return trovate[0]


def sost(doc, vecchio, nuovo, attese=1):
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
    if attese is not None and n != attese:
        raise SystemExit(f'«{vecchio[:60]}»: attese {attese}, trovate {n}')
    return n


def tab_op(doc):
    for t in doc.tables:
        if any(r.cells[0].text.strip() == 'OP-105' for r in t.rows):
            return t
    raise SystemExit('tabella degli open point non trovata')


# ───────────────────────────────────────────────────────────── riferimenti e componenti
def riferimenti(doc):
    cella(doc, 'R23', 2, 'Il processo della numerazione comunale ereditato da Side e adattato a '
          'Roma: attori, scenari, pagine di richiesta e di ricerca del back-office, servizio '
          f'{SERV}, punti aperti NC-nn.')
    cella(doc, 'R23', 1, 'PROCESSO_Numerazione-Comunale_SIPO-ANSC_v0.x.docx (versione '
          'corrente: v0.6)')
    t = D.trova_tabella(doc, 'R1') if False else None
    rif = [tb for tb in doc.tables if any(r.cells[0].text.strip() == 'R25' for r in tb.rows)][0]
    D.clona_riga(rif, ('R26', 'Sorgenti Documentali/SERVIZI numeratore.md — servizi esposti '
                       'dal modulo be-ansc-numerazione-comunale',
                       'La descrizione dei servizi della numerazione comunale scritta dagli '
                       'sviluppatori: percorsi, parametri, risposte, errori, stati del numero, '
                       'sicurezza e configurazione. Fa fede sulle operazioni del servizio.'))

    cella(doc, 'Servizio della numerazione', 0, f'Servizio della numerazione {SERV} (nuovo)')
    cella(doc, 'Servizio della numerazione', 1,
          'Stacca i numeri comunali dalla serie annuale, unica per tutti i registri, '
          'serializzando gli stacchi. Con la prenotazione ne registra la sorte (Disponibile, '
          'Utilizzato, Scartato, Evento acquisito) in PRENOTAZIONE_ATTI e DATI_ATTO_ESTERNO; con '
          'lo stacco diretto, usato dalla validazione, li restituisce soltanto (OP-106). Lo '
          'chiamano il concentratore, il back-office e le maschere SIPO. Non parla con ANSC e non '
          'detiene credenziali verso la piattaforma.')
    cella(doc, 'DATI_ATTO_ESTERNO', 2, 'Ereditata da Side. Stato Disponibile, Utilizzato, '
          'Scartato o Evento acquisito; identificativo nazionale e atto SIPO collegati. Vi '
          'passano i numeri staccati con la prenotazione; quelli dello stacco diretto, usato dal '
          'percorso ordinario, no (OP-106).', 'Oggetto', 'Ruolo', 'Note principali')


# ───────────────────────────────────────────────────────────── capitolo della numerazione
def capitolo(doc):
    riscrivi(par(doc, 'Nessun buco per una transazione fallita.'),
             'Con la prenotazione il numeratore avanza nella stessa transazione che registra i '
             'numeri: se la transazione fallisce, anche il numeratore torna al valore precedente, '
             'e nessun numero va perduto. Con lo stacco diretto il numero è consumato quando il '
             'servizio risponde: se il deposito poi fallisce, il chiamante lo conserva sull’atto e '
             'lo riusa; se l’atto è abbandonato, il numero resta un buco della serie (OP-106).',
             'Nessun buco per una transazione fallita, con la prenotazione. ')
    riscrivi(par(doc, 'La riga dell’anno si crea alla prima richiesta.'),
             'Il servizio non crea la riga alla prima richiesta: la creazione automatica è '
             'disattivata e, se la riga manca, ogni stacco dell’anno risponde 404. Gli script '
             'creano la riga del 2026 insieme alla tabella; per gli anni successivi manca '
             'un’operazione, e senza la riga dell’anno nuovo dal 1° gennaio nessun atto si valida '
             '(OP-79).', 'La riga dell’anno si crea a mano. ')
    t = D.tabella_colonne(doc, 'pg_atto')
    for r in t.rows:
        k = r.cells[0].text.strip()
        if k == 'id_anno_documento':
            D.riscrivi_cella(r.cells[2], 'L’anno della serie. La riga si crea a mano: il servizio '
                             'non la crea alla prima richiesta e, se manca, lo stacco risponde '
                             '404 (OP-79). Gli script creano la riga del 2026 insieme alla '
                             'tabella.')
        elif k == 'dt_aggiornamento':
            D.riscrivi_cella(r.cells[2], 'Ultimo stacco, diretto o con prenotazione, che ha fatto '
                             'avanzare il numeratore.')
    t = D.tabella_colonne(doc, 'cd_stato_numero_prenotato')
    for r in t.rows:
        k = r.cells[0].text.strip()
        if k == 'cd_stato_numero_prenotato':
            D.riscrivi_cella(r.cells[2], 'Dominio di Side (SIDe_17): 1 Disponibile, alla '
                             'creazione; 2 Utilizzato; 3 Scartato, che PUT /ritorna-disponibile '
                             'riporta a Disponibile; 4 Evento acquisito, quando l’atto formato '
                             'altrove è stato agganciato in SIPO.')
        elif k == 'id_ansc_collegato':
            D.riscrivi_cella(r.cells[2], 'L’identificativo nazionale dell’atto che ha usato il '
                             'numero. Lo scrive PUT /utilizza, che lo richiede.')
        elif k == 'id_atto_sipo':
            D.riscrivi_cella(r.cells[2], 'L’atto di SIPO. In Side la colonna si chiama id_evento '
                             'e punta alla tabella degli eventi, che SIPO non ha: è lo stesso '
                             'adattamento fatto per ALLEGATO. Lo scrivono PUT /utilizza e, se '
                             'indicato, PUT /scarta; PUT /ritorna-disponibile lo toglie.')

    riscrivi(par(doc, 'In Side DATI_ATTO_ESTERNO raccoglie i soli numeri'),
             'In Side DATI_ATTO_ESTERNO raccoglie i soli numeri chiesti per atti da redigere sulla '
             'web app, mentre gli atti formati nel gestionale prendono il numero da un numeratore '
             'interno. Il disegno di SIPO voleva che tutti i numeri passassero da qui, anche quelli '
             'del percorso ordinario, perché la serie fosse verificabile in un luogo solo e un '
             'buco spiegabile. Il servizio realizzato non lo fa: per il percorso ordinario stacca '
             'il numero con lo stacco diretto, che non registra nulla, e il numero resta soltanto '
             'sull’atto. È OP-106. Il nome della tabella resta quello di origine, benché non '
             'descriva più soltanto atti esterni.')

    t = D.trova_tabella(doc, 'Percorso', 'Quando si stacca', 'Che cosa accade al numero')
    for r in t.rows:
        if r.cells[0].text.strip() == 'Atto formato in SIPO':
            D.riscrivi_cella(r.cells[2], 'Conservato sull’atto (ANSC_STATO_ATTO.NUMERO_ATTO). '
                             'Deposito respinto → resta all’atto e si riusa al tentativo '
                             'successivo. Lo stacco diretto non registra il numero in '
                             'DATI_ATTO_ESTERNO: deposito riuscito e abbandono non vi lasciano '
                             'traccia, e un numero abbandonato è un buco della serie (OP-106).')
        elif r.cells[0].text.strip() == 'Atto formato sulla web app':
            D.riscrivi_cella(r.cells[2], r.cells[2].text.replace(
                'oppure 3 Scartato;', 'oppure 3 Scartato, che si può annullare;'))

    riscrivi(par(doc, 'Le operazioni sono quattro'),
             'Le operazioni sono sette, in due gruppi: lo stacco diretto (POST /numeratore), che '
             'preleva i numeri senza registrarli ed è quello che usa la validazione di un evento, '
             'e la numerazione con prenotazione (POST /richiesta, GET /ricerca, GET /riepilogo, '
             'PUT /utilizza, PUT /scarta, PUT /ritorna-disponibile), che li registra e ne governa '
             f'lo stato. Sono descritte nel paragrafo «Le API del servizio {SERV}» [R26] e '
             'inventariate nell’Appendice B. Il contratto ansc-numerazione-v1.yaml [R7] ne descrive '
             'quattro, con percorsi diversi, e va riallineato (OP-79). La tabella che segue dice '
             'quale operazione serve a ciascun percorso e che cosa le operazioni non coprono '
             'ancora (OP-79, OP-106).')
    t = D.trova_tabella(doc, 'Percorso', 'Chi chiama', 'Operazioni')
    nuovi = {
        'Atto formato in SIPO':
            'POST /numeratore per un numero, all’Anteprima e prima del deposito: il numero resta '
            'sull’atto (ANSC_STATO_ATTO.NUMERO_ATTO) e si riusa se il deposito è respinto. Lo '
            'stacco diretto non registra il numero: nessuna operazione lo segna come Utilizzato o '
            'Scartato, e la serie non sa a quale atto sia andato (OP-106).',
        'Atto formato sulla web app':
            'POST /richiesta; poi PUT /utilizza con l’identificativo nazionale al ritorno '
            'dell’atto, oppure PUT /scarta; PUT /ritorna-disponibile annulla uno scarto. La '
            'destinazione del numero alla web app, la scadenza dopo un numero di giorni e il '
            'passaggio a Evento acquisito non hanno un’operazione (OP-79).',
        'Parto plurimo':
            'POST /richiesta con numeroElementi pari ai nati, poi la prenotazione R009; ciascun '
            'numero segue la sorte del proprio atto, e quello di un gemello chiuso si scarta '
            '[R18]. Lo stacco diretto, con quantita pari ai nati, darebbe numeri consecutivi ma '
            'non registrati: quale dei due usi la divisione della pratica non è dichiarato '
            '(OP-106).',
        'Governo delle serie':
            'GET /ricerca, per stato, atto, numero, intervallo di date e operatore, con '
            'l’ordinamento a scelta; GET /riepilogo, per la situazione dell’anno precedente e del '
            'corrente con i buchi. La riga dell’anno nuovo non ha un’operazione che la crei e si '
            'crea a mano (OP-79).',
    }
    for r in t.rows:
        k = r.cells[0].text.strip()
        if k in nuovi:
            D.riscrivi_cella(r.cells[2], nuovi.pop(k))
    assert not nuovi, nuovi

    riscrivi(par(doc, 'Lo stacco è la sola operazione del servizio'),
             'Lo stacco è il solo modo in cui il servizio fa avanzare il numeratore, ed è quello '
             'da cui dipendono le due garanzie: numeri consecutivi per una stessa richiesta e '
             'nessun numero perduto. Si svolge in una sola transazione. I passi sono quelli della '
             'prenotazione (POST /richiesta); lo stacco diretto (POST /numeratore) esegue il '
             'controllo, la serializzazione e l’avanzamento del numeratore, senza registrare '
             'richiesta e numeri.')
    riscrivi(par(doc, 'Controllo dei valori.'),
             'L’anno deve stare fra 2023 e 9999 e i numeri richiesti fra 1 e 999. Il servizio non '
             'limita l’anno al corrente o al precedente: la regola la applica la pagina di '
             'richiesta.', 'Controllo dei valori. ')
    riscrivi(par(doc, 'Serializzazione.'),
             'Il servizio blocca la riga dell’anno in NUMERATORE_COMUNALE (SELECT … FOR UPDATE). '
             'Se la riga non c’è, lo stacco risponde 404: il servizio non la crea (OP-79). Da qui '
             'alla conferma nessun altro stacco dello stesso anno procede; le letture continuano.',
             'Serializzazione. ')
    p = par(doc, 'Numeri. Per ciascuno dei numeri richiesti')
    riscrivi(p, p.text[len('Numeri. '):] + ' Oltre 999.999 lo stacco risponde 409: la serie '
             'dell’anno è esaurita.', 'Numeri. ')

    cella(doc, 'Numeri comunali', 2, 'Stacca un numero, lega un numero a un atto agganciato, '
          'chiudi un numero non utilizzato e annulla lo scarto, consulta la situazione delle serie '
          'e i loro buchi.', 'Schermata', 'Scopo')


# ───────────────────────────────────────────────────────────── API, appendice, altrove
def api(doc):
    modello = D.trova_tabella(doc, 'Elemento', 'Valore')
    NS.svuota_e_scrivi(doc, f'Le API del servizio {VECCHIO}', 2,
                       f'Le API del servizio {SERV}', NS.blocchi('R26'), modello)


def appendice(doc):
    cella(doc, 'Contesto e versione', 1,
          '/ansc/v1 per le operazioni dei concentratori e del processo di automazione. Il servizio '
          'della numerazione fa eccezione: espone le proprie operazioni sotto il contesto '
          '/numerazione-comunale, nei gruppi /api/v1/numeratore e /api/v1/numerazione, come '
          'descritte nel capitolo «La numerazione comunale». Il contesto esprime il dominio, non '
          'il componente che lo serve: il percorso dei dizionari non dice quale unità di '
          'deployment li espone, coerentemente con il principio di opacità dell’implementazione '
          'dello standard [R9].')
    r = cella(doc, 'Forma delle risposte', 0, 'Forma delle risposte')
    D.riscrivi_cella(r.cells[1], r.cells[1].text.replace(
        'con 200 e il corpo o 204 senza corpo.', 'con 200 e il corpo, oppure 200 senza corpo '
        'nei cambi di stato.'))
    riscrivi(par(doc, 'Stacco dei numeri comunali dalla serie annuale e governo'),
             'Stacco dei numeri comunali dalla serie annuale e governo della loro sorte. '
             'L’inventario è quello dei servizi realizzati [R26]: il contratto '
             'ansc-numerazione-v1.yaml non ne riporta ancora tre e usa percorsi diversi, quindi '
             'gli identificativi delle operazioni nuove sono da assegnare (OP-79).')
    t = [tb for tb in doc.tables
         if any('numerazione-comunale/richiesta' in r.cells[0].text for r in tb.rows)][0]
    righe = [
        ('POST /numerazione-comunale/api/v1/numeratore', 'da assegnare',
         'Stacca uno o più numeri consecutivi senza registrarli (stacco diretto)'),
        ('POST /numerazione-comunale/api/v1/numerazione/richiesta', 'creaRichiesta',
         'Stacca uno o più numeri consecutivi e li registra come disponibili'),
        ('GET /numerazione-comunale/api/v1/numerazione/ricerca', 'cercaNumeri',
         'Ricerca paginata e ordinabile dei numeri registrati'),
        ('GET /numerazione-comunale/api/v1/numerazione/riepilogo', 'da assegnare',
         'Situazione delle serie dell’anno precedente e del corrente'),
        ('PUT /numerazione-comunale/api/v1/numerazione/utilizza', 'utilizzaNumero',
         'Segna un numero come utilizzato, con l’identificativo nazionale e l’atto SIPO'),
        ('PUT /numerazione-comunale/api/v1/numerazione/scarta', 'scartaNumero',
         'Segna un numero come scartato'),
        ('PUT /numerazione-comunale/api/v1/numerazione/ritorna-disponibile', 'da assegnare',
         'Riporta disponibile un numero scartato'),
    ]
    vecchie = list(t.rows[1:])
    for (a, b, c), r in zip(righe, vecchie):
        for j, v in enumerate((a, b, c, 'Non dichiarati dal servizio')):
            D.riscrivi_cella(r.cells[j], v)
    for a, b, c in righe[len(vecchie):]:
        D.clona_riga(t, (a, b, c, 'Non dichiarati dal servizio'))

    # altrove nel documento
    riscrivi(par(doc, 'Il numero comunale. Se all’atto era associato un numero'),
             'Se all’atto era associato un numero staccato con la prenotazione, si segna come '
             f'scartato con PUT /scarta di {SERV}; altrimenti nella ricerca dei numeri resta '
             'assegnato a un atto che non esiste. Un numero dello stacco diretto non ha una riga '
             'da scartare: resta un buco della serie (OP-106).', 'Il numero comunale. ')
    cella(doc, '7 — Anteprima: il numero comunale', 2,
          'ANSC_STATO_ATTO.NUMERO_ATTO. Lo stacco diretto non scrive DATI_ATTO_ESTERNO (OP-106).',
          'Passo', 'Che cosa legge')
    r = cella(doc, 'OP-60', 0, 'OP-60')
    D.riscrivi_cella(r.cells[2], r.cells[2].text.replace(
        'DATI_ATTO_ESTERNO per la serie,',
        'DATI_ATTO_ESTERNO per la serie (non per i numeri dello stacco diretto, OP-106),'))
    r = cella(doc, 'OP-44', 0, 'OP-44')
    D.riscrivi_cella(r.cells[2], r.cells[2].text.replace(
        'nella stessa transazione in cui è preso.',
        'nella stessa transazione in cui è preso. Il servizio realizzato lo fa per la sola '
        'prenotazione: i numeri dello stacco diretto non si registrano (OP-106).'))


def open_point(doc):
    t = tab_op(doc)
    r = [x for x in t.rows if x.cells[0].text.strip() == 'OP-79'][0]
    D.riscrivi_cella(r.cells[2],
                     f'Le sette operazioni di {SERV} [R26] coprono lo stacco diretto, lo stacco '
                     'con prenotazione, la ricerca, la situazione delle serie dell’anno precedente '
                     'e del corrente con i buchi, e i passaggi a Utilizzato, con l’identificativo '
                     'nazionale, a Scartato e di ritorno a Disponibile. Restano senza operazione: '
                     '(a) la registrazione a posteriori di un numero già usato fuori da SIPO, con '
                     'l’allineamento del numeratore (percorso «SIPO non disponibile»); (b) il '
                     'passaggio allo stato 4 Evento acquisito, all’aggancio di un atto formato '
                     'sulla web app; (c) la creazione della riga dell’anno: la creazione automatica '
                     'è disattivata e, se la riga manca, ogni stacco risponde 404, quindi senza '
                     'un’operazione o un processo pianificato che la crei prima del 1° gennaio, dal '
                     'primo giorno dell’anno nessun atto si valida; (d) l’operatore reale della '
                     'richiesta, oggi sempre «admin»; (e) la destinazione del numero alla web app e '
                     'il passaggio a Scartato dopo un numero di giorni configurabile [R21]; (f) il '
                     'controllo dello stato di partenza in PUT /utilizza e PUT /scarta, che non c’è: '
                     'un numero Utilizzato può essere scartato. Vanno inoltre riallineati il '
                     'contratto ansc-numerazione-v1.yaml e la specifica delle API, che descrivono '
                     'quattro operazioni con percorsi diversi.')
    D.clona_riga(t, ('OP-106', 'Numeri del percorso ordinario fuori dalla serie',
                     f'Il servizio {SERV} stacca il numero di un atto formato in SIPO con lo '
                     'stacco diretto (POST /numeratore), che non registra né la richiesta né il '
                     'numero [R26]: il numero resta soltanto sull’atto (ANSC_STATO_ATTO.'
                     'NUMERO_ATTO, MATR_USR.ATTO.NUM_COMUNALE_ANSC). Ne seguono tre cose: la serie '
                     'non è verificabile in un luogo solo, come il capitolo «La numerazione '
                     'comunale» assumeva; il riepilogo delle serie conta come buchi i numeri del '
                     'percorso ordinario compresi fra il primo e l’ultimo numero prenotato; un '
                     'numero staccato per un atto poi abbandonato non lascia traccia. Va deciso se '
                     'registrare anche questi numeri — con uno stacco diretto che scriva la riga, o '
                     'con la prenotazione seguita da PUT /utilizza — oppure ricostruire la serie '
                     'dagli atti e correggere il calcolo dei buchi. Non è dichiarato neppure quale '
                     'dei due stacchi usi la divisione della pratica del parto plurimo.',
                     'Aperto', 'Analisi / Sviluppo', 'Alta'))


def main():
    doc = docx.Document(SRC)
    prima = sum(1 for _ in doc.part.package.parts if False)
    riferimenti(doc)
    capitolo(doc)
    api(doc)
    appendice(doc)
    open_point(doc)
    n = sost(doc, VECCHIO, SERV, attese=None)
    print('   altre occorrenze del nome vecchio:', n)
    for f in D.frontespizio(doc, '3.65', 'ANALISI_Integrazione-ANSC_v3.65', DATA) or []:
        print('  ', f)
    for s in doc.sections:
        for parte in (s.header, s.footer):
            for t in parte.tables:
                for r in t.rows:
                    for c in r.cells:
                        if c.text.strip() == 'Versione 3.64':
                            D.riscrivi_cella(c, 'Versione 3.65')
    D.storia(doc, DATA, '3.65',
             'Riferimenti · Architettura (componenti) · Adeguamenti database · Il flusso operativo '
             '· Cancellazione · La numerazione comunale · Back-office · Open Point · Appendice B',
             'Recepita la descrizione dei servizi realizzati per la numerazione comunale [R26]. Il '
             f'servizio si chiama {SERV} ed espone sette operazioni: lo stacco diretto, usato dalla '
             'validazione e senza registrazione, e le sei della prenotazione, fra cui il riepilogo '
             'delle serie con i buchi e il ritorno a Disponibile di un numero scartato; '
             'l’identificativo nazionale si registra con PUT /utilizza. Paragrafo delle API '
             'riscritto, percorsi e Appendice B riallineati. La riga dell’anno si crea a mano. '
             'OP-79 riformulato; OP-106, i numeri del percorso ordinario che non passano da '
             'DATI_ATTO_ESTERNO.')
    doc.save(OUT)
    print('salvato', OUT, D.riepilogo(OUT))


if __name__ == '__main__':
    main()
