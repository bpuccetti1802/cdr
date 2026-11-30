# -*- coding: utf-8 -*-
"""Genera la v0.1 di «ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC» (28/11/2026).

Richiesta dell'utente: dal capitolo 5 dell'analisi su annullamento, cancellazione e rettifiche
(v0.4, «Annotazioni - Il flusso in SIPO – Punti di intervento»), un documento che dica punto per
punto che cosa fare perché TUTTE le pagine di ricerca di stato civile di SIPO siano compatibili
con gli elementi ANSC: ricerca per IdSoggettoAnsc, IdSchedaAnpr e Identificativo Unico Nazionale
negli «Estremi anagrafici», ricerca per IdAnsc negli «Estremi pratica», uno standard di
rappresentazione, le logiche applicative (su quali tabelle) e il raccordo con i flussi di oggi.

Decisioni dell'utente (28/11/2026): perimetro = tutte le pagine con le linguette; per l'IdAnsc il
CAMPO AGGIUNTIVO (non la casella su Numero Atto); se in SIPO non si trova nulla, si propone la
consultazione di ANSC (R005).

Fatti (ricognizione del codice del 28/11, verificati a campione):
  * 12 pagine di ricerca di atti/pratiche, 7 di ricerca di soggetti, 3 altre; nessun frammento,
    JS o endpoint comune; switch su `tabRicerca` per registro, divorzi un endpoint per linguetta;
    ATTO_SINTESI per scansionati e sospesi; funzioni Oracle per le annotazioni.
  * Codice individuale cercato su MATR_USR.SOGGETTO.CODICE_INDIVIDUALE; i selettori di soggetti
    leggono ANAG_USR.SOGGETTO (query nativa, Constant.java:781).
  * NUMESTESO_ATTO è colonna virtuale di MATR_USR.ATTO (sql/matr_usr.sql:10389); nascite e
    decessi la riordinano nel back-end.
  * Nessuna ricerca usa identificativi ANSC/ANPR.
  * Script di collaudo [R25]: ANSC_STATO_ATTO.ID_ANSC senza indice; ANSC_SOGGETTO_IDENTIFICATIVI
    con ID_ATTO_SIPO, ID_SOGGETTO_SIPO, ID_ANSC_SOGGETTO (indicizzato), ID_SCHEDA_ANPR e
    ID_UNICO_NAZIONALE VARCHAR2(50); SOGGETTI_EVENTO con ID_SOGGETTO_ANSC/_ANPR/ID_ANPR (15).
  * ANAG_USR.SOGGETTO.ID_SCHEDA_ANPR NUMBER(15) (Soggetto.java:122), ID_UNICO_NAZIONALE (:482).
  * R005: CriteriRicercaEvento.idAnsc; CriteriRicercaSoggetto.idAnpr, idAnprUnico,
    idAnscSoggetto; /soggetto/sintetico con permesso SCCPA.
  * AttoAnscBL.validaIdAttoAnsc(id, dataFormazione) vuole la data (-6 se manca).

    /Library/Developer/CommandLineTools/usr/bin/python3 strumenti/genera_ricerca_atti_ansc.py
"""
import os
import shutil
import sys

import docx
from docx.oxml.ns import qn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import docx_comune as D   # noqa: E402
from genera_testo_libero import testo, h, par, voce, tabella, figura   # noqa: E402

QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(QUI))
TEMPLATE = os.path.join(BASE, 'Template documentale', 'template_DAD_roma-capitale.docx')
NOME = 'ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC_v0.1'
OUT = os.path.join(BASE, 'Documenti finali', NOME + '.docx')
IMG = os.path.join(QUI, 'img', 'ricerche_ansc')
TAGLIA_DA = 29
DATA = '28/11/2026'


def costruisci():
    shutil.copyfile(TEMPLATE, OUT)
    d = docx.Document(OUT)
    body = d.element.body
    for ch in list(body.iterchildren())[TAGLIA_DA:]:
        if ch.tag != qn('w:sectPr'):
            body.remove(ch)
    for p in d.paragraphs:
        if '“Lorem Ipsum”' in p.text:
            testo(p, '“Integrazione SIPO – ANSC”')
        elif p.style.name == 'Subtitle':
            testo(p, 'Le pagine di ricerca degli atti di stato civile: identificativi ANSC e '
                     'ANPR, standard di rappresentazione, logiche e interventi pagina per pagina')
    return d


def mono(d, righe):
    for r in righe:
        p = d.add_paragraph(style='Normal')
        run = p.add_run(r)
        run.font.name = 'Courier New'
        run.font.size = docx.shared.Pt(8.5)
        p.paragraph_format.space_after = docx.shared.Pt(0)
    d.add_paragraph()


# =================================================================== tabelle
RIFERIMENTI = [
    ['#', 'Riferimento', 'Natura'],
    ['[R1]', 'ANALISI_Annullamento-Cancellazione-Rettifiche_SIPO-ANSC_v0.4 — capitolo 5 '
     '«Annotazioni - Il flusso in SIPO – Punti di intervento»: la ricerca per identificativo '
     'ANSC, l’elenco dei risultati, i pulsanti, il dettaglio; i due percorsi dell’annullamento.',
     'Documento di progetto'],
    ['[R2]', 'ANALISI_Integrazione-ANSC_v3.66 — ANSC_STATO_ATTO, ANSC_SOGGETTO_IDENTIFICATIVI e '
     'la regola sui codici ANPR di ANAG_USR.SOGGETTO, il percorso dell’atto, la sessione OTP, '
     'OP-23, OP-60, OP-74, OP-102.', 'Documento di progetto'],
    ['[R3]', 'ANALISI_Certificazioni-Stato-Civile_SIPO-ANSC_v0.8 — le operazioni del '
     'concentratore cercaEventiAnsc e leggiEventoAnsc, la ricerca dell’atto in ANSC.',
     'Documento di progetto'],
    ['[R4]', 'ANALISI_Recupero-Atti-WebApp_SIPO-ANSC_v0.3 — l’aggancio di un atto formato sulla '
     'web app (agganciaAtto), la pagina di recupero, l’OTP nella testata.',
     'Documento di progetto'],
    ['[R5]', 'ANALISI_Atti-Testo-Libero_SIPO-ANSC_v0.7 — le pagine «Recupero Atto ANSC» e '
     '«Acquisizione Atto ANSC».', 'Documento di progetto'],
    ['[R6]', 'Script della base dati di collaudo («DDL Roma / COLLAUDO - DDL e DML»): '
     'DDL_ANSC_STATO_ATTO_V.2, DDL_ANSC_SOGGETTO_IDENTIFICATIVI_V.1, DDL_SOGGETTI_EVENTO_V.1, '
     'ALTER TABLE ATTO, indici.', 'Sorgente di progetto'],
    ['[A1]', 'ansc/docs/openapi/R005_consultazione_ansc.yaml — CriteriRicercaEvento, '
     'CriteriRicercaSoggetto, ModelEventoRidotto.', 'Contratto ANSC'],
    ['[A2]', 'ansc/docs/Decodifiche: ANSC_01 tipo evento, ANSC_03 casi d’uso, ANSC_11 stati.',
     'Decodifiche ANSC'],
    ['[S1]', 'Codice SIPO: front-end nascita-web, decessi-web, matrim-web, unioni-web, '
     'cittadinanza-web, divorzi-web, commonsc-web, annotazioni-web, statocivile-web, '
     'agendasc-web, statistica-web; i back-end corrispondenti; common (matrim-entities, '
     'decessi-entities, commonsc-entities, anagrafe-entities, common-fe-be-sc).',
     'Sorgente applicativo'],
    ['[S2]', 'Esportazioni della struttura delle basi dati: sql/matr_usr.sql, sql/anag_usr.sql.',
     'Sorgente di base dati'],
]

GLOSSARIO = [
    ['Termine', 'Significato'],
    ['Identificativo ANSC dell’atto (idAnsc)', 'Identificativo nazionale dell’evento assegnato '
     'da ANSC al deposito: anno, progressivo nazionale, progressivo comunale, codice ISTAT del '
     'comune, separati da trattino (es. 2026-0000731-124-058091).'],
    ['Identificativo ANSC del soggetto (idSoggettoAnsc)', 'Identificativo della persona in ANSC '
     '(R005 idAnscSoggetto), restituito dalla consultazione dei soggetti.'],
    ['Identificativo della scheda ANPR', 'Numero della scheda anagrafica della persona in ANPR '
     '(R005 idAnpr); in SIPO ANAG_USR.SOGGETTO.ID_SCHEDA_ANPR.'],
    ['Identificativo unico nazionale', 'Codice unico della persona in ANPR (R005 idAnprUnico); '
     'in SIPO ANAG_USR.SOGGETTO.ID_UNICO_NAZIONALE.'],
    ['Atto digitale', 'Atto che ha un identificativo ANSC, formato da SIPO o agganciato da un '
     'atto formato sulla web app.'],
    ['Risolutore ANSC', 'Il componente comune proposto in questo documento: trasforma un '
     'identificativo ANSC o ANPR nella chiave che le ricerche di oggi già usano.'],
    ['Ramo di ricerca', 'Il caso di una ricerca di oggi, scelto dal back-end del registro secondo '
     'la linguetta (tabRicerca).'],
]

