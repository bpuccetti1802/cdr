# -*- coding: utf-8 -*-
"""ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC v0.3, dal FILE REALE della v0.2 (ritoccata a mano
dall'utente il 04/12/2026: non rieseguire ricerca_atti_v0_2.py).

Richiesta dell'utente: nel § «La ricerca» del capitolo «La ricerca degli atti firmati in ANSC»
non sono descritte le azioni della pagina → elenco delle azioni con descrizione e note per gli
sviluppatori. Fonti: R005_consultazione_ansc.yaml (CriteriRicercaEventoSintetico,
CriteriRicercaSoggetto, ConsultazioneSinteticaANSCResponse/ModelEventoRidotto, risposte 400/403),
base_servizi.yaml (DatiPaginazione), schermata raf_ricerca.png.

    /Library/Developer/CommandLineTools/usr/bin/python3 strumenti/ricerca_atti_v0_3.py
"""
import os
import sys

import docx

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import docx_comune as D               # noqa: E402

BASE = os.path.dirname(QUI)
SRC = os.path.join(BASE, 'ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC_v0.2.docx')
OUT = os.path.join(BASE, 'ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC_v0.3.docx')
DATA = '04/12/2026'
TITOLO = 'Le azioni della pagina'

AZIONI = [
    ('#', 'Azione', 'Che cosa fa', 'Note per gli sviluppatori'),
    ('A1', 'Scelta della linguetta «Per atto» o «Per soggetto»',
     'Mostra i criteri dell’una o dell’altra ricerca.',
     'Le due linguette corrispondono a due operazioni distinte di R005 '
     '(/consultazione/ansc/evento/sintetico e /consultazione/ansc/soggetto/sintetico) e i loro '
     'criteri non si combinano: CERCA invia solo quelli della linguetta attiva. I valori '
     'immessi nell’altra linguetta si conservano ma non si inviano. Il cambio di linguetta '
     'svuota l’elenco, che appartiene all’altra ricerca. Nessuna chiamata.'),
    ('A2', 'Compilazione dei criteri',
     'Prepara la ricerca; CERCA si abilita quando i criteri bastano.',
     'Il contratto di R005 non dichiara alcun criterio obbligatorio, né per l’atto né per il '
     'soggetto: il minimo lo impone SIPO. Proposta: per atto, l’identificativo ANSC, oppure '
     'il numero comunale con l’intervallo di date, oppure il solo intervallo di date entro '
     'un’ampiezza massima; per soggetto, un identificativo, oppure il codice fiscale, oppure '
     'cognome, nome e data di nascita. [DA VERIFICARE: con Sogei, come si comporta ANSC con '
     'una ricerca troppo ampia e se esistono limiti all’intervallo di date.] Controlli locali prima della chiamata: forma '
     'dell’identificativo ANSC (anno, progressivo nazionale, numero comunale, codice ISTAT), '
     'numero comunale solo cifre, data «dal» non successiva alla data «al». Tipo evento dalla '
     'decodifica ANSC_01; comune di registrazione dall’archivio comuni di ANPR, che è la '
     'codifica attesa da idComuneRegistrazione (Roma per difetto).'),
    ('A3', 'CERCA',
     'Interroga ANSC con i criteri della linguetta attiva e mostra la prima pagina dei '
     'risultati.',
     'Il front-end chiama cercaEventiAnsc del concentratore, che chiama R005 con l’OTP della '
     'sessione: la pagina non parla mai con ANSC. In ingresso datiPaginazione con numPagina 1 '
     'e numRecordTotali a 0 (lo calcola ANSC). Se l’OTP manca o è scaduto si apre la finestra '
     'del codice (A9) e, consegnato il codice, la ricerca riparte da sola. La risposta è un '
     'elenco di ModelEventoRidotto: idAnsc, numeroatto, dataformazione, idUsecase e '
     'descrizioneCasoUso, intestatari (per il matrimonio lo sposo all’indice 0 e la sposa '
     'all’indice 1: si mostrano entrambi), nomeComuneRegistrazione, stato da decodificare con '
     'ANSC_11, flagsecretato. La colonna «In SIPO» si calcola con una sola lettura di '
     'ANSC_STATO_ATTO per tutti gli identificativi della pagina, non una per riga, e richiede '
     'l’indice su ID_ANSC. Errori: 403 = operatore senza il permesso di consultazione '
     '(SCCPA), messaggio e nessun nuovo tentativo; 400 = token non valido, si tratta come OTP '
     'da richiedere; gli errors[] della risposta si mostrano come arrivano. Durante la '
     'chiamata CERCA è disabilitato; una ricerca fallita si può ripetere, perché non ha '
     'effetti.'),
    ('A4', 'PULISCI',
     'Riporta i criteri della linguetta attiva ai valori iniziali e svuota l’elenco.',
     'Valori iniziali: comune di registrazione Roma, stato «Firmati (5 FIRMATO DA USC)», gli '
     'altri campi vuoti. Non tocca l’altra linguetta né l’OTP. Nessuna chiamata.'),
    ('A5', 'Filtro «Stato dell’atto»',
     'Limita l’elenco agli stati scelti: per difetto 5 FIRMATO DA USC; a scelta anche 3 '
     'ANNULLATO e 10 INEFFICACE.',
     'R005 non ha un criterio di stato: il filtro lo applica SIPO sulla risposta, quindi '
     'cambiarlo dopo una ricerca rifiltra la pagina già ricevuta senza chiamare ANSC. '
     'Conseguenza da gestire: il totale e le pagine di ANSC contano tutti gli stati, per cui '
     'una pagina può mostrare meno righe del previsto, anche nessuna. L’intestazione '
     'dell’elenco dichiara entrambi i numeri (trovati in ANSC, mostrati) e, se nella pagina '
     'ci sono atti in lavorazione, lo dice rinviando alla modalità 1. Gli atti in '
     'lavorazione non si mostrano in nessun caso.'),
    ('A6', 'Paginazione',
     'Passa a un’altra pagina dei risultati.',
     'La paginazione è di ANSC: ogni cambio di pagina è una nuova chiamata a R005 con '
     'numPagina e numRecordPagina, con l’OTP e con gli stessi criteri della ricerca, che la '
     'pagina conserva. Il contratto non dichiara l’ordine dei risultati: un ordinamento per '
     'colonna, se c’è, vale solo per la pagina corrente e va detto. [DA VERIFICARE: ordine '
     'dei risultati e numero massimo di righe per pagina accettato da ANSC.]'),
    ('A7', '«vedi» (azione di riga)',
     'Apre la visualizzazione dell’atto (§ «La visualizzazione dell’atto»).',
     'Passa all’indirizzo della visualizzazione il solo identificativo ANSC: è lo stesso '
     'indirizzo usato dall’ingresso dalla modalità 1 (M2-11). La visualizzazione rilegge '
     'l’atto con leggiEventoAnsc; i dati della riga non si passano. Per un atto con '
     'flagsecretato a 1 la riga porta un contrassegno. [DA VERIFICARE: se un atto secretato '
     'si mostra nell’elenco e se e con quale abilitazione si può aprire.] La colonna «In SIPO» non è un collegamento alla pratica.'),
    ('A8', 'TORNA ALLA RICERCA (dalla visualizzazione)',
     'Riporta all’elenco con i criteri, la linguetta, il filtro e la pagina di prima.',
     'Lo stato della ricerca si conserva nell’applicazione (servizio di stato o parametri '
     'dell’indirizzo, così che funzionino anche il pulsante «indietro» del browser e il '
     'ricaricamento). Il ritorno ripresenta l’elenco già letto, senza chiamare ANSC; una '
     'nuova chiamata parte solo da CERCA o dalla paginazione. Se si è entrati dalla modalità '
     '1, senza una ricerca alle spalle, il pulsante porta alla ricerca vuota.'),
    ('A9', 'RICHIEDI OTP / RINNOVA OTP (testata)',
     'Apre la finestra in cui l’operatore inserisce il codice generato sulla web app OTP di '
     'ANSC.',
     'Lo stesso componente di testata di [R4]: rosso con RICHIEDI OTP se il codice manca, '
     'verde con il tempo residuo se è valido, giallo sotto i 15 minuti con RINNOVA OTP. Il '
     'codice si consegna al concentratore con PUT /ansc/v1/sessione e lo stato si legge con '
     'GET /ansc/v1/sessione (dataScadenza, numMinutiResidui); il front-end non lo conserva.'),
]


