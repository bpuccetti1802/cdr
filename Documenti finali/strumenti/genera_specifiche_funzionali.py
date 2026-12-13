# -*- coding: utf-8 -*-
"""Specifiche funzionali dell'integrazione SIPO-ANSC (v0.1, 13/12/2026).

Documento unico e autonomo per la consegna finale, dal template DAD con le sole sezioni
funzionali. Riorganizza per funzione ciò che sta nell'analisi di integrazione v3.68 e nei
documenti di dettaglio; le parti tecniche restano nei deliverable Documentazione dati e
Disegno di dettaglio.

Decisioni dell'utente (13/12/2026): documento unico autonomo; template DAD, sezioni
funzionali; registro ridotto ai punti aperti che toccano le funzioni; figure principali.
Conflitti fra le fonti risolti: (1) la validazione parte dal pulsante VALIDA; (2) la ricerca
degli atti firmati è una voce di menu (area «Certificati» del menu Municipi); (3) un atto
recuperato dalla WebApp entra in SIPO come scheda essenziale; (4) classe di rischio e
priorità proposte, da confermare.
"""
import os
import shutil
import sys

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import docx_comune as D   # noqa: E402
from genera_testo_libero import (BASE, TAGLIA_DA, TEMPLATE, h, par, voce,  # noqa: E402
                                 tabella, testo, _versa)

NOME = 'SPECIFICHE_Funzionali_SIPO-ANSC_v0.1'
OUT = os.path.join(BASE, 'Documenti finali', NOME + '.docx')
DATA = '13/12/2026'
IMG = os.path.join(QUI, 'img')

N_FIG = [0]


def figura(d, rel, pollici, didascalia):
    N_FIG[0] += 1
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(os.path.join(IMG, rel), width=Inches(pollici))
    c = d.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _versa(c, 'Figura %d — %s' % (N_FIG[0], didascalia), dim=9, corsivo=True)


# =========================================================================== testi fissi
GLOSSARIO = [
    ['Acronimo', 'Significato', 'Descrizione'],
    ['ANSC', 'Anagrafe Nazionale dello Stato Civile',
     'Sistema centrale del Ministero dell’Interno in cui si formano gli atti di stato civile '
     'digitali.'],
    ['ANPR', 'Anagrafe Nazionale della Popolazione Residente',
     'Sistema centrale dell’anagrafe; titolare degli identificativi delle persone.'],
    ['SIPO', 'Sistema informativo della popolazione di Roma Capitale',
     'Il gestionale con cui gli uffici di stato civile compilano gli atti.'],
    ['USC', 'Ufficiale dello Stato Civile', 'Chi firma l’atto e ne risponde.'],
    ['UC', 'Caso d’uso ANSC', 'La fattispecie dell’atto come la classifica ANSC (per esempio '
     '«dichiarazione di nascita entro dieci giorni resa dal padre»). Determina dati, '
     'documenti, firmatari e formule richiesti.'],
    ['Modello', 'Modello dell’atto di SIPO', 'La fattispecie dell’atto come la classifica '
     'il Comune. A un Modello possono corrispondere più UC, secondo i dati dell’atto.'],
    ['idAnsc', 'Identificativo nazionale dell’atto', 'Assegnato da ANSC alla validazione.'],
    ['Numero comunale', 'Numero dell’atto nel registro del Comune',
     'Attribuito dal Comune prima della validazione; serie unica per anno.'],
    ['OTP di sessione', 'Codice monouso di accesso ad ANSC',
     'Generato dall’USC sulla WebApp OTP di ANSC con la propria identità digitale; vale '
     'quattro ore e abilita SIPO a chiamare ANSC per suo conto.'],
    ['WebApp', 'Applicazione web di ANSC', 'Consente di formare gli atti direttamente in '
     'ANSC; per alcune funzioni è l’unico canale disponibile.'],
    ['Back-office', 'Back-office dell’integrazione',
     'Applicazione di supervisione, configurazione e gestione delle eccezioni, distinta '
     'dalle maschere di lavoro di SIPO.'],
]

RIFERIMENTI = [
    ['ID', 'Data', 'Versione', 'Documento', 'Descrizione'],
    ['[D1]', '07/12/2026', '3.68', 'ANALISI_Integrazione-ANSC',
     'Analisi tecnico-funzionale dell’integrazione: fonte principale di questo documento.'],
    ['[D2]', '12/12/2026', '1.3', 'ANALISI_Nascite-Gemellari_SIPO-ANSC', 'Parti plurimi.'],
    ['[D3]', '13/11/2026', '0.7', 'ANALISI_Atti-Testo-Libero_SIPO-ANSC',
     'Atti a testo libero e atti senza UC determinabile.'],
    ['[D4]', '14/11/2026', '0.4', 'ANALISI_Annullamento-Cancellazione-Rettifiche_SIPO-ANSC',
     'Cancellazione, annullamento, rettifiche e annotazioni rettificative.'],
    ['[D5]', '11/11/2026', '0.8', 'ANALISI_Certificazioni-Stato-Civile_SIPO-ANSC',
     'Certificazioni degli atti formati in ANSC.'],
    ['[D6]', '10/11/2026', '0.3', 'ANALISI_Recupero-Atti-WebApp_SIPO-ANSC',
     'Atti formati sulla WebApp con numero staccato in SIPO.'],
    ['[D7]', '07/12/2026', '0.4', 'ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC',
     'Ricerca degli atti con gli identificativi ANSC.'],
    ['[D8]', '08/11/2026', '0.6', 'WORKFLOW_Interfacce-SIPO-ANSC',
     'Le pagine del percorso di formazione dell’atto.'],
    ['[D9]', '28/10/2026', '0.11', 'DISEGNO_Back-Office_ANSC', 'Il back-office pagina per pagina.'],
    ['[D10]', '27/11/2026', '0.6', 'PROCESSO_Numerazione-Comunale_SIPO-ANSC',
     'Processo della numerazione comunale.'],
    ['[D11]', '22/10/2026', '0.1', 'PROCESSO_Attestato-Conformita_SIPO-ANSC',
     'Processo dell’attestazione di conformità.'],
    ['[N1]', '—', '—', 'D.P.R. 396/2000', 'Ordinamento dello stato civile.'],
    ['[N2]', '—', '—', 'D.M. 18/10/2022', 'Modalità di funzionamento di ANSC.'],
    ['[A1]', '—', '—', 'Documentazione ANSC (repository italia/ansc)',
     'Contratti dei servizi cooperativi, guide operative, decodifiche, mapping dei casi d’uso.'],
]

STAKEHOLDER = [
    ['Stakeholder', 'Funzioni'],
    ['Operatore di stato civile (sportello)',
     'Compila l’atto nelle maschere di SIPO, cerca i soggetti, carica i documenti, prepara '
     'la pratica per la firma.'],
    ['Ufficiale dello Stato Civile (USC)',
     'Genera l’OTP di sessione, valida l’atto, attesta la conformità dei documenti, firma '
     'l’atto, conferma o rifiuta le notifiche, emette le certificazioni da ANSC.'],
    ['Dichiaranti, comparenti, testimoni',
     'Firmano l’atto, su carta o per posta elettronica, quando l’UC lo prevede.'],
    ['Operatore di supporto (back-office)',
     'Segue le eccezioni per municipio, ricerca gli atti, riconcilia lo stato con ANSC.'],
    ['Amministratore della configurazione',
     'Mantiene casi d’uso, campi, documenti e soggetti per UC, dizionari e riconciliazione '
     'dei valori; attiva le versioni della configurazione.'],
    ['Auditor', 'Consulta tracce, log e storico, senza azioni di modifica.'],
    ['Ministero dell’Interno / Sogei (ANSC)',
     'Gestore del sistema centrale e dei servizi cooperativi; pubblica le revisioni dei '
     'casi d’uso e delle decodifiche.'],
    ['Altri comuni', 'Ricevono e confermano le notifiche generate dagli atti di Roma, e ne '
     'inviano a Roma.'],
]

# Classe di rischio: A alta · B media · C bassa (definizioni del capitolo «Classi di
# rischio» del template). Priorità: Alta · Media · Bassa. Entrambe PROPOSTE.
FUNZIONI = []


def F(cod, titolo, classe, priorita):
    f = dict(cod=cod, titolo=titolo, classe=classe, priorita=priorita, req=[])
    FUNZIONI.append(f)
    return f


def R(f, testo_req, origine):
    n = sum(len(x['req']) for x in FUNZIONI) + 1
    f['req'].append(('SF-%02d' % n, testo_req, origine))


# --------------------------------------------------------------------------- F1
f1 = F('F1', 'Sessione verso ANSC (OTP)', 'B', 'Alta')
R(f1, 'Ogni chiamata ad ANSC avviene per conto dell’USC autenticato, con un OTP di sessione '
      'generato da lui sulla WebApp OTP di ANSC e consegnato a SIPO.', 'RF-7')
R(f1, 'L’OTP si chiede solo quando serve (prima azione verso ANSC senza OTP valido, scadenza '
      'delle quattro ore, invalidazione), non all’accesso a SIPO.', 'RF-7')
R(f1, 'Le pagine mostrano lo stato della sessione e il tempo residuo; un’azione verso ANSC '
      'non si avvia se il tempo residuo è sotto una soglia configurabile (proposta: 15 '
      'minuti).', 'RF-14')