DECISIONI = [
    ['Tema', 'Decisione', 'Conseguenza'],
    ['Perimetro', 'Tutte le pagine con le linguette «Estremi anagrafici» o «Estremi pratica».',
     'Il capitolo degli interventi copre 22 pagine, in tre classi; dove un elemento ANSC non ha '
     'senso lo si dice con la ragione.'],
    ['Identificativo ANSC dell’atto', 'Campo aggiuntivo nella linguetta «Estremi pratica» (non '
     'la casella che cambia il significato di Numero Atto).', 'Numero Atto conserva il suo '
     'significato e la sua validazione; il campo nuovo ha la propria.'],
    ['Identificativi del soggetto', 'Nella linguetta «Estremi anagrafici», con il tipo di '
     'identificativo e il valore.', 'Tre identificativi in un blocco solo, non tre campi.'],
    ['Dove cercare', 'Prima nelle tabelle di SIPO; se non si trova nulla, su richiesta, in ANSC '
     'con R005.', 'La consultazione di ANSC chiede l’OTP della sessione e passa dal '
     'concentratore.'],
]

PAGINE = [
    ['#', 'Pagina', 'Modulo e modello', 'Linguette', 'Back-end e sorgente dei dati', 'Classe'],
    ['P1', 'Gestione Nascite', 'nascita-web · gestioneNascita.html', 'anagrafici, CF, codice '
     'individuale, estremi pratica', 'nascita-be /cercaAttiNascita; ATTO_NASCITA, ATTO, '
     'GESTIONE_ATTO_NASCITA, MATR_USR.SOGGETTO', 'Atti'],
    ['P2', 'Gestione Decessi', 'decessi-web · gestioneDecessi.html', 'come P1', 'decessi-be '
     '/cercaAttiDecesso; ATTO_DECESSO, ATTO, MATR_USR.SOGGETTO', 'Atti'],
    ['P3', 'Gestione Atti Matrimonio', 'matrim-web · gestioneAttiMatrimonio.html', 'come P1',
     'matrim-be /cercaAttiMatrimonio; ATTO_MATRIMONIO, ATTO, MATR_USR.SOGGETTO', 'Atti'],
    ['P4', 'Gestione Atti Unione Civile', 'unioni-web · gestioneAttiUnioni.html', 'come P1',
     'unioni-be /cercaAttiUnioniCivili; ATTO_UNIONE, GESTIONE_ATTO_UNIONE', 'Atti'],
    ['P5', 'Gestione Cittadinanze', 'cittadinanza-web · gestioneAttiCittadinanza.html',
     'come P1', 'cittadinanza-be /cercaAttiCittadinanza; ATTO_CITTADINANZA, '
     'GESTIONE_ATTO_CITTADINANZA', 'Atti'],
    ['P6', 'Gestione atti di separazione e divorzio', 'divorzi-web · '
     'gestioneAttiSeparazioneDivorzio.html', 'come P1 + Dati sentenza', 'divorzi-be, un '
     'endpoint per linguetta (/ricercaPerEstremiPratica…); ATTO_DIVORZIO, '
     'GESTIONE_ATTO_DIVORZIO', 'Atti'],
    ['P7', 'Atti scansionati', 'commonsc-web · attiScansionati.html', 'estremi pratica, '
     'anagrafici, CF, codice individuale', 'commonsc-be /searchAttiScansionati; ATTO_SINTESI',
     'Atti'],
    ['P8', 'Atti sospesi', 'commonsc-web · attiSospesi.html', 'estremi atto, CF, codice '
     'individuale', 'commonsc-be /searchAttiSospesi; ATTO_SINTESI', 'Atti'],
    ['P9', 'Gestione annotazioni', 'annotazioni-web · gestioneAnnotazioni.html', 'estremi atto, '
     'anagrafici, codice individuale', 'annotazioni-be /servizioRicercaAtto; funzione Oracle '
     'RicercaAnnotazione', 'Atti'],
    ['P10', 'Gestione proposte di annotazione', 'annotazioni-web · '
     'gestioneProposteAnnotazione.html', 'filtri, anagrafici, codice individuale, estremi atto',
     'annotazioni-be; funzione RicercaGestioneAnnotazione, GESTIONE_ANNOTAZIONE', 'Atti'],
    ['P11', 'Gestione pubblicazioni', 'matrim-web · gestionePubblicazioni.html', 'anagrafici, '
     'CF, codice individuale, carta d’identità, estremi pratica', 'matrim-be '
     '/cercaPraticheSoggetti; PUBBLICAZIONI', 'Pratiche'],
    ['P12', 'Gestione bassotti', 'cittadinanza-web · gestioneBassotti.html', 'anagrafici, CF, '
     'codice individuale, estremi atto', 'cittadinanza-be /cercaBassotti; '
     'ATTO_CITTADINANZA_BASSOTTO', 'Pratiche'],
    ['P13', 'Selettori di soggetti (7 pagine)', 'commonsc-web ricercaSoggettoEstratti; '
     'cittadinanza-web art14Legge9192; matrim-web inserimentoProcuratore, riconoscimentoFigli, '
     'ricercaSposi; statocivile-web inserimentoProcuratore, ricercaConiugi, ricercaSoggetto',
     'anagrafici, CF, codice individuale (in alcune carta d’identità)', 'statocivile-be '
     '/getRicercheAnagraficheStatoCivile; ANAG_USR.SOGGETTO, ANAG_USR.NASCITA', 'Soggetti'],
    ['P14', 'Agenda (2 pagine)', 'agendasc-web agenda; divorzi-web agendaDivorzi', 'anagrafici, '
     'CF, codice individuale, carta d’identità, altri filtri', '/cercaPrenotazioni; vista '
     'V_PRENOTAZIONI', 'Altro'],
    ['P15', 'Modelli ISTAT D.4', 'statistica-web · gestioneModelliD4.html', 'anagrafici, '
     'estremi atto, data decesso', 'statistica-be /cercaModelliD4D4Bis', 'Altro'],
]

IDENTIFICATIVI = [
    ['Identificativo', 'Dove sta in SIPO', 'Chi lo scrive e quando', 'Criterio di R005'],
    ['idAnsc dell’atto', 'MATR_USR.ANSC_STATO_ATTO.ID_ANSC (VARCHAR2(50)); copia sull’anagrafe '
     'in ANAG_USR.ATTO.ID_ATTO_ANSC', 'Il concentratore al deposito R009 (atti formati da SIPO) '
     'e all’aggancio (atti formati sulla web app, [R4]); le colonne di ANAG_USR.ATTO le scrivono '
     'le maschere dell’anagrafe', 'CriteriRicercaEvento.idAnsc'],
    ['idSoggettoAnsc', 'MATR_USR.ANSC_SOGGETTO_IDENTIFICATIVI.ID_ANSC_SOGGETTO, una riga per '
     'atto e soggetto (ID_ATTO_SIPO, ID_SOGGETTO_SIPO)', 'Il concentratore, dopo la '
     'consultazione R005 dei soggetti nel percorso dell’atto', 'CriteriRicercaSoggetto.'
     'idAnscSoggetto'],
    ['Identificativo della scheda ANPR', 'ANAG_USR.SOGGETTO.ID_SCHEDA_ANPR (NUMBER(15)); '
     'anche ANSC_SOGGETTO_IDENTIFICATIVI.ID_SCHEDA_ANPR (VARCHAR2(50))', 'I canali ANPR '
     '(consultazione 3002, notifiche); il concentratore nella tabella degli identificativi',
     'CriteriRicercaSoggetto.idAnpr'],
    ['Identificativo unico nazionale', 'ANAG_USR.SOGGETTO.ID_UNICO_NAZIONALE; anche '
     'ANSC_SOGGETTO_IDENTIFICATIVI.ID_UNICO_NAZIONALE', 'Come la scheda ANPR',
     'CriteriRicercaSoggetto.idAnprUnico'],
]