def main():
    doc = docx.Document(SRC)
    if any(p.text.strip() == TITOLO for p in doc.paragraphs):
        raise SystemExit('sezione già presente')
    ancora = D.h(doc, 2, 'La visualizzazione dell’atto')._p
    modello = D.trova_tabella(doc, '#', 'intervento', 'dettaglio')

    D.para(doc, ancora, TITOLO, stile='Heading 3')
    D.para(doc, ancora,
           'Le azioni della pagina di ricerca sono nove. Per ciascuna la tabella dice che cosa '
           'fa per l’operatore e che cosa deve sapere chi la realizza. Nessuna di esse scrive: '
           'né in ANSC né nelle tabelle di SIPO, che la pagina legge solo per la colonna «In '
           'SIPO».')
    D.tabella(doc, ancora, AZIONI, modello, larghezze=[0.4, 1.2, 1.6, 3.3])
    D.para(doc, ancora, '')

    for f in D.frontespizio(doc, '0.3', 'ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC_v0.3', DATA) or []:
        print('  ', f)
    D.storia(doc, DATA, '0.3',
             'La ricerca degli atti firmati in ANSC',
             'Nel paragrafo «La ricerca» la nuova sezione «Le azioni della pagina»: nove azioni '
             '(linguette, criteri, CERCA, PULISCI, filtro dello stato, paginazione, apertura '
             'dell’atto, ritorno alla ricerca, codice OTP) con che cosa fanno e le note per '
             'gli sviluppatori ricavate dal contratto di R005.')
    doc.save(OUT)
    print('salvato', OUT, D.riepilogo(OUT))


if __name__ == '__main__':
    main()
