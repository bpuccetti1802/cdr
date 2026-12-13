# -*- coding: utf-8 -*-
"""Analisi delle nascite gemellari, v1.3 (12/12/2026), dal file reale della v1.2.

Allinea l'analisi alla proposta PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.9.pptx:
- la raccolta di documenti e firmatari per nato non è più una pagina a linguette: sta nella
  pagina reale di SIPO «Riepilogo Atto - Dichiarazione Nascita Figli Gemelli», sotto i Dati Atto,
  dopo la conferma della divisione, con un pannello per nato (accordion); AVANTI porta a
  «Parto plurimo»;
- nuova sezione «Come si aggiornano le card»: chi scrive i dati, l'interrogazione che dà le
  card, le regole delle chip, quando la pagina rilegge, concorrenza, ciò che cambia fuori da SIPO.
Figure: diagrammi_gemellari_v1_3_pptx.py (gem13_*).

    /Library/Developer/CommandLineTools/usr/bin/python3 gemellari_v1_3.py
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
IN = os.path.join(BASE, 'ANALISI_Nascite-Gemellari_SIPO-ANSC_v1.2.docx')
OUT = os.path.join(BASE, 'ANALISI_Nascite-Gemellari_SIPO-ANSC_v1.3.docx')
NOME = 'ANALISI_Nascite-Gemellari_SIPO-ANSC'
DATA = '12/12/2026'
IMG = os.path.join(QUI, 'img', 'gemellari')
LARGO = 6.3


def png(nome):
    return os.path.join(IMG, nome)


# ═══════════════════════════════════════════════ 1. il Riepilogo Atto
def riepilogo_atto(d):
    h(d, 2, 'Il Riepilogo Atto: la conferma e un pannello per nato')
    par(d, 'È la pagina di SIPO «Riepilogo Atto - Dichiarazione Nascita Figli Gemelli», che oggi '
        'chiede la conferma della divisione. Si modifica in due punti: i Dati Atto passano in '
        'testa alla pagina e, dopo la conferma, sotto i Dati Atto compare la sezione «Riepilogo '
        'per nato», con un pannello per ciascun nato che si apre e si chiude (accordion). Il '
        'pannello contiene Documenti e Firmatari del Riepilogo del workflow standard [R5], '
        'applicati all’atto del gemello: gli atti esistono già, e documenti e firmatari si '
        'registrano su di essi come per l’atto singolo, senza tabelle di appoggio. Vale per '
        'entrambi i casi.')

    h(d, 3, 'Prima della conferma')
    figura(d, png('gem13_s_riepilogo_prima.png'), LARGO, 'Il Riepilogo Atto prima della '
           'conferma: Dati Atto in testa, avviso della divisione, nati in sola lettura e '
           'CONFERMA (ipotesi)')
    voce(d, 'Ordine della pagina.', 'Dati Atto; avviso «Attenzione! Se si conferma, la pratica '
         'verrà divisa in N atti diversi, ciascuno per ogni nato»; sezione «Riepilogo per nato» '
         'con le intestazioni dei nati; CONFERMA; in fondo INDIETRO e AVANTI. Nella pagina di '
         'oggi i Dati Atto stanno in fondo: in testa la pagina ha lo stesso ordine prima e dopo la '
         'conferma.')
    voce(d, 'Nati in sola lettura.', 'Le intestazioni dei pannelli compaiono in grigio e non si '
         'aprono: gemello, sesso, nome, UC previsto e tipologia di nascita, letti dalla pratica '
         '(ATTO_NASCITA_SOGGETTO, nell’ordine POS_GEMELLO); il numero comunale non c’è ancora. '
         'Documenti e firmatari non si raccolgono prima della divisione perché appartengono '
         'all’atto di ciascun nato, che nasce con la conferma. Il messaggio «Non è stato possibile '
         'leggere i nati del parto» compare solo se la lettura non riesce.')
    pulsanti(d, [
        ['CONFERMA', 'pratica non ancora divisa', '(1) esegue la divisione, lo stacco dei numeri '
         'e la prenotazione descritti in «La divisione: numeri comunali e prenotazione»; (2) '
         'ricarica la pagina nello stato «dopo la conferma», con l’esito della divisione e il '
         'primo pannello da completare aperto; (3) se numeri o prenotazione non riescono, mostra '
         'l’avviso con RECUPERA NUMERI E PRENOTAZIONE e lascia i pannelli chiusi.',
         'si veda «La divisione»'],
        ['AVANTI', 'mai, prima della conferma', '—', '—'],
    ])

    h(d, 3, 'Dopo la conferma: un pannello per nato')
    figura(d, png('gem13_s_riepilogo_dopo.png'), LARGO, 'Il Riepilogo Atto dopo la conferma: '
           'l’esito della divisione, i Dati Atto e un pannello per nato; il gemello 1 aperto e '
           'completo, il gemello 2 da completare (ipotesi)')
    voce(d, 'Esito.', 'Al posto dell’avviso e di CONFERMA, che non ricompaiono più, l’esito '
         '«La pratica è stata divisa in N atti, uno per ogni nato» con i numeri comunali.')
    voce(d, 'Intestazione del pannello.', 'Sempre visibile, anche a pannello chiuso: gemello, '
         'sesso e nome, numero comunale, UC e tipologia di nascita, e due indicatori: '
         '«Documenti n/m» (documenti obbligatori dell’UC caricati, sul totale) e «Firmatari '
         'salvati» o «Firmatari da salvare». Verdi se completi, gialli se manca qualcosa. Un clic '
         'apre o chiude il pannello.')
    voce(d, 'Corpo del pannello.', 'Documenti e Firmatari, i componenti del Riepilogo standard, '
         'sull’atto del gemello (il suo ID_ATTO). Le intestazioni mostrano insieme lo stato di '
         'tutti i nati: è ciò che le linguette non permettevano.')
    voce(d, 'Documenti.', 'L’elenco richiesto dall’UC del gemello, letto da ALLEGATI_USECASE con '
         'la presenza (obbligatorio, facoltativo, condizionato): per il nato morto e per il nato '
         'vivo poi deceduto compare il certificato medico. Ogni documento si carica in SIPO '
         '(stato 0, locale). Nel caso 1 va in ANSC con R001 quando si preme VALIDA nella pagina '
         'Anteprima Atto; nel caso 2 la pagina Dati per la WebApp lo offre da scaricare, per '
         'caricarlo sulla bozza (GE-30).')
    voce(d, 'Firmatari.', 'Dichiarante e altri soggetti che firmano l’atto, proposti da '
         'SOGGETTI_USECASE (fg_firmatario) e dai dati della pratica: uno, due o nessun '
         'dichiarante. Il modo di firma (elettronico o su carta) non si sceglie qui ma nella '
         'pagina Firme dei dichiaranti.')
    voce(d, 'Un pannello alla volta.', 'All’arrivo si apre il primo nato da completare; se sono '
         'tutti completi restano tutti chiusi. Aprirne uno chiude quello aperto; se quello aperto '
         'ha firmatari modificati e non salvati, la finestra «Modifiche non salvate» chiede '
         'SALVA, NON SALVARE o ANNULLA.')
    voce(d, 'Mancanze.', 'Come nel Riepilogo standard: AVANTI resta inibito finché un nato non '
         'ha i documenti obbligatori del suo UC e i firmatari salvati. Un riquadro accanto ad '
         'AVANTI dice che cosa manca e a quale nato.')
    voce(d, 'Ritorno e ripresa.', 'Da «Parto plurimo» si torna qui con INDIETRO: i pannelli dei '
         'gemelli già validati sono in sola lettura, con l’indicazione «Validato · sola '
         'lettura». Riaprendo la pratica dalla ricerca o dal dettaglio si apre questa pagina '
         'finché nessun gemello è validato, altrimenti «Parto plurimo».')
    figura(d, png('gem13_s_accordion.png'), LARGO, 'Il comportamento dell’accordion: stato '
           'dell’intestazione e regole, momento per momento (ipotesi)')
    pulsanti(d, [
        ['Intestazione del pannello (clic)', 'dopo la conferma, nessuna chiamata in corso',
         '(1) se il pannello aperto ha firmatari modificati e non salvati, apre la finestra '
         '«Modifiche non salvate»; (2) chiude il pannello aperto; (3) legge UC del gemello, '
         'documenti richiesti, documenti caricati e firmatari; (4) apre il pannello.',
         'ANSC_STATO_ATTO (UC); ALLEGATI_USECASE; SOGGETTI_USECASE; ALLEGATO; firmatari; '
         'ATTO_NASCITA_SOGGETTO'],
        ['CARICA (+) su un documento', 'documento richiesto e non ancora caricato, o da '
         'sostituire; gemello non validato', '(1) apre la scelta del file (PDF, JPG, TIF, P7M: '
         'ANSC_10); (2) controlla formato e dimensione; (3) registra il file sull’atto del '
         'gemello, in stato 0 (locale), con il tipo ANSC_09 del documento; (4) aggiorna '
         'l’intestazione del pannello e il riquadro delle mancanze.',
         'MATR_USR.ALLEGATO (cd_stato 0, ty_allegato, id_atto_sipo del gemello)'],
        ['ELIMINA su un documento', 'documento in stato 0, mai inviato ad ANSC', '(1) chiede '
         'conferma; (2) cancella la riga; (3) aggiorna l’intestazione e le mancanze. Un '
         'documento già inviato non si elimina da qui.', 'MATR_USR.ALLEGATO'],
        ['SALVA FIRMATARI', 'firmatari del pannello aperto modificati', '(1) controlla che ci '
         'sia almeno l’ufficiale e che i soggetti obbligatori dell’UC siano presenti; (2) '
         'registra i firmatari del solo pannello aperto, con stato «da firmare»; (3) l’intestazione '
         'passa a «Firmatari salvati».', 'ANSC_USR.firmatari dell’atto del pannello '
         '(ty_soggetto, cd_stato_firma); SOGGETTI_USECASE in lettura'],
        ['AVANTI', 'tutti i pannelli verdi', '(1) ricontrolla le mancanze su tutti i nati; (2) '
         'apre la pagina «Parto plurimo» sul primo gemello non concluso nell’ordine di nascita, '
         'con la sua pagina di destra (Anteprima Atto nel caso 1, Dati per la WebApp nel caso 2).',
         'ALLEGATO e ALLEGATI_USECASE di tutti i gemelli, in lettura'],
        ['INDIETRO', 'sempre', 'torna alla maschera dei gemelli, come oggi; dopo la divisione la '
         'divisione non si annulla.', '—'],
    ])


# ═══════════════════════════════════════════════ 2. come si aggiornano le card
SQL = [
    'SELECT g.NUM_PROGRESSIVO_GEMELLO, g.ID_TIPO_NASCITA, s.ID_ATTO_SIPO, s.ID_UC_ANSC,',
    '       s.NUMERO_ATTO, s.ID_ANSC, s.ID_STATO, s.STATO, s.COD_FASE,',
    '       s.ULTIMO_ERRORE, s.TS_UPD, a.ID_STATO_PRATICA,',
    '       (SELECT COUNT(*) FROM ANSC_USR.FIRMATARI f',
    '         WHERE f.ID_ATTO_SIPO = s.ID_ATTO_SIPO',
    '           AND f.TY_SOGGETTO = :dichiarante) AS N_DICHIARANTI,',
    '       (SELECT COUNT(*) FROM ANSC_USR.FIRMATARI f',
    '         WHERE f.ID_ATTO_SIPO = s.ID_ATTO_SIPO',
    '           AND f.TY_SOGGETTO = :dichiarante',
    '           AND f.CD_STATO_FIRMA = :firmata) AS N_FIRME,',
    '       (SELECT COUNT(*) FROM MATR_USR.ALLEGATO al',
    '         WHERE al.ID_ATTO_SIPO = s.ID_ATTO_SIPO) AS N_DOCUMENTI',
    '  FROM ANSC_USR.ANSC_SOGGETTO_ATTO g',
    '  JOIN ANSC_USR.ANSC_STATO_ATTO s ON s.ID_ATTO_SIPO = g.ID_ATTO_SIPO',
    '  JOIN MATR_USR.ATTO a ON a.ID_ATTO = s.ID_ATTO_SIPO',
    ' WHERE g.COD_RUOLO = \'INTESTATARIO\'',
    '   AND g.ID_LAVORAZIONE_PADRE = (SELECT x.ID_LAVORAZIONE_PADRE',
    '                                   FROM ANSC_USR.ANSC_SOGGETTO_ATTO x',
    '                                  WHERE x.ID_ATTO_SIPO = :idAtto',
    '                                    AND x.COD_RUOLO = \'INTESTATARIO\')',
    ' ORDER BY g.NUM_PROGRESSIVO_GEMELLO;',
]


def aggiornamento_card(d):
    h(d, 3, 'Come si aggiornano le card')
    par(d, 'La card non chiede nulla ad ANSC per disegnarsi: è la lettura delle tabelle '
        'dell’integrazione, che il concentratore aggiorna con l’esito di ogni chiamata ad ANSC. '
        'Mentre il workflow di firma va avanti, quindi, la pagina non deve inseguire ANSC: le basta '
        'rileggere le tabelle nei momenti in cui qualcosa può essere cambiato.')
    figura(d, png('gem13_s_aggiornamento.png'), LARGO, 'Come si aggiornano le card: chi scrive i '
           'dati e quando la pagina li rilegge (ipotesi)')
    voce(d, 'Chi scrive.', 'Il concentratore, e solo lui, alla risposta di ogni chiamata ad ANSC '
         'e nella stessa transazione: ANSC_STATO_ATTO (ID_STATO e STATO secondo ANSC_11, COD_FASE, '
         'ULTIMO_ERRORE, TS_UPD), firmatari (TY_FIRMA, CD_STATO_FIRMA, ID_PRESA_VISIONE), '
         'MATR_USR.ALLEGATO (CD_STATO, ID_ANSC_ALLEGATO) e ANSC_LOG_AUDIT. Lo stato della pratica in '
         'SIPO (MATR_USR.ATTO.ID_STATO_PRATICA) lo scrive la /finalizzaAtto lanciata da DEFINISCI '
         'IN SIPO. La pagina non scrive stati.')
    voce(d, 'Che cosa restituisce un passo.', 'Ogni operazione del gemello (validazione, firme '
         'dei dichiaranti, stato della firma elettronica, attestazione, firma dell’USC, verifica in '
         'ANSC, recupero) restituisce, oltre all’esito, la riga aggiornata del gemello nella stessa '
         'forma della lettura del parto. La pagina sostituisce la card, ricalcola chip e comandi di '
         'testata e apre a destra la pagina del passo successivo, senza una seconda chiamata.')
    voce(d, 'Una lettura sola.', 'Tutte le card del parto vengono da un’interrogazione, che '
         'estende quella descritta in «Le tabelle» con ciò che serve alle chip: errore, data '
         'dell’ultimo aggiornamento, stato della pratica, dichiaranti e firme raccolte, documenti '
         'dell’atto. Per una card sola si aggiunge la condizione g.ID_ATTO_SIPO = :idAtto.')
    codice(d, SQL)
    par(d, 'I valori di :dichiarante e :firmata sono quelli dei domini di Side da cui vengono '
        'TY_SOGGETTO e CD_STATO_FIRMA della tabella firmatari (GE-35).')
    voce(d, 'Le regole delle chip.', 'Si calcolano in un solo punto, nel servizio che legge il '
         'parto, che restituisce le chip già calcolate: le stesse regole valgono all’apertura, '
         'dopo un passo e al clic su una card.')
    figura(d, png('gem13_s_chip_fonti.png'), LARGO, 'Da dove viene ogni chip: quando è verde, '
           'quando è di turno, chi scrive il dato e quando (ipotesi)')
    tabella(d, [
        ['Chip', 'Verde quando', 'Di turno quando', 'Chi scrive il dato, e quando'],
        ['Validato', 'ID_STATO 2, 4, 11 o 5', 'ID_STATO 1 BOZZA, o 0 dopo TORNA ALLA '
         'COMPILAZIONE', 'concentratore, esito di VALIDA (R009): ID_STATO 2, COD_FASE VALIDATO'],
        ['Firme dichiaranti', 'ID_STATO 4, 11 o 5; tratteggiata se N_DICHIARANTI è 0',
         'ID_STATO 2 con dichiaranti; la nota dice «firme N_FIRME di N_DICHIARANTI»',
         'concentratore: CARICA FILE (R006) e AGGIORNA STATO (R012) scrivono '
         'firmatari.CD_STATO_FIRMA; CONTINUA rilegge con R005 e scrive ID_STATO 4'],
        ['Conformità', 'ID_STATO 11 o 5; «non serve» se N_DOCUMENTI è 0', 'firme raccolte e '
         'N_DOCUMENTI maggiore di 0', 'concentratore, FIRMA dell’attestazione (R007): ID_STATO 11'],
        ['Firmato USC', 'ID_STATO 5', 'passi precedenti conclusi', 'concentratore, SÌ della Firma '
         'dell’USC (R007): ID_STATO 5, COD_FASE FIRMATO'],
        ['Definito in SIPO', 'ID_STATO_PRATICA 2', 'ID_STATO 5 e ID_STATO_PRATICA 1',
         '/finalizzaAtto, da DEFINISCI IN SIPO'],
        ['Da fare in WebApp (caso 2)', 'atto recuperato a 5 FIRMATO DA USC', 'COD_FASE '
         'PRENOTATO', 'concentratore, RECUPERA DA ANSC (R005)'],
        ['Recuperato da ANSC (caso 2)', 'COD_FASE RECUPERATO', 'atto firmato sulla WebApp e non '
         'ancora recuperato', 'concentratore, RECUPERA DA ANSC: ID_STATO 5, COD_FASE RECUPERATO'],
        ['Qualsiasi, rossa con la croce', '—', 'ULTIMO_ERRORE valorizzato sul passo di turno',
         'concentratore, a un esito incerto o a un errore; lo azzera il primo esito positivo '
         'successivo'],
    ], [1.3, 1.55, 1.6, 1.85])
    voce(d, 'Quando la pagina rilegge.', 'Solo in risposta a un gesto dell’operatore: la pagina '
         'non interroga ANSC a intervalli.')
    tabella(d, [
        ['Momento', 'Che cosa si rilegge', 'Chiamata ad ANSC'],
        ['Apertura della pagina', 'tutte le card', 'R005 per ogni idAnsc (si veda «Quando si '
         'apre»)'],
        ['Esito di un pulsante della pagina di destra', 'la card del gemello, dalla risposta del '
         'passo', 'nessuna: l’ha già scritta il concentratore'],
        ['Clic su una card', 'la card del gemello', 'R005 per il suo idAnsc'],
        ['AGGIORNA STATO (firma elettronica)', 'firmatari e card del gemello', 'R012, stato della '
         'presa visione'],
        ['RECUPERA DA ANSC (caso 2)', 'la card del gemello', 'R005 per idAnsc'],
        ['DEFINISCI IN SIPO', 'tutte le card', 'nessuna'],
        ['Risposta «stato cambiato»', 'la card del gemello', 'nessuna'],
    ], [2.2, 2.2, 1.9])
    voce(d, 'Due operatori sulla stessa pratica.', 'Ogni pulsante invia, con l’atto, il TS_UPD '
         'letto con la card. Se nel frattempo la riga è cambiata il concentratore non chiama ANSC '
         'e risponde «stato cambiato» con la riga nuova: la card si aggiorna e l’operatore vede '
         'dove è arrivato il gemello prima di ripetere il gesto.')
    voce(d, 'Ciò che cambia fuori da SIPO.', 'La firma elettronica del dichiarante (R012), l’atto '
         'completato sulla WebApp nel caso 2 e le azioni di un altro operatore non arrivano da '
         'soli: si vedono alla prossima rilettura, al clic sulla card, con AGGIORNA STATO o con '
         'RECUPERA DA ANSC. Lo stato letto in ANSC, se diverso, prevale sullo store e vi si '
         'riscrive con una riga di ANSC_LOG_AUDIT (RICONCILIAZIONE).')


# ═══════════════════════════════════════════════ main
def main():
    d = docx.Document(IN)
    fatti = []

    # ── A. sezione del Riepilogo riscritta
    a = heading(d, 'Il Riepilogo per gemello: documenti e firmatari', 2)
    b = heading(d, 'La pagina «Parto plurimo»', 2)
    fatti.append('tolti %d elementi (Riepilogo per gemello)' % togli_da_a(d, a, b))
    scrivi_prima(d, b, lambda: riepilogo_atto(d))

    # ── B. come si aggiornano le card, prima di DEFINISCI IN SIPO
    c = heading(d, 'DEFINISCI IN SIPO e CANCELLA PRATICA', 3)
    scrivi_prima(d, c, lambda: aggiornamento_card(d))

    # ── C. testi che citavano le linguette
    D.sostituisci(d, 'Una pagina esistente si modifica, il Riepilogo, che dopo la divisione ha '
                  'una linguetta per gemello.', 'Una pagina esistente si modifica, il Riepilogo '
                  'Atto, che conferma la divisione e poi raccoglie documenti e firmatari con un '
                  'pannello per nato.', attese=1, fatti=fatti)
    D.sostituisci(d, 'dopo il Riepilogo per gemello', 'dopo la raccolta per nato nel Riepilogo '
                  'Atto', attese=1, fatti=fatti)
    rifai_voce(d, para_che_inizia(d, 'Dopo la divisione. Si apre il Riepilogo per gemello'),
               'Dopo la divisione.', 'La pagina Riepilogo Atto si ricarica: al posto dell’avviso e '
               'di CONFERMA compaiono l’esito della divisione e, sotto i Dati Atto, un pannello per '
               'nato, in cui documenti e firmatari si registrano sugli atti appena creati.')
    rifai_voce(d, para_che_inizia(d, 'Dopo la CONFERMA del Riepilogo.'), 'Da AVANTI del '
               'Riepilogo Atto.', 'Sul primo gemello non concluso, con la sua pagina di destra.')
    D.sostituisci(d, 'se il Riepilogo non è stato confermato si apre il Riepilogo', 'finché '
                  'nessun gemello è validato si apre il Riepilogo Atto, sui pannelli dei nati',
                  attese=1, fatti=fatti)
    rifai_voce(d, para_che_inizia(d, 'Divisione, Riepilogo per gemello e una sola pagina.'),
               'Divisione, Riepilogo Atto e una sola pagina.', 'La conferma di oggi, nella '
               'pagina Riepilogo Atto, divide la pratica, stacca i numeri comunali e prenota gli '
               'atti; la stessa pagina mostra poi, sotto i Dati Atto, un pannello per nato con '
               'documenti e firmatari. Con AVANTI si apre la pagina «Parto plurimo»: una testata '
               'con il riquadro dello UC, DEFINISCI IN SIPO e CANCELLA PRATICA, una card per '
               'gemello con chip di stato e, a destra, la pagina del passo a cui il gemello '
               'selezionato è arrivato. Le card si aggiornano con l’esito di ogni passo, '
               'rileggendo le tabelle dell’integrazione. I gemelli si lavorano in qualsiasi '
               'ordine; riaprire la pratica dalla ricerca è già riprendere.')

    # ── D. tabelle
    pag = tabella_con(d, '#', 'Pagina o modale', 'Tipo', 'Caso', 'Si apre da', 'Sezione')
    r = riga_di(pag, 'P1')
    D.riscrivi_cella(r.cells[1], 'Riepilogo Atto: conferma della divisione, un pannello per nato '
                     'con documenti e firmatari')
    D.riscrivi_cella(r.cells[4], 'maschera dei gemelli; INDIETRO di P2; dettaglio o ricerca di '
                     'un gemello, finché nessuno è validato')
    D.riscrivi_cella(r.cells[5], 'Il Riepilogo Atto')
    D.riscrivi_cella(riga_di(pag, 'P2').cells[4], 'AVANTI di P1; dettaglio o ricerca di un '
                     'gemello')
    sint = tabella_con(d, 'Fase', 'Pagina', 'Servizi', 'Tabelle scritte', 'Stato SIPO · ANSC')
    D.riscrivi_cella(riga_di(sint, 'Divisione').cells[1], 'Riepilogo Atto, CONFERMA («la '
                     'pratica verrà divisa in N atti»)')
    D.riscrivi_cella(riga_di(sint, 'Riepilogo').cells[1], 'P1, un pannello per nato')
    tr = tabella_con(d, 'Da', 'Comando o evento', 'A', 'Condizione')
    r = riga_di(tr, 'Maschera dei gemelli')
    D.riscrivi_cella(r.cells[0], 'Riepilogo Atto (P1), prima della conferma')
    D.riscrivi_cella(r.cells[1], 'CONFERMA («la pratica verrà divisa in N atti»)')
    D.riscrivi_cella(r.cells[2], 'divisione automatica, poi P1 con un pannello per nato')
    r = riga_di(tr, 'Riepilogo (P1)')
    D.riscrivi_cella(r.cells[0], 'Riepilogo Atto (P1), dopo la conferma')
    D.riscrivi_cella(r.cells[1], 'AVANTI')
    D.riscrivi_cella(r.cells[3], 'ogni nato ha i documenti obbligatori del suo UC e i firmatari '
                     'salvati')
    D.riscrivi_cella(riga_di(tr, 'Dettaglio o ricerca di un gemello').cells[2], 'P2 sul primo '
                     'gemello non concluso; P1 finché nessun gemello è validato')
    nuova = D.clona_riga(tr, ('P2', 'INDIETRO', 'Riepilogo Atto (P1)', 'pannelli dei gemelli '
                              'validati in sola lettura'))
    riga_di(tr, 'Riepilogo Atto (P1), dopo la conferma')._tr.addnext(nuova._tr)
    err = tabella_con(d, 'Dove si ferma', 'Che cosa resta', 'Che cosa offre la pagina')
    r = riga_di(err, 'Riepilogo con documenti obbligatori mancanti')
    D.riscrivi_cella(r.cells[0], 'Riepilogo Atto con documenti obbligatori o firmatari mancanti')
    D.riscrivi_cella(r.cells[2], 'AVANTI inibito; l’intestazione del pannello è gialla e il '
                     'riquadro dice che cosa manca, nato per nato')
    it = tabella_con(d, 'Componente', 'Intervento')
    r = riga_di(it, 'Riepilogo della pratica (front-end e back-end delle nascite)')
    D.riscrivi_cella(r.cells[0], 'Riepilogo Atto (front-end e back-end delle nascite)')
    D.riscrivi_cella(r.cells[1], 'Dati Atto in testa; dopo la conferma della divisione la '
                     'sezione «Riepilogo per nato» con un pannello per nato (accordion): '
                     'intestazione con numero comunale, UC e stato, documenti e firmatari '
                     'registrati sull’atto del gemello, SALVA FIRMATARI per pannello; AVANTI '
                     'verso «Parto plurimo» inibito finché mancano documenti obbligatori o '
                     'firmatari, come nel Riepilogo standard.')
    cella(it, 'all-ansc-sipo', 1, 'Operazioni nuove da aggiungere al contratto ansc-v1.yaml: '
          'prenotazione del parto (numeri, R009 /prenota/evento, store e ANSC_SOGGETTO_ATTO in '
          'una sola azione), lettura del parto con rilettura dello stato e chip già calcolate, '
          'firme R012/R006/R007 per atto, recupero da ANSC del caso 2 (R005, controlli e '
          'registrazione), cancellazione del parto. Ogni operazione del gemello restituisce la '
          'riga aggiornata del gemello e, se il TS_UPD inviato non è più quello della riga, non '
          'chiama ANSC e risponde «stato cambiato».')

    # ── E. testata di «Parto plurimo»: INDIETRO
    for t in d.tables:
        if [c.text for c in t.rows[0].cells] == ['Pulsante', 'Quando è attivo',
                                                  'Che cosa deve fare, in ordine',
                                                  'Servizi e tabelle'] \
                and any(r.cells[0].text == 'Stato OTP ANSC' for r in t.rows):
            nuova = D.clona_riga(t, ('INDIETRO', 'nessuna chiamata in corso', '(1) apre il '
                                     'Riepilogo Atto del parto; (2) i pannelli dei gemelli già '
                                     'validati sono in sola lettura.', 'lettura dei pannelli come '
                                     'nel Riepilogo Atto'))
            break
    else:
        raise SystemExit('tabella della testata non trovata')

    # ── F. figure, riferimenti, punti aperti
    sostituisci_figura(d, 'Dalla divisione alla pagina «Parto plurimo»',
                       png('gem13_navigazione.pptx.png'), LARGO, 'Dal Riepilogo Atto alla pagina '
                       '«Parto plurimo»: conferma e raccolta per nato, comandi di testata, pagine '
                       'di destra nei due casi e card')
    sostituisci_figura(d, 'Il percorso pagina per pagina', png('gem13_s_percorso.png'), LARGO,
                       'Il percorso pagina per pagina: gemelli in stato omogeneo e in stato '
                       'eterogeneo')
    rif = D.trova_tabella(d, 'riferimento', 'natura')
    cella(rif, '[P1]', 1, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.9.pptx e '
          'DIMOSTRATORE_Pagina-Gemelli_SIPO-ANSC_v0.2.html — il Riepilogo Atto con un pannello per '
          'nato e la pagina «Parto plurimo» per i gemelli in stato omogeneo ed eterogeneo, con il '
          'modo in cui si aggiornano le card; mockup su dati fittizi; il dimostratore, con chiamate simulate, mostra '
          'anche le tabelle dell’integrazione e lo stato in ANSC accanto alle card.')
    op = D.trova_tabella(d, 'tema', 'questione')
    D.clona_riga(op, ('GE-35', 'Valori dei firmatari', 'La lettura delle card conta i dichiaranti '
                      'e le firme raccolte su firmatari.TY_SOGGETTO e CD_STATO_FIRMA, che '
                      'prendono i valori dai domini di Side (18 e 19, secondo i commenti degli '
                      'script). I valori non sono fra le sorgenti: vanno fissati, insieme al '
                      'valore che indica il dichiarante e a quello della firma raccolta.',
                      'Aperto'))

    # ── G. controllo dei residui, figure, frontespizio, storia
    residui = []
    for p in d.paragraphs:
        if re.search(r'linguett|Riepilogo per gemello', p.text) and \
                'le linguette non permettevano' not in p.text:
            residui.append(p.text[:90])
    for t in d.tables:
        intest = ' '.join(c.text for c in t.rows[0].cells).lower()
        if 'sintesi' in intest:      # Storia del documento: cita per mestiere il passato
            continue
        for r in t.rows:
            for c in r.cells:
                if re.search(r'linguett|Riepilogo per gemello', c.text):
                    residui.append(c.text[:90])
    assert not residui, residui
    n = 0
    for p in d.paragraphs:
        m = re.match(r'Figura \d+ – ', p.text)
        if m:
            n += 1
            D.testo_di(p, 'Figura %d – ' % n + p.text[m.end():])
    fatti.append('figure: %d' % n)
    fatti += D.frontespizio(d, '1.3', NOME, DATA)
    D.storia(d, DATA, '1.3', 'In sintesi · La modalità di integrazione · Punti aperti',
             'Il Riepilogo per gemello a linguette diventa la pagina Riepilogo Atto di SIPO: Dati '
             'Atto in testa, conferma della divisione e, dopo, un pannello per nato (accordion) '
             'con documenti e firmatari; AVANTI verso «Parto plurimo», INDIETRO da «Parto '
             'plurimo». Nuova sezione «Come si aggiornano le card»: chi scrive i dati, '
             'l’interrogazione del parto, le regole delle chip, quando la pagina rilegge, due '
             'operatori sulla stessa pratica. GE-35.')
    d.save(OUT)
    for f in fatti:
        print(' ·', f)
    print('salvato', OUT)


if __name__ == '__main__':
    main()