ANOMALIE_DB = [
    ['Rilievo', 'Effetto sulla ricerca', 'Intervento'],
    ['ANSC_STATO_ATTO.ID_ANSC non ha indice negli script [R6].', 'Ogni ricerca per idAnsc e '
     'ogni verifica «In SIPO» leggerebbe tutta la tabella.', 'Indice IX_ANSC_STATO_ATTO_ID_ANSC '
     '(non unico: un atto cancellato e rifatto può avere avuto un altro identificativo).'],
    ['ANSC_SOGGETTO_IDENTIFICATIVI ha l’indice solo su ID_ANSC_SOGGETTO.', 'La ricerca per '
     'scheda ANPR o identificativo unico non ha appoggio.', 'Indici su ID_SCHEDA_ANPR e '
     'ID_UNICO_NAZIONALE.'],
    ['ANAG_USR.SOGGETTO: nell’esportazione [S2] non compaiono indici su ID_SCHEDA_ANPR né su '
     'ID_UNICO_NAZIONALE; l’indice IDX_SOGGETTO_CF_ANPR_AIRE ha in testa il codice fiscale.',
     'La ricerca per identificativo ANPR rischia la scansione della tabella anagrafica.',
     'Da verificare con il DBA sulla base in esercizio (RA-03).'],
    ['ID_SCHEDA_ANPR è numerico in ANAG_USR.SOGGETTO e testo in '
     'ANSC_SOGGETTO_IDENTIFICATIVI.', 'Un confronto fra le due colonne converte implicitamente '
     'e può ignorare l’indice.', 'Il risolutore accetta solo cifre e confronta ciascuna '
     'colonna con il proprio tipo.'],
    ['SOGGETTI_EVENTO porta altre tre colonne di identificativi (ID_SOGGETTO_ANSC, '
     'ID_SOGGETTO_ANPR, ID_ANPR, VARCHAR2(15)).', 'Due posti per lo stesso dato, con lunghezze '
     'diverse.', 'La ricerca legge solo ANSC_SOGGETTO_IDENTIFICATIVI; il rapporto fra le due '
     'tabelle è RA-02.'],
]

STATI = [
    ['Stato ANSC (ANSC_11)', 'Rappresentazione nell’elenco', 'Cancella pratica',
     'Riprendi lavorazione', 'Dettaglio pratica'],
    ['nessun identificativo, pratica del nuovo percorso', '«non ancora in ANSC», corsivo grigio',
     'come oggi', 'dal punto salvato in ANSC_STATO_ATTO.COD_PAGINA_RIPRESA', 'come oggi'],
    ['1 BOZZA · 2 CONFERMATO · 4 FIRMATO DAL DICHIARANTE · 11 FIRMATO PER CONFORMITA',
     'idAnsc in corsivo, stato in arancio', 'R011 prima della procedura di SIPO [R1]',
     'dal punto salvato', 'binario dell’atto digitale'],
    ['5 FIRMATO DA USC', 'idAnsc in grassetto, stato in verde', 'disabilitato: l’atto si '
     'annulla con i due percorsi di [R1]', 'disabilitato', 'binario dell’atto digitale, con '
     'ANNULLA ATTO e PROPOSTA ANNOTAZIONE'],
    ['3 ANNULLATO · 9 CANCELLATO · 10 INEFFICACE', 'idAnsc barrato, stato in rosso',
     'disabilitato', 'disabilitato', 'sola consultazione'],
    ['6 GENERATO DA SISTEMA · 7 APPROVATO · 8 RIFIUTATA', 'idAnsc, stato in grigio',
     'disabilitato', 'disabilitato', 'sola consultazione'],
    ['atto tradizionale (cartaceo)', 'come oggi, trattino nello stato', 'come oggi',
     'come oggi', 'come oggi'],
]

SERVIZI = [
    ['Operazione', 'Dove', 'Che cosa fa', 'Note'],
    ['risolviAttoDaIdAnsc', 'Risolutore (componente comune)', 'idAnsc → elenco di ID_ATTO '
     'dell’area', 'Nessuna chiamata ad ANSC; controllo del formato prima della lettura.'],
    ['risolviSoggetto', 'Risolutore', 'tipo + valore → codici individuali (intestatario) o '
     'ID_ATTO (qualsiasi ruolo)', 'Tre tipi: SOGGETTO_ANSC, SCHEDA_ANPR, UNICO_NAZIONALE.'],
    ['statoAnscPerAtti', 'Risolutore', 'elenco di ID_ATTO → idAnsc, codice e descrizione dello '
     'stato', 'Una lettura per pagina di risultati, non una per riga.'],
    ['estremiDaIdAnsc', 'Risolutore', 'idAnsc → numero, parte, serie, esponente, anno, area',
     'Per le pagine che cercano con funzioni Oracle (P9, P10) e per P15.'],
    ['cercaEventiAnsc', 'Concentratore all-ansc-sipo, POST /ansc/v1/eventi-ansc/ricerche [R3]',
     'R005 evento/sintetico (idAnsc) o soggetto/sintetico (identificativo del soggetto)',
     'Con l’OTP della sessione; da aggiungere al contratto ansc-v1.yaml (RA-06).'],
    ['agganciaAtto', 'Concentratore [R4]', 'aggancia in SIPO un atto di Roma formato sulla web '
     'app', 'Non si chiama dalla pagina di ricerca: si apre la pagina di recupero.'],
]

APERTI = [
    ['#', 'Punto aperto', 'Con chi'],
    ['RA-01', 'Come si riconosce l’intestatario fra le righe di ANSC_SOGGETTO_IDENTIFICATIVI '
     '(CD_SOGGETTO e TY_SOGGETTO dipendono dal caso d’uso), per i soggetti che non hanno codice '
     'individuale.', 'Sviluppatori'],
    ['RA-02', 'Rapporto fra SOGGETTI_EVENTO (ID_SOGGETTO_ANSC, ID_SOGGETTO_ANPR, ID_ANPR) e '
     'ANSC_SOGGETTO_IDENTIFICATIVI: quale fa fede per gli identificativi (cfr. OP-102 di [R2]).',
     'Sviluppatori'],
    ['RA-03', 'Indici di ANAG_USR.SOGGETTO su ID_SCHEDA_ANPR e ID_UNICO_NAZIONALE nella base in '
     'esercizio.', 'DBA'],
    ['RA-04', 'Ordine del «Numero Atto Esteso»: nascite e decessi lo mostrano NUMERO/PARTE '
     'SERIE ESPONENTE/ANNO, gli altri registri come la colonna NUMESTESO_ATTO '
     '(ANNO/…/NUMERO). Uniformarlo o lasciarlo per registro.', 'Comune'],
    ['RA-05', 'Il numero comunale dell’atto digitale come terza chiave della linguetta '
     '«Estremi pratica»: utile quando l’operatore non ha l’identificativo, ma il numero sta in '
     'tre sedi e non è deciso quale faccia fede (OP-60 di [R2]).', 'Comune'],
    ['RA-06', 'cercaEventiAnsc [R3] e cercaAttiAnsc [R4] descrivono la stessa ricerca R005 con '
     'due nomi: unificarle e aggiungerle a ansc-v1.yaml con i criteri del soggetto.',
     'Progettazione'],
    ['RA-07', 'Tracciatura delle consultazioni di ANSC senza un atto: ANSC_LOG_AUDIT richiede un '
     'atto.', 'Progettazione'],
    ['RA-08', '«Finalizza atto» delle pagine dei matrimoni e delle unioni civili per gli atti '
     'digitali: la definizione segue il percorso ANSC, il pulsante va disabilitato o ricondotto '
     'a DEFINISCI.', 'Comune'],
    ['RA-09', 'Le funzioni RicercaAnnotazione e RicercaGestioneAnnotazione restituiscono '
     'l’identificativo dell’atto? Il corpo non è fra le sorgenti; senza, lo stato ANSC si '
     'ricava dagli estremi.', 'DBA'],
    ['RA-10', 'Pubblicazioni, bassotti e appuntamenti non sono eventi di ANSC (nessun caso '
     'd’uso in ANSC_03): conferma che l’identificativo ANSC dell’atto non vi si applica.',
     'Comune'],
    ['RA-11', 'Permesso SCCPA per R005 soggetto/sintetico e OTP per le letture (OP-23 di [R2]).',
     'Sogei'],
    ['RA-12', 'La consultazione per soggetto è nazionale: conferma che l’operatore della ricerca '
     'possa vedere gli atti di altri comuni (cfr. CE-28 di [R3]).', 'Comune'],
    ['RA-13', 'Ricerca per identificativo di un’annotazione: risolverlo all’atto annotato '
     'richiede la tabella delle annotazioni proposta in [R1] (AR-25).', 'Progettazione'],
]