R(f1, 'L’unità di verifica della sessione è l’azione avviata da un comando di SIPO, '
      'qualunque sequenza di chiamate richieda.', 'RF-14')

f2 = F('F2', 'Formazione dell’atto', 'A', 'Alta')
R(f2, 'L’atto si compila nelle maschere di SIPO; ANSC è il passo di formazione, non la '
      'superficie di lavoro.', 'RF-2, RF-6')
R(f2, 'Il percorso vale per tutte le famiglie di atti; il primo rilascio riguarda gli atti di '
      'morte.', 'RF-8')
R(f2, 'Nella pagina di dettaglio i soggetti si cercano in ANSC; per l’intestatario la '
      'ricerca è obbligatoria, il risultato no.', 'RF-16')
R(f2, 'Nel Riepilogo l’UC si determina in automatico dalla configurazione; la scelta '
      'dell’operatore è ammessa solo se la configurazione è ambigua e resta registrata come '
      'tale. Il Riepilogo non si chiude senza UC.', 'RF-11, RF-19')
R(f2, 'Prima della validazione una verifica locale, che non chiama ANSC, segnala i dati '
      'obbligatori dell’UC mancanti; finché mancano non si prosegue.', 'RF-1, RF-3, RF-9')
R(f2, 'La validazione parte dal pulsante VALIDA della pagina di anteprima: deposita l’atto in '
      'ANSC e ne restituisce l’identificativo nazionale. Se ANSC respinge i dati, in ANSC non '
      'resta nulla e si torna ai dati.', 'RF-4, RF-5')
R(f2, 'Se ANSC segnala anomalie superabili, solo l’USC può forzare la validazione, con un '
      'secondo passaggio esplicito; la forzatura resta registrata.', 'D1 «Il codice di '
      'forzatura»')
R(f2, 'Fino alla firma dell’USC si può tornare ai dati; un dato cambiato riporta l’atto in '
      'bozza e richiede una nuova validazione dello stesso atto.', 'D1 «Le quattro fasi»')
R(f2, 'La firma dell’USC è il punto di non ritorno, mostrato prima che l’operatore lo '
      'attraversi; dopo, l’atto non è più modificabile in SIPO.', 'RF-20')
R(f2, 'Con DEFINISCI l’atto passa in SIPO a DEFINITO e, se l’UC la prevede, parte la '
      'comunicazione anagrafica.', 'D1 «Le quattro fasi»')
R(f2, 'Ogni passo aggiorna lo stato dell’atto (fase locale e stato ANSC) e lascia una traccia '
      'con fase, esito e operatore.', 'RF-18, RF-22')
R(f2, 'Una lavorazione interrotta riprende dalla pagina in cui si era fermata, rileggendo '
      'prima lo stato reale in ANSC; un esito incerto si accerta in ANSC, mai ripetendo la '
      'chiamata alla cieca.', 'RNF-1, D1 «Esiti indeterminati»')

f3 = F('F3', 'Documenti dell’atto e attestazione di conformità', 'A', 'Alta')
R(f3, 'L’elenco dei documenti richiesti dipende dall’UC determinato e dalle sue condizioni.',
  'D1 «Gli allegati richiesti dall’UC»')
R(f3, 'I documenti si caricano in SIPO, si trasmettono ad ANSC e si prosegue solo quando ANSC '
      'li ha accettati.', 'RF-17')
R(f3, 'Oltre ai documenti previsti è ammesso allegarne altri, contrassegnati come tali.',
  'RF-21')
R(f3, 'L’USC sceglie i documenti da includere nell’attestazione di conformità e la firma '
      'prima di firmare l’atto.', 'D11')
R(f3, 'I documenti trasmessi restano consultabili da SIPO.', 'RF-17')

f4 = F('F4', 'Numerazione comunale', 'A', 'Alta')
R(f4, 'Il numero comunale si stacca alla pagina di anteprima, prima della validazione, da una '
      'serie unica per anno.', 'D1 «La numerazione comunale»')
R(f4, 'Se la validazione è respinta il numero resta all’atto e si riusa; se l’atto è '
      'abbandonato il numero si scarta.', 'D1 «Esiti indeterminati»')
R(f4, 'Dal back-office si possono richiedere numeri per gli atti da formare fuori dal '
      'percorso ordinario, cercarli, segnarli come utilizzati (con l’identificativo '
      'nazionale) o scartati, e vedere la serie dell’anno con i buchi.', 'D10')

f5 = F('F5', 'Nascite plurime', 'A', 'Media')
R(f5, 'Nel Riepilogo della pratica unica, la conferma divide la pratica in un atto per nato, '
      'stacca i numeri comunali in blocco e prenota gli atti in ANSC.', 'D2')
R(f5, 'Documenti e firmatari si raccolgono per nato, in un pannello per ciascuno.', 'D2')
R(f5, 'Se gli UC dei nati coincidono, gli atti si completano da SIPO un gemello alla volta '
      'nella pagina «Parto plurimo»; se differiscono, si formano sulla WebApp e si '
      'recuperano.', 'D2')
R(f5, 'Lo stato di ciascun gemello si legge dalle tabelle dell’integrazione, aggiornate a ogni '
      'esito; un’azione su un gemello il cui stato è cambiato nel frattempo è rifiutata.', 'D2')

f6 = F('F6', 'Atti a testo libero e atti senza UC', 'A', 'Media')
R(f6, 'Se nessun UC è determinabile, il Riepilogo non consente la conferma e indirizza '
      'l’ufficiale alla WebApp.', 'RF-19, D3')
R(f6, 'SIPO prepara i dati per la WebApp (testo dell’atto, numero comunale staccato) e, al '
      'ritorno, DEFINISCI aggancia l’atto formato in ANSC e lo definisce in SIPO.', 'D3')

f7 = F('F7', 'Formula di celebrazione', 'C', 'Bassa')
R(f7, 'La stampa della formula di celebrazione per matrimoni e unioni civili resta '
      'disponibile anche nel percorso integrato con ANSC.', 'D1 «La formula di celebrazione»')

f8 = F('F8', 'Cancellazione dell’atto in lavorazione', 'A', 'Media')
R(f8, 'La cancellazione di una pratica con atto già validato elimina prima l’atto in ANSC '
      '(stato CANCELLATO) e solo dopo la pratica in SIPO; un esito incerto si accerta in ANSC.',
  'D1, D4')
R(f8, 'La cancellazione scarta il numero comunale.', 'D1')

f9 = F('F9', 'Interventi sull’atto firmato', 'A', 'Media')
R(f9, 'Annullamento e annotazioni rettificative (errore materiale, art. 98; rettifica, art. '
      '95) si fanno in due modi, entrambi disponibili: sulla WebApp con riallineamento in '
      'SIPO, oppure da SIPO.', 'D4')
R(f9, 'La rettifica tecnica (nota tecnica) si fa sulla WebApp; SIPO la riallinea su richiesta, '
      'senza riaprire l’atto.', 'D4')
R(f9, 'La competenza a intervenire su un atto firmato è del comune che lo ha formato.', 'D4')

f10 = F('F10', 'Atti formati sulla WebApp', 'B', 'Media')
R(f10, 'Un atto formato sulla WebApp con un numero staccato in SIPO si ritrova e si aggancia '
       'in SIPO, dopo averne verificato numero, stato e intestatario.', 'D6')
R(f10, 'L’atto recuperato entra in SIPO come scheda essenziale (atto, intestatari, testo), '
       'già definito.', 'D6, decisione del 13/12/2026')

f11 = F('F11', 'Ricerca degli atti', 'B', 'Media')
R(f11, 'Le pagine di ricerca dei registri accettano anche l’identificativo ANSC dell’atto e '
       'gli identificativi del soggetto.', 'D7')
R(f11, 'Una pratica in lavorazione si riprende dal punto in cui il lavoro si è fermato; su un '
       'atto firmato o chiuso ogni azione di modifica è inibita.', 'D7')
R(f11, 'Gli atti firmati in ANSC si cercano e si consultano, in sola lettura, da una voce di '
       'menu dedicata.', 'D7, D5')

f12 = F('F12', 'Certificazione degli atti formati in ANSC', 'B', 'Media')
R(f12, 'La fonte del certificato la decide l’atto: per un atto con identificativo ANSC '
       'certificati, estratti e copie si emettono da ANSC; per gli altri resta SIPO.', 'RF-23')

f13 = F('F13', 'Notifiche, comunicazioni e solleciti', 'A', 'Media')
R(f13, 'Le notifiche ANSC (proposte di annotazione, prese visione) si ricercano, consultano, '
       'confermano o rifiutano una alla volta, nella sessione dell’USC.', 'RF-13')
R(f13, 'Per gli atti formati da Roma si vede se gli altri comuni coinvolti hanno confermato le '
       'proprie notifiche.', 'D1 «Le notifiche»')
R(f13, 'Comunicazioni e solleciti sono consultabili.', 'D1 «Il flusso in ingresso»')

f14 = F('F14', 'Dizionari e riconciliazione dei valori', 'B', 'Media')
R(f14, 'Le decodifiche ANSC si replicano in locale su comando e sono disponibili a tutto SIPO.',
  'RF-10')
R(f14, 'Per ogni decodifica ANSC si dichiara la corrispondenza con i valori di SIPO.',
  'D1 «La riconciliazione dei valori»')

