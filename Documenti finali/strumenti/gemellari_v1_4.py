# -*- coding: utf-8 -*-
"""Analisi delle nascite gemellari, v1.4 (13/12/2026), dal file reale della v1.3.

Decisioni dell'utente:
- ANSC_SOGGETTO_ATTO non si crea: il parto si legge con una vista (V_ANSC_PARTO_PLURIMO) su
  MATR_USR.ATTO, ATTO_NASCITA_SOGGETTO e ANSC_STATO_ATTO; il testo dell'atto sta in
  MATR_USR.ATTO_TESTO_FORMULATO, gli identificativi del nato in ANSC_SOGGETTO_IDENTIFICATIVI;
- alla divisione ogni atto nasce completo: riga di ANSC_STATO_ATTO legata all'atto SIPO, con
  l'idAnsc della prenotazione e lo stato giusto, righe di ANSC_SOGGETTO_IDENTIFICATIVI e righe
  di ALLEGATO dei documenti richiesti;
- allineamento alla proposta v0.13: AVANTI della pagina dei dati apre «Conferma divisione», si
  atterra su «Parto plurimo» sul gemello 1, il Riepilogo del gemello è la prima pagina di
  destra in entrambi i casi, card a 6 e 4 chip, niente INDIETRO in testata.
Figure: diagrammi_gemellari_v1_4_pptx.py (gem14_*).

    /Library/Developer/CommandLineTools/usr/bin/python3 gemellari_v1_4.py
"""
import os
import re
import sys

import docx

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import docx_comune as D                                             # noqa: E402
from genera_testo_libero import par, voce, tabella                 # noqa: E402
from gemellari_v0_2 import para_che_inizia, figura, codice         # noqa: E402
from gemellari_v0_4 import rifai_voce, riga_di, sostituisci_figura  # noqa: E402
from gemellari_v1_2 import (h, tabella_con, cella, scrivi_prima, heading,  # noqa: E402
                            togli_da_a, pulsanti)

BASE = os.path.dirname(QUI)
IN = os.path.join(BASE, 'ANALISI_Nascite-Gemellari_SIPO-ANSC_v1.3.docx')
OUT = os.path.join(BASE, 'ANALISI_Nascite-Gemellari_SIPO-ANSC_v1.4.docx')
NOME = 'ANALISI_Nascite-Gemellari_SIPO-ANSC'
DATA = '13/12/2026'
IMG = os.path.join(QUI, 'img', 'gemellari')
LARGO = 6.3


def png(nome):
    return os.path.join(IMG, nome)


def riscrivi(d, inizio, testo):
    p = para_che_inizia(d, inizio)
    assert not D.ha_commenti(p._p)
    D.testo_di(p, testo)


# ═══════════════════════════════════════════════ testi nuovi
VISTA = [
    'CREATE OR REPLACE VIEW V_ANSC_PARTO_PLURIMO AS',
    'SELECT NVL(a.ID_LAVORAZIONE_PADRE, a.ID_ATTO)        AS ID_PARTO,',
    '       a.ID_ATTO,',
    '       ns.ID                                       AS ID_NASCITA_SOGGETTO,',
    '       ns.ID_SOGGETTO_INTERESSATO,',
    '       ns.POS_GEMELLO,',
    "       CASE WHEN ns.FLG_NATO_MORTO = 'S'        THEN '2'",
    "            WHEN ns.FLG_MORTO_PREDENUNCIA = 'S' THEN '3'",
    "            ELSE '1' END                           AS ID_TIPO_NASCITA,",
    '       s.ID_UC_ANSC, s.NUMERO_ATTO, s.ID_ANSC,',
    '       s.ID_STATO, s.STATO, s.COD_FASE,',
    '       a.ID_STATO_PRATICA,',
    '       LAG(s.ID_ANSC)  OVER (PARTITION BY NVL(a.ID_LAVORAZIONE_PADRE, a.ID_ATTO)',
    '                             ORDER BY ns.POS_GEMELLO) AS ID_ANSC_GEMELLO_PREC,',
    '       LEAD(s.ID_ANSC) OVER (PARTITION BY NVL(a.ID_LAVORAZIONE_PADRE, a.ID_ATTO)',
    '                             ORDER BY ns.POS_GEMELLO) AS ID_ANSC_GEMELLO_SUCC,',
    '       COUNT(*)        OVER (PARTITION BY NVL(a.ID_LAVORAZIONE_PADRE, a.ID_ATTO))',
    '                                                   AS NUMERO_GEMELLI',
    '  FROM MATR_USR.ATTO a',
    '  JOIN MATR_USR.ATTO_NASCITA_SOGGETTO ns',
    '    ON ns.ID_ATTO_NASCITA = a.ID_ATTO',
    '   AND ns.POS_GEMELLO IS NOT NULL',
    '  JOIN ANSC_STATO_ATTO s',
    '    ON s.ID_ATTO_SIPO = a.ID_ATTO;',
]

CARD = [
    'SELECT v.POS_GEMELLO, v.ID_TIPO_NASCITA, v.ID_ATTO, v.ID_UC_ANSC,',
    '       v.NUMERO_ATTO, v.ID_ANSC, v.ID_STATO, v.STATO, v.COD_FASE,',
    '       s.ULTIMO_ERRORE, s.TS_UPD, v.ID_STATO_PRATICA,',
    '       (SELECT COUNT(*) FROM MATR_USR.ALLEGATO al',
    '         WHERE al.ID_ATTO_SIPO = v.ID_ATTO',
    '           AND al.OJ_ALLEGATO IS NULL) AS N_DOC_DA_CARICARE,',
    '       (SELECT COUNT(*) FROM MATR_USR.ALLEGATO al',
    '         WHERE al.ID_ATTO_SIPO = v.ID_ATTO',
    '           AND al.OJ_ALLEGATO IS NOT NULL) AS N_DOCUMENTI,',
    '       (SELECT COUNT(*) FROM FIRMATARI f',
    '         WHERE f.ID_ATTO_SIPO = v.ID_ATTO) AS N_FIRMATARI,',
    '       (SELECT COUNT(*) FROM FIRMATARI f',
    '         WHERE f.ID_ATTO_SIPO = v.ID_ATTO',
    '           AND f.TY_SOGGETTO = :dichiarante) AS N_DICHIARANTI,',
    '       (SELECT COUNT(*) FROM FIRMATARI f',
    '         WHERE f.ID_ATTO_SIPO = v.ID_ATTO',
    '           AND f.TY_SOGGETTO = :dichiarante',
    '           AND f.CD_STATO_FIRMA = :firmata) AS N_FIRME',
    '  FROM V_ANSC_PARTO_PLURIMO v',
    '  JOIN ANSC_STATO_ATTO s ON s.ID_ATTO_SIPO = v.ID_ATTO',
    ' WHERE v.ID_PARTO = (SELECT x.ID_PARTO',
    '                       FROM V_ANSC_PARTO_PLURIMO x',
    '                      WHERE x.ID_ATTO = :idAtto)',
    ' ORDER BY v.POS_GEMELLO;',
]


def finestra_conferma(d):
    par(d, 'La divisione parte da AVANTI della pagina di inserimento dei dati dei gemelli '
        '(«Dichiarazione Nascita Figli Gemelli», con INDIETRO, GESTIONE DOC. e AVANTI), che '
        'apre la finestra «Conferma divisione». Il Riepilogo Atto di oggi non si apre più per i '
        'gemelli: alla conferma la divisione, i numeri e la prenotazione avvengono in un’azione '
        'sola e si atterra sulla pagina «Parto plurimo», sul gemello 1.')
    h(d, 3, 'La finestra «Conferma divisione»')
    figura(d, png('gem14_s_conferma.png'), LARGO, 'La finestra «Conferma divisione», aperta da '
           'AVANTI della pagina dei dati: i nati con la tipologia di nascita e il caso d’uso ANSC '
           '(ipotesi)')
    par(d, 'Elenca i nati nell’ordine di POS_GEMELLO, con sesso e nome, la tipologia di nascita '
        'ricavata dai due flag di ATTO_NASCITA_SOGGETTO e il caso d’uso ANSC che la '
        'configurazione determina per ciascuno. Sotto, un riquadro dice che cosa succederà: «La '
        'pratica verrà divisa in N atti, uno per ciascun nato», e in quale caso si è — stesso UC '
        'per tutti (stato omogeneo) oppure UC diversi, con la prenotazione sul caso d’uso di '
        'servizio 11999999 (stato eterogeneo). La finestra non scrive nulla.')
    pulsanti(d, [
        ['AVANTI (pagina dei dati)', 'pratica non ancora divisa, dati salvati', '(1) salva i dati '
         'come oggi; (2) determina l’UC di ciascun nato; (3) apre la finestra «Conferma '
         'divisione». Su una pratica già divisa AVANTI non apre la finestra: porta a «Parto '
         'plurimo» sul gemello da cui si è arrivati.', 'nascita-be; configurazione degli UC '
         '(ANSC_CFG_UC), in lettura'],
        ['CONFERMA', 'finestra aperta', '(1) chiude la finestra e disabilita la pagina; (2) esegue '
         'i passi descritti più sotto; (3) apre «Parto plurimo» sul gemello 1, con a destra il '
         'suo Riepilogo; (4) se numeri o prenotazione non riescono, apre «Parto plurimo» con '
         'l’avviso e RECUPERA NUMERI E PRENOTAZIONE (M3).', 'si veda «I passi della divisione»'],
        ['ANNULLA', 'finestra aperta', 'chiude la finestra e lascia la pratica com’è, sulla '
         'pagina dei dati.', '—'],
    ])
    h(d, 3, 'I passi della divisione')