# =================================================================== testo
def scrivi(d):
    h(d, 1, 'Scopo del documento')
    par(d, 'Il documento dice, punto per punto, che cosa fare perché le pagine di ricerca di '
           'stato civile di SIPO trovino e mostrino gli atti digitali, cioè gli atti che hanno un '
           'identificativo ANSC. Parte dal capitolo 5 di [R1], che ha individuato il primo punto '
           'di intervento nella pagina di ricerca delle nascite, e lo estende a tutte le pagine.')
    par(d, 'Tre cose si aggiungono rispetto a [R1]:')
    voce(d, 'La ricerca per identificativo del soggetto.', 'Nella linguetta «Estremi '
         'anagrafici», con l’identificativo ANSC del soggetto, l’identificativo della scheda '
         'ANPR o l’identificativo unico nazionale.')
    voce(d, 'Uno standard.', 'Lo stesso modo di raccogliere gli identificativi, di mostrare '
         'l’atto digitale nell’elenco e di abilitare i pulsanti, per tutte le pagine.')
    voce(d, 'Le logiche e il raccordo.', 'Su quali tabelle si cerca e come la ricerca nuova '
         'rientra in quella di oggi, senza duplicarla.')
    par(d, 'Il codice è stato letto, non modificato: ogni intervento indica il punto del codice '
           'da cui partire.')
    h(d, 2, 'Riferimenti')
    tabella(d, RIFERIMENTI, [0.55, 4.9, 1.35])
    h(d, 2, 'Glossario')
    tabella(d, GLOSSARIO, [2.0, 4.8])

    # ------------------------------------------------------------------- 2
    h(d, 1, 'Il punto di partenza')
    h(d, 2, 'Che cosa dice il capitolo 5 di [R1]')
    voce(d, 'Ricerca.', 'La linguetta «Estremi pratica» deve raccogliere l’identificativo ANSC, '
         'con un campo aggiuntivo oppure con una casella che cambi il significato di Numero '
         'Atto.')
    voce(d, 'Elenco.', 'Per l’atto digitale il «Numero Atto Esteso» tradizionale va tra '
         'parentesi tonde e, sotto, in grassetto, l’identificativo ANSC.')
    voce(d, 'Pulsanti.', 'CANCELLA PRATICA solo finché l’atto non è firmato dall’ufficiale '
         '(stato 5), con R011 prima della procedura di SIPO; RIPRENDI LAVORAZIONE dal punto '
         'salvato in ANSC_STATO_ATTO; DETTAGLIO PRATICA su un doppio binario, atto cartaceo e '
         'atto digitale.')
    voce(d, 'Regola.', 'Le azioni si fanno prima in ANSC e poi in SIPO: un errore di ANSC ferma '
         'SIPO, un errore di SIPO si segnala ma l’operazione è conclusa.')
    h(d, 2, 'Le decisioni prese per questo documento')
    tabella(d, DECISIONI, [1.5, 2.8, 2.5])

    # ------------------------------------------------------------------- 3
    h(d, 1, 'Le pagine di ricerca di SIPO oggi')
    par(d, 'Le pagine con le linguette «Estremi anagrafici» o «Estremi pratica» sono 22, in tre '
           'classi: dodici cercano atti o pratiche (P1-P12), sette cercano una persona da '
           'inserire in una pratica (P13), tre cercano altro (P14, P15).')
    tabella(d, PAGINE, [0.4, 1.15, 1.45, 1.15, 1.95, 0.6])
    h(d, 2, 'Che cosa hanno in comune')
    voce(d, 'Nessuna parte condivisa.', 'Ogni registro ha copiato il proprio modello di pagina, '
         'in due stili (linguette Bootstrap per P1-P4, P11, P12; linguette a pulsanti di '
         'scelta per P5-P10), e ha il proprio endpoint. Non esiste un frammento né uno script '
         'comune: l’intervento va ripetuto pagina per pagina, ed è l’occasione per scrivere la '
         'parte nuova una volta sola (capitolo «Lo standard di rappresentazione»).')
    voce(d, 'La linguetta decide il ramo.', 'I back-end dei registri P1-P5 ricevono `tabRicerca` '
             '(«Estremi Anagrafici», «Codice Fiscale», «Codice Individuale», «Estremi '
             'Pratica») e scelgono la query con uno switch; P6 ha un endpoint per linguetta; '
             'P7 e P8 interrogano la vista ATTO_SINTESI; P9 e P10 chiamano funzioni Oracle.')
    voce(d, 'Gli estremi di pratica.', 'Sono sempre numero, parte, serie, esponente e anno di '
         'MATR_USR.ATTO, con stato della pratica e tipo di rito; nascite e decessi esigono la '
         'quaterna completa o il tipo con lo stato.')
    voce(d, 'Il codice individuale.', 'I registri lo confrontano con '
         'MATR_USR.SOGGETTO.CODICE_INDIVIDUALE, la copia di stato civile della persona; P7 e P8 '
         'con ATTO_SINTESI.CODICE_INDIVIDUALE; solo i selettori di soggetti (P13) leggono '
         'ANAG_USR.SOGGETTO.')
    voce(d, 'Il «Numero Atto Esteso».', 'È la colonna virtuale MATR_USR.ATTO.NUMESTESO_ATTO '
         '(ANNO/PARTE SERIE ESPONENTE/NUMERO). Nascite e decessi la ricompongono nel back-end '
         'come NUMERO/PARTE SERIE ESPONENTE/ANNO; matrimoni, unioni, divorzi e cittadinanze la '
         'mostrano com’è (RA-04).')
    voce(d, 'Nessun identificativo ANSC o ANPR.', 'Nessuna ricerca di stato civile usa '
         'ID_ATTO_ANSC, NUMERO_COMUNALE, ID_SCHEDA_ANPR, ID_UNICO_NAZIONALE o NUM_COMUNALE_ANSC. '
         'Gli identificativi ANSC compaiono solo come campi di immissione nelle maschere '
         'dell’anagrafe, validati da AttoAnscBL.')

    # ------------------------------------------------------------------- 4
    h(d, 1, 'Gli identificativi e dove stanno')
    tabella(d, IDENTIFICATIVI, [1.4, 2.1, 2.0, 1.3])
    par(d, 'Due conseguenze guidano le logiche:')
    voce(d, 'L’identificativo dell’atto esiste solo per gli atti digitali.', 'Un atto '
         'tradizionale non ha idAnsc: la ricerca per idAnsc trova solo atti formati da SIPO con '
         'il nuovo percorso o agganciati dalla web app.')
    voce(d, 'I codici ANPR del soggetto valgono anche per gli atti tradizionali.', 'Stanno '
         'sull’anagrafe e portano al codice individuale, con cui i registri già trovano gli atti '
         'della persona. Una ricerca per scheda ANPR trova quindi anche gli atti cartacei di chi '
         'è in anagrafe.')
    par(d, 'La ricognizione degli script [R6] e delle esportazioni [S2] ha trovato cinque '
           'rilievi che toccano la ricerca:')
    tabella(d, ANOMALIE_DB, [2.4, 2.2, 2.2])

    # ------------------------------------------------------------------- 5
    h(d, 1, 'Lo standard di rappresentazione')
    par(d, 'Lo standard vale per tutte le pagine di classe «Atti»; le pagine delle altre classi '
           'ne adottano la sola parte che le riguarda (capitolo «Gli interventi pagina per '
           'pagina»). Le figure usano la pagina delle nascite come esempio.')
    h(d, 2, 'La linguetta «Estremi pratica»: l’identificativo ANSC dell’atto')
    figura(d, os.path.join(IMG, 'ric_pratica.png'), 6.3, 'Figura 1 — La linguetta «Estremi '
           'pratica» con il campo dell’identificativo ANSC dell’atto (ipotesi di schermata).')
    voce(d, 'S-1 Posizione.', 'Una riga propria sotto gli estremi tradizionali, preceduta dal '
         'separatore «oppure, per identificativo ANSC dell’atto».')
    voce(d, 'S-2 Etichetta e suggerimento.', '«Identificativo ANSC dell’atto», con sotto il '
         'formato: anno, progressivo nazionale, progressivo comunale, codice ISTAT, separati da '
         'trattino. Lunghezza massima 50, come ANSC_STATO_ATTO.ID_ANSC.')
    voce(d, 'S-3 Esclusività.', 'Valorizzato l’identificativo, gli estremi tradizionali si '
         'disabilitano; svuotandolo tornano attivi. Le due ricerche non si combinano.')
    voce(d, 'S-4 Controllo.', 'Spazi tolti, quattro parti separate da trattino, anno di quattro '
         'cifre dal 2023, progressivi numerici, codice ISTAT di sei cifre. Sono le regole di '
         'AttoAnscBL.validaIdAttoAnsc, che però vuole la data di formazione dell’atto (senza, '
         'risponde -6) e controlla il codice ISTAT su quella data: alla ricerca serve una '
         'variante senza data. Messaggio: «L’identificativo ANSC non è nel formato atteso».')
    voce(d, 'S-5 Nome del parametro.', '`idAnsc` in tutti i front-end e back-end, accanto ai '
         'parametri di oggi; `tabRicerca` resta quello della linguetta.')
    h(d, 2, 'La linguetta «Estremi anagrafici»: l’identificativo del soggetto')
    figura(d, os.path.join(IMG, 'ric_anagrafici.png'), 6.3, 'Figura 2 — La linguetta «Estremi '
           'anagrafici» con il blocco dell’identificativo nazionale del soggetto (ipotesi di '
           'schermata).')
    voce(d, 'S-6 Un blocco, non tre campi.', '«Tipo identificativo» (Identificativo ANSC del '
         'soggetto · Identificativo della scheda ANPR · Identificativo unico nazionale) e '
         '«Identificativo», obbligatori insieme, sotto i campi di oggi con il separatore '
         '«oppure, per identificativo nazionale del soggetto».')
    voce(d, 'S-7 Ruolo nell’atto.', '«Intestatario» per difetto, come la ricerca anagrafica di '
         'oggi; «Qualsiasi ruolo» trova anche gli atti in cui la persona è genitore, '
         'dichiarante, testimone, limitatamente agli atti del nuovo percorso, gli unici che '
         'hanno i soggetti registrati per ANSC.')
    voce(d, 'S-8 Esclusività.', 'Come S-3: valorizzato l’identificativo, cognome, nome, sesso e '
         'date si disabilitano.')
    voce(d, 'S-9 Controllo.', 'Scheda ANPR: solo cifre, al più 15. Identificativo ANSC del '
         'soggetto e unico nazionale: alfanumerici senza spazi, al più 50.')
    voce(d, 'S-10 Nomi dei parametri.', '`tipoIdentificativo` (SOGGETTO_ANSC, SCHEDA_ANPR, '
         'UNICO_NAZIONALE), `identificativo`, `ruoloSoggetto` (INTESTATARIO, QUALSIASI).')
    h(d, 2, 'L’elenco dei risultati')
    figura(d, os.path.join(IMG, 'ric_risultati.png'), 6.3, 'Figura 3 — L’elenco dei risultati '
           'con lo standard della colonna «Numero Atto Esteso» e lo stato ANSC (ipotesi di '
           'schermata, dati di fantasia).')
    voce(d, 'S-11 Numero Atto Esteso.', 'Per l’atto con identificativo, il numero tradizionale '
         'tra parentesi tonde e sotto l’identificativo ANSC: in grassetto se l’atto è firmato '
         'dall’ufficiale, in corsivo se non lo è ancora. Senza identificativo la cella resta '
         'com’è (standard di [R1], esteso agli atti non firmati).')
    voce(d, 'S-12 Colonna «Stato ANSC».', 'Nuova, accanto a quella del numero: codice e '
         'descrizione di ANSC_11 letti da ANSC_STATO_ATTO; «non ancora in ANSC» per una pratica '
         'del nuovo percorso senza identificativo; trattino per l’atto tradizionale. Dove la '
         'tabella è già piena (P5) lo stato va nella stessa cella del numero, sotto '
         'l’identificativo.')
    voce(d, 'S-13 Colori.', 'Verde per 5 FIRMATO DA USC; arancio per gli stati di lavorazione; '
         'rosso per annullato, cancellato, inefficace; grigio per gli altri.')
    voce(d, 'S-14 Ordinamento.', 'Invariato. L’identificativo non entra nell’ordinamento.')
    h(d, 2, 'I pulsanti')
    par(d, 'I pulsanti sotto l’elenco seguono lo stato ANSC dell’atto selezionato, secondo le '
           'regole di [R1]:')
    tabella(d, STATI, [1.65, 1.35, 1.3, 1.25, 1.25])
    voce(d, 'S-15 Pulsante disabilitato.', 'Resta visibile e spiega perché al passaggio del '
         'mouse (per esempio «Atto firmato in ANSC: si annulla dal dettaglio»).')
    voce(d, 'S-16 Il valore della riga.', 'Oggi il pulsante di scelta porta `idAtto &&& '
         'maschera_ui &&& stato`: vi si aggiunge lo stato ANSC, così le regole si applicano nel '
         'front-end senza un’altra chiamata, e il back-end le ricontrolla prima di agire.')
    h(d, 2, 'Il dettaglio')
    par(d, 'Il dettaglio della pratica segue il doppio binario di [R1]: per l’atto digitale un '
           'riquadro «Dati ANSC» con identificativo, stato, caso d’uso, data di validazione e '
           'numero comunale ANSC, sopra i dati di oggi. Il riquadro si legge da ANSC_STATO_ATTO; '
           'nessuna chiamata ad ANSC all’apertura.')

    # ------------------------------------------------------------------- 6
    h(d, 1, 'Le logiche applicative')
    par(d, 'Il principio: l’identificativo nuovo non apre una ricerca parallela. Si risolve '
           'nella chiave che il ramo di oggi già usa — l’identificativo dell’atto o il codice '
           'individuale — e l’elenco si costruisce come oggi, con in più lo stato ANSC.')
    figura(d, os.path.join(IMG, 'logica_ricerca.pptx.png'), 6.3, 'Figura 4 — La logica della '
           'ricerca con gli identificativi ANSC (il diagramma è in PowerPoint, modificabile: '
           'img/ricerche_ansc/logica_ricerca.pptx).')
    h(d, 2, 'Il risolutore ANSC')
    par(d, 'È un componente comune ai back-end di stato civile, nel codice condiviso (`common`), '
           'senza un servizio nuovo: legge MATR_USR e ANAG_USR, non chiama ANSC. Le utenze dei '
           'back-end di stato civile leggono già ANAG_USR.SOGGETTO (la query nativa dei '
           'selettori di soggetti, common-fe-be-sc Constant.java:781); le tabelle '
           'ANSC_STATO_ATTO e ANSC_SOGGETTO_IDENTIFICATIVI stanno in MATR_USR [R6].')
    par(d, '**Identificativo ANSC dell’atto → atti.** Si filtra sull’area del registro, perché '
           'ANSC_STATO_ATTO non la porta:')
    mono(d, ['SELECT a.ID_ATTO',
             '  FROM MATR_USR.ANSC_STATO_ATTO s',
             '  JOIN MATR_USR.ATTO a ON a.ID_ATTO = s.ID_ATTO_SIPO',
             ' WHERE s.ID_ANSC = :idAnsc',
             '   AND a.AREA = :area'])
    par(d, '**Soggetto, intestatario → codici individuali.** Si uniscono le due fonti: '
           'l’anagrafe, per chi vi è iscritto, e gli identificativi raccolti nel percorso '
           'dell’atto. Il codice individuale si passa poi al ramo «Codice individuale» del '
           'registro, che sa già chi è l’intestatario dei propri atti (il neonato, il defunto, '
           'gli sposi, gli uniti civilmente).')
    mono(d, ['-- scheda ANPR (sostituire la colonna per l’identificativo unico nazionale)',
             'SELECT DISTINCT s.CODICE_INDIVIDUALE',
             '  FROM ANAG_USR.SOGGETTO s',
             ' WHERE s.ID_SCHEDA_ANPR = :numeroScheda',
             'UNION',
             'SELECT DISTINCT m.CODICE_INDIVIDUALE',
             '  FROM MATR_USR.ANSC_SOGGETTO_IDENTIFICATIVI i',
             '  JOIN MATR_USR.SOGGETTO m ON m.ID_SOGGETTO = i.ID_SOGGETTO_SIPO',
             ' WHERE i.ID_SCHEDA_ANPR = :testoScheda',
             '   AND m.CODICE_INDIVIDUALE IS NOT NULL'])
    par(d, 'Per l’identificativo ANSC del soggetto vale la sola seconda parte, con '
           'ID_ANSC_SOGGETTO. Se il soggetto non ha codice individuale (non residente, non in '
           'anagrafe) si passa al caso successivo limitato all’intestatario, che richiede di '
           'riconoscerlo fra le righe della tabella (RA-01).')
    par(d, '**Soggetto, qualsiasi ruolo → atti.** Solo dagli identificativi raccolti nel '
           'percorso dell’atto:')
    mono(d, ['SELECT DISTINCT i.ID_ATTO_SIPO',
             '  FROM MATR_USR.ANSC_SOGGETTO_IDENTIFICATIVI i',
             '  JOIN MATR_USR.ATTO a ON a.ID_ATTO = i.ID_ATTO_SIPO',
             ' WHERE i.ID_ANSC_SOGGETTO = :identificativo   -- o ID_SCHEDA_ANPR, ID_UNICO_NAZIONALE',
             '   AND a.AREA = :area'])
    par(d, '**Stato ANSC per l’elenco.** Una lettura per pagina di risultati (dieci righe), '
           'dopo la query di oggi: non si tocca nessuna delle query esistenti.')
    mono(d, ['SELECT ID_ATTO_SIPO, ID_ANSC, ID_STATO, STATO',
             '  FROM MATR_USR.ANSC_STATO_ATTO',
             ' WHERE ID_ATTO_SIPO IN (:idAttiDellaPagina)'])
    par(d, '**Identificativo ANSC → estremi.** Per le pagine che passano gli estremi a una '
           'funzione Oracle: la prima query restituisce NUMERO_ATTO, PARTE, SERIE, ESPONENTE, '
           'ANNO e AREA di MATR_USR.ATTO invece del solo ID_ATTO.')
    tabella(d, SERVIZI, [1.4, 1.7, 2.0, 1.7])
    h(d, 2, 'Il raccordo con i flussi di ricerca di oggi')
    par(d, 'Il raccordo dipende da come la pagina cerca oggi. Sono cinque modi:')
    voce(d, 'R-1 Registri con lo switch (P1-P5).', 'Il front-end manda `tabRicerca` come oggi e '
         'in più `idAnsc` oppure `tipoIdentificativo`, `identificativo`, `ruoloSoggetto`. Il '
         'back-end, all’inizio del caso «Estremi Pratica» o «Estremi Anagrafici», controlla i '
         'parametri nuovi: se ci sono, chiama il risolutore e prosegue nel ramo nuovo «per '
         'ID_ATTO» oppure nel ramo «Codice Individuale» di oggi con i codici trovati; se non ci '
         'sono, il caso resta com’è. Il ramo «per ID_ATTO» è una query nuova per registro '
         '(ATTO_<registro> con ATTO, ID_ATTO in elenco) che restituisce le stesse entità del '
         'ramo di oggi, così la costruzione dell’elenco (`perform()` e simili) non cambia.')
    voce(d, 'R-2 Un endpoint per linguetta (P6).', 'La stessa logica dentro '
         '/ricercaPerEstremiPratica e /ricercaPerEstremiAnagrafici; il ramo per codice '
         'individuale è /ricercaPerCodiceIndividuale, da richiamare come metodo, non come '
         'servizio.')
    voce(d, 'R-3 Vista ATTO_SINTESI (P7, P8).', 'Il risolutore dà gli ID_ATTO o i codici '
         'individuali; la query su ATTO_SINTESI ha già ID_ATTO e CODICE_INDIVIDUALE e si filtra '
         'su quelli, con l’area scelta nella pagina.')
    voce(d, 'R-4 Funzioni Oracle (P9, P10).', 'Il corpo delle funzioni non è fra le sorgenti: '
         'non si toccano. Il back-end risolve l’identificativo ANSC in estremi, e quello del '
         'soggetto in codice individuale, e li passa ai parametri che le funzioni hanno già.')
    voce(d, 'R-5 Pagine con la sola linguetta «Codice individuale» come appiglio (P11-P14).',
         'L’identificativo del soggetto si risolve in codice individuale e si riusa la ricerca '
         'per codice individuale della pagina.')
    h(d, 2, 'Quando in SIPO non si trova nulla: la consultazione di ANSC')
    figura(d, os.path.join(IMG, 'ric_ansc.png'), 6.3, 'Figura 5 — La consultazione di ANSC '
           'dopo una ricerca vuota per identificativo (ipotesi di schermata, dati di fantasia).')
    voce(d, 'C-1 Quando.', 'Solo dopo una ricerca per identificativo (dell’atto o del soggetto) '
         'che non ha trovato nulla in SIPO, e solo su richiesta: pulsante CERCA IN ANSC '
         'nell’avviso dell’elenco vuoto. Le ricerche di oggi non la propongono.')
    voce(d, 'C-2 Con che cosa.', 'L’operazione del concentratore cercaEventiAnsc [R3], che '
         'chiama R005 /consultazione/ansc/evento/sintetico con idAnsc oppure '
         '/consultazione/ansc/soggetto/sintetico con idAnscSoggetto, idAnpr (la scheda) o '
         'idAnprUnico [A1]. La consultazione per soggetto chiede il permesso SCCPA (RA-11).')
    voce(d, 'C-3 L’OTP.', 'Serve quello della sessione: se manca o è scaduto si apre la finestra '
         'del codice di [R4], poi la ricerca riparte da sola.')
    voce(d, 'C-4 Il risultato.', 'Identificativo, registro (ANSC_01), caso d’uso, data di '
         'formazione, comune, stato e la colonna «In SIPO», calcolata da SIPO: atto già in '
         'ANSC_STATO_ATTO → si apre la pratica; atto di Roma che SIPO non conosce → la pagina '
         'di recupero, che lo aggancia ([R4], [R5]); atto di un altro comune → sola '
         'consultazione. Gli atti del registro della pagina vengono per primi.')
    voce(d, 'C-5 Nessuna scrittura.', 'La consultazione non scrive nulla in SIPO; l’unica '
         'scrittura possibile è l’aggancio, nella pagina di recupero, con i suoi controlli. '
         'Resta da decidere dove tracciarla (RA-07).')

    # ------------------------------------------------------------------- 7
    h(d, 1, 'Gli interventi pagina per pagina')
    par(d, 'Per ogni pagina: che cosa fare nel modello di pagina, nel controller del front-end, '
           'nel back-end e nell’elenco. I numeri di riga sono quelli della ricognizione del '
           '28/11/2026. Gli interventi del capitolo «Gli interventi comuni» sono il '
           'prerequisito di tutti.')
    for titolo, righe in INTERVENTI:
        h(d, 2, titolo)
        tabella(d, [['#', 'Dove', 'Che cosa fare']] + righe, [0.45, 2.35, 4.0])

    # ------------------------------------------------------------------- 8
    h(d, 1, 'Gli interventi comuni')
    tabella(d, [['#', 'Intervento', 'Dettaglio']] + COMUNI, [0.45, 1.9, 4.45])

    h(d, 1, 'Difetti incontrati nella ricognizione')
    par(d, 'Non fanno parte dell’adeguamento, ma stanno nel codice che l’adeguamento tocca: '
           'conviene correggerli insieme.')
    tabella(d, DIFETTI, [2.3, 2.3, 2.2])

    h(d, 1, 'Punti aperti')
    tabella(d, APERTI, [0.6, 5.0, 1.2])

    h(d, 1, 'Ordine di realizzazione')
    voce(d, 'Primo — la base.', 'Indici, risolutore, lettura dello stato ANSC e colonna «Stato '
         'ANSC» nell’elenco di nascite e decessi; regole dei pulsanti. Da qui gli atti digitali '
         'si riconoscono a colpo d’occhio.')
    voce(d, 'Secondo — l’identificativo dell’atto.', 'Il campo nella linguetta «Estremi '
         'pratica» delle pagine P1-P10, P15.')
    voce(d, 'Terzo — l’identificativo del soggetto.', 'Il blocco nella linguetta «Estremi '
         'anagrafici» delle pagine P1-P14.')
    voce(d, 'Quarto — la consultazione di ANSC.', 'Quando cercaEventiAnsc è nel contratto del '
         'concentratore e la pagina di recupero è disponibile.')