f15 = F('F15', 'Configurazione dei casi d’uso e versionamento', 'B', 'Alta')
R(f15, 'Per ogni tipo atto si configurano gli UC possibili, la condizione e la priorità con '
       'cui si sceglie fra essi, i campi, i documenti e i soggetti di ciascun UC.',
  'RF-9, RF-11')
R(f15, 'La configurazione è versionata: le revisioni ANSC si recepiscono in una versione '
       'nuova, con un rapporto d’impatto, e diventano operative solo con un’attivazione '
       'esplicita.', 'RF-12')

f16 = F('F16', 'Supervisione ed eccezioni', 'B', 'Media')
R(f16, 'Gli atti che non si sono conclusi nel percorso ordinario compaiono in una lista di '
       'eccezioni per categoria, municipio, fase e stato in ANSC, con l’azione di recupero '
       'determinata dallo stato.', 'D1 «La vista di supervisione»')
R(f16, 'Di ogni atto si consulta la storia: passi, esiti, operatori.', 'RF-18')
R(f16, 'Le discordanze fra gli identificativi dei soggetti restituiti da ANSC e quelli in '
       'anagrafe si mostrano e non si sovrascrivono.', 'D9')

f17 = F('F17', 'Continuità operativa', 'B', 'Media')
R(f17, 'Un atto può essere posto in modalità di emergenza: si prepara ma non si firma; il '
       'rientro dichiara il motivo del recupero e ripete la ricerca dei soggetti.', 'RF-15')

RNF = [
    ['Codice', 'Descrizione', 'Implicito/Esplicito'],
    ['RNF-1', 'Nessuna perdita di dati sulle operazioni verso ANSC: un esito incerto si '
              'accerta, non si ripete.', 'Esplicito'],
    ['RNF-2', 'La formazione dell’atto è presidiata dall’USC e non è differibile a un processo '
              'automatico: ANSC richiede l’OTP del singolo ufficiale e la sua firma per singolo '
              'atto.', 'Esplicito'],
    ['RNF-3', 'Volumi: circa 144.000 atti l’anno su tutto lo stato civile di Roma; per il '
              'pilota sugli atti di morte l’ordine di grandezza è 3·10⁴ l’anno [DA VERIFICARE].',
     'Implicito'],
    ['RNF-4', 'Tempo di risposta della verifica locale: proposta p95 inferiore a 2 secondi, '
              'perché l’operatore attende l’esito.', 'Esplicito'],
    ['RNF-5', 'Base dati Oracle 12.2.', 'Esplicito'],
    ['RNF-6', 'Ambiente di esecuzione Kubernetes, descritto nel manuale dedicato.', 'Esplicito'],
    ['RNF-7', 'Modifiche all’esistente: tabelle nuove ammesse; modifiche a tabelle o campi '
              'esistenti solo su proposta approvata.', 'Esplicito'],
    ['RNF-8', 'Lingua italiana in tutte le pagine; terminologia coerente con quella di ANSC per '
              'stati e casi d’uso.', 'Implicito'],
    ['RNF-9', 'Riservatezza: gli atti secretati e i dati particolari seguono le regole del '
              'capitolo «Criteri di riservatezza delle informazioni».', 'Implicito'],
]

APERTI = [
    ['Codice', 'Funzione', 'Questione', 'Con chi'],
    ['OP-22', 'F2', 'Chi, fra i ruoli, è abilitato a firmare l’atto e a riprendere una '
                    'lavorazione, anche in relazione alle deleghe di firma.', 'Comune'],
    ['OP-75', 'F2', 'Con quale identificativo ANSC riconosca l’atto già validato quando lo si '
                    'rivalida dopo una correzione: un errore produce un secondo atto, non un '
                    'errore.', 'Sogei'],
    ['OP-76', 'F2, F3', 'Punti del processo da fissare, fra cui la pagina in cui parte l’invio '
                        'dei documenti e il significato di DEFINISCI.', 'Comune / Analisi'],
    ['OP-78', 'F2', 'Su quale UC si legga l’intestatario nella pagina dei dati, quando il '
                    'Modello indirizza più UC con intestatari diversi.', 'Analisi'],
    ['OP-46', 'F5', 'Con quale identificativo ANSC riconosca, alla validazione, l’atto già '
                    'creato dalla prenotazione dei gemelli: un errore produce un duplicato.',
     'Sogei'],
    ['OP-73', 'F4', 'Se ANSC accetti il numero comunale di sei cifre: il modello evento ne '
                    'dichiara al massimo cinque (vedi anche RW-02).', 'Sogei'],
    ['OP-79', 'F4', 'Funzioni della numerazione oggi senza operazione: registrazione a '
                    'posteriori di un numero usato, passaggio a «Evento acquisito», creazione '
                    'della serie del nuovo anno.', 'Sviluppo'],
    ['OP-106', 'F4', 'I numeri degli atti formati in SIPO non passano dal registro della serie, '
                     'che li conta come buchi.', 'Sviluppo'],
    ['TL-12', 'F6, F10', 'Che cosa fare se l’atto ritrovato porta un numero comunale diverso da '
                         'quello staccato (vedi anche RW-03).', 'Comune'],
    ['OP-43', 'F9', 'Come SIPO venga a sapere di una nota tecnica fatta sulla WebApp, e se e '
                    'come l’ufficiale la firmi.', 'Comune / Sogei'],
    ['AR-10', 'F9', 'Criterio di scelta fra nota tecnica e annotazione per errore materiale per '
                    'gli errori dell’ufficiale.', 'Comune'],
    ['AR-24', 'F9', 'Che cosa accada a un’annotazione depositata e non ancora firmata, se la si '
                    'vuole scartare.', 'Sogei'],
    ['RW-15', 'F10', 'Chi usa la pagina di recupero: consultazione a tutti, aggancio al solo '
                     'ufficiale.', 'Comune'],
    ['CE-02', 'F12', 'Se il Comune possa certificare con ANSC atti formati da altri comuni.',
     'Sogei'],
    ['CE-29', 'F11, F12', 'Quali operatori ricevono la voce di menu degli atti firmati in ANSC.',
     'Comune'],
    ['CE-33', 'F12', 'Pratica, diritti e bollo dei certificati rilasciati da ANSC, e '
                     'conservazione delle consultazioni.', 'Comune'],
    ['OP-38', 'F13', 'Volume delle notifiche in ingresso alla scala di Roma: la conferma è per '
                     'singola notifica.', 'Comune'],
    ['OP-40', 'F13', 'Entro quale termine una notifica vada confermata.', 'Sogei'],
    ['OP-41', 'F13', 'Il flusso di conferma per gli atti registrati con forzatura non è ancora '
                     'implementato in ANSC.', 'Sogei'],
    ['OP-37', 'F15', 'Chi, fra gli USC, è responsabile di attivare una nuova versione della '
                     'configurazione.', 'Comune'],
    ['BO-32', 'F16', 'Se chi tratta le discordanze degli identificativi debba poter dichiarare un '
                     'caso esaminato.', 'Comune'],
    ['OP-42', 'F17', 'Se la WebApp sia ammessa come percorso di riserva quando a non essere '
                     'disponibile è SIPO.', 'Comune'],
    ['OP-48', 'F17', 'Termine massimo di permanenza di un atto in modalità di emergenza.',
     'Comune'],
    ['OP-49', 'F17', 'Base normativa del registro di emergenza.', 'Comune'],
]

CORRISPONDENZA = [
    ['Funzione', 'Dove approfondire'],
    ['F1 Sessione verso ANSC', 'D1, «Sessione OTP e token»; D9, «Il codice di sessione verso '
                               'ANSC»'],
    ['F2 Formazione dell’atto', 'D1, «Il flusso operativo» e «Il processo di gestione dei dati '
                                'ANSC in SIPO»; D8'],
    ['F3 Documenti e conformità', 'D1, «La gestione dei documenti»; D11'],
    ['F4 Numerazione comunale', 'D1, «La numerazione comunale»; D10'],
    ['F5 Nascite plurime', 'D2'],
    ['F6 Atti a testo libero', 'D3'],
    ['F7 Formula di celebrazione', 'D1, «La formula di celebrazione»'],
    ['F8 Cancellazione', 'D1, «Cancellazione Atto in lavorazione»; D4'],
    ['F9 Atto firmato', 'D4'],
    ['F10 Atti formati sulla WebApp', 'D6; D1, «SIPO in relazione alla web app ANSC»'],
    ['F11 Ricerca degli atti', 'D7'],
    ['F12 Certificazione', 'D5'],
    ['F13 Notifiche', 'D1, «Il flusso in ingresso» e «La gestione delle notifiche»'],
    ['F14 Dizionari', 'D1, «Gestione dei dizionari SIPO» e «Gestione dei dizionari ANSC»'],
    ['F15 Configurazione e versionamento', 'D1, «La determinazione dell’UC», «Il versionamento '
                                           'della configurazione»; D9'],
    ['F16 Supervisione', 'D1, «Back-office del componente ANSC»; D9'],
    ['F17 Continuità operativa', 'D1, «Indisponibilità: la modalità di emergenza e il rientro», '
                                 '«La continuità operativa»'],
]


# =========================================================================== scrittura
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
            testo(p, 'Specifiche funzionali')
    return d