def alla_fine_della_divisione(d):
    h(d, 3, 'Che cosa deve esistere alla fine della divisione')
    par(d, 'Quando la conferma si chiude con esito positivo, ciascun atto creato dalla divisione '
        'deve essere già completo per tutte le pagine che seguono: la card si disegna dallo '
        'store, il Riepilogo del gemello trova documenti e soggetti dell’atto, VALIDA trova '
        'l’idAnsc della bozza. Non si crea alcuna tabella di appoggio per il parto: ogni riga è '
        'legata al suo atto di SIPO con ID_ATTO_SIPO = MATR_USR.ATTO.ID_ATTO, e il parto si legge '
        'con la vista V_ANSC_PARTO_PLURIMO descritta in «Le tabelle».')
    par(d, 'Tutto avviene nella stessa azione del concentratore. Le righe di ANSC_STATO_ATTO '
        'nascono al passo 2, con l’UC, e ricevono il numero comunale al passo 3. La risposta di '
        'R009 /prenota/evento si registra in ANSC_LOG_AUDIT (fase PRENOTAZIONE, con la lista '
        'degli idAnsc), in una transazione propria; poi, in una sola transazione, si completano le '
        'righe dello store e si creano quelle di ANSC_PAYLOAD, ANSC_SOGGETTO_IDENTIFICATIVI e '
        'ALLEGATO per tutti gli atti del parto. Se questa '
        'transazione non riesce non resta alcuna riga a metà: le bozze esistono in ANSC e '
        'RECUPERA NUMERI E PRENOTAZIONE ricostruisce le righe dalla risposta registrata, senza '
        'una seconda prenotazione.')
    par(d, 'ANSC_STATO_ATTO: una riga per atto. Quella del gemello 1 esiste già dalla '
        'compilazione (è la riga della pratica, che ha lo stesso ID_ATTO) e si aggiorna; quelle '
        'dei gemelli 2…N si inseriscono al passo 2. Alla fine della divisione ogni riga ha questi '
        'valori:')
    tabella(d, [
        ['Colonna', 'Valore alla fine della divisione', 'Da dove viene'],
        ['ID_ATTO_SIPO', 'ID_ATTO dell’atto del gemello', 'divisione (PKG_PRATICA.'
         'CREA_ATTI_NASCITA_FIGLI); il nato dell’atto è la riga di ATTO_NASCITA_SOGGETTO con il '
         'suo POS_GEMELLO'],
        ['ID_UC_ANSC', 'caso 1: l’UC comune; caso 2: 11999999', 'determinazione dell’UC (passo 2)'],
        ['COD_ORIGINE_UC, COD_LOGICA', 'AUTOMATICA; la logica che ha scelto l’UC', 'configurazione '
         '(ANSC_CFG_UC)'],
        ['NUMERO_ATTO', 'il numero comunale del gemello', 'stacco (passo 3), nell’ordine di '
         'POS_GEMELLO'],
        ['ID_ANSC', 'l’idAnsc che contiene NUMERO_ATTO', 'risposta di R009 /prenota/evento, '
         'abbinata per numero comunale'],
        ['ID_STATO, STATO', '1, BOZZA', 'ANSC_11; il contratto non dichiara lo stato delle bozze '
         'prenotate [DA VERIFICARE con la prima lettura R005]'],
        ['COD_FASE', 'PRENOTATO', '—'],
        ['COD_PAGINA_RIPRESA', 'RIEPILOGO: la pagina Riepilogo del gemello', '—'],
        ['ID_TIPO_EVENTO, ID_TIPO_CONTENUTO, COD_TIPO_OPERAZIONE, FLG_SECRETATO, '
         'FLG_CASA_COMUNALE, COD_RUOLO_OPERATORE, COD_MUNICIPIO, TS_DECORRENZA, ID_VERSIONE_ANSC, '
         'FLG_EMERGENZA', 'uguali a quelle del gemello 1', 'riga del gemello 1: sono i dati comuni '
         'della pratica'],
        ['ULTIMO_ERRORE, TS_VALIDAZIONE, DATA_VALIDITA_EVENTO, ID_ATTO_CARTACEO, '
         'ID_MOTIVO_RECUPERO, COD_MOTIVO_RECUPERO', 'vuote', 'si valorizzano nei passi '
         'successivi'],
        ['TS_INS, UTENTE_INS (TS_UPD, UTENTE_UPD per il gemello 1)', 'istante e operatore della '
         'conferma', '—'],
    ], [1.9, 2.0, 2.4])
    par(d, 'ANSC_PAYLOAD: una riga per atto, con il modello evento inviato alla prenotazione; la '
        'validazione (caso 1) o il recupero (caso 2) la sostituiscono.')
    par(d, 'ANSC_SOGGETTO_IDENTIFICATIVI: per ciascun atto una riga per ogni soggetto che '
        'SOGGETTI_USECASE prevede per l’UC del gemello (righe operanti, versione in vigore) e '
        'che la pratica valorizza. Il nato è l’intestatario del proprio atto; genitori e '
        'dichiarante sono gli stessi per tutti i gemelli e la ricerca R005 fatta in compilazione '
        'sull’atto della pratica vale per tutti: si copia, non si ripete. Un soggetto obbligatorio '
        'per l’UC (TY_PRESENZA O) che la pratica non valorizza non ha riga, e il Riepilogo del '
        'gemello lo segnala come mancante.')
    tabella(d, [
        ['Colonna', 'Intestatario (il nato)', 'Genitori, dichiarante e altri soggetti'],
        ['ID_ATTO_SIPO', 'l’atto del gemello', 'l’atto del gemello'],
        ['CD_SOGGETTO, TY_SOGGETTO, NM_SOGGETTO, TY_PRESENZA, FG_DICHIARANTE, FG_COMPARENTE, '
         'FG_FIRMATARIO, NR_ORDINAMENTO', 'da SOGGETTI_USECASE dell’UC del gemello',
         'da SOGGETTI_USECASE dell’UC del gemello'],
        ['NOME, COGNOME, SESSO, DATA_NASCITA', 'da ATTO_NASCITA_SOGGETTO del nato', 'dalla riga '
         'dello stesso soggetto sull’atto del gemello 1'],
        ['ID_SOGGETTO_SIPO', 'vuota: il nato ha una riga in MATR_USR.SOGGETTO solo dopo '
         'l’iscrizione anagrafica della definizione; la scrive DEFINISCI IN SIPO',
         'dalla riga del gemello 1 (MATR_USR.SOGGETTO del genitore)'],
        ['CODICE_FISCALE', 'vuota', 'dalla riga del gemello 1'],
        ['ID_ANSC_SOGGETTO, ID_SCHEDA_ANPR, ID_UNICO_NAZIONALE', 'vuote: il nato non esiste '
         'ancora in ANSC né in ANPR; l’identificativo ANSC arriva con la validazione (caso 1) o '
         'con il recupero (caso 2)', 'dalla riga del gemello 1'],
        ['COD_ESITO_RICERCA_ANSC, COD_ESITO_ANSC, ID_AUDIT', 'vuote', 'dalla riga del gemello 1'],
        ['TS_RICERCA, UTENTE_RICERCA', '[DA VERIFICARE] TS_RICERCA è obbligatoria negli script '
         'della base dati, ma per il nato non c’è ricerca: o diventa facoltativa o vi si registra '
         'l’istante della divisione', 'dalla riga del gemello 1'],
        ['TS_INS, UTENTE_INS', 'istante e operatore della conferma', 'istante e operatore della '
         'conferma'],
    ], [1.9, 2.2, 2.2])
    par(d, 'MATR_USR.ALLEGATO: per ciascun atto una riga per ogni documento richiesto dall’UC del '
        'gemello in ALLEGATI_USECASE (righe operanti, versione in vigore): gli obbligatori e i '
        'condizionati la cui condizione i dati della pratica soddisfano. Il documento nasce senza '
        'file: il file si carica nel Riepilogo del gemello. I facoltativi non si creano: si '
        'aggiungono nel Riepilogo. È qui che il nato morto e il nato vivo poi deceduto ricevono il '
        'proprio certificato medico, perché il loro UC lo chiede.')
    tabella(d, [
        ['Colonna', 'Valore alla fine della divisione', 'Da dove viene'],
        ['ID_ATTO_SIPO', 'l’atto del gemello', 'divisione'],
        ['TY_ALLEGATO, DS_TIPO_ALLEGATO', 'tipo ANSC_09 e descrizione del documento',
         'ALLEGATI_USECASE (TY_ALLEGATO, DS_ALLEGATO) dell’UC del gemello; nel caso 2 dell’UC '
         'specifico del nato, non del caso d’uso di servizio (GE-33)'],
        ['FG_TESTO_LIBERO', '0', '—'],
        ['TY_FILE, NM_FILE, OJ_ALLEGATO, CD_HASH', 'vuote', 'caricamento nel Riepilogo del '
         'gemello'],
        ['ID_ANSC_ALLEGATO', 'vuota', 'R001, alla validazione (caso 1)'],
        ['CD_STATO', '[DA VERIFICARE] il processo degli allegati prevede lo stato 0 (locale) per '
         'un file caricato e nessun valore per un documento atteso senza file', '—'],
        ['FG_ATTESTAZIONE, FG_INCLUSO_ATT_CONFORMITA', 'vuote: all’attestazione il documento è '
         'proposto selezionato', '—'],
        ['CD_OPE_INS_DT, TS_INS_DT', 'operatore e istante della conferma', '—'],
    ], [1.9, 2.0, 2.4])
    par(d, 'FIRMATARI non si scrive alla divisione: lo scrive SALVA FIRMATARI nel Riepilogo del '
        'gemello, una riga per ciascun soggetto scelto, che punta alla sua riga di '
        'ANSC_SOGGETTO_IDENTIFICATIVI (ID_SOGGETTO_IDENTIFICATIVI). Il testo dell’atto si compone '
        'subito dopo, con il formulario (passo 5), in MATR_USR.ATTO_TESTO_FORMULATO, una riga per '
        'atto.')