# ------------------------------------------------------------------ interventi
def registro(fe, ctrl, be, extra_fe=(), extra_be=(), elenco=None, pulsanti=None):
    righe = [
        ['1', fe + ' — linguetta «Estremi pratica»', 'Riga nuova «Identificativo ANSC '
         'dell’atto» (S-1…S-4), con lo script che spegne gli altri campi (S-3).'],
        ['2', fe + ' — linguetta «Estremi anagrafici»', 'Blocco «Tipo identificativo», '
         '«Identificativo», «Ruolo nell’atto» (S-6…S-9).'],
        ['3', ctrl, 'Campi nuovi nel modello del form; validazione: l’identificativo da solo è '
         'una ricerca completa (oggi la validazione degli estremi pretende la quaterna); '
         'parametri `idAnsc`, `tipoIdentificativo`, `identificativo`, `ruoloSoggetto` nella '
         'chiamata al back-end.'],
        ['4', be, 'In testa ai casi «Estremi Pratica» ed «Estremi Anagrafici»: se ci sono i '
         'parametri nuovi, risolutore e poi ramo «per ID_ATTO» o ramo «Codice Individuale» '
         '(R-1).'],
    ] + list(extra_fe) + list(extra_be)
    righe.append([str(len(righe) + 1), elenco or (fe + ' — elenco'),
                  'Cella «Numero Atto Esteso» e colonna «Stato ANSC» (S-11…S-13); stato ANSC '
                  'letto con statoAnscPerAtti dopo la query.'])
    righe.append([str(len(righe) + 1), pulsanti or (fe + ' — pulsanti'),
                  'Abilitazione secondo lo stato ANSC (tabella dei pulsanti, S-15, S-16).'])
    righe.append([str(len(righe) + 1), 'Consultazione di ANSC', 'Avviso con CERCA IN ANSC '
                  'sull’elenco vuoto dopo una ricerca per identificativo (C-1…C-5).'])
    return righe