def scheda(d, f, scopo, attori, flusso, regole, figure=(), note=None):
    """Una funzione: scopo, attori, flusso, regole, figure, requisiti, punti aperti."""
    h(d, 2, '%s — %s' % (f['cod'], f['titolo']))
    h(d, 3, 'Scopo')
    for s in ([scopo] if isinstance(scopo, str) else scopo):
        par(d, s)
    h(d, 3, 'Attori')
    par(d, attori)
    h(d, 3, 'Il flusso')
    for i, passo in enumerate(flusso, 1):
        if isinstance(passo, tuple):
            voce(d, '%d. %s.' % (i, passo[0]), passo[1])
        else:
            voce(d, '%d.' % i, passo)
    for rel, larg, did in figure:
        figura(d, rel, larg, did)
    h(d, 3, 'Regole funzionali')
    for testa, corpo in regole:
        voce(d, testa, corpo)
    if note:
        par(d, note)
    h(d, 3, 'Requisiti e punti aperti')
    aperti = [r[0] for r in APERTI[1:] if f['cod'] in [x.strip() for x in r[1].split(',')]]
    par(d, 'Requisiti: %s (capitolo «Requisiti Utente»). Classe di rischio proposta: %s. '
           'Punti aperti: %s.' % (', '.join(r[0] for r in f['req']), f['classe'],
                                  ', '.join(aperti) if aperti else 'nessuno'))