def riepilogo_gemello(d):
    h(d, 2, 'Il Riepilogo del gemello')
    par(d, 'È la pagina Riepilogo del workflow SIPO-ANSC standard [R5], applicata all’atto del '
        'gemello selezionato, ed è la prima pagina di destra di «Parto plurimo» in entrambi i '
        'casi. Mostra i dati del gemello, i documenti e i firmatari del suo atto; documenti e '
        'firmatari si registrano sull’atto come per l’atto singolo, sulle righe che la divisione '
        'ha già creato.')
    figura(d, png('gem14_s_riepilogo.png'), LARGO, 'Stato omogeneo: il Riepilogo del gemello 1, '
           'subito dopo la conferma della divisione (ipotesi)')
    figura(d, png('gem14_s_riepilogo_2.png'), LARGO, 'Stato eterogeneo: il Riepilogo del '
           'gemello 2, nato morto: i documenti richiesti dal suo UC e i firmatari; AVANTI apre i '
           'Dati per la WebApp (ipotesi)')
    par(d, 'In testa la riga «Riepilogo Atto: ID ANSC … - Usecase: … - <descrizione dell’UC>». Il '
        'riquadro «Dati del gemello» riporta posizione, sesso, nome, tipologia di nascita, UC, '
        'numero comunale e stato in ANSC, in sola lettura: i dati si correggono tornando alla '
        'pagina di inserimento con INDIETRO.')
    par(d, 'Il riquadro «Documenti» elenca le righe di MATR_USR.ALLEGATO dell’atto: quelle create '
        'alla divisione per i documenti richiesti dall’UC, con l’asterisco se obbligatori, e '
        'quelle dei facoltativi aggiunti. Ogni documento si carica in SIPO (stato 0, locale). Nel '
        'caso 1 va in ANSC con R001 quando si preme VALIDA nell’Anteprima Atto; nel caso 2 la '
        'pagina Dati per la WebApp lo offre da scaricare, per caricarlo sulla bozza (GE-30).')
    par(d, 'Il riquadro «Firmatari» elenca le righe di ANSC_SOGGETTO_IDENTIFICATIVI dell’atto, '
        'proposte selezionate se FG_FIRMATARIO lo dice: uno, due o nessun dichiarante. Il modo '
        'di firma (elettronico o su carta) non si sceglie qui ma nella pagina Firme dei '
        'dichiaranti; nel caso 2 le firme si raccolgono sulla WebApp.')
    par(d, 'Come nel Riepilogo standard, AVANTI resta inibito finché l’atto non ha i documenti '
        'obbligatori caricati e i firmatari salvati; un riquadro accanto dice che cosa manca. La '
        'chip «Riepilogo» della card è di turno finché il Riepilogo non è completo. Se si '
        'seleziona un’altra card con firmatari modificati e non salvati, la finestra «Modifiche '
        'non salvate» chiede SALVA, NON SALVARE o ANNULLA. Dopo la validazione il Riepilogo del '
        'gemello si apre in sola lettura.')
    pulsanti(d, [
        ['CARICA (+) su un documento', 'documento senza file, o da sostituire; gemello non '
         'validato', '(1) apre la scelta del file (PDF, JPG, TIF, P7M: ANSC_10); (2) controlla '
         'formato e dimensione; (3) scrive il file sulla riga del documento (stato 0, locale); '
         '(4) aggiorna il riquadro delle mancanze e la chip «Riepilogo».', 'MATR_USR.ALLEGATO '
         '(TY_FILE, NM_FILE, OJ_ALLEGATO, CD_HASH, CD_STATO)'],
        ['ELIMINA su un documento', 'file caricato e mai inviato ad ANSC', '(1) chiede conferma; '
         '(2) toglie il file; la riga di un documento richiesto dall’UC resta, senza file; quella '
         'di un facoltativo si cancella; (3) aggiorna le mancanze. Un documento già inviato non '
         'si elimina.', 'MATR_USR.ALLEGATO'],
        ['SALVA FIRMATARI', 'firmatari modificati, gemello non validato', '(1) controlla che i '
         'soggetti obbligatori dell’UC ci siano; (2) registra i firmatari scelti, con stato «da '
         'firmare»; (3) aggiorna le mancanze e la chip «Riepilogo».', 'FIRMATARI '
         '(ID_SOGGETTO_IDENTIFICATIVI, TY_SOGGETTO, CD_STATO_FIRMA); '
         'ANSC_SOGGETTO_IDENTIFICATIVI e SOGGETTI_USECASE in lettura'],
        ['INDIETRO', 'nessuna chiamata in corso', '(1) se ci sono firmatari non salvati chiede '
         'conferma; (2) apre la pagina di inserimento dei dati sul gemello selezionato; la '
         'divisione non si annulla. Al salvataggio dei dati il testo si ricompone e la pagina '
         'riapre «Parto plurimo» sullo stesso gemello.', 'nascita-be; ATTO_TESTO_FORMULATO'],
        ['AVANTI', 'documenti obbligatori caricati e firmatari salvati', '(1) ricontrolla le '
         'mancanze; (2) apre a destra la pagina successiva: Anteprima Atto nel caso 1, Dati per '
         'la WebApp nel caso 2; (3) aggiorna COD_PAGINA_RIPRESA.', 'ALLEGATO, FIRMATARI in '
         'lettura; ANSC_STATO_ATTO.COD_PAGINA_RIPRESA'],
    ])


def vista(d):
    h(d, 3, 'La vista V_ANSC_PARTO_PLURIMO')
    par(d, 'Il parto non ha una tabella propria. SIPO lega già gli atti dei gemelli fra loro '
        '(ATTO.ID_LAVORAZIONE_PADRE verso l’atto del gemello 1, vuoto sul gemello 1) e ciascun '
        'atto al suo nato (ATTO_NASCITA_SOGGETTO, con POS_GEMELLO e i due flag dello stato); lo '
        'store ha per ogni atto UC, numero comunale, idAnsc e stato. La vista unisce le tre '
        'tabelle e calcola ciò che altrimenti si sarebbe copiato: il parto, la tipologia di '
        'nascita, il numero dei gemelli e gli idAnsc dei gemelli adiacenti.')
    tabella(d, [
        ['Colonna della vista', 'Da dove viene', 'Uso'],
        ['ID_PARTO', 'ATTO.ID_LAVORAZIONE_PADRE, o ATTO.ID_ATTO sul gemello 1', 'raggruppa il '
         'parto: è l’ID_ATTO del gemello 1'],
        ['ID_ATTO', 'ATTO.ID_ATTO', 'l’atto del gemello; = ANSC_STATO_ATTO.ID_ATTO_SIPO'],
        ['ID_NASCITA_SOGGETTO, ID_SOGGETTO_INTERESSATO', 'ATTO_NASCITA_SOGGETTO', 'il nato in '
         'SIPO; ID_SOGGETTO_INTERESSATO si valorizza con l’iscrizione anagrafica'],
        ['POS_GEMELLO', 'ATTO_NASCITA_SOGGETTO.POS_GEMELLO', 'ordine di nascita = '
         'progressivoGemello'],
        ['ID_TIPO_NASCITA', 'calcolata dai due flag del nato', 'ANSC_107 = tipoNascitaSoggetto: 1 '
         'nato vivo, 2 nato morto, 3 nato vivo poi deceduto'],
        ['ID_UC_ANSC, NUMERO_ATTO, ID_ANSC, ID_STATO, STATO, COD_FASE', 'ANSC_STATO_ATTO', 'card '
         'e comandi di testata'],
        ['ID_STATO_PRATICA', 'ATTO', 'chip «Definito in SIPO»'],
        ['ID_ANSC_GEMELLO_PREC, ID_ANSC_GEMELLO_SUCC', 'calcolate: ID_ANSC del gemello che '
         'precede e che segue nell’ordine di nascita', 'elenchi dei fratelli, nel modello evento e '
         'nel testo dell’atto'],
        ['NUMERO_GEMELLI', 'calcolata: righe del parto', 'numeroGemelli'],
    ], [2.0, 2.2, 2.1])
    codice(d, VISTA)
    par(d, 'Una riga del nato per atto. [DA VERIFICARE] La vista presuppone che, dopo la '
         'divisione, ciascun atto abbia in ATTO_NASCITA_SOGGETTO la sola riga del proprio nato, '
         'con il POS_GEMELLO della pratica (GE-07): il corpo di PKG_PRATICA.'
         'CREA_ATTI_NASCITA_FIGLI non è fra le sorgenti. Se la procedura copiasse su ogni atto '
         'tutti i nati, la vista va ristretta al nato dell’atto.')
    par(d, 'Nessuna copia da tenere allineata. Identità, posizione e stato del gemello si '
         'leggono dove già stanno: se la validazione cambiasse l’idAnsc di un atto (GE-02) gli '
         'elenchi dei fratelli seguirebbero da soli, senza riallineare altre righe.')
    par(d, 'Prestazioni. La vista si interroga sempre per parto. Serve un indice su '
         'MATR_USR.ATTO(ID_LAVORAZIONE_PADRE) e uno su ATTO_NASCITA_SOGGETTO(ID_ATTO_NASCITA) '
         '[DA VERIFICARE se esistono]; ANSC_STATO_ATTO si raggiunge per chiave primaria.')
    par(d, 'Schema. La vista sta nello schema dello store, come le altre tabelle '
         'dell’integrazione [R1], con il diritto di lettura su ATTO e ATTO_NASCITA_SOGGETTO.')