INTERVENTI = [
    ('P1 Gestione Nascite', registro(
        'gestioneNascita.html :300-379', 'GestioneNascitaController.java: '
        'validaRicercaEstremiPratica :448-485, callRicerca :585-643',
        'nascita-be GestioneAttoNascitaContoller.java :222 (switch :233, estremi pratica '
        ':239-298); AttoNascitaRepository: nuova query per ID_ATTO',
        elenco='gestioneNascita.html :404-419; perform() :482 (numero esteso ricomposto '
        ':500-505)', pulsanti='gestioneNascita.html :472-485; valore della riga :426')),
    ('P2 Gestione Decessi', registro(
        'gestioneDecessi.html :295-351', 'GestioneDecessiController.java: parametri '
        ':478-509, chiamata :511',
        'decessi-be GestioneAttoContoller.java :181; AttoDecessoRepository :61-77 e nuova query '
        'per ID_ATTO', elenco='gestioneDecessi.html :378-391 (intestazione «Numero Esteso '
        'Atto»); numero esteso ricomposto :435-442', pulsanti='gestioneDecessi.html :444-458')),
    ('P3 Gestione Atti Matrimonio', registro(
        'gestioneAttiMatrimonio.html :305-426', 'GestioneAttiMatrimonioController.java: '
        'cercaByEstremiPratica e cercaByEstremiAnagrafici :1215-1275, parametri :297-372',
        'matrim-be GestioneAttoContoller.java :204; AttoMatrimonioRepository :70-110 e nuova '
        'query per ID_ATTO; per gli estremi anagrafici di oggi le query native di '
        'Constant.java :920-995 non cambiano',
        elenco='gestioneAttiMatrimonio.html :464-471 (numero esteso da matrim-be :551)',
        pulsanti='gestioneAttiMatrimonio.html :507-521; FINALIZZA ATTO per gli atti digitali: '
                 'RA-08')),
    ('P4 Gestione Atti Unione Civile', registro(
        'gestioneAttiUnioni.html (linguetta Estremi Pratica)', 'GestioneUnioniController.java '
        ':55, chiamata :218; il riempimento a 10 cifre del numero di VERBALE (:294-304) non si '
        'applica all’identificativo',
        'unioni-be GestioneAttoController.java :167; AttoUnioneRepository e '
        'GestioneAttoUnioneRepository :18 (unendi 1 e 2: entrambi intestatari)',
        extra_fe=[['5', 'gestioneAttiUnioni.html — tipo atto VERBALE', 'Con «Numero '
                   'Richiesta» al posto di Numero Atto il campo dell’identificativo resta '
                   'disponibile: il verbale non è un atto ANSC, ma la pagina non lo sa prima '
                   'della ricerca.']],
        elenco='gestioneAttiUnioni.html :425-432', pulsanti='gestioneAttiUnioni.html '
        ':467-482; FINALIZZA ATTO: RA-08')),
    ('P5 Gestione Cittadinanze', registro(
        'gestioneAttiCittadinanza.html :337-400', 'GestioneCittadinanzaController.java :56, '
        'chiamata :311',
        'cittadinanza-be GestioneAttoContoller.java :121; AttoCittadinanzaRepository e '
        'GestioneAttoCittadinanzaRepository; numero esteso :447',
        elenco='gestioneAttiCittadinanza.html :429-442 (tabella già larga: stato ANSC nella '
        'cella del numero, S-12)', pulsanti='gestioneAttiCittadinanza.html :485-499')),
    ('P6 Gestione atti di separazione e divorzio', [
        ['1', 'gestioneAttiSeparazioneDivorzio.html — linguetta Estremi pratica (:378)',
         'Riga «Identificativo ANSC dell’atto» (S-1…S-4). Gli accordi di separazione e '
         'divorzio sono casi d’uso del registro del matrimonio in ANSC (341000-344000, '
         '348000, 349999 in ANSC_03).'],
        ['2', 'gestioneAttiSeparazioneDivorzio.html — linguetta Estremi anagrafici',
         'Blocco dell’identificativo del soggetto (S-6…S-9); intestatari: i due coniugi.'],
        ['3', 'gestioneAttiSeparazioneDivorzio.html — linguetta Dati sentenza (:508)',
         'Nessun intervento: cerca per sentenza, non per atto.'],
        ['4', 'GestioneAttiSeparazioneDivorzioController.java :54 (chiamate :165-180)',
         'Campi nuovi e parametri verso /ricercaPerEstremiPratica e '
         '/ricercaPerEstremiAnagrafici.'],
        ['5', 'divorzi-be RicercaController.java :80 e :237', 'Risolutore all’inizio dei due '
         'endpoint; ramo per ID_ATTO su ATTO_DIVORZIO, ramo per codice individuale riusando il '
         'metodo di /ricercaPerCodiceIndividuale (:330) (R-2).'],
        ['6', 'DivorziConstants.java :148-153 e fragments/tableFragment', 'Colonna «Stato ANSC» '
         'e cella del numero (S-11…S-13): la tabella è costruita da un frammento comune del '
         'modulo, l’intervento vale per tutte le sue tabelle.'],
        ['7', 'gestioneAttiSeparazioneDivorzio.html :632-681', 'Pulsanti secondo lo stato '
         'ANSC.'],
        ['8', 'Consultazione di ANSC', 'Come negli altri registri (C-1…C-5).'],
    ]),
    ('P7 Atti scansionati', [
        ['1', 'attiScansionati.html — linguetta Estremi pratica', 'Riga «Identificativo ANSC '
         'dell’atto»; l’area resta da scegliere, il risolutore la usa come filtro.'],
        ['2', 'attiScansionati.html — linguetta Estremi anagrafici', 'Blocco dell’identificativo '
         'del soggetto, con l’area.'],
        ['3', 'AttiScansionatiController.java (front-end) :49, chiamata :435', 'Parametri '
         'nuovi.'],
        ['4', 'commonsc-be AttiScansionatiController.java :52; AttoSintesiRepository :78-102',
         'Filtro su ATTO_SINTESI.ID_ATTO o CODICE_INDIVIDUALE con i valori del risolutore '
         '(R-3); il filtro di oggi sugli stati 2 e 3 resta.'],
        ['5', 'attiScansionati.html — elenco', 'Cella del numero e colonna «Stato ANSC». Per un '
         'atto digitale la scansione non è il documento dell’atto: il documento è in ANSC (cfr. '
         '[R3]).'],
    ]),
    ('P8 Atti sospesi', [
        ['1', 'attiSospesi.html — linguetta Estremi atto', 'Riga «Identificativo ANSC '
         'dell’atto».'],
        ['2', 'attiSospesi.html — linguette CF e codice individuale', 'Nessun intervento: la '
         'pagina non ha la linguetta «Estremi anagrafici».'],
        ['3', 'AttiSospesiController.java (front-end) :61; commonsc-be /searchAttiSospesi',
         'Filtro su ATTO_SINTESI.ID_ATTO (R-3).'],
        ['4', 'attiSospesi.html — elenco e pulsanti', 'Cella del numero e stato ANSC; ANNULLA '
         'SOSPENSIONE disabilitato per gli atti con stato ANSC 3, 9, 10.'],
    ]),
    ('P9 Gestione annotazioni', [
        ['1', 'gestioneAnnotazioni.html — linguetta Estremi atto (:121)', 'Riga «Identificativo '
         'ANSC dell’atto».'],
        ['2', 'gestioneAnnotazioni.html — linguetta Estremi anagrafici', 'Blocco '
         'dell’identificativo del soggetto.'],
        ['3', 'GestioneAnnotazioniController.java (front-end) :106, chiamata :413',
         'Parametri nuovi.'],
        ['4', 'annotazioni-be GestioneAnnotazioniController.java :45-52', 'Prima della funzione '
         'RicercaAnnotazione: estremiDaIdAnsc, oppure risolviSoggetto per il codice '
         'individuale; i valori vanno nei parametri che la funzione ha già (R-4). La funzione '
         'non cambia.'],
        ['5', 'Constant.java :890 (intestazione dell’elenco)', 'Colonna «Stato ANSC»; se la '
         'funzione non restituisce l’identificativo dell’atto lo stato si cerca dagli estremi '
         '(RA-09).'],
        ['6', 'Annotazioni digitali', 'Le annotazioni formate in ANSC hanno un proprio '
         'identificativo: la ricerca per quello porta all’atto annotato (RA-13).'],
    ]),
    ('P10 Gestione proposte di annotazione', [
        ['1', 'gestioneProposteAnnotazione.html — linguetta Estremi atto', 'Riga '
         '«Identificativo ANSC dell’atto»; area e stato dell’annotazione restano obbligatori.'],
        ['2', 'gestioneProposteAnnotazione.html — linguetta Estremi anagrafici', 'Blocco '
         'dell’identificativo del soggetto.'],
        ['3', 'annotazioni-be GestioneProposteAnnotazioneController.java: /ricercaPerEstremiAtto '
         ':982, /ricercaPerEstremiAnagrafici :821', 'estremiDaIdAnsc prima della funzione '
         'RicercaGestioneAnnotazione; risolviSoggetto e filtro per codice individuale su '
         'GESTIONE_ANNOTAZIONE (R-4).'],
        ['4', 'Constant.java :896', 'Colonna «Stato ANSC» dell’atto annotato.'],
        ['5', 'Rapporto con le notifiche ANSC', 'Le proposte che arrivano da ANSC (R008) sono '
         'altra cosa e si lavorano dove le pone [R2]; questa pagina resta quella delle '
         'proposte di SIPO.'],
    ]),
    ('P11 Gestione pubblicazioni', [
        ['1', 'gestionePubblicazioni.html — linguetta Estremi Pratica', 'Nessun identificativo '
         'ANSC: la pubblicazione di matrimonio non è un evento di ANSC (RA-10).'],
        ['2', 'gestionePubblicazioni.html — linguetta Estremi anagrafici', 'Blocco '
         'dell’identificativo del soggetto, senza la scelta del ruolo (gli sposi sono i soli '
         'soggetti).'],
        ['3', 'GestionePubblicazioniController.java (front-end) :55, chiamata :252; matrim-be '
         'GestionePubblicazioniController.java :46', 'Risoluzione in codice individuale e ricerca '
         'per codice individuale di oggi (R-5).'],
        ['4', 'Copia orfana commonsc-web/gestionePubblicazioni.html', 'Nessun controller la usa: '
         'non va adeguata, conviene toglierla.'],
    ]),
    ('P12 Gestione bassotti', [
        ['1', 'gestioneBassotti.html — linguetta Estremi Atto', 'Nessun identificativo ANSC: il '
         'bassotto non è un evento di ANSC (RA-10).'],
        ['2', 'gestioneBassotti.html — linguetta Estremi anagrafici', 'Blocco '
         'dell’identificativo del soggetto, senza ruolo.'],
        ['3', 'GestioneBassottiController.java (front-end) :46; cittadinanza-be '
         'GestioneBassottiController.java :65', 'Risoluzione in codice individuale e ricerca di '
         'oggi (R-5).'],
    ]),
    ('P13 Selettori di soggetti', [
        ['1', 'Le sette pagine (ricercaSoggettoEstratti, art14Legge9192, inserimentoProcuratore '
         'nei due moduli, riconoscimentoFigli, ricercaSposi, ricercaConiugi, ricercaSoggetto) — '
         'linguetta Estremi anagrafici', 'Blocco dell’identificativo del soggetto, senza ruolo: '
         'il risultato è una persona, non un atto. Nessun identificativo dell’atto.'],
        ['2', 'statocivile-be SoggettoController.java :476 e :531; '
         'SoggettoMatrRepository.ricercaVerificheAnagrafichePageStatoCivile :142',
         'Scheda ANPR e identificativo unico: condizione diretta su ANAG_USR.SOGGETTO nella '
         'query nativa (Constant.java :781). Identificativo ANSC del soggetto: '
         'ANSC_SOGGETTO_IDENTIFICATIVI → MATR_USR.SOGGETTO → codice individuale → stessa query.'],
        ['3', 'Consultazione di ANSC', 'Non si propone: la ricerca R005 delle persone appartiene '
         'al riepilogo dei soggetti del percorso dell’atto [R2], che registra anche l’esito.'],
        ['4', 'Copia orfana statocivile-web/richiestaPubblicazioni/ricercaSposi.html',
         'Nessun controller la usa: non va adeguata.'],
    ]),
    ('P14 Agenda', [
        ['1', 'agenda.html, agendaDivorzi.html — linguetta Estremi anagrafici', 'Blocco '
         'dell’identificativo del soggetto, senza ruolo; facoltativo, a bassa priorità: '
         'l’agenda cerca appuntamenti.'],
        ['2', 'statocivile-be e matrim-be /cercaPrenotazioni; vista V_PRENOTAZIONI',
         'Risoluzione in codice individuale e filtro della linguetta di oggi (R-5).'],
        ['3', 'Identificativo dell’atto', 'Non si applica (RA-10).'],
    ]),
    ('P15 Modelli ISTAT D.4', [
        ['1', 'gestioneModelliD4.html — linguetta Estremi Atto', 'Riga «Identificativo ANSC '
         'dell’atto», a bassa priorità: il modello D.4 si lega all’atto di morte.'],
        ['2', 'statistica-be InserimentoModelloD4D4bisController.java :1282',
         'estremiDaIdAnsc e ricerca di oggi per estremi (R-4).'],
        ['3', 'gestioneModelliD4.html — linguetta Estremi anagrafici', 'Blocco '
         'dell’identificativo del soggetto, senza ruolo.'],
    ]),
]