def scrivi(d):
    # ---------------------------------------------------------------- 1
    h(d, 1, 'Scopo del documento')
    par(d, 'Il documento descrive le funzioni con cui SIPO forma gli atti di stato civile '
           'nell’Anagrafe Nazionale dello Stato Civile (ANSC) e ne gestisce il ciclo di vita: '
           'che cosa fa ciascuna funzione, chi la usa, in quale ordine si svolge, quali regole '
           'rispetta e a quali requisiti risponde.')
    par(d, 'È un documento autonomo: si legge senza aprire gli altri. Non contiene il disegno '
           'tecnico — tabelle, servizi, contratti delle interfacce — che sta nei deliverable '
           '«Documentazione dati» e «Disegno di dettaglio»; nomina servizi e tabelle solo dove '
           'servono a capire una regola. Per ogni funzione l’appendice indica dove '
           'approfondire.')
    par(d, 'Classe di rischio e priorità dei requisiti sono proposte e vanno confermate con il '
           'Comune.')
    h(d, 2, 'Glossario')
    tabella(d, GLOSSARIO, [1.2, 2.0, 3.7])
    h(d, 2, 'Riferimenti')
    tabella(d, RIFERIMENTI, [0.55, 0.85, 0.65, 2.2, 2.65])

    # ---------------------------------------------------------------- 2
    h(d, 1, 'Contesto di riferimento della Soluzione')
    par(d, 'Dal giorno dell’adesione ad ANSC un atto di stato civile esiste quando è formato '
           'in ANSC e firmato dall’Ufficiale dello Stato Civile: il registro cartaceo non si '
           'usa più. ANSC offre due canali per formare un atto: la propria applicazione web '
           '(WebApp), che copre tutti i casi d’uso, e i servizi cooperativi, che un gestionale '
           'comunale chiama per conto dell’ufficiale.')
    par(d, 'Roma ha scelto il secondo canale. Il sistema è centrato su SIPO: l’operatore '
           'compila l’atto nelle maschere che già conosce, l’atto si salva in SIPO e poi si '
           'forma in ANSC con una sequenza presidiata di passi — validazione, firme, '
           'definizione. ANSC è un passo di finalizzazione dell’atto, non un sottosistema '
           'attorno a cui riorganizzare il lavoro.')
    par(d, 'Tre caratteristiche di ANSC determinano il disegno di tutte le funzioni:')
    voce(d, 'La formazione è presidiata.', 'Ogni chiamata ad ANSC avviene per conto di un '
         'ufficiale autenticato con un codice monouso (OTP) che lui stesso genera, e la firma '
         'è sua, atto per atto. Nessun processo automatico può formare atti.')
    voce(d, 'La validazione crea l’atto.', 'Quando ANSC accetta i dati deposita l’atto e gli '
         'assegna l’identificativo nazionale. Da quel momento l’atto esiste in ANSC e un errore '
         'non si rimedia ripetendo l’operazione, ma riprendendo dallo stato raggiunto.')
    voce(d, 'Il caso d’uso decide tutto.', 'ANSC classifica ogni atto in un caso d’uso (UC), '
         'che determina dati obbligatori, documenti, firmatari e formule. Un Modello di atto di '
         'SIPO può corrispondere a più UC secondo i dati: la scelta dell’UC è il cuore della '
         'configurazione.')
    par(d, 'SIPO non è l’unico canale verso ANSC. Alcune funzioni restano solo sulla WebApp — '
           'la generazione dell’OTP, la nota tecnica, l’annullamento per inefficacia, alcuni '
           'casi d’uso di servizio — e gli atti che SIPO non sa formare si formano lì. Per '
           'questo diverse funzioni di questo documento servono a riallineare SIPO con ciò che '
           'accade sulla WebApp.')
    h(d, 2, 'Perimetro')
    par(d, 'Rientrano nel perimetro tutte le famiglie di atti di stato civile — nascita, morte, '
           'matrimonio, unione civile, cittadinanza e le relative trascrizioni — a partire dal '
           'pilota sugli atti di morte; le funzioni di supporto (numerazione, documenti, '
           'notifiche, certificazione, ricerca) e il back-office di supervisione e '
           'configurazione.')
    par(d, 'Restano fuori: le certificazioni anagrafiche, le funzioni disponibili solo sulla '
           'WebApp (che si usano lì), le comunicazioni automatiche ad altri enti per posta '
           'certificata o protocollo, la predisposizione dell’ambiente di esecuzione.')
    h(d, 2, 'Stati dell’atto')
    par(d, 'Lo stato di un atto si legge su tre piani, che le funzioni tengono allineati.')
    tabella(d, [
        ['Piano', 'Valori principali', 'Chi lo decide'],
        ['Stato in ANSC', 'Bozza · 2 Confermato (validato) · 4 Firmato dal dichiarante · '
                          '11 Firmato per conformità · 5 Firmato da USC (atto formato) · '
                          '9 Cancellato · 3 Annullato · 10 Inefficace', 'ANSC: SIPO lo replica'],
        ['Stato della pratica in SIPO', '1 In lavorazione · 2 Definito · 3 Sospeso · '
                                        '4 Annullato · 5 Cancellato', 'SIPO'],
        ['Fase della lavorazione', 'In lavorazione · UC determinato · Documenti acquisiti · '
                                   'Prevalidato · Validato · Firmato', 'SIPO: dice fin dove è '
                                                                       'arrivato il lavoro'],
    ], [1.6, 3.6, 1.7])
    figura(d, 'specifiche/ciclo_vita_ansc.png', 5.0,
           'Il ciclo di vita dell’atto in ANSC (decodifica ufficiale degli stati).')

    # ---------------------------------------------------------------- 3
    h(d, 1, 'Stakeholder')
    tabella(d, STAKEHOLDER, [2.2, 4.7])
    h(d, 2, 'Caratteristiche di accesso per utenti interni')
    par(d, 'Gli utenti accedono a SIPO con le credenziali di oggi. L’accesso ad ANSC è '
           'personale e passa dall’OTP di sessione dell’ufficiale (funzione F1): un operatore '
           'senza qualifica di ufficiale prepara l’atto, ma validazione, firme, notifiche e '
           'certificazione da ANSC richiedono un ufficiale.')
    par(d, 'Il back-office distingue tre ruoli: operatore di supporto (eccezioni per '
           'municipio, ricerca, riconciliazione dello stato), amministratore (configurazione, '
           'dizionari, versioni, postazioni) e auditor (sola lettura). Chi possa firmare e '
           'riprendere una lavorazione, e con quali deleghe, è da definire (OP-22).')
    h(d, 2, 'Caratteristiche di accesso per utenti esterni')
    par(d, 'Non ci sono utenti esterni. I dichiaranti firmano su carta o tramite il messaggio '
           'di posta elettronica che ANSC invia loro, senza accedere a SIPO.')
    h(d, 2, 'Criteri di riservatezza delle informazioni')
    par(d, 'Gli atti di stato civile contengono dati personali e, in alcuni casi, dati '
           'particolari (per esempio nelle adozioni e nei riconoscimenti). Valgono tre regole: '
           'ogni accesso ad ANSC è dell’ufficiale autenticato e resta tracciato; le tracce '
           'conservano ciò che è stato inviato e da chi, con tempi di conservazione da '
           'definire con il Comune; gli atti secretati restano visibili solo a chi ne ha '
           'titolo secondo le regole di ANSC [DA VERIFICARE: modalità di visualizzazione degli '
           'atti secretati nelle pagine di ricerca].')

    # ---------------------------------------------------------------- 4
    h(d, 1, 'Le funzioni')
    par(d, 'Le funzioni sono diciassette. La F2, la formazione dell’atto, è il percorso '
           'ordinario; le altre lo servono (F1, F3, F4), ne trattano varianti (F5, F6, F7), '
           'intervengono prima o dopo la formazione (F8–F12), gestiscono ciò che arriva da '
           'ANSC (F13) o governano il sistema (F14–F17). Per ciascuna: scopo, attori, flusso, '
           'regole, requisiti e punti aperti.')
    tabella(d, [['Codice', 'Funzione', 'Dove si usa']] + [
        ['F1', 'Sessione verso ANSC', 'Testata delle pagine di SIPO e del back-office'],
        ['F2', 'Formazione dell’atto', 'Maschere di SIPO, pagine nuove di anteprima e firma'],
        ['F3', 'Documenti e attestazione di conformità', 'Riepilogo e pagina di conformità'],
        ['F4', 'Numerazione comunale', 'Anteprima; back-office'],
        ['F5', 'Nascite plurime', 'Riepilogo Atto e pagina «Parto plurimo»'],
        ['F6', 'Atti a testo libero e senza UC', 'Riepilogo, WebApp, ritorno in SIPO'],
        ['F7', 'Formula di celebrazione', 'Stampe di matrimonio e unione civile'],
        ['F8', 'Cancellazione dell’atto in lavorazione', 'Pagine di gestione atti di SIPO'],
        ['F9', 'Interventi sull’atto firmato', 'SIPO e WebApp'],
        ['F10', 'Atti formati sulla WebApp', 'Back-office, pagina di recupero'],
        ['F11', 'Ricerca degli atti', 'Pagine di ricerca dei registri; voce di menu'],
        ['F12', 'Certificazione', 'Ufficio certificati; voce di menu'],
        ['F13', 'Notifiche, comunicazioni e solleciti', 'Back-office'],
        ['F14', 'Dizionari e riconciliazione dei valori', 'Back-office'],
        ['F15', 'Configurazione e versionamento', 'Back-office'],
        ['F16', 'Supervisione ed eccezioni', 'Back-office'],
        ['F17', 'Continuità operativa', 'SIPO e back-office'],
    ], [0.7, 2.9, 3.3])

    # F1 -----------------------------------------------------------------
    scheda(d, f1,
           'Dare a SIPO l’autorizzazione a chiamare ANSC per conto dell’ufficiale, per il tempo '
           'necessario e senza interrompere il lavoro a metà di una sequenza.',
           'Ufficiale dello Stato Civile.',
           [('Richiesta', 'Alla prima azione che richiede ANSC, se non c’è un OTP valido, la '
                          'testata mostra «OTP ANSC assente» e il pulsante RICHIEDI OTP.'),
            ('Generazione', 'L’ufficiale apre la WebApp OTP di ANSC, si autentica con la '
                            'propria identità digitale (SPID, CIE, CNS o smart card) e copia il '
                            'codice.'),
            ('Consegna', 'Incolla il codice nella finestra di SIPO; da quel momento SIPO chiama '
                         'ANSC per suo conto per quattro ore.'),
            ('Uso', 'La testata mostra il tempo residuo: verde, giallo sotto la soglia, rosso se '
                    'assente o non più valido; il pulsante diventa RINNOVA OTP.')],
           [('Nessun accesso automatico.', 'L’OTP non si ottiene da programma: lo genera '
             'sempre l’ufficiale.'),
            ('Soglia di guardia.', 'Un’azione non si avvia se il tempo residuo è sotto la soglia: '
             'si chiede prima un OTP nuovo.'),
            ('Invalidazione.', 'Se ANSC dichiara l’OTP non valido o scaduto, le operazioni si '
             'fermano, si chiede un OTP nuovo e il lavoro riprende dallo stato raggiunto.'),
            ('Due codici diversi.', 'L’OTP di sessione non è il codice della firma remota, che '
             'l’ufficiale inserisce a ogni firma (F2).')],
           [('specifiche/otp_webapp.png', 3.6, 'La WebApp OTP di ANSC: generazione e copia del '
                                               'codice.'),
            ('otp_valido.png', 6.0, 'Lo stato della sessione nella testata.')])

    # F2 -----------------------------------------------------------------
    scheda(d, f2,
           ['Formare in ANSC l’atto compilato in SIPO, con il minor numero di passaggi e senza '
            'che l’operatore lasci le pagine di SIPO.',
            'Il percorso è diviso in quattro fasi. Ciascuna ha una condizione di uscita che va '
            'soddisfatta prima di passare alla successiva.'],
           'Operatore di stato civile (fasi A e B), Ufficiale dello Stato Civile (fasi C e D), '
           'dichiaranti e altri firmatari (fase D).',
           [('Fase A — Dati anagrafici e dettaglio', 'L’operatore sceglie il tipo atto e '
             'compila l’atto. Nella pagina di dettaglio cerca i soggetti in ANSC: per '
             'l’intestatario la ricerca è obbligatoria, il risultato no. La pagina mostra i dati '
             'che ANSC richiede e SIPO non ha; finché mancano non si prosegue.'),
            ('Fase B — Riepilogo', 'SIPO determina l’UC e ne mostra codice e descrizione, i '
             'firmatari previsti (modificabili) e i documenti richiesti, che si caricano e si '
             'trasmettono ad ANSC (F3). Una verifica locale segnala ciò che manca. Se nessun UC '
             'è determinabile si segue la funzione F6.'),
            ('Fase C — Anteprima e VALIDA', 'Si stacca il numero comunale (F4), si mostra il '
             'testo dell’atto e l’ufficiale preme VALIDA: ANSC deposita l’atto (stato 2 '
             'Confermato) e restituisce l’identificativo nazionale. Se ANSC respinge i dati si '
             'torna alle pagine dei dati con l’elenco degli errori.'),
            ('Fase D — Firme e definizione', 'Firmano i dichiaranti, su carta o per posta '
             'elettronica (stato 4); l’ufficiale attesta la conformità dei documenti (stato 11) '
             'e firma l’atto con le credenziali di firma remota (stato 5: l’atto è formato). '
             'Con DEFINISCI la pratica passa in SIPO a Definito e, se l’UC la prevede, parte la '
             'comunicazione anagrafica.')],
           [('Verifica locale prima di ANSC.', 'Intercetta le mancanze prima che un '
             'identificativo nazionale sia consumato. Nel primo rilascio può essere '
             'semplificata, ma non si valida finché i dati obbligatori dell’UC non ci sono.'),
            ('La forzatura.', 'Se ANSC risponde con anomalie superabili, la pagina le mostra e '
             'offre FORZA LA VALIDAZIONE; solo l’ufficiale può farlo, con una conferma '
             'esplicita, e la forzatura resta registrata.'),
            ('Il ritorno ai dati.', 'Fino alla firma dell’ufficiale si può tornare ai dati. Se '
             'un dato cambia l’atto torna in bozza e le firme non sono raggiungibili finché non '
             'lo si valida di nuovo, con lo stesso identificativo nazionale. Dopo le firme dei '
             'dichiaranti il ritorno è consentito solo se tutti possono firmare di nuovo. Se la '
             'correzione cambia l’UC, l’atto validato si elimina e se ne valida uno nuovo [DA '
             'VERIFICARE].'),
            ('Senza firmatari.', 'Se l’UC non prevede firme dei dichiaranti la pagina si salta.'),
            ('Il punto di non ritorno.', 'La firma dell’ufficiale chiude l’atto in SIPO, anche '
             'nello stesso giorno: viene meno la prassi di correggere fino a mezzanotte. Da lì '
             'si interviene solo con gli istituti di ANSC (F9). La pagina lo dichiara prima '
             'della firma.'),
            ('Interruzione e ripresa.', 'Ogni salvataggio registra la pagina raggiunta; una '
             'lavorazione interrotta riprende da lì, dopo aver riletto lo stato reale in ANSC, '
             'che prevale su quello registrato in SIPO.'),
            ('Esiti incerti.', 'Se una chiamata non dà risposta, lo stato si accerta in ANSC '
             'prima di decidere: si adotta l’esito, si ripete il solo passo mancante o si '
             'elimina un duplicato. Una chiamata non si ripete mai alla cieca.'),
            ('Errori di autenticazione e di firma.', 'OTP scaduto o non valido, credenziali di '
             'firma errate: la lavorazione si ferma e riprende dal passo non riuscito.')],
           [('specifiche/workflow.png', 5.4, 'Le pagine di SIPO, i servizi chiamati e i cambi di '
                                             'stato in ANSC e in SIPO.'),
            ('gemellari/gem12_s_anteprima.png', 6.3, 'L’anteprima dell’atto con il pulsante '
                                                     'VALIDA.')])

    # F3 -----------------------------------------------------------------
    scheda(d, f3,
           'Raccogliere i documenti che l’UC richiede, trasmetterli ad ANSC e farli attestare '
           'conformi dall’ufficiale. SIPO adotta il processo già in esercizio presso un altro '
           'grande comune, con i soli adattamenti necessari.',
           'Operatore di stato civile, Ufficiale dello Stato Civile.',
           [('Elenco', 'Nel Riepilogo la pagina elenca i documenti richiesti dall’UC, con la '
                       'loro obbligatorietà, che può dipendere dai dati dell’atto.'),
            ('Caricamento', 'L’operatore carica ciascun documento (PDF, JPG, TIF o P7M), '
                            'firmato digitalmente o scansionato.'),
            ('Trasmissione', 'Il documento si invia ad ANSC, che lo verifica; si prosegue solo '
                             'quando lo stato è «Inserito».'),
            ('Attestazione', 'Dopo la validazione e le firme dei dichiaranti l’ufficiale '
                             'sceglie i documenti da includere nell’attestazione di '
                             'conformità, ne vede l’anteprima e la firma.')],
           [('Documenti in più.', 'Si possono allegare documenti non previsti dall’UC, '
             'contrassegnati come tali: la verifica locale non li conta fra quelli richiesti.'),
            ('Preselezione.', 'Nell’attestazione tutti i documenti sono proposti come '
             'selezionati; l’ufficiale può escluderne.'),
            ('Un documento trasmesso non si modifica.', 'Si sostituisce con uno nuovo.')],
           [('wf3_sch_conformita.png', 5.2, 'La pagina dell’attestazione di conformità.')])

    # F4 -----------------------------------------------------------------
    scheda(d, f4,
           'Attribuire a ogni atto il numero del registro comunale, che ANSC chiede al Comune e '
           'non assegna, senza buchi né duplicati anche con molti operatori al lavoro insieme.',
           'Ufficiale dello Stato Civile; operatore di supporto del back-office.',
           [('Stacco nel percorso ordinario', 'All’apertura dell’anteprima SIPO stacca il '
             'numero successivo della serie dell’anno e lo associa all’atto.'),
            ('Richiesta dal back-office', 'Per un atto da formare fuori dal percorso '
             'ordinario (per esempio sulla WebApp) si richiede uno o più numeri; restano '
             '«Disponibili».'),
            ('Esito', 'Il numero richiesto diventa «Utilizzato», con l’identificativo nazionale '
                      'dell’atto, oppure «Scartato».'),
            ('Consultazione', 'Il back-office mostra i numeri per anno e stato e il riepilogo '
                              'della serie dell’anno corrente e precedente con i buchi.')],
           [('Serie unica per anno.', 'Sei cifre, nessuna distinzione per registro.'),
            ('Riuso dopo un rifiuto.', 'Se ANSC respinge la validazione il numero resta '
             'all’atto e si riusa al tentativo successivo.'),
            ('Abbandono.', 'Se l’atto è cancellato il numero si scarta; uno scarto per errore '
             'si può riportare a «Disponibile».'),
            ('Nuovo anno.', 'La serie del nuovo anno deve esistere dal 1° gennaio, altrimenti '
             'nessun atto si valida.')],
           [('pr6_num_richiesta.png', 5.6, 'Back-office: la richiesta di numeri comunali.')])

    # F5 -----------------------------------------------------------------
    scheda(d, f5,
           'Formare gli atti di un parto plurimo, uno per nato, partendo dall’unica pratica che '
           'SIPO compila per il parto. Ogni nato può essere nato vivo, nato morto o nato vivo e '
           'poi deceduto, e da questo dipende il suo UC.',
           'Operatore di stato civile, Ufficiale dello Stato Civile.',
           [('Riepilogo Atto', 'L’operatore conferma la pratica: SIPO la divide in un atto per '
             'nato, stacca i numeri comunali in blocco e prenota gli atti in ANSC.'),
            ('Un pannello per nato', 'Sotto i dati dell’atto, un pannello per ciascun nato con '
             'documenti e firmatari; si salva pannello per pannello. AVANTI porta alla pagina '
             '«Parto plurimo» quando tutti i pannelli sono completi.'),
            ('Stato omogeneo', 'Se gli UC coincidono, nella pagina «Parto plurimo» ogni '
             'gemello ha una scheda con lo stato dei suoi passi; scelto un gemello, a destra '
             'si aprono le pagine di SIPO del passo di turno (anteprima e VALIDA, firme, '
             'conformità, firma dell’ufficiale).'),
            ('Stato eterogeneo', 'Se gli UC differiscono, gli atti si formano sulla WebApp: '
             'SIPO prepara per ciascun gemello i dati da riportare e il testo, poi recupera da '
             'ANSC l’atto formato.'),
            ('Definizione', 'DEFINISCI IN SIPO definisce gli atti firmati; CANCELLA PRATICA è '
                            'ammesso finché nessun atto è firmato.')],
           [('Lo stato dei gemelli si legge in SIPO.', 'Le schede non chiamano ANSC: leggono lo '
             'stato che SIPO registra a ogni esito, e si aggiornano a ogni azione '
             'dell’operatore.'),
            ('Concorrenza.', 'Se nel frattempo un altro operatore ha fatto un passo sullo stesso '
             'gemello, l’azione è rifiutata con «stato cambiato» e la scheda si aggiorna.'),
            ('Testo dell’atto.', 'Il testo con le formule dei gemelli lo compone SIPO e lo '
             'trasmette ad ANSC alla validazione.')],
           [('gemellari/gem13_navigazione.pptx.png', 6.3, 'Le pagine del parto plurimo nei due '
                                                          'casi.')])

    # F6 -----------------------------------------------------------------
    scheda(d, f6,
           'Formare gli atti che SIPO non sa formare in automatico — atti a testo libero e atti '
           'per cui nessun UC è determinabile — senza perdere in SIPO né il lavoro fatto né la '
           'traccia dell’atto.',
           'Operatore di stato civile, Ufficiale dello Stato Civile.',
           [('Riepilogo senza UC', 'Il Riepilogo segnala che l’atto non ha un UC: CONFERMA è '
             'inibito, è attivo DATI PER ANSC.'),
            ('Dati per ANSC', 'SIPO stacca il numero comunale e mostra il testo dell’atto e i '
                              'dati da riportare, con i comandi di copia.'),
            ('WebApp', 'L’ufficiale forma e firma l’atto sulla WebApp, con il numero staccato.'),
            ('Ritorno', 'Con DEFINISCI SIPO ritrova l’atto in ANSC, lo aggancia alla pratica e '
                        'la definisce; non importa i dati.')],
           [('In attesa della WebApp.', 'Finché l’atto non torna, la pratica resta in '
             'lavorazione in SIPO con lo stato «Attesa WebApp».'),
            ('Le trascrizioni.', 'Seguono la stessa strada.'),
            ('Numero diverso.', 'Se l’atto ritrovato porta un numero diverso da quello staccato '
             'la regola è da stabilire (TL-12).')],
           [('testo_libero/strategia_adottata.png', 5.0, 'La strada per gli atti che SIPO non '
                                                         'gestisce in automatico.')])

    # F7 -----------------------------------------------------------------
    scheda(d, f7,
           'Mettere a disposizione dell’ufficiale il testo da leggere durante il rito di '
           'matrimonio o di unione civile.',
           'Ufficiale dello Stato Civile.',
           [('Stampa', 'Dalle stampe della pratica pronta per il rito si ottiene la formula di '
                       'celebrazione, come oggi.'),
            ('Finestra', 'In alternativa, dalle pagine di finalizzazione un pulsante FORMULA DI '
                         'CELEBRAZIONE mostra il testo a video, con la possibilità di stamparlo.')],
           [('Non è una formula ANSC.', 'Il testo è fisso nel modello di stampa di SIPO e '
             'riporta i nomi degli sposi o delle parti.'),
            ('Compatibilità.', 'Il nuovo percorso deve continuare a riconoscere la pratica come '
             'pronta per il rito, perché la stampa resti disponibile.')],
           [('formula_celebrazione/due_modalita.pptx.png', 5.2, 'Le due modalità di accesso alla '
                                                                'formula di celebrazione.')])

    # F8 -----------------------------------------------------------------
    scheda(d, f8,
           'Eliminare una pratica abbandonata prima della firma dell’ufficiale, lasciando '
           'coerenti SIPO, ANSC e la numerazione.',
           'Operatore di stato civile, Ufficiale dello Stato Civile (se l’atto è validato).',
           [('Avvio', 'Dalle pagine di gestione atti l’operatore sceglie la pratica e preme '
                      'CANCELLA PRATICA, poi conferma.'),
            ('ANSC', 'Se l’atto è già validato, SIPO lo cancella prima in ANSC (stato 9 '
                     'Cancellato).'),
            ('SIPO', 'Solo a cancellazione riuscita la pratica si cancella in SIPO e il numero '
                     'comunale si scarta.')],
           [('Prima della firma dell’ufficiale.', 'Dopo, l’atto si annulla con gli strumenti '
             'della F9.'),
            ('Esito incerto.', 'Se la cancellazione in ANSC non dà risposta, se ne accerta '
             'l’esito prima di procedere.'),
            ('Atto senza identificativo nazionale.', 'Si cancella solo in SIPO.')],
           [('cancella_pratica/Diapositiva1.png', 3.6, 'La cancellazione di una pratica in '
                                                       'lavorazione.')])

    # F9 -----------------------------------------------------------------
    scheda(d, f9,
           'Correggere o annullare un atto già firmato con gli istituti che ANSC prevede, '
           'tenendo SIPO allineato.',
           'Ufficiale dello Stato Civile del comune che ha formato l’atto.',
           [('Annullamento', 'Annotazione per rettifica di tipo annullamento: l’atto passa in '
                             'ANSC allo stato Annullato.'),
            ('Annotazioni rettificative', 'Per errore materiale (art. 98) o per rettifica '
             '(art. 95): si compone l’annotazione con la formula e il dettaglio della '
             'correzione, la si valida e la firma l’ufficiale.'),
            ('Due percorsi', 'Per entrambe si può operare sulla WebApp e poi riallineare SIPO '
             'con RIALLINEA DA ANSC, oppure formarle da SIPO.'),
            ('Rettifica tecnica', 'La nota tecnica si fa solo sulla WebApp; SIPO, dal pulsante '
             'RETTIFICA TECNICA, guida l’ufficiale e poi rilegge l’atto da ANSC e aggiorna i '
             'propri dati senza riaprire l’atto.')],
           [('Competenza.', 'Interviene il comune che ha formato l’atto.'),
            ('Nessuna modifica diretta.', 'L’atto firmato non si riapre in SIPO: la vecchia '
             'rettifica in giornata non è più disponibile per gli atti formati in ANSC.'),
            ('Atti cartacei.', 'Le annotazioni sugli atti del registro cartaceo seguono il caso '
             'd’uso dedicato di ANSC.')],
           [('annullamento/mappa_azioni.png', 6.0, 'Le azioni possibili secondo lo stato '
                                                   'dell’atto.')])

    # F10 ----------------------------------------------------------------
    scheda(d, f10,
           'Riportare in SIPO gli atti formati interamente sulla WebApp con un numero comunale '
           'staccato in SIPO, così che SIPO sappia che esistono.',
           'Ufficiale dello Stato Civile (aggancio); operatori del back-office (consultazione).',
           [('Elenco', 'La pagina del back-office elenca i numeri in attesa e gli atti '
                       'ritrovati in ANSC, con l’esito dell’abbinamento: abbinabile, senza '
                       'numero SIPO, incoerente, non firmato, annullato o cancellato, già in '
                       'SIPO.'),
            ('Aggancio', 'L’ufficiale apre un atto abbinabile: SIPO lo rilegge da ANSC e, alla '
                         'conferma, crea la scheda essenziale e segna il numero come '
                         'utilizzato.'),
            ('Esito', 'La pagina riporta che cosa è stato registrato.')],
           [('Scheda essenziale.', 'L’atto entra in SIPO con atto, intestatari e testo, già '
             'definito; i dati di dettaglio restano in ANSC.'),
            ('Controlli.', 'Numero comunale, stato firmato e intestatario devono coincidere.'),
            ('Anagrafe.', 'Per un atto recuperato SIPO non comunica nulla ad ANPR: lo fa ANSC.'),
            ('Numeri non usati.', 'Un numero richiesto e non usato passa a «Scartato» dopo un '
             'numero di giorni configurabile.')],
           [('recupero/bo_rec_elenco.png', 5.0, 'Back-office: gli atti formati sulla WebApp da '
                                                'agganciare.')])

    # F11 ----------------------------------------------------------------
    scheda(d, f11,
           'Ritrovare un atto anche con gli identificativi di ANSC, e aprirlo nel modo giusto '
           'secondo il suo stato.',
           'Operatori e ufficiali di stato civile.',
           [('Pratiche in lavorazione', 'Le pagine di ricerca dei registri accettano anche '
             'l’identificativo ANSC dell’atto e, negli estremi anagrafici, gli identificativi '
             'del soggetto. Una pratica in lavorazione si riprende dal punto in cui il lavoro '
             'si è fermato.'),
            ('Atti firmati o chiusi', 'Dalle stesse pagine un atto firmato, annullato o '
             'cancellato si apre solo in visualizzazione (VISUALIZZA IN ANSC).'),
            ('Atti firmati in ANSC', 'Una voce di menu dedicata cerca gli atti in ANSC per '
             'estremi dell’atto o per soggetto e li mostra in sola lettura.')],
           [('Prima SIPO, poi ANSC.', 'Se la ricerca per identificativo non trova nulla in SIPO, '
             'la pagina propone CERCA IN ANSC.'),
            ('Modifica inibita.', 'Su un atto firmato o chiuso ogni azione di modifica è '
             'inibita, anche nei servizi.'),
            ('Voce di menu.', 'La ricerca degli atti firmati è la terza voce dell’area '
             '«Certificati» del menu dei Municipi, «Certificati ANSC», condivisa con la '
             'certificazione (F12).'),
            ('Atti tradizionali.', 'Gli atti del registro cartaceo si cercano come oggi.')],
           [('ricerche_ansc/due_modalita.pptx.png', 5.8, 'Le due modalità di ricerca. La pagina '
                                                         'degli atti firmati si apre dalla '
                                                         'voce «Certificati ANSC».')])

    # F12 ----------------------------------------------------------------
    scheda(d, f12,
           'Emettere certificati, estratti e copie integrali degli atti formati in ANSC dalla '
           'fonte corretta.',
           'Ufficiale dello Stato Civile; operatori dell’ufficio certificati.',
           [('Ricerca', 'Dalla voce «Certificati ANSC» l’ufficiale cerca l’atto in ANSC.'),
            ('Scelta', 'Sceglie il tipo di documento fra quelli che ANSC dichiara emettibili '
                       'per l’atto.'),
            ('Emissione', 'ANSC restituisce il documento in PDF; SIPO lo mostra e lo registra.')],
           [('Instradamento per atto.', 'Un atto con identificativo ANSC si certifica da ANSC; '
             'un atto del registro tradizionale con il formulario di SIPO. Non sceglie '
             'l’operatore.'),
            ('Firma.', 'Il certificato semplice esce con il sigillo del Ministero e un codice '
             'di verifica; estratto per riassunto e copia integrale richiedono la firma remota '
             'dell’ufficiale.'),
            ('Ogni richiesta è un’emissione.', 'ANSC non offre un’anteprima del certificato '
             'fra i servizi cooperativi.'),
            ('Ufficio certificati.', 'Le richieste di certificati di stato civile allo sportello '
             'seguono lo stesso instradamento.')],
           [('certificazioni/instradamento.png', 5.6, 'Dalla richiesta al documento: la fonte la '
                                                      'decide l’atto.')])

    # F13 ----------------------------------------------------------------
    scheda(d, f13,
           ['Lavorare ciò che ANSC invia al Comune: notifiche da confermare o rifiutare, '
            'comunicazioni, solleciti.',
            'La conferma di una notifica è un atto di volontà dell’ufficiale: collega '
            'l’annotazione all’atto e sblocca la comunicazione anagrafica. Finché tutte le '
            'notifiche generate da un atto non sono confermate dai comuni coinvolti, '
            'l’anagrafe non riceve nulla; un solo rifiuto annulla gli effetti anagrafici.'],
           'Ufficiale dello Stato Civile; addetti all’archivio e alla posta certificata.',
           [('Scarico', 'Le notifiche si scaricano da ANSC e si presentano per operatore e per '
                        'stato.'),
            ('Dettaglio', 'L’ufficiale apre la notifica, vede l’atto e l’annotazione proposta.'),
            ('Decisione', 'Conferma o rifiuta, una notifica alla volta, nella propria sessione.'),
            ('Atti di Roma', 'Per gli atti formati da Roma una seconda sezione mostra se gli '
                             'altri comuni hanno confermato le proprie notifiche.')],
           [('Tre situazioni.', 'Roma detiene l’atto primario digitale (proposta di '
             'annotazione); Roma è comune di residenza (presa visione); Roma ha formato l’atto '
             'e il primario è cartaceo (ANSC notifica a Roma stessa, che conferma e invia '
             'l’annotazione per posta certificata al comune che detiene il registro).'),
            ('Niente conferme massive.', 'Ogni conferma è una decisione distinta.'),
            ('Comunicazioni ad altri enti.', 'Si consultano; l’invio automatico è fuori '
             'perimetro.')],
           [('specifiche/notifiche_situazioni.png', 5.8, 'Le tre situazioni in cui il Comune '
                                                         'riceve una notifica.')])

    # F14 ----------------------------------------------------------------
    scheda(d, f14,
           'Tenere in SIPO le tabelle di decodifica di ANSC e la corrispondenza fra i loro '
           'valori e quelli di SIPO, così che i dati si traducano senza errori.',
           'Amministratore della configurazione.',
           [('Aggiornamento', 'Su comando dell’amministratore SIPO scarica da ANSC le '
             'decodifiche, tutte o una alla volta, e le carica con la loro validità.'),
            ('Consultazione', 'Il back-office mostra decodifiche, valori e storico degli '
                              'aggiornamenti.'),
            ('Riconciliazione', 'Per ogni decodifica si dichiara a quale valore di SIPO '
                                'corrisponde ciascun valore ANSC.')],
           [('Su comando.', 'L’aggiornamento non è pianificato: lo avvia l’amministratore, '
             'tipicamente quando ANSC pubblica una revisione.'),
            ('Validità.', 'Un valore scaduto non è proposto.'),
            ('Comuni e stati.', 'Comuni, province e stati esteri restano quelli di ANPR, già in '
             'SIPO.'),
            ('Un aggiornamento fallito non ferma il lavoro.', 'La formazione degli atti continua '
             'con le decodifiche già caricate.')],
           [('specifiche/riconciliazione.png', 5.8, 'Back-office: la riconciliazione dei valori.')])

    # F15 ----------------------------------------------------------------
    scheda(d, f15,
           ['Dire al sistema, per ogni tipo atto, quali UC sono possibili, come scegliere fra '
            'essi, e che cosa ciascun UC richiede.',
            'ANSC rivede i casi d’uso in media ogni diciassette giorni: la configurazione non è '
            'un carico iniziale ma un flusso, e va versionata.'],
           'Amministratore della configurazione; USC che attiva le versioni.',
           [('Casi d’uso per tipo atto', 'Per ogni tipo atto si elencano gli UC possibili con '
             'la condizione che li sceglie e la priorità.'),
            ('Campi, documenti, soggetti', 'Per ogni UC si dichiarano i campi con la loro '
             'corrispondenza in SIPO e l’obbligatorietà, i documenti e i soggetti con i '
             'firmatari.'),
            ('Nuova versione', 'Quando ANSC pubblica una revisione si prepara una versione in '
             'bozza, copia della corrente con le sole differenze; un rapporto d’impatto indica '
             'tipi atto coinvolti, campi nuovi senza corrispondenza, UC ritirati.'),
            ('Attivazione', 'Completata la bozza, la si attiva: diventa la versione operativa '
                            'e la precedente resta come storico.')],
           [('Determinazione dell’UC.', 'Vince il primo UC la cui condizione è soddisfatta, in '
             'ordine di priorità; se più UC rispondono a pari titolo l’operatore sceglie fra i '
             'candidati e la scelta resta registrata.'),
            ('Simulazione.', 'Prima di attivare si prova la configurazione su atti reali.'),
            ('Una sola versione operativa.', 'Il ritorno alla precedente è un cambio di stato.'),
            ('Importazione.', 'Le righe proposte dal mapping ufficiale di ANSC si confermano o '
             'si correggono; il lavoro già fatto non si perde a una nuova importazione.')],
           [('specifiche/recepimento.png', 5.6, 'Il recepimento di una revisione ANSC.')])

    # F16 ----------------------------------------------------------------
    scheda(d, f16,
           'Dare a chi supervisiona la lista degli atti che non si sono conclusi nel percorso '
           'ordinario, con lo strumento per chiuderli. Non è la superficie di lavoro, che resta '
           'nelle maschere di SIPO.',
           'Operatore di supporto; auditor in sola lettura.',
           [('Lista delle eccezioni', 'In testa i contatori per categoria; la lista è '
             'filtrabile per municipio, categoria, fase e stato in ANSC.'),
            ('Dettaglio', 'Per l’atto: stato reale letto da ANSC, storia dei passi, ultimo '
                          'errore, soggetti e documenti.'),
            ('Azione', 'Le azioni proposte dipendono dallo stato: riprendere, accertare lo '
                       'stato, correggere, eliminare un duplicato.')],
           [('Categorie.', 'Da riprendere, esiti incerti, scartati in validazione, bloccati su '
             'documento o su soggetto, firma non riuscita, UC non determinato, UC ambiguo, '
             'valore non traducibile, configurazione disallineata, in emergenza da far '
             'rientrare.'),
            ('Nessun ritentativo automatico.', 'Ogni recupero è un’azione presidiata.'),
            ('Identificativi dei soggetti.', 'Una pagina in sola lettura mostra le discordanze '
             'fra gli identificativi restituiti da ANSC e quelli in anagrafe; l’anagrafe si '
             'aggiorna solo se il dato è vuoto.')],
           [('specifiche/supervisione.png', 5.8, 'Back-office: la lista delle eccezioni.')])

    # F17 ----------------------------------------------------------------
    scheda(d, f17,
           'Continuare a lavorare quando ANSC non è raggiungibile, senza formare atti fuori '
           'dalle regole.',
           'Ufficiale dello Stato Civile.',
           [('Ingresso', 'L’ufficiale pone l’atto in modalità di emergenza: riceve un '
                         'identificativo locale e le verifiche che dipendono da ANSC sono '
                         'sospese.'),
            ('Preparazione', 'L’atto si compila e si prepara; le letture verso ANSC restano '
                             'possibili se il servizio lo consente.'),
            ('Rientro', 'Tornato ANSC disponibile, l’atto rientra nel percorso ordinario '
                        'dichiarando il motivo del recupero; la ricerca dei soggetti si '
                        'ripete.')],
           [('Si prepara, non si forma.', 'In emergenza la firma non è mai eseguibile.'),
            ('Termini di legge.', 'La modalità tecnica non sospende i termini per la formazione '
             'degli atti: a questo risponde il registro di emergenza dell’ordinamento, che è '
             'altra cosa.'),
            ('Indisponibilità di SIPO.', 'Se a non essere disponibile è SIPO, la strada è da '
             'decidere (OP-42).')],
           [('specifiche/emergenza.png', 5.6, 'La modalità di emergenza e il rientro.')])

    # ---------------------------------------------------------------- 5
    h(d, 1, 'Requisiti Utente')
    par(d, 'Nel presente capitolo sono declinati i requisiti utente soddisfatti dal sistema. '
           'Il primo livello è l’area, il secondo la funzione, il terzo il requisito puntuale. '
           'La colonna «Origine» rimanda ai requisiti RF dell’analisi di integrazione [D1] o '
           'al documento di dettaglio da cui il requisito deriva.')
    par(d, 'Classe di rischio e priorità sono proposte: la classe segue le definizioni del '
           'capitolo «Classi di rischio» (A per le funzioni che formano o modificano un atto, '
           'B per quelle che lo cercano, lo certificano o governano la configurazione, C per la '
           'sola consultazione); la priorità indica l’ordine di realizzazione, a partire dal '
           'percorso ordinario del pilota. Vanno confermate con il Comune.')
    h(d, 2, 'Product Backlog')
    AREA = {'F1': 'Formazione dell’atto', 'F2': 'Formazione dell’atto',
            'F3': 'Formazione dell’atto', 'F4': 'Formazione dell’atto',
            'F5': 'Varianti della formazione', 'F6': 'Varianti della formazione',
            'F7': 'Varianti della formazione',
            'F8': 'Ciclo di vita dell’atto', 'F9': 'Ciclo di vita dell’atto',
            'F10': 'Ciclo di vita dell’atto', 'F11': 'Ciclo di vita dell’atto',
            'F12': 'Ciclo di vita dell’atto', 'F13': 'Flusso in ingresso da ANSC',
            'F14': 'Governo del sistema', 'F15': 'Governo del sistema',
            'F16': 'Governo del sistema', 'F17': 'Governo del sistema'}
    righe = [['Requisito I Livello', 'Requisito II Livello', 'Requisito III Livello',
              'Classe di Rischio', 'Priorità', 'Origine']]
    for f in FUNZIONI:
        for cod, txt, orig in f['req']:
            righe.append([AREA[f['cod']], '%s %s' % (f['cod'], f['titolo']),
                          '%s — %s' % (cod, txt), f['classe'], f['priorita'], orig])
    tabella(d, righe, [1.05, 1.15, 2.85, 0.55, 0.6, 0.75])
    par(d, 'I requisiti RF-3, RF-4, RF-5 e RF-8 dell’analisi [D1] sono formulati con una '
           'terminologia anteriore al percorso in quattro fasi («Verifica», «Finalizza», pilota '
           'sulla sola morte): qui sono riformulati sul percorso attuale (%s, %s) e sul '
           'perimetro esteso a tutte le famiglie di atti.' % (f2['req'][4][0], f2['req'][5][0]))

    # ---------------------------------------------------------------- 6
    h(d, 1, 'Requisiti non funzionali')
    par(d, 'I requisiti non funzionali sono raccolti all’interno della seguente tabella.')
    tabella(d, RNF, [0.8, 4.6, 1.5])

    # ---------------------------------------------------------------- 7
    classi_di_rischio(d)

    # ---------------------------------------------------------------- 8
    h(d, 1, 'Punti aperti funzionali')
    par(d, 'Sono riportati solo i punti aperti che cambiano il comportamento di una funzione. I '
           'codici sono quelli dei documenti di origine, così che si ritrovino lì con il '
           'dettaglio; i punti di natura tecnica restano nei documenti di dettaglio.')
    tabella(d, APERTI, [0.7, 0.8, 4.3, 1.1])

    # ---------------------------------------------------------------- A
    h(d, 1, 'Appendice — Dove approfondire')
    par(d, 'Per ciascuna funzione, i capitoli dei documenti consegnati che la descrivono nel '
           'dettaglio (sigle del paragrafo «Riferimenti»).')
    tabella(d, CORRISPONDENZA, [2.5, 4.4])