def legami(d):
    h(d, 3, 'I legami')
    figura(d, png('gem14_erd.pptx.png'), LARGO, 'Le tabelle del parto plurimo: le righe che la '
           'divisione crea per ogni atto e la vista V_ANSC_PARTO_PLURIMO')
    tabella(d, [
        ['Legame', 'Da', 'A', 'Come', 'Cardinalità'],
        ['Stato in ANSC ↔ atto SIPO', 'ANSC_STATO_ATTO.ID_ATTO_SIPO', 'ATTO.ID_ATTO (MATR_USR)',
         'Per valore, come in tutto lo store; la riga nasce alla divisione per ogni atto.',
         '1:1 per gli atti del parto'],
        ['Gemello ↔ parto', 'ATTO.ID_LAVORAZIONE_PADRE', 'ATTO.ID_ATTO del gemello 1', 'Legame '
         'di SIPO, scritto dalla divisione; nella vista è ID_PARTO.', 'N:1'],
        ['Atto ↔ nato', 'ATTO_NASCITA_SOGGETTO.ID_ATTO_NASCITA', 'ATTO.ID_ATTO', 'Legame di '
         'SIPO; POS_GEMELLO dà la posizione, uguale a progressivoGemello (GE-08).', '1:1 dopo la '
         'divisione (si veda la vista)'],
        ['Numero comunale', 'ANSC_STATO_ATTO.NUMERO_ATTO', 'DATI_ATTO_ESTERNO.nr_atto_comunale',
         'Per valore.', '1:1'],
        ['Soggetti dell’atto', 'ANSC_SOGGETTO_IDENTIFICATIVI.ID_ATTO_SIPO', 'ANSC_STATO_ATTO.'
         'ID_ATTO_SIPO', 'Per valore; righe create alla divisione da SOGGETTI_USECASE.', 'N:1'],
        ['Nato in SIPO ↔ soggetto ANSC', 'ANSC_SOGGETTO_IDENTIFICATIVI.ID_SOGGETTO_SIPO, '
         'ID_ANSC_SOGGETTO', 'MATR_USR.SOGGETTO.ID_SOGGETTO; soggetto in ANSC', 'Per valore; '
         'ID_SOGGETTO_SIPO dalla definizione, ID_ANSC_SOGGETTO dalla validazione o dal '
         'recupero.', '1:1'],
        ['Firmatari', 'FIRMATARI.ID_SOGGETTO_IDENTIFICATIVI', 'ANSC_SOGGETTO_IDENTIFICATIVI',
         'Chiave del firmatario; ID_ATTO_SIPO ripete l’atto.', '0..1:1'],
        ['Documenti dell’atto', 'MATR_USR.ALLEGATO.ID_ATTO_SIPO', 'ATTO.ID_ATTO', 'Per valore; '
         'righe create alla divisione da ALLEGATI_USECASE.', 'N:1'],
        ['Testo dell’atto', 'MATR_USR.ATTO_TESTO_FORMULATO.ID_ATTO', 'ATTO.ID_ATTO', 'Chiave '
         'esterna degli script; unica per atto.', '0..1:1'],
        ['Fratelli in ANSC', 'V_ANSC_PARTO_PLURIMO.ID_ANSC_GEMELLO_PREC, ID_ANSC_GEMELLO_SUCC',
         'ANSC_STATO_ATTO.ID_ANSC del gemello adiacente', 'Calcolati dalla vista, non '
         'registrati.', '1:0..1'],
    ], [1.2, 1.5, 1.4, 1.6, 0.6])
    par(d, 'Tutti i gemelli di un parto si ritrovano dalla vista, partendo da qualunque di essi; '
        'l’interrogazione delle card in «Come si aggiornano le card» la estende con ciò che serve '
        'alle chip:')
    codice(d, [
        'SELECT v.*',
        '  FROM V_ANSC_PARTO_PLURIMO v',
        ' WHERE v.ID_PARTO = (SELECT x.ID_PARTO',
        '                       FROM V_ANSC_PARTO_PLURIMO x',
        '                      WHERE x.ID_ATTO = :idAtto)',
        ' ORDER BY v.POS_GEMELLO;',
    ])
    h(d, 3, 'Gli elenchi dei fratelli')
    par(d, 'attiGemelliPrec del gemello k sono gli ID_ANSC dei gemelli con POS_GEMELLO minore, '
        'attiGemelliSucc quelli con POS_GEMELLO maggiore, nell’ordine di nascita: si leggono '
        'dalla vista, che dà anche l’adiacente in ID_ANSC_GEMELLO_PREC e ID_ANSC_GEMELLO_SUCC. '
        'numeroGemelli è NUMERO_GEMELLI, progressivoGemello è POS_GEMELLO, tipoNascitaSoggetto è '
        'ID_TIPO_NASCITA, partoGemellare vale SI. Gli stessi dati entrano nel testo dell’atto in '
        'entrambi i casi e, nel caso 1, nel modello evento a ogni validazione.')