COMUNI = [
    ['C1', 'Indici', 'IX su ANSC_STATO_ATTO.ID_ANSC; IX su ANSC_SOGGETTO_IDENTIFICATIVI '
     '.ID_SCHEDA_ANPR e .ID_UNICO_NAZIONALE; verifica degli indici di ANAG_USR.SOGGETTO (RA-03).'],
    ['C2', 'Entità e repository', 'Mappatura JPA di sola lettura di ANSC_STATO_ATTO e '
     'ANSC_SOGGETTO_IDENTIFICATIVI nel codice comune, se non già fornita dal componente di '
     'integrazione.'],
    ['C3', 'Risolutore ANSC', 'Le quattro operazioni della tabella dei servizi, in una classe '
     'del codice comune, con i controlli di formato (S-4, S-9) e la variante di '
     'validaIdAttoAnsc senza data.'],
    ['C4', 'Costanti', 'Nomi dei parametri (S-5, S-10), valori di tipoIdentificativo e '
     'ruoloSoggetto, messaggi; un solo punto, non uno per modulo.'],
    ['C5', 'Frammento di pagina', 'La riga dell’identificativo dell’atto, il blocco del '
     'soggetto, la cella del numero e la cella dello stato come frammenti Thymeleaf e uno '
     'script comuni (common/commo-web), inclusi dalle pagine: oggi ogni registro copia il '
     'proprio markup.'],
    ['C6', 'Concentratore', 'cercaEventiAnsc nel contratto ansc-v1.yaml con i criteri del '
     'soggetto (RA-06); rigenerazione della specifica delle API.'],
    ['C7', 'Pagina di recupero', 'Ingresso dalla consultazione con l’identificativo già '
     'valorizzato ([R4], [R5]).'],
    ['C8', 'Prove', 'Per ogni pagina: atto tradizionale, atto digitale firmato, atto digitale '
     'in bozza, pratica senza identificativo; identificativo malformato; soggetto con e senza '
     'codice individuale; ricerca vuota con e senza OTP.'],
]