def classi_di_rischio(d):
    """Copia dal template il capitolo «Classi di rischio» con le sue definizioni."""
    import copy
    t = docx.Document(TEMPLATE)
    dentro, presi = False, []
    for el in t.element.body.iterchildren():
        if el.tag == qn('w:p'):
            stile = el.find(qn('w:pPr'))
            sid = ''
            if stile is not None and stile.find(qn('w:pStyle')) is not None:
                sid = stile.find(qn('w:pStyle')).get(qn('w:val'))
            testo_el = ''.join(x.text or '' for x in el.iter(qn('w:t'))).strip()
            if sid in ('Heading1', 'Titolo1'):
                if dentro:
                    break
                dentro = testo_el == 'Classi di rischio'
        if dentro and el.tag in (qn('w:p'), qn('w:tbl')):
            presi.append(copy.deepcopy(el))
    assert presi, 'capitolo «Classi di rischio» non trovato nel template'
    sect = d.element.body.find(qn('w:sectPr'))
    for el in presi:
        sect.addprevious(el)
    for p in d.paragraphs:
        if p.text.strip() == 'Calsse A – Alta':
            testo(p, 'Classe A – Alta')
    print('  classi di rischio: %d elementi dal template' % len(presi))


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
             'Prima stesura per la consegna finale: contesto e perimetro, stati dell’atto, '
             'stakeholder e accessi, diciassette funzioni con scopo, attori, flusso, regole e '
             'figure, product backlog con classe di rischio e priorità proposte, requisiti non '
             'funzionali, punti aperti funzionali, corrispondenza con i documenti di dettaglio.')


if __name__ == '__main__':
    doc = costruisci()
    scrivi(doc)
    intesta(doc)
    doc.save(OUT)
    print('scritto:', os.path.relpath(OUT, BASE))
    cap, tab, fig = D.riepilogo(OUT)
    print('capitoli %d | tabelle %d | figure %d | requisiti %d' %
          (cap, tab, fig, sum(len(f['req']) for f in FUNZIONI)))