# ═══════════════════════════════════════════════ main
def main():
    d = docx.Document(IN)
    fatti = []

    # ── A. Executive summary
    rifai_voce(d, para_che_inizia(d, 'Divisione, Riepilogo Atto'), 'Divisione e pagina «Parto '
               'plurimo».', 'AVANTI della pagina di inserimento dei dati apre la finestra '
               '«Conferma divisione»; alla conferma SIPO divide la pratica, stacca i numeri '
               'comunali e prenota gli atti, poi apre la pagina «Parto plurimo» sul gemello 1: '
               'una testata con il riquadro dello UC, DEFINISCI IN SIPO e CANCELLA PRATICA, una '
               'card per gemello con chip di stato e, a destra, la pagina del passo a cui il '
               'gemello selezionato è arrivato, a cominciare dal suo Riepilogo (documenti e '
               'firmatari). Le card si aggiornano con l’esito di ogni passo, rileggendo le '
               'tabelle dell’integrazione. I gemelli si lavorano in qualsiasi ordine; riaprire la '
               'pratica dalla ricerca è già riprendere.')
    rifai_voce(d, para_che_inizia(d, 'Il testo dell’atto. Lo compone'), 'Il testo dell’atto.',
               'Lo compone SIPO con gli identificativi nazionali dei fratelli, noti in entrambi i '
               'casi dalla prenotazione, e lo conserva in MATR_USR.ATTO_TESTO_FORMULATO: nel caso '
               '1 viaggia con la validazione, nel caso 2 si copia nella composizione libera della '
               'bozza sulla WebApp.')
    rifai_voce(d, para_che_inizia(d, 'Il soggetto e il suo atto ANSC.'), 'Nessuna tabella '
               'nuova.', 'Il parto si legge con una vista, V_ANSC_PARTO_PLURIMO, sulle tabelle che '
               'già ci sono: MATR_USR.ATTO (ID_LAVORAZIONE_PADRE), ATTO_NASCITA_SOGGETTO '
               '(POS_GEMELLO e stato del nato) e ANSC_STATO_ATTO. Tipologia di nascita, numero '
               'dei gemelli e identificativi dei gemelli adiacenti si calcolano, non si '
               'registrano.')
    riscrivi(d, 'Sul DB ci dovrà essere una riga per gemello.', 'Sul DB ogni atto nasce completo '
             'alla divisione. ANSC_STATO_ATTO ha una riga per ogni atto di SIPO, legata con '
             'ID_ATTO_SIPO: la riga creata con la pratica diventa quella del gemello 1, le altre '
             'si inseriscono; tutte portano il numero comunale, l’idAnsc della prenotazione e lo '
             'stato 1 BOZZA con la fase PRENOTATO. Nella stessa azione si creano, per ogni atto, '
             'le righe di ANSC_SOGGETTO_IDENTIFICATIVI (il nato e i soggetti dell’UC) e quelle di '
             'MATR_USR.ALLEGATO per i documenti richiesti dall’UC, ancora senza file.')

    # ── B. confronto e capitolo dell'integrazione, parte generale
    D.sostituisci(d, 'e si conserva in ANSC_SOGGETTO_ATTO.', 'e si conserva in '
                  'MATR_USR.ATTO_TESTO_FORMULATO.', attese=1, fatti=fatti)
    D.sostituisci(d, 'poi, dopo la raccolta per nato nel Riepilogo Atto, apre la stessa pagina',
                  'poi apre la stessa pagina', attese=1, fatti=fatti)
    D.sostituisci(d, 'Una pagina esistente si modifica, il Riepilogo Atto, che conferma la '
                  'divisione e poi raccoglie documenti e firmatari con un pannello per nato.',
                  'La pagina di inserimento dei dati dei gemelli si modifica in un punto: AVANTI '
                  'apre la finestra «Conferma divisione». Il Riepilogo del workflow standard è la '
                  'prima pagina di destra, per il gemello selezionato, in entrambi i casi.',
                  attese=1, fatti=fatti)
    pag = tabella_con(d, '#', 'Pagina o modale', 'Tipo', 'Caso', 'Si apre da', 'Sezione')
    r = riga_di(pag, 'P1')
    for i, v in enumerate(['P1', 'Riepilogo del gemello: documenti e firmatari dell’atto del '
                           'gemello', 'pagina del workflow standard, a destra di P2', '1 e 2',
                           'conferma della divisione (gemello 1); gemello con il Riepilogo da '
                           'completare selezionato; INDIETRO di P3', 'Il Riepilogo del gemello']):
        D.riscrivi_cella(r.cells[i], v)
    cella(pag, 'P2', 4, 'CONFERMA di M10; dettaglio o ricerca di un gemello')
    cella(pag, 'P3', 4, 'AVANTI di P1; gemello in BOZZA con il Riepilogo completo')
    cella(pag, 'P7', 4, 'AVANTI di P1; gemello da fare in WebApp con il Riepilogo completo')
    nuova = D.clona_riga(pag, ('M10', 'Conferma divisione', 'modale', '1 e 2', 'AVANTI della '
                               'pagina di inserimento dei dati, pratica non ancora divisa',
                               'La divisione'))
    riga_di(pag, 'P8')._tr.addnext(nuova._tr)
    sostituisci_figura(d, 'Dal Riepilogo Atto alla pagina', png('gem14_navigazione.pptx.png'),
                       LARGO, 'Dalla pagina dei dati a «Parto plurimo»: conferma della divisione, '
                       'Riepilogo del gemello, comandi di testata, pagine di destra nei due casi '
                       'e card')
    sostituisci_figura(d, 'Il percorso pagina per pagina', png('gem14_s_percorso.png'), LARGO,
                       'Il percorso pagina per pagina: gemelli in stato omogeneo e in stato '
                       'eterogeneo')
    sint = tabella_con(d, 'Fase', 'Pagina', 'Servizi', 'Tabelle scritte', 'Stato SIPO · ANSC')
    r = riga_di(sint, 'Divisione')
    D.riscrivi_cella(r.cells[1], 'AVANTI della pagina dei dati, finestra «Conferma divisione» '
                     '(M10), CONFERMA')
    D.riscrivi_cella(r.cells[3], 'ATTO (N atti); numerazione; ANSC_STATO_ATTO; ANSC_PAYLOAD; '
                     'ANSC_SOGGETTO_IDENTIFICATIVI; ALLEGATO; ATTO_TESTO_FORMULATO; '
                     'ANSC_LOG_AUDIT')
    r = riga_di(sint, 'Riepilogo')
    D.riscrivi_cella(r.cells[1], 'P1 Riepilogo del gemello, a destra di P2')
    D.riscrivi_cella(r.cells[3], 'MATR_USR.ALLEGATO (file), FIRMATARI, sull’atto di ciascun '
                     'gemello')
    r = riga_di(sint, 'Pagine del gemello, caso 1')
    D.riscrivi_cella(r.cells[1], 'P2 con P3…P6 a destra, dopo P1')
    D.riscrivi_cella(r.cells[3], 'store, ANSC_PAYLOAD, ALLEGATO, FIRMATARI, '
                     'forzatura_validazione, ANSC_SOGGETTO_IDENTIFICATIVI, ANSC_LOG_AUDIT')
    r = riga_di(sint, 'WebApp e recupero, caso 2')
    D.riscrivi_cella(r.cells[1], 'P2 con P7 e P8 a destra, dopo P1; WebApp ANSC')
    D.riscrivi_cella(r.cells[3], 'ANSC_STATO_ATTO, ANSC_SOGGETTO_IDENTIFICATIVI, ANSC_PAYLOAD, '
                     'ATTO_TESTO_FORMULATO, ANSC_LOG_AUDIT')
    cella(sint, 'Definizione, entrambi i casi', 3, 'ATTO, ATTO_SCANSIONATO, '
          'ANSC_SOGGETTO_IDENTIFICATIVI (ID_SOGGETTO_SIPO del nato)')

    # ── C. la divisione
    p134 = para_che_inizia(d, 'Alla conferma di oggi')
    scrivi_prima(d, p134._p, lambda: finestra_conferma(d))
    D.testo_di(p134, 'Alla conferma della finestra SIPO esegue in sequenza cinque passi, prima di '
               'aprire «Parto plurimo». Dal secondo in poi sono un’azione del concentratore, che '
               'registra numeri, righe e identificativi insieme; la prenotazione è una sola '
               'chiamata per il parto.')
    div = tabella_con(d, '#', 'Passo', 'Servizio', 'Tabelle scritte', 'Stati dopo il passo')
    cella(div, '4', 3, 'ANSC_LOG_AUDIT (PRENOTAZIONE, con la risposta); poi, in una sola '
          'transazione, ANSC_STATO_ATTO (ID_ANSC, ID_STATO 1, STATO BOZZA, COD_FASE PRENOTATO), '
          'ANSC_PAYLOAD, ANSC_SOGGETTO_IDENTIFICATIVI e MATR_USR.ALLEGATO di ogni atto (si veda '
          '«Che cosa deve esistere alla fine della divisione»); numeri PUT /utilizza')
    cella(div, '5', 3, 'MATR_USR.ATTO_TESTO_FORMULATO, una riga per atto')
    D.sostituisci(d, 'la divisione resta: si apre il Riepilogo con un avviso', 'la divisione '
                  'resta: si apre «Parto plurimo» con un avviso', attese=1, fatti=fatti)
    riscrivi(d, 'Dopo la divisione la pagina Riepilogo Atto si ricarica', 'Dopo la divisione si '
             'apre la pagina «Parto plurimo» sul gemello 1, con a destra il suo Riepilogo: '
             'documenti e firmatari si registrano sull’atto appena creato, sulle righe che la '
             'divisione ha già predisposto.')
    D.sostituisci(d, 'è l’unico pulsante di questa fase oltre alla conferma di oggi:', 'è l’unico '
                  'pulsante di questa fase oltre a CONFERMA della finestra:', attese=1,
                  fatti=fatti)
    m3 = None
    for t in d.tables:
        if t.rows[0].cells[0].text == 'Pulsante' and len(t.rows) == 2 and \
                t.rows[1].cells[0].text.startswith('RECUPERA NUMERI E PRENOTAZIONE'):
            m3 = t
    assert m3 is not None
    r = m3.rows[1]
    D.riscrivi_cella(r.cells[1], 'in «Parto plurimo», solo se dopo la divisione manca un numero '
                     'comunale, un idAnsc o una delle righe di «Che cosa deve esistere alla fine '
                     'della divisione»')
    D.riscrivi_cella(r.cells[2], '(1) disabilita la pagina; (2) legge le righe del parto in '
                     'ANSC_STATO_ATTO e l’ultima risposta di prenotazione registrata in '
                     'ANSC_LOG_AUDIT; (3) per ciascun numero già staccato e senza idAnsc cerca in '
                     'ANSC con R005 (numero comunale e data) se la bozza esiste già; (4) stacca i '
                     'soli numeri mancanti, nello stesso ordine di POS_GEMELLO; (5) prenota i soli '
                     'atti mancanti, con gli stessi numeri; (6) abbina gli idAnsc per numero; (7) '
                     'crea in una transazione le righe mancanti di ANSC_STATO_ATTO, '
                     'ANSC_SOGGETTO_IDENTIFICATIVI e ALLEGATO; (8) compone i testi; (9) toglie '
                     'l’avviso. Un esito incerto non si ripete alla cieca: si torna al passo (3).')
    D.riscrivi_cella(r.cells[3], 'R005; POST /richiesta; R009 /prenota/evento; ANSC_STATO_ATTO, '
                     'ANSC_SOGGETTO_IDENTIFICATIVI, ALLEGATO, DATI_ATTO_ESTERNO, ANSC_LOG_AUDIT '
                     '(PRENOTAZIONE)')

    # ── D. il Riepilogo: via il Riepilogo Atto a pannelli, dentro la sezione nuova
    inizio = heading(d, 'Il Riepilogo Atto: la conferma e un pannello per nato', 2)
    parto = heading(d, 'La pagina «Parto plurimo»', 2)
    fatti.append('tolti %d elementi del Riepilogo Atto' % togli_da_a(d, inizio, parto))
    scrivi_prima(d, parto, lambda: (alla_fine_della_divisione(d), riepilogo_gemello(d)))

    # ── E. la pagina «Parto plurimo»
    riscrivi(d, 'Si apre da AVANTI del Riepilogo Atto.', 'Si apre alla conferma della divisione, '
             'sul gemello 1, con a destra il suo Riepilogo.')
    riscrivi(d, 'Dal dettaglio o dalla ricerca di un gemello.', 'Dal dettaglio o dalla ricerca di '
             'un gemello. Qualunque atto con ID_LAVORAZIONE_PADRE, o che lo è per altri, porta '
             'alla pagina del suo parto, sul primo gemello non concluso nell’ordine di nascita.')
    riscrivi(d, '1. legge le righe del parto', '1. legge le righe del parto dalla vista '
             'V_ANSC_PARTO_PLURIMO descritta in «Le tabelle»;')
    riscrivi(d, '3. confronta ID_ANSC e ID_UC_ANSC', '3. controlla che ogni atto del parto abbia '
             'la sua riga in ANSC_STATO_ATTO, con un idAnsc che contiene il suo numero comunale: '
             'un atto senza riga o con un idAnsc diverso blocca la card del gemello e lo segnala '
             'alla supervisione [R1];')
    for t in d.tables:
        if t.rows[0].cells[0].text == 'Pulsante' and any(
                x.cells[0].text == 'Stato OTP ANSC' for x in t.rows):
            r = riga_di(t, 'INDIETRO')
            r._tr.getparent().remove(r._tr)
            fatti.append('tolto INDIETRO dalla testata')
            break
    else:
        raise SystemExit('tabella della testata non trovata')
    sostituisci_figura(d, 'La pagina «Parto plurimo», stato omogeneo',
                       png('gem14_s_anteprima.png'), LARGO, 'La pagina «Parto plurimo», stato '
                       'omogeneo: il gemello 3 selezionato, a destra la sua Anteprima Atto '
                       '(ipotesi)')
    D.sostituisci(d, 'Le chip sono cinque nel caso 1 e tre nel caso 2.', 'Le chip sono sei nel '
                  'caso 1 e quattro nel caso 2; la prima, Riepilogo, è comune ai due casi.',
                  attese=1, fatti=fatti)
    cardt = tabella_con(d, 'Elemento della card', 'Caso', 'Fonte')
    cella(cardt, 'Gemello k · sesso · nome', 2, 'V_ANSC_PARTO_PLURIMO.POS_GEMELLO; '
          'ATTO_NASCITA_SOGGETTO')
    r = [x for x in cardt.rows if x.cells[0].text.startswith('UC del gemello e tipologia')]
    assert len(r) == 1
    D.riscrivi_cella(r[0].cells[2], 'UC specifico (GE-33); V_ANSC_PARTO_PLURIMO.ID_TIPO_NASCITA '
                     '(ANSC_107, dai due flag del nato)')
    nuova = D.clona_riga(cardt, ('Chip Riepilogo', '1 e 2', 'MATR_USR.ALLEGATO dell’atto '
                                 '(documenti richiesti con il file) e FIRMATARI salvati'))
    r[0]._tr.addnext(nuova._tr)
    sostituisci_figura(d, 'Stato omogeneo: le chip della card', png('gem14_s_regole.png'), LARGO,
                       'Stato omogeneo: le sei chip della card, la pagina che si apre per '
                       'ciascuno stato e l’abilitazione dei comandi di testata (ipotesi)')
    sostituisci_figura(d, 'Come si aggiornano le card', png('gem14_s_aggiornamento.png'), LARGO,
                       'Come si aggiornano le card: chi scrive i dati e quando la pagina li '
                       'rilegge (ipotesi)')
    sostituisci_figura(d, 'Da dove viene ogni chip', png('gem14_s_chip_fonti.png'), LARGO,
                       'Da dove viene ogni chip: quando è verde, quando è di turno, chi scrive '
                       'il dato e quando (ipotesi)')
    D.sostituisci(d, 'stato della pratica, dichiaranti e firme raccolte, documenti dell’atto. Per '
                  'una card sola si aggiunge la condizione g.ID_ATTO_SIPO = :idAtto.',
                  'stato della pratica, documenti ancora da caricare e caricati, firmatari, '
                  'dichiaranti e firme raccolte. Per una card sola si aggiunge la condizione '
                  'v.ID_ATTO = :idAtto.', attese=1, fatti=fatti)
    # interrogazione delle card: dal SELECT alla riga ORDER BY compresa
    sel = [p for p in d.paragraphs if p.text.startswith('SELECT g.NUM_PROGRESSIVO_GEMELLO')]
    assert len(sel) == 2, len(sel)                      # card (prima) e legami (seconda)
    fine = sel[0]._p
    while not fine.xpath('string(.)').startswith(' ORDER BY'):
        fine = fine.getnext()
    fine = fine.getnext()
    scrivi_prima(d, sel[0]._p, lambda: codice(d, CARD))
    togli_da_a(d, sel[0]._p, fine)
    if not fine.xpath('string(.)').strip():             # riga vuota doppia lasciata da codice()
        fine.getparent().remove(fine)
    rg = tabella_con(d, 'Chip', 'Verde quando', 'Di turno quando', 'Chi scrive il dato, e quando')
    nuova = D.clona_riga(rg, ('Riepilogo (1 e 2)', 'N_DOC_DA_CARICARE 0 e N_FIRMATARI maggiore '
                              'di 0', 'ID_STATO 1 BOZZA, COD_FASE PRENOTATO, Riepilogo non '
                              'completo', 'SIPO: caricamento dei documenti (ALLEGATO) e SALVA '
                              'FIRMATARI (FIRMATARI); nessuna chiamata ad ANSC'))
    rg.rows[0]._tr.addnext(nuova._tr)
    cella(rg, 'Validato', 2, 'ID_STATO 1 BOZZA con il Riepilogo completo, o 0 dopo TORNA ALLA '
          'COMPILAZIONE')
    cella(rg, 'Conformità', 1, 'ID_STATO 11 o 5; «non serve» se N_DOCUMENTI è 0')
    cella(rg, 'Da fare in WebApp (caso 2)', 2, 'COD_FASE PRENOTATO con il Riepilogo completo')
    rl = tabella_con(d, 'Momento', 'Che cosa si rilegge', 'Chiamata ad ANSC')
    nuova = D.clona_riga(rl, ('Caricamento di un documento, SALVA FIRMATARI (Riepilogo del '
                              'gemello)', 'la card del gemello', 'nessuna'))
    riga_di(rl, 'Esito di un pulsante della pagina di destra')._tr.addnext(nuova._tr)

    # ── F. definizione, testo, pagine del gemello
    D.sostituisci(d, 'chiama la /finalizzaAtto, che genera il PDF da TXT_TESTO_ATTO e porta '
                  'l’atto a 2 DEFINITO; (4) dopo l’iscrizione anagrafica scrive '
                  'ANSC_SOGGETTO_ATTO.ID_SOGGETTO;', 'chiama la /finalizzaAtto, che genera il PDF '
                  'dal testo di ATTO_TESTO_FORMULATO e porta l’atto a 2 DEFINITO; (4) dopo '
                  'l’iscrizione anagrafica scrive ID_SOGGETTO_SIPO sulla riga del nato in '
                  'ANSC_SOGGETTO_IDENTIFICATIVI;', attese=1, fatti=fatti)
    D.sostituisci(d, 'ATTO_SCANSIONATO; ANSC_SOGGETTO_ATTO.ID_SOGGETTO; ANSC_LOG_AUDIT',
                  'ATTO_SCANSIONATO; ANSC_SOGGETTO_IDENTIFICATIVI.ID_SOGGETTO_SIPO; ANSC_LOG_AUDIT',
                  attese=1, fatti=fatti)
    sostituisci_figura(d, 'DEFINISCI IN SIPO con un atto', png('gem14_s_definisci.png'), LARGO,
                       'DEFINISCI IN SIPO con un atto non ancora firmato: la modale dice che cosa '
                       'si definisce e che cosa resta (ipotesi)')
    D.sostituisci(d, 'e lo conserva in ANSC_SOGGETTO_ATTO.TXT_TESTO_ATTO.', 'e lo conserva in '
                  'MATR_USR.ATTO_TESTO_FORMULATO, la tabella di SIPO del testo formulato, una riga '
                  'per atto (intestazione, corpo, annotazioni); composizioneCompleta se ne ricava '
                  '(GE-24).', attese=1, fatti=fatti)
    riscrivi(d, 'DEFINISCI IN SIPO genera il PDF da TXT_TESTO_ATTO.', 'DEFINISCI IN SIPO genera il '
             'PDF dal testo di ATTO_TESTO_FORMULATO. Nel caso 1 è il testo inviato ad ANSC; nel '
             'caso 2 il recupero vi registra la composizione letta da ANSC, cioè il testo firmato '
             'sulla WebApp (GE-25).')
    D.sostituisci(d, 'a destra il testo dell’atto (TXT_TESTO_ATTO)', 'a destra il testo dell’atto '
                  '(ATTO_TESTO_FORMULATO)', attese=1, fatti=fatti)
    D.sostituisci(d, '(1) torna ai dati del gemello nella maschera dei gemelli, sull’atto del '
                  'gemello (la divisione non si annulla); (2) al salvataggio dei dati ricompone '
                  'il testo; (3) riapre la pagina del parto sullo stesso gemello.', 'torna al '
                  'Riepilogo del gemello, nell’area di destra; da lì INDIETRO porta ai dati del '
                  'gemello (la divisione non si annulla) e al salvataggio il testo si ricompone.',
                  attese=1, fatti=fatti)
    D.sostituisci(d, 'nessuna chiamata ad ANSC; ANSC_SOGGETTO_ATTO.TXT_TESTO_ATTO', 'nessuna '
                  'chiamata ad ANSC', attese=1, fatti=fatti)
    D.sostituisci(d, 'composizioneCompleta = TXT_TESTO_ATTO', 'composizioneCompleta dal testo di '
                  'ATTO_TESTO_FORMULATO', attese=1, fatti=fatti)
    for inizio_cap, f in [('La pagina Firme dei dichiaranti', 'gem14_s_firma_dich.png'),
                          ('La pagina Attestazione di conformità', 'gem14_s_conformita.png'),
                          ('La pagina Firma dell’Ufficiale', 'gem14_s_firma_usc.png'),
                          ('La pagina Dati per la WebApp', 'gem14_s_dati_webapp.png'),
                          ('La pagina Recupero da ANSC', 'gem14_s_recupero.png'),
                          ('Stato eterogeneo: gli esiti del recupero', 'gem14_s_esiti.png')]:
        cap = [p for p in d.paragraphs if re.match(r'Figura \d+ – ' + re.escape(inizio_cap),
                                                    p.text)]
        assert len(cap) == 1, inizio_cap
        resto = cap[0].text.split(' – ', 1)[1]
        sostituisci_figura(d, inizio_cap, png(f), LARGO, resto)
    D.sostituisci(d, 'Sulla card ci sono anche l’UC del gemello e la tipologia di nascita, e tre '
                  'chip: Da fare in WebApp, Recuperato da ANSC, Definito in SIPO.', 'Sulla card '
                  'ci sono anche l’UC del gemello e la tipologia di nascita, e quattro chip: '
                  'Riepilogo, Da fare in WebApp, Recuperato da ANSC, Definito in SIPO. Il '
                  'Riepilogo del gemello viene prima, come nel caso 1: documenti e firmatari si '
                  'raccolgono in SIPO e AVANTI apre i Dati per la WebApp.', attese=1, fatti=fatti)
    st2 = tabella_con(d, 'Stato del gemello', 'Pagina che si apre a destra')
    nuova = D.clona_riga(st2, ('da fare in WebApp, Riepilogo non completo', 'Riepilogo del '
                               'gemello'))
    st2.rows[0]._tr.addnext(nuova._tr)
    cella(st2, 'da fare in WebApp (1 BOZZA in ANSC, o firmato ma non ancora recuperato)', 0,
          'da fare in WebApp, Riepilogo completo (1 BOZZA in ANSC, o firmato ma non ancora '
          'recuperato)')
    st1 = tabella_con(d, 'Stato del gemello (ANSC_11 · COD_FASE)', 'Pagina che si apre a destra')
    nuova = D.clona_riga(st1, ('1 BOZZA · PRENOTATO, Riepilogo non completo', 'Riepilogo del '
                               'gemello'))
    st1.rows[0]._tr.addnext(nuova._tr)
    cella(st1, '1 BOZZA · PRENOTATO, o dopo TORNA ALLA COMPILAZIONE', 0, '1 BOZZA · PRENOTATO '
          'con il Riepilogo completo, o dopo TORNA ALLA COMPILAZIONE')
    dw = tabella_con(d, 'Riquadro', 'Campi (mapping Dic_Nasc_999)', 'Fonte in SIPO')
    cella(dw, 'Dati generali', 2, 'V_ANSC_PARTO_PLURIMO.ID_TIPO_NASCITA; ATTO_NASCITA_SOGGETTO')
    cella(dw, 'Soggetto (intestatario)', 2, 'ATTO_NASCITA_SOGGETTO (POS_GEMELLO), ATTO_NASCITA')
    cella(dw, 'Madre, Padre, Dichiarante', 2, 'ANSC_SOGGETTO_IDENTIFICATIVI dell’atto; SOGGETTO '
          'dei genitori; FIRMATARI')
    cella(dw, 'Composizione libera', 2, 'MATR_USR.ATTO_TESTO_FORMULATO')
    D.sostituisci(d, 'ANSC_SOGGETTO_ATTO.TXT_TESTO_ATTO in lettura', 'ATTO_TESTO_FORMULATO in '
                  'lettura', attese=1, fatti=fatti)
    D.sostituisci(d, 'registra stato, data di formazione e fase in ANSC_STATO_ATTO e, in '
                  'ANSC_SOGGETTO_ATTO, l’idAnsc confermato, l’identificativo del soggetto e la '
                  'composizione letta da ANSC come testo dell’atto;', 'registra stato, data di '
                  'formazione e fase in ANSC_STATO_ATTO, l’identificativo ANSC del nato sulla sua '
                  'riga di ANSC_SOGGETTO_IDENTIFICATIVI, il modello evento letto in ANSC_PAYLOAD '
                  'e la composizione letta da ANSC in ATTO_TESTO_FORMULATO;', attese=1,
                  fatti=fatti)
    D.sostituisci(d, 'ANSC_SOGGETTO_ATTO (ID_ANSC, ID_ANSC_SOGGETTO, TXT_TESTO_ATTO)',
                  'ANSC_SOGGETTO_IDENTIFICATIVI (ID_ANSC_SOGGETTO); ANSC_PAYLOAD; '
                  'ATTO_TESTO_FORMULATO', attese=1, fatti=fatti)

    # ── G. transizioni ed errori
    tr = tabella_con(d, 'Da', 'Comando o evento', 'A', 'Condizione')
    r = riga_di(tr, 'Riepilogo Atto (P1), prima della conferma')
    for i, v in enumerate(['Pagina di inserimento dei dati', 'AVANTI', 'finestra «Conferma '
                           'divisione» (M10)', 'pratica non ancora divisa']):
        D.riscrivi_cella(r.cells[i], v)
    r = riga_di(tr, 'Riepilogo Atto (P1), dopo la conferma')
    for i, v in enumerate(['M10 Conferma divisione', 'CONFERMA', 'divisione automatica, poi P2 '
                           'sul gemello 1 con P1 a destra', 'divisione riuscita; numeri e '
                           'prenotazione riusciti o da recuperare (M3)']):
        D.riscrivi_cella(r.cells[i], v)
    r = [x for x in tr.rows if x.cells[0].text == 'P2' and x.cells[1].text == 'INDIETRO']
    assert len(r) == 1
    for i, v in enumerate(['P1 Riepilogo del gemello', 'AVANTI', 'caso 1: P3; caso 2: P7',
                           'documenti obbligatori caricati e firmatari salvati']):
        D.riscrivi_cella(r[0].cells[i], v)
    nuova = D.clona_riga(tr, ('P1 Riepilogo del gemello', 'INDIETRO', 'pagina di inserimento dei '
                              'dati, sul gemello', 'la divisione non si annulla'))
    r[0]._tr.addnext(nuova._tr)
    nuova = D.clona_riga(tr, ('M10 Conferma divisione', 'ANNULLA', 'pagina di inserimento dei '
                              'dati', 'nulla cambia'))
    [x for x in tr.rows if x.cells[0].text == 'M10 Conferma divisione'
     and x.cells[1].text == 'CONFERMA'][0]._tr.addnext(nuova._tr)
    cella(tr, 'Dettaglio o ricerca di un gemello', 2, 'P2 sul primo gemello non concluso')
    r = [x for x in tr.rows if x.cells[0].text == 'P3 Anteprima Atto'
         and x.cells[1].text == 'INDIETRO']
    assert len(r) == 1
    D.riscrivi_cella(r[0].cells[2], 'P1 Riepilogo del gemello')
    err = tabella_con(d, 'Dove si ferma', 'Che cosa resta', 'Che cosa offre la pagina')
    r = riga_di(err, 'Riepilogo Atto con documenti obbligatori o firmatari mancanti')
    D.riscrivi_cella(r.cells[0], 'Riepilogo del gemello con documenti obbligatori o firmatari '
                     'mancanti')
    D.riscrivi_cella(r.cells[2], 'AVANTI inibito; la chip «Riepilogo» resta di turno e la pagina '
                     'dice che cosa manca')
    nuova = D.clona_riga(err, ('Righe dopo la prenotazione', 'bozze in ANSC, risposta registrata '
                               'in ANSC_LOG_AUDIT, nessuna riga a metà', 'avviso e RECUPERA '
                               'NUMERI E PRENOTAZIONE, che crea le righe dalla risposta '
                               'registrata, senza prenotare di nuovo'))
    riga_di(err, 'Prenotazione dall’esito incerto')._tr.addnext(nuova._tr)

    # ── H. le tabelle
    riscrivi(d, 'Le azioni scrivono in tabelle già descritte', 'Le azioni scrivono in tabelle già '
             'descritte nell’analisi di integrazione [R1] e negli script della base dati — '
             'ANSC_STATO_ATTO, ANSC_PAYLOAD, ANSC_LOG_AUDIT, ANSC_SOGGETTO_IDENTIFICATIVI, '
             'FIRMATARI, forzatura_validazione, MATR_USR.ALLEGATO, MATR_USR.ATTO_TESTO_FORMULATO, '
             'NUMERATORE_COMUNALE, PRENOTAZIONE_ATTI, DATI_ATTO_ESTERNO. Non serve una tabella '
             'nuova: il parto si ricava dai legami che SIPO ha già e dalle righe dello store, con '
             'una vista.')
    a = heading(d, 'ANSC_SOGGETTO_ATTO', 3)
    b = heading(d, 'Le scelte di Side', 3)
    fatti.append('tolti %d elementi di ANSC_SOGGETTO_ATTO' % togli_da_a(d, a, b))
    scrivi_prima(d, b, lambda: vista(d))
    side = tabella_con(d, 'Scelta di Side', 'Per Roma', 'Ragione')
    cella(side, 'Tabella atti_gemellari.', 1, 'Non si crea, e non la sostituisce un’altra '
          'tabella: il parto si legge con la vista V_ANSC_PARTO_PLURIMO.')
    cella(side, 'Tabella atti_gemellari.', 2, 'Avrebbe ripetuto per ogni gemello atto, posizione '
          'e UC, che SIPO e lo store hanno già.')
    cella(side, 'Colonne id_richiesta_prenotazione, cd_operatore, ts_operazione.', 1,
          'ANSC_LOG_AUDIT (fase PRENOTAZIONE) e i campi tecnici di ANSC_STATO_ATTO.')
    cella(side, 'Colonne ty_use_case, nr_progressivo_gemello.', 1, 'ANSC_STATO_ATTO.ID_UC_ANSC e '
          'ATTO_NASCITA_SOGGETTO.POS_GEMELLO, esposte dalla vista.')
    cella(side, 'Colonne ty_use_case, nr_progressivo_gemello.', 2, 'Il dato c’è già: si legge, '
          'non si copia.')
    cella(side, 'Colonne idAnsc, atti_gemelli_prec, atti_gemelli_succ.', 1, 'ID_ANSC in '
          'ANSC_STATO_ATTO; i gemelli adiacenti si calcolano nella vista.')
    cella(side, 'Colonne idAnsc, atti_gemelli_prec, atti_gemelli_succ.', 2, 'Nessuna copia da '
          'tenere allineata: gli elenchi dei fratelli seguono sempre lo store, nell’ordine di '
          'nascita.')
    cella(side, '—', 1, 'MATR_USR.ATTO.ID_LAVORAZIONE_PADRE, esposta dalla vista come ID_PARTO.')
    az = tabella_con(d, 'Momento', 'ANSC_STATO_ATTO', 'ANSC_SOGGETTO_ATTO', 'Altre tabelle')
    D.riscrivi_cella(az.rows[0].cells[2], 'ANSC_SOGGETTO_IDENTIFICATIVI e ALLEGATO')
    for primo, c1, c2, c3 in [
            ('Dati della pratica (R005 sui genitori)', None, 'soggetti dell’atto della pratica, '
             'con l’esito di R005', None),
            ('Prenotazione', 'tutte: ID_ANSC, 1 BOZZA, PRENOTATO, RIEPILOGO', 'per ogni atto: il '
             'nato e i soggetti dell’UC; i documenti richiesti, senza file', 'ANSC_PAYLOAD; '
             'ANSC_LOG_AUDIT (PRENOTAZIONE); DATI_ATTO_ESTERNO (2 Utilizzato)'),
            ('Composizione del testo', None, '—', 'ATTO_TESTO_FORMULATO'),
            ('Riepilogo', None, 'ALLEGATO: file caricati', 'FIRMATARI, sull’atto di ciascun '
             'gemello'),
            ('VALIDA (caso 1)', None, 'ALLEGATO (ID_ANSC_ALLEGATO, CD_STATO); identificativo ANSC '
             'del nato, se restituito', 'ANSC_PAYLOAD; forzatura_validazione; audit'),
            ('Firme del dichiarante, conformità (caso 1)', None, 'ALLEGATO (modulo firmato)',
             'FIRMATARI; audit'),
            ('DEFINISCI IN SIPO (caso 1)', None, 'ID_SOGGETTO_SIPO del nato', None),
            ('Recupero (caso 2)', None, 'ID_ANSC_SOGGETTO del nato', 'ANSC_PAYLOAD (modello '
             'letto); ATTO_TESTO_FORMULATO (composizione letta); audit (RICONCILIAZIONE)'),
            ('DEFINISCI IN SIPO (caso 2)', None, 'ID_SOGGETTO_SIPO del nato', None),
            ('Apertura della pagina; clic su una card', None, '—', None)]:
        r = riga_di(az, primo)
        for col, v in ((1, c1), (2, c2), (3, c3)):
            if v is not None:
                D.riscrivi_cella(r.cells[col], v)
    a = heading(d, 'I legami', 3)
    b = heading(d, 'Gli interventi da realizzare', 2)
    fatti.append('tolti %d elementi dei legami' % togli_da_a(d, a, b))
    scrivi_prima(d, b, lambda: legami(d))

    # ── I. interventi e riferimenti
    it = tabella_con(d, 'Componente', 'Intervento')
    r = riga_di(it, 'Riepilogo Atto (front-end e back-end delle nascite)')
    D.riscrivi_cella(r.cells[0], 'Pagina di inserimento dei dati dei gemelli (front-end e '
                     'back-end delle nascite)')
    D.riscrivi_cella(r.cells[1], 'AVANTI apre la finestra «Conferma divisione» (nati, tipologia, '
                     'UC, caso); CONFERMA avvia la divisione e apre «Parto plurimo». Il Riepilogo '
                     'Atto di oggi non si apre più per i gemelli; il pulsante «indietro» che '
                     'annulla la divisione si toglie.')
    nuova = D.clona_riga(it, ('Riepilogo del workflow standard [R5]', 'Si riusa come prima pagina '
                              'di destra di «Parto plurimo», per il gemello selezionato, in '
                              'entrambi i casi: documenti dalle righe di ALLEGATO create alla '
                              'divisione, firmatari da ANSC_SOGGETTO_IDENTIFICATIVI; AVANTI verso '
                              'Anteprima Atto (caso 1) o Dati per la WebApp (caso 2).'))
    r._tr.addnext(nuova._tr)
    D.sostituisci(d, '(numeri, R009 /prenota/evento, store e ANSC_SOGGETTO_ATTO in una sola '
                  'azione)', '(numeri, R009 /prenota/evento e, in una sola transazione, le righe '
                  'di ANSC_STATO_ATTO, ANSC_PAYLOAD, ANSC_SOGGETTO_IDENTIFICATIVI e ALLEGATO di '
                  'ogni atto)', attese=1, fatti=fatti)
    D.sostituisci(d, 'dalle tabelle dell’integrazione (GE-26).', 'dalla vista '
                  'V_ANSC_PARTO_PLURIMO (GE-26) e scrivere il testo in ATTO_TESTO_FORMULATO.',
                  attese=1, fatti=fatti)
    D.sostituisci(d, 'PDF da TXT_TESTO_ATTO invece che dal formulario', 'PDF dal testo di '
                  'ATTO_TESTO_FORMULATO invece che dal formulario', attese=1, fatti=fatti)
    cella(it, 'ANSC_USR', 1, 'Vista V_ANSC_PARTO_PLURIMO; valori PRENOTATO e RECUPERATO di '
          'COD_FASE, DATI_WEBAPP e WEBAPP di COD_PAGINA_RIPRESA; fase PRENOTAZIONE di '
          'ANSC_LOG_AUDIT (GE-14). Da decidere sugli script: TS_RICERCA di '
          'ANSC_SOGGETTO_IDENTIFICATIVI per il nato e il valore di ALLEGATO.CD_STATO per un '
          'documento atteso senza file [DA VERIFICARE].')
    rif = D.trova_tabella(d, 'riferimento', 'natura')
    cella(rif, '[P1]', 1, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.13.pptx e '
          'DIMOSTRATORE_Pagina-Gemelli_SIPO-ANSC_v0.2.html — la conferma della divisione da '
          'AVANTI della pagina dei dati, la pagina «Parto plurimo» con il Riepilogo del gemello '
          'come prima pagina di destra, per i gemelli in stato omogeneo ed eterogeneo, e il modo '
          'in cui si aggiornano le card; mockup su dati fittizi. Il dimostratore, con chiamate '
          'simulate, è fermo alla proposta v0.9 (Riepilogo Atto con un pannello per nato).')

    # ── J. controllo dei residui, figure, frontespizio, storia
    vietati = re.compile(r'ANSC_SOGGETTO_ATTO|TXT_TESTO_ATTO|Riepilogo Atto[^:]|pannell|'
                         r'accordion|NUM_PROGRESSIVO_GEMELLO|COD_ORIGINE PRENOTAZIONE')
    ammessi = ('Il Riepilogo Atto di oggi', 'fermo alla proposta v0.9')
    residui = []
    storia = D.trova_tabella(d, 'versione', 'sintesi')
    for p in d.paragraphs:
        if vietati.search(p.text) and not any(x in p.text for x in ammessi):
            residui.append(p.text[:100])
    for t in d.tables:
        if t._tbl is storia._tbl:
            continue
        for r in t.rows:
            for c in r.cells:
                if vietati.search(c.text) and not any(x in c.text for x in ammessi):
                    residui.append(c.text[:100])
    assert not residui, '\n'.join(sorted(set(residui)))
    n = 0
    for p in d.paragraphs:
        m = re.match(r'Figura \d+ – ', p.text)
        if m:
            n += 1
            D.testo_di(p, 'Figura %d – ' % n + p.text[m.end():])
    fatti.append('figure: %d' % n)
    fatti += D.frontespizio(d, '1.4', NOME, DATA)
    D.storia(d, DATA, '1.4', 'In sintesi · Riferimenti · La modalità di integrazione · Le '
             'tabelle', 'ANSC_SOGGETTO_ATTO non si crea: il parto si legge con la vista '
             'V_ANSC_PARTO_PLURIMO su ATTO, ATTO_NASCITA_SOGGETTO e ANSC_STATO_ATTO; testo '
             'dell’atto in ATTO_TESTO_FORMULATO. Nuova sezione «Che cosa deve esistere alla fine '
             'della divisione»: per ogni atto la riga di ANSC_STATO_ATTO con l’idAnsc della '
             'prenotazione e lo stato 1 BOZZA · PRENOTATO, le righe di '
             'ANSC_SOGGETTO_IDENTIFICATIVI e di ALLEGATO. Allineamento alla proposta v0.13: '
             'AVANTI della pagina dei dati apre la conferma della divisione, «Parto plurimo» si '
             'apre sul gemello 1 con a destra il Riepilogo del gemello, in entrambi i casi; card a '
             'sei e quattro chip; niente INDIETRO in testata.')
    d.save(OUT)
    for f in fatti:
        print(' ·', f)
    print('salvato', OUT)


if __name__ == '__main__':
    main()