DIFETTI = [
    ['Difetto', 'Dove', 'Effetto'],
    ['La ricerca anagrafica di ripiego sul nome del neonato assegna il risultato a una variabile '
     'che non viene restituita.', 'nascita-be GestioneAttoNascitaContoller.java :336-344',
     'L’endpoint risponde vuoto quando il ripiego trova qualcosa.'],
    ['numeroProcedimentoPenale è valorizzato con il codice individuale.', 'GestioneNascita'
     'Controller.java (front-end) :609', 'Il parametro è sempre sbagliato; il back-end lo '
     'ignora.'],
    ['Le query con «parziale» mescolano OR e AND senza parentesi.', 'AttoNascitaRepository '
     ':57-60 e AttoDecessoRepository', 'Risultati più ampi del criterio.'],
    ['La linguetta del codice fiscale delle annotazioni è nascosta, il front-end manda ancora '
     'il parametro.', 'gestioneAnnotazioni.html :385-392', 'Parametro ignorato dalla '
     'funzione.'],
]


def intesta(d):
    for r in d.tables[0].rows:
        if len(r.cells) < 2:
            continue
        etichetta = r.cells[0].text.strip().lower()
        valore = {'progetto': 'SIPO — Integrazione con ANSC',
                  'data consegna': DATA}.get(etichetta)
        if valore:
            D.riscrivi_cella(r.cells[1], valore)
    for fatto in D.frontespizio(d, '0.1', NOME):
        print('  ' + fatto)
    storia = D.trova_tabella(d, 'versione', 'sintesi dei cambiamenti')
    for r in list(storia.rows[1:]):
        if not any(c.text.strip() for c in r.cells):
            r._tr.getparent().remove(r._tr)
    D.storia(d, DATA, '0.1', 'Tutti',
             'Prima stesura, dal capitolo 5 dell’analisi su annullamento, cancellazione e '
             'rettifiche. Le 22 pagine di ricerca di stato civile; gli identificativi ANSC e '
             'ANPR e dove stanno; lo standard di rappresentazione (ricerca, elenco, pulsanti, '
             'dettaglio); il risolutore e il raccordo con le ricerche di oggi; la consultazione '
             'di ANSC dopo una ricerca vuota; gli interventi pagina per pagina e comuni; '
             'difetti incontrati; tredici punti aperti.')


if __name__ == '__main__':
    doc = costruisci()
    scrivi(doc)
    intesta(doc)
    doc.save(OUT)
    print('scritto:', os.path.relpath(OUT, BASE))
    cap, tab, fig = D.riepilogo(OUT)
    print('capitoli %d | tabelle %d | figure %d' % (cap, tab, fig))
