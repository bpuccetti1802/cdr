# -*- coding: utf-8 -*-
"""Analisi delle nascite gemellari, v1.2 (11/12/2026), dal FILE REALE della v1.1.

Allinea l'analisi alla proposta PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.7.pptx, approvata
dall'utente, per ENTRAMBI i casi:
- la pagina si chiama «Parto plurimo»; testata con il riquadro dello UC, DEFINISCI IN SIPO e
  CANCELLA PRATICA (niente RECUPERA PRATICA, niente riepilogo dei numeri);
- stato omogeneo: a destra le pagine di SIPO di oggi (Anteprima Atto con VALIDA, Firme dei
  dichiaranti, Attestazione di conformità, Firma dell'Ufficiale di Stato Civile); la
  validazione parte da VALIDA, non all'apertura (GE-32 chiuso);
- stato eterogeneo: stessa pagina, a destra «Dati per la WebApp» (ex modale) e «Recupero da
  ANSC» in un passo solo (niente confronto campo per campo, l'atto SIPO non si riscrive).
Per ogni pulsante: condizione di abilitazione, passi da implementare, servizi, tabelle, esito.
Il capitolo «La modalità di integrazione» si riscrive dal paragrafo «Le pagine da costruire»
alle «Trascrizioni da ospedale», conservando la sezione della divisione; più i refusi residui.
Figure: diagrammi_gemellari_v1_2_pptx.py (gem12_*).

    /Library/Developer/CommandLineTools/usr/bin/python3 gemellari_v1_2.py
"""
import os
import re
import sys

import docx
from docx.text.paragraph import Paragraph

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import docx_comune as D                                             # noqa: E402
from genera_testo_libero import par, voce, tabella                 # noqa: E402
from gemellari_v0_2 import in_coda, sposta_prima, para_che_inizia, figura  # noqa: E402
from gemellari_v0_4 import rifai_voce, riga_di                     # noqa: E402

BASE = os.path.dirname(QUI)
IN = os.path.join(BASE, 'ANALISI_Nascite-Gemellari_SIPO-ANSC_v1.1.docx')
OUT = os.path.join(BASE, 'ANALISI_Nascite-Gemellari_SIPO-ANSC_v1.2.docx')
NOME = 'ANALISI_Nascite-Gemellari_SIPO-ANSC'
DATA = '11/12/2026'
IMG = os.path.join(QUI, 'img', 'gemellari')
LARGO = 6.3


def png(nome):
    return os.path.join(IMG, nome)


def h(d, livello, t):
    return d.add_paragraph(t, style='Heading %d' % livello)


def tabella_con(d, *voci):
    t = [x for x in d.tables if all(v in [c.text for c in x.rows[0].cells] for v in voci)]
    assert len(t) == 1, (voci, len(t))
    return t[0]


def cella(t, primo, col, testo):
    D.riscrivi_cella(riga_di(t, primo).cells[col], testo)


def scrivi_prima(d, ancora, funzione):
    racc = in_coda(d)
    funzione()
    nuovi = racc()
    sposta_prima(nuovi, ancora)
    return nuovi


def heading(d, testo, livello):
    t = [p for p in d.paragraphs if p.style.name == 'Heading %d' % livello
         and p.text.strip() == testo]
    assert len(t) == 1, (testo, len(t))
    return t[0]._p


def togli_da_a(d, inizio, fine):
    """Toglie gli elementi del corpo da `inizio` (compreso) a `fine` (escluso)."""
    corpo = inizio.getparent()
    figli = list(corpo)
    i, j = figli.index(inizio), figli.index(fine)
    for e in figli[i:j]:
        assert not D.ha_commenti(e)
        corpo.remove(e)
    return j - i


# I pulsanti si descrivono con la stessa tabella ovunque.
INTEST = ['Pulsante', 'Quando è attivo', 'Che cosa deve fare, in ordine', 'Servizi e tabelle']
LARG = [1.05, 1.15, 2.6, 1.5]


def pulsanti(d, righe):
    tabella(d, [INTEST] + righe, LARG)


# ═══════════════════════════════════════════════ 1. pagine da costruire e percorso
def pagine_e_percorso(d):
    h(d, 2, 'Le pagine da costruire')
    par(d, 'La pagina del parto è una sola, «Parto plurimo», per entrambi i casi: a sinistra una '
        'card per gemello, a destra la pagina del passo a cui è arrivato il gemello selezionato. '
        'Per i gemelli in stato omogeneo (caso 1) le pagine di destra sono quelle del workflow '
        'SIPO-ANSC dell’atto singolo [R5], come SIPO le mostra oggi per gli altri UC; per i '
        'gemelli in stato eterogeneo (caso 2) gli atti si formano sulla WebApp e a destra ci sono '
        'due pagine nuove, che preparano i dati per la WebApp e recuperano l’atto firmato. Una '
        'pagina esistente si modifica, il Riepilogo, che dopo la divisione ha una linguetta per '
        'gemello. La colonna «Sezione» rimanda al punto del capitolo che le descrive.')
    tabella(d, [
        ['#', 'Pagina o modale', 'Tipo', 'Caso', 'Si apre da', 'Sezione'],
        ['P1', 'Riepilogo per gemello: documenti e firmatari', 'pagina esistente, modificata',
         '1 e 2', 'divisione riuscita', 'Il Riepilogo per gemello'],
        ['P2', 'Parto plurimo', 'pagina nuova', '1 e 2', 'CONFERMA di P1; dettaglio o ricerca '
         'di un gemello', 'La pagina «Parto plurimo»'],
        ['P3', 'Anteprima Atto', 'pagina di SIPO di oggi, a destra di P2', '1', 'gemello in '
         'BOZZA selezionato', 'Stato omogeneo'],
        ['P4', 'Firme dei dichiaranti', 'come P3', '1', 'gemello CONFERMATO con dichiaranti',
         'Stato omogeneo'],
        ['P5', 'Attestazione di conformità', 'come P3', '1', 'firme raccolte e documenti da '
         'attestare', 'Stato omogeneo'],
        ['P6', 'Firma dell’Ufficiale di Stato Civile', 'come P3', '1', 'nessun documento da '
         'attestare, oppure atto FIRMATO PER CONFORMITÀ', 'Stato omogeneo'],
        ['P7', 'Dati per la WebApp', 'pagina nuova, a destra di P2', '2', 'gemello da fare in '
         'WebApp selezionato', 'Stato eterogeneo'],
        ['P8', 'Recupero da ANSC', 'pagina nuova, a destra di P2', '2', 'RECUPERA DA ANSC; '
         'gemello recuperato e non definito', 'Stato eterogeneo'],
        ['M1', 'Definisci in SIPO', 'modale', '1 e 2', 'DEFINISCI IN SIPO, se non tutti gli '
         'atti sono firmati dall’USC', 'DEFINISCI IN SIPO e CANCELLA PRATICA'],
        ['M2', 'Cancella pratica', 'modale', '1 e 2', 'CANCELLA PRATICA', 'DEFINISCI IN SIPO e '
         'CANCELLA PRATICA'],
        ['M3', 'Recupera numeri e prenotazione', 'modale', '1 e 2', 'avviso dopo la divisione, '
         'solo se numeri o prenotazione non sono completi', 'La divisione'],
        ['M8', 'Verifica in ANSC', 'modale', '1', 'chip rossa dopo un esito incerto',
         'Stato omogeneo'],
    ], [0.4, 1.55, 1.25, 0.45, 1.55, 1.1])
    par(d, 'Non ci sono altre modali: la validazione e le firme sono pagine (P3…P6), i dati per '
        'la WebApp e il recupero pure (P7, P8). Non ci sono più il comando per riprendere la '
        'pratica, il riepilogo dei numeri, la verifica campo per campo del recupero e '
        'l’aggiornamento di SIPO dai dati di ANSC.')
    figura(d, png('gem12_navigazione.pptx.png'), LARGO, 'Dalla divisione alla pagina «Parto '
           'plurimo»: comandi di testata, pagine di destra nei due casi e card')
    par(d, 'Il percorso dei due casi, pagina per pagina; è la slide della proposta che riassume '
        'il flusso [P1].')
    figura(d, png('gem12_s_percorso.png'), LARGO, 'Il percorso pagina per pagina: gemelli in '
           'stato omogeneo e in stato eterogeneo')
    h(d, 2, 'Il percorso in sintesi')
    tabella(d, [
        ['Fase', 'Pagina', 'Servizi', 'Tabelle scritte', 'Stato SIPO · ANSC'],
        ['Compilazione', 'maschera dei gemelli (come oggi)', 'nascita-be; R005 sui genitori',
         'ATTO_NASCITA, ATTO_NASCITA_SOGGETTO; riga dello store del gemello 1',
         '1 IN LAVORAZIONE · —'],
        ['Divisione', 'conferma di oggi («la pratica verrà divisa in N atti»)',
         '/performAttiPlurigemellari; POST /richiesta; R009 /prenota/evento; PKG_FORMULARI',
         'ATTO (N atti); numerazione; ANSC_STATO_ATTO; ANSC_SOGGETTO_ATTO; ANSC_LOG_AUDIT',
         '1 · 1 BOZZA per ciascun gemello'],
        ['Riepilogo', 'P1, una linguetta per gemello', '—', 'MATR_USR.ALLEGATO, '
         'ANSC_USR.firmatari, sull’atto di ciascun gemello', '1 · 1 BOZZA'],
        ['Pagine del gemello, caso 1', 'P2 con P3…P6 a destra', 'R001, R009, R010, R012, R006, '
         'R007', 'store, ANSC_PAYLOAD, ALLEGATO, firmatari, forzatura_validazione, '
         'ANSC_SOGGETTO_ATTO, ANSC_LOG_AUDIT', 'per gemello: 1 · 1 → 5 FIRMATO DA USC'],
        ['WebApp e recupero, caso 2', 'P2 con P7 e P8 a destra; WebApp ANSC', 'R005 per '
         'idAnsc', 'ANSC_STATO_ATTO, ANSC_SOGGETTO_ATTO, ANSC_LOG_AUDIT', 'per gemello: 1 · 1 '
         '→ 5 sulla WebApp, poi recuperato'],
        ['Definizione, entrambi i casi', 'DEFINISCI IN SIPO in testata di P2 (M1 se non tutti '
         'firmati)', '/finalizzaAtto per ciascun atto firmato e non definito', 'ATTO, '
         'ATTO_SCANSIONATO, ANSC_SOGGETTO_ATTO', 'per gemello: 1 → 2 DEFINITO · 5'],
        ['Parto concluso', 'P2, tutti i gemelli definiti', '—', '—',
         'tutti 2 DEFINITO · 5 FIRMATO DA USC'],
    ], [1.0, 1.25, 1.35, 1.6, 1.1])


# ═══════════════════════════════════════════════ 2. M3, in coda alla divisione
def recupera_numeri(d):
    par(d, 'Il comando dell’avviso, RECUPERA NUMERI E PRENOTAZIONE (M3), è l’unico pulsante di '
        'questa fase oltre alla conferma di oggi:')
    pulsanti(d, [
        ['RECUPERA NUMERI E PRENOTAZIONE (M3)', 'nel Riepilogo, solo se dopo la divisione manca '
         'un numero comunale o un idAnsc', '(1) disabilita la pagina; (2) legge le righe del parto '
         'in ANSC_STATO_ATTO; (3) per ciascun numero già staccato cerca in ANSC con R005 '
         '(numero comunale e data) se la bozza esiste già; (4) stacca i soli numeri mancanti, '
         'nello stesso ordine di POS_GEMELLO; (5) prenota i soli atti mancanti, con gli stessi '
         'numeri; (6) abbina gli idAnsc per numero; (7) compone i testi; (8) toglie l’avviso. '
         'Un esito incerto non si ripete alla cieca: si torna al passo (3).',
         'R005; POST /richiesta; R009 /prenota/evento; ANSC_STATO_ATTO, ANSC_SOGGETTO_ATTO, '
         'DATI_ATTO_ESTERNO, ANSC_LOG_AUDIT (PRENOTAZIONE)'],
    ])


# ═══════════════════════════════════════════════ 3. Riepilogo, pagina, casi, stati, errori
def riepilogo(d):
    h(d, 2, 'Il Riepilogo per gemello: documenti e firmatari')
    par(d, 'È la pagina Riepilogo del workflow standard [R5], con i firmatari e i documenti '
        'richiesti dall’UC, che per il parto plurimo si apre dopo la divisione e mostra una '
        'linguetta per ciascun gemello. Gli atti esistono già: documenti e firmatari si '
        'registrano sull’atto del gemello, come per l’atto singolo, senza tabelle di appoggio. '
        'Vale per entrambi i casi.')
    figura(d, png('gem12_s_riepilogo.png'), LARGO, 'Il Riepilogo per gemello: una linguetta per '
           'ciascun atto, con documenti e firmatari, e il riquadro delle mancanze (ipotesi)')
    voce(d, 'Linguette.', 'Una per gemello, nell’ordine di nascita (POS_GEMELLO), con '
         'l’etichetta «GEMELLO k · COGNOME NOME». Dentro ci sono solo Documenti e Firmatari: i '
         'dati del nato restano nella maschera dei gemelli.')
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
    voce(d, 'Mancanze.', 'Come nel Riepilogo standard: CONFERMA resta inibita finché un gemello '
         'non ha tutti i documenti obbligatori del suo UC. Un riquadro elenca, gemello per '
         'gemello, che cosa manca.')
    pulsanti(d, [
        ['Linguetta «GEMELLO k»', 'sempre', '(1) se la linguetta lasciata ha firmatari '
         'modificati e non salvati chiede se salvarli; (2) legge UC del gemello, documenti '
         'richiesti, documenti caricati e firmatari; (3) mostra documenti e firmatari del gemello.',
         'ANSC_STATO_ATTO (UC); ALLEGATI_USECASE; SOGGETTI_USECASE; ALLEGATO; firmatari; '
         'ATTO_NASCITA_SOGGETTO'],
        ['CARICA (+) su un documento', 'documento richiesto e non ancora caricato, o da '
         'sostituire', '(1) apre la scelta del file (PDF, JPG, TIF, P7M: ANSC_10); (2) controlla '
         'formato e dimensione; (3) registra il file sull’atto del gemello, in stato 0 (locale), '
         'con il tipo ANSC_09 del documento; (4) aggiorna il riquadro delle mancanze.',
         'MATR_USR.ALLEGATO (cd_stato 0, ty_allegato, id_atto_sipo del gemello)'],
        ['ELIMINA su un documento', 'documento in stato 0, mai inviato ad ANSC', '(1) chiede '
         'conferma; (2) cancella la riga; (3) aggiorna le mancanze. Un documento già inviato '
         'non si elimina da qui.', 'MATR_USR.ALLEGATO'],
        ['SALVA FIRMATARI', 'firmatari della linguetta modificati', '(1) controlla che ci sia '
         'almeno l’ufficiale e che i soggetti obbligatori dell’UC siano presenti; (2) registra '
         'i firmatari della sola linguetta attiva, con stato «da firmare»; (3) conferma con un '
         'messaggio.', 'ANSC_USR.firmatari dell’atto della linguetta (ty_soggetto, '
         'cd_stato_firma); SOGGETTI_USECASE in lettura'],
        ['CONFERMA', 'tutti i gemelli hanno i documenti obbligatori del loro UC e i firmatari '
         'salvati', '(1) ricontrolla le mancanze su tutti i gemelli; (2) apre la pagina «Parto '
         'plurimo» sul primo gemello nell’ordine di nascita, con la sua pagina di destra '
         '(Anteprima Atto nel caso 1, Dati per la WebApp nel caso 2).', 'ALLEGATO e '
         'ALLEGATI_USECASE di tutti i gemelli, in lettura'],
    ])


def pagina_parto(d):
    h(d, 2, 'La pagina «Parto plurimo»')
    par(d, 'La pagina ha tre zone: una testata con i dati del parto, il riquadro dello UC e i '
        'comandi del parto; a sinistra una card per ciascun gemello, piccola e senza pulsanti, '
        'con le chip di stato; a destra la pagina di SIPO del passo a cui è arrivato il gemello '
        'selezionato. I gemelli possono essere in stati diversi e si lavorano in qualsiasi '
        'ordine; ogni esito aggiorna le chip della card.')
    figura(d, png('gem12_s_anteprima.png'), LARGO, 'La pagina «Parto plurimo», stato omogeneo: '
           'il gemello 3 selezionato, a destra la sua Anteprima Atto (ipotesi)')

    h(d, 3, 'Quando si apre')
    voce(d, 'Dopo la CONFERMA del Riepilogo.', 'Sul primo gemello, con la sua pagina di destra.')
    voce(d, 'Dal dettaglio o dalla ricerca di un gemello.', 'Qualunque atto con '
         'ID_LAVORAZIONE_PADRE, o che lo è per altri, porta alla pagina del suo parto; se il '
         'Riepilogo non è stato confermato si apre il Riepilogo. Non c’è un comando per '
         'riprendere: riaprire la pratica è già riprendere.')
    par(d, 'All’apertura la pagina esegue, nell’ordine:')
    voce(d, '1.', 'legge le righe del parto con l’interrogazione descritta in «Le tabelle»;')
    voce(d, '2.', 'per ciascuna riga con idAnsc legge lo stato in ANSC con R005 per idAnsc; se '
         'lo store è rimasto indietro, per esempio dopo una chiusura del browser, vale lo stato '
         'letto in ANSC, che si riscrive in ANSC_STATO_ATTO (ID_STATO, STATO) con una riga di '
         'ANSC_LOG_AUDIT (RICONCILIAZIONE);')
    voce(d, '3.', 'confronta ID_ANSC e ID_UC_ANSC di ANSC_SOGGETTO_ATTO con lo store: una '
         'differenza blocca la card del gemello e lo segnala alla supervisione [R1];')
    voce(d, '4.', 'blocca anche la card di un atto a 3 ANNULLATO, 9 CANCELLATO o 10 INEFFICACE;')
    voce(d, '5.', 'calcola le chip di ciascuna card e l’abilitazione dei comandi di testata;')
    voce(d, '6.', 'seleziona il primo gemello non concluso nell’ordine di nascita e apre a '
         'destra la pagina del suo passo; se tutti sono conclusi seleziona il gemello 1, in sola '
         'lettura.')
    par(d, 'Se R005 non risponde per un gemello la pagina si apre lo stesso, con lo stato dello '
        'store e la chip del passo in corso rossa: la rilettura si ripete selezionando la card.')

    h(d, 3, 'La testata')
    par(d, 'Riporta genitori e dichiarante (codici fiscali mascherati), data e luogo, tipo atto, '
        'Modello e numero degli atti, lo stato della sessione OTP verso ANSC e due comandi, '
        'DEFINISCI IN SIPO e CANCELLA PRATICA. Al centro il riquadro dello UC, ben visibile, che '
        'dice anche in quale dei due casi si è:')
    tabella(d, [
        ['Caso', 'Riquadro dello UC', 'Fonte'],
        ['1 — stato omogeneo', 'bordo rosso: «UC 11111000» in grande, la descrizione dell’UC '
         '(per esempio «Dichiarazione entro i 10 giorni – resa dal padre») e «lo stesso per i N '
         'gemelli · stato omogeneo»', 'ANSC_STATO_ATTO.ID_UC_ANSC, uguale su tutte le righe del '
         'parto; descrizione dal catalogo degli UC (decodifica ANSC_03)'],
        ['2 — stato eterogeneo', 'bordo giallo: «UC diversi» in grande, «Atti da formare sulla '
         'WebApp» e «in ANSC caso di servizio 11999999 · lo UC di ciascun gemello è sulla sua '
         'card»', 'ANSC_STATO_ATTO.ID_UC_ANSC = 11999999; UC specifico di ciascun gemello sulla '
         'card (GE-33)'],
    ], [1.3, 2.8, 2.2])
    pulsanti(d, [
        ['Stato OTP ANSC', 'sempre', '(1) mostra il tempo residuo della sessione verso ANSC '
         '(verde se valido, giallo sotto la soglia di guardia, rosso se assente); (2) con il clic '
         'apre la richiesta o il rinnovo del codice; (3) a codice consegnato aggiorna il tempo.',
         'GET e PUT /ansc/v1/sessione [R1]'],
        ['DEFINISCI IN SIPO', 'almeno un atto FIRMATO DA USC (caso 1) o recuperato (caso 2) e '
         'non ancora definito in SIPO', 'si veda «DEFINISCI IN SIPO e CANCELLA PRATICA»',
         '/finalizzaAtto per atto'],
        ['CANCELLA PRATICA', 'nessun atto del parto FIRMATO DA USC', 'si veda «DEFINISCI IN SIPO '
         'e CANCELLA PRATICA»', 'R005, R011, PUT /scarta, /cancellaAnnullaAtto'],
    ])

    h(d, 3, 'Le card e le chip')
    par(d, 'Una card per gemello, nell’ordine di nascita. Dice chi è il gemello e dove è '
        'arrivato. Le chip non si cliccano: il clic sulla card seleziona il gemello e apre a '
        'destra la pagina del suo passo. Le chip sono cinque nel caso 1 e tre nel caso 2.')
    figura(d, png('gem12_s_regole.png'), LARGO, 'Stato omogeneo: le chip della card, la pagina '
           'che si apre per ciascuno stato e l’abilitazione dei comandi di testata (ipotesi)')
    tabella(d, [
        ['Elemento della card', 'Caso', 'Fonte'],
        ['Gemello k · sesso · nome', '1 e 2', 'ANSC_SOGGETTO_ATTO.NUM_PROGRESSIVO_GEMELLO; '
         'ATTO_NASCITA_SOGGETTO'],
        ['Numero comunale, in grande', '1 e 2', 'ANSC_STATO_ATTO.NUMERO_ATTO'],
        ['idAnsc, con il numero comunale evidenziato', '1 e 2', 'ANSC_STATO_ATTO.ID_ANSC'],
        ['UC del gemello e tipologia di nascita (1 nato vivo, 2 nato morto, 3 nato vivo poi '
         'deceduto)', '2', 'UC specifico (GE-33); ANSC_SOGGETTO_ATTO.ID_TIPO_NASCITA (ANSC_107)'],
        ['Chip Validato', '1', 'ID_STATO 2 o successivo, COD_FASE VALIDATO'],
        ['Chip Firme dichiaranti', '1', 'ID_STATO 4 o successivo; firmatari.cd_stato_firma'],
        ['Chip Conformità', '1', 'ID_STATO 11; «non serve» se l’atto non ha documenti da '
         'attestare'],
        ['Chip Firmato USC', '1', 'ID_STATO 5'],
        ['Chip Da fare in WebApp', '2', 'verde quando l’atto risulta FIRMATO DA USC in ANSC'],
        ['Chip Recuperato da ANSC', '2', 'COD_FASE RECUPERATO'],
        ['Chip Definito in SIPO', '1 e 2', 'MATR_USR.ATTO.ID_STATO_PRATICA = 2; rossa se la '
         '/finalizzaAtto non è riuscita'],
        ['Chip rossa su un passo', '1 e 2', 'esito incerto o recupero INCOERENTE o NON TROVATO '
         '(ANSC_STATO_ATTO.ULTIMO_ERRORE)'],
        ['Nota sotto le chip', '1 e 2', 'stato in parole, per esempio «2 DEFINITO il …» o '
         '«recuperato il … alle …»'],
    ], [2.6, 0.6, 3.1])
    par(d, 'La chip ha cinque aspetti: verde con la spunta (passo concluso), rossa con il punto '
        '(passo di turno: è la pagina aperta a destra), grigia (passo successivo), tratteggiata '
        '(«Conformità: non serve», senza documenti da attestare), rossa piena con la croce '
        '(esito da verificare, recupero non riuscito o definizione non riuscita).')
    pulsanti(d, [
        ['Clic su una card', 'nessuna chiamata in corso nella pagina', '(1) se la pagina di '
         'destra ha dati non salvati chiede conferma; (2) seleziona la card; (3) rilegge lo stato '
         'del gemello in ANSC con R005 e lo riscrive nello store se è cambiato; (4) apre a destra '
         'la pagina del suo passo (tabelle «Stato del gemello → pagina» nei due casi).',
         'R005 per idAnsc; ANSC_STATO_ATTO (ID_STATO, STATO); ANSC_LOG_AUDIT (RICONCILIAZIONE)'],
    ])
    voce(d, 'Un’azione alla volta.', 'Mentre la pagina di destra o una modale chiama un servizio, '
         'i suoi pulsanti, le card e i comandi di testata si disabilitano: nessuna chiamata parte '
         'due volte.')
    voce(d, 'Sessione OTP.', 'Se la sessione verso ANSC manca o è sotto la soglia di guardia, i '
         'pulsanti che chiamano ANSC la chiedono prima di partire, con il comando dello stato OTP '
         'in testata.')

    h(d, 3, 'DEFINISCI IN SIPO e CANCELLA PRATICA')
    figura(d, png('gem12_s_definisci.png'), 5.2, 'DEFINISCI IN SIPO con un atto non ancora '
           'firmato: la modale dice che cosa si definisce e che cosa resta (ipotesi)')
    par(d, 'DEFINISCI IN SIPO è il «Definisci» del workflow standard portato al parto, uguale nei '
        'due casi: definisce in SIPO gli atti già formati in ANSC. La Firma dell’Ufficiale di '
        'Stato Civile e il recupero non definiscono nulla in SIPO.')
    pulsanti(d, [
        ['DEFINISCI IN SIPO', 'almeno un atto FIRMATO DA USC (caso 1) o recuperato (caso 2) non '
         'ancora definito', '(1) rilegge con R005 lo stato di ogni atto del parto; (2) se non '
         'tutti sono firmati apre la modale M1 con, per ogni gemello, numero comunale, stato in '
         'ANSC e «si definisce in SIPO» o «resta da completare», e attende PROSEGUI; se tutti lo '
         'sono prosegue senza chiedere; (3) per ogni atto firmato e non definito, nell’ordine di '
         'nascita, chiama la /finalizzaAtto, che genera il PDF da TXT_TESTO_ATTO e porta l’atto a '
         '2 DEFINITO; (4) dopo l’iscrizione anagrafica scrive ANSC_SOGGETTO_ATTO.ID_SOGGETTO; '
         '(5) accende la chip «Definito in SIPO» o, se la /finalizzaAtto non riesce, la fa rossa '
         'e passa all’atto successivo (GE-21); (6) aggiorna i comandi di testata.',
         '/finalizzaAtto; ATTO (ID_STATO_PRATICA 2, DATA_DEFINIZIONE_ATTO); ATTO_SCANSIONATO; '
         'ANSC_SOGGETTO_ATTO.ID_SOGGETTO; ANSC_LOG_AUDIT'],
        ['PROSEGUI (M1)', 'sempre', 'chiude la modale e continua dal passo (3).', '—'],
        ['ANNULLA (M1)', 'sempre', 'chiude la modale senza scrivere nulla.', '—'],
        ['CANCELLA PRATICA', 'nessun atto del parto FIRMATO DA USC', '(1) rilegge con R005 lo '
         'stato di ogni atto (nel caso 2 un atto può essere stato firmato sulla WebApp dopo '
         'l’ultima lettura: se lo è, la cancellazione si ferma e il comando si disabilita); '
         '(2) apre la modale M2, che elenca gli atti e dice che bozze e numeri saranno '
         'cancellati; (3) a conferma chiama R011 /evento/elimina su ogni bozza; (4) scarta i '
         'numeri comunali; (5) cancella la pratica in SIPO; (6) torna alla ricerca degli atti. '
         'Se R011 non risponde per un atto non si ripete: si legge lo stato con R005 e si '
         'cancella solo ciò che è ancora in bozza.', 'R005; R011; PUT /scarta; '
         '/cancellaAnnullaAtto (ANNULLAMENTOPRATICA); ANSC_STATO_ATTO (ID_STATO 9, COD_FASE '
         'ANNULLATO); DATI_ATTO_ESTERNO (3 Scartato)'],
    ])
    voce(d, 'Più volte.', 'DEFINISCI IN SIPO si può eseguire più volte: tratta solo gli atti '
         'firmati e non ancora definiti. Un gemello rimasto indietro si riprende selezionandone '
         'la card.')

    h(d, 3, 'Il testo dell’atto')
    par(d, 'Lo compone SIPO con il formulario dopo la prenotazione, quando sono noti il numero '
        'comunale del gemello e gli identificativi nazionali dei fratelli, e lo conserva in '
        'ANSC_SOGGETTO_ATTO.TXT_TESTO_ATTO. Nel caso 1 compare a destra nella pagina Anteprima '
        'Atto e viaggia con la validazione in evento.composizioneCompleta, come chiede ANSC per '
        'le bozze prenotate da gestionale [A12]; nel caso 2 compare nella pagina Dati per la '
        'WebApp e l’ufficiale lo copia nella composizione libera della bozza.')
    par(d, 'Per poter inserire il testo dell’atto per i gemelli sarà necessario intervenire sul '
        'processo che genera il testo, in quanto dovranno essere aggiunte le informazioni '
        'relative agli IdAnsc di ogni atto e ai riferimenti agli altri gemelli (GE-26).')
    voce(d, 'Come si corregge.', 'Il testo non si scrive nelle pagine: si corregge correggendo i '
         'dati della pratica (INDIETRO o TORNA ALLA COMPILAZIONE) e si ricompone. [DA VERIFICARE: '
         'se serva anche una modifica libera del testo, come per gli atti a testo libero.]')
    voce(d, 'Che cosa resta in SIPO.', 'DEFINISCI IN SIPO genera il PDF da TXT_TESTO_ATTO. Nel '
         'caso 1 è il testo inviato ad ANSC; nel caso 2 il recupero vi registra la composizione '
         'letta da ANSC, cioè il testo firmato sulla WebApp (GE-25).')


def caso_1(d):
    h(d, 2, 'Gemelli in stato omogeneo (caso 1): le pagine del gemello')
    par(d, 'Le pagine sono quelle del workflow SIPO-ANSC dell’atto singolo [R5], come SIPO le '
        'mostra oggi per gli altri UC: Anteprima Atto, Firme dei dichiaranti, Attestazione di '
        'conformità, Firma dell’Ufficiale di Stato Civile. Si riusano adattandole in tre punti: '
        'si aprono nell’area di destra della pagina del parto, per il gemello selezionato; '
        'l’esito di un passo aggiorna le chip della card e apre nella stessa area la pagina del '
        'passo successivo; la Firma dell’USC non definisce l’atto in SIPO, perché la definizione '
        'si fa per il parto con DEFINISCI IN SIPO. Ogni pagina ha in testa la riga «<pagina> per '
        'l’atto: ID ANSC … - Usecase: … - <descrizione dell’UC>».')
    tabella(d, [
        ['Stato del gemello (ANSC_11 · COD_FASE)', 'Pagina che si apre a destra'],
        ['1 BOZZA · PRENOTATO, o dopo TORNA ALLA COMPILAZIONE', 'Anteprima Atto'],
        ['2 CONFERMATO · VALIDATO, con dichiaranti', 'Firme dei dichiaranti'],
        ['firme raccolte, con documenti da attestare', 'Attestazione di conformità'],
        ['senza documenti da attestare, oppure 11 FIRMATO PER CONFORMITÀ', 'Firma dell’Ufficiale '
         'di Stato Civile'],
        ['5 FIRMATO DA USC, non definito in SIPO', 'atto in sola lettura; DEFINISCI IN SIPO in '
         'testata'],
        ['5 FIRMATO DA USC e 2 DEFINITO in SIPO', 'atto concluso, in sola lettura'],
    ], [3.3, 3.0])

    h(d, 3, 'Anteprima Atto')
    par(d, 'A sinistra gli estremi dell’atto (registro, parte e serie, numero comunale, cognome, '
        'nome e sesso del nato), a destra il testo dell’atto (TXT_TESTO_ATTO), in basso INDIETRO '
        'e VALIDA. Come nelle pagine di oggi la validazione non parte all’apertura: parte da '
        'VALIDA. Aprire la pagina, o passare da un gemello all’altro, non chiama ANSC (GE-32).')
    pulsanti(d, [
        ['INDIETRO', 'sempre, finché l’atto non è CONFERMATO', '(1) torna ai dati del gemello '
         'nella maschera dei gemelli, sull’atto del gemello (la divisione non si annulla); '
         '(2) al salvataggio dei dati ricompone il testo; (3) riapre la pagina del parto sullo '
         'stesso gemello.', 'nessuna chiamata ad ANSC; ANSC_SOGGETTO_ATTO.TXT_TESTO_ATTO'],
        ['VALIDA', 'gemello in BOZZA, sessione OTP valida', '(1) disabilita la pagina; (2) invia '
         'con R001 i documenti del gemello ancora in stato 0 e attende ANSC_08 = 3 Inserito; '
         '(3) costruisce il modello evento del gemello con i campi del parto (si veda sotto) e '
         'composizioneCompleta = TXT_TESTO_ATTO; (4) respinge senza chiamare ANSC la '
         'combinazione dei due flag dello stato del nato entrambi a S; (5) chiama R009 '
         '/validazione/evento sulla bozza prenotata (GE-02); (6) mostra l’esito nella pagina. '
         'Esito positivo: scrive lo stato 2 CONFERMATO e la chip «Validato» diventa verde; a '
         'destra si apre Firme dei dichiaranti, o la pagina successiva se l’atto non ha '
         'dichiaranti. Errori: l’atto resta in BOZZA, gli errori si leggono nella pagina '
         '(codice, campo, testo) e si correggono con INDIETRO. Anomalie superabili: come nel '
         'workflow standard, il solo USC può forzare con una seconda R009 con il forcingCode. '
         'Esito incerto: non si ripete; la chip diventa rossa e si offre VERIFICA IN ANSC (M8).',
         'R001; R009 /validazione/evento; ALLEGATO (cd_stato, id_ansc_allegato); ANSC_STATO_ATTO '
         '(ID_STATO, STATO, COD_FASE VALIDATO, TS_VALIDAZIONE, ULTIMO_ERRORE); '
         'ANSC_PAYLOAD.TXT_PAYLOAD; forzatura_validazione; ANSC_LOG_AUDIT (VALIDAZIONE)'],
    ])
    voce(d, 'Il modello evento.', 'Il concentratore valorizza i campi che nessun mapping '
         'dichiara: partoGemellare, numeroGemelli, progressivoGemello, gli elenchi dei fratelli e '
         'lo stato del nato (natoMorto, natoVivoMaDeceduto) dai flag di SIPO.')
    voce(d, 'L’identificativo.', 'La validazione deve riconoscere la bozza prenotata (GE-02): se '
         'restituisce un idAnsc diverso, si riallineano lo store, la riga del gemello e i '
         'riferimenti dei due fratelli adiacenti.')

    h(d, 3, 'Firme dei dichiaranti')
    figura(d, png('gem12_s_firma_dich.png'), LARGO, 'La pagina Firme dei dichiaranti del '
           'gemello 2: il padre con la firma elettronica, la madre su carta (ipotesi)')
    par(d, 'Elenca i dichiaranti registrati nel Riepilogo per quel gemello, uno per riga, con la '
        'modalità di firma, lo stato e le azioni; sotto, il conteggio delle firme raccolte. La '
        'pagina non è fra gli esempi di SIPO di oggi: è resa nello stesso stile e va confermata '
        '(GE-28). Senza dichiaranti non si apre: dopo VALIDA si passa all’attestazione o alla '
        'firma dell’USC.')
    pulsanti(d, [
        ['Modalità di firma (per dichiarante)', 'finché per quel dichiarante non è stato inviato '
         'un link né caricato un file', '(1) firma elettronica o su carta; (2) registra la '
         'scelta; (3) mostra le azioni della modalità.', 'firmatari.ty_firma (ELETTRONICA, '
         'CARTA)'],
        ['INVIA LINK', 'firma elettronica, link non ancora inviato o annullato', '(1) chiede o '
         'conferma l’indirizzo di posta del dichiarante; (2) chiama R012 per l’invio del link '
         'all’anteprima; (3) registra l’identificativo della presa visione; (4) mostra «Link '
         'inviato alle … · in attesa».', 'R012 /firmadichiarante/invio-email; firmatari '
         '(ds_email_notifica_firma, id_presa_visione, cd_stato_firma)'],
        ['AGGIORNA STATO', 'firma elettronica, link inviato', '(1) chiede ad ANSC lo stato della '
         'presa visione; (2) se visionato segna il dichiarante come firmato, se annullato '
         'riabilita INVIA LINK; (3) aggiorna il conteggio.', 'R012 '
         '/firmadichiarante/pooling-statoatto; firmatari.cd_stato_firma'],
        ['STAMPA MODULO', 'firma su carta', '(1) chiede ad ANSC il documento da far firmare; '
         '(2) lo apre per la stampa.', 'R010 /anteprima/evento con presaVisione; ANSC_LOG_AUDIT '
         '(ANTEPRIMA)'],
        ['CARICA FILE', 'firma su carta, modulo stampato', '(1) apre la scelta del file firmato '
         '(PDF o immagine); (2) lo carica con R006, con l’elenco dei dichiaranti su carta; '
         '(3) lo registra come documento dell’atto (processo verbale), che diventa un documento '
         'da attestare; (4) segna i dichiaranti su carta come firmati.', 'R006 '
         '/firmadichiarante/upload; ALLEGATO (ANSC_09 999); firmatari (cd_stato_firma FIRMATO)'],
        ['TORNA ALLA COMPILAZIONE', 'atto non ancora FIRMATO DA USC', '(1) chiede conferma, '
         'avvertendo che le firme raccolte vanno ripetute; ammesso solo se tutti i firmatari '
         'possono firmare di nuovo; (2) annulla con R012 i link aperti; (3) riporta l’atto allo '
         'stato 0 per SIPO (BOZZA in ANSC) e azzera le firme; (4) apre l’Anteprima Atto: dopo la '
         'correzione serve una nuova VALIDA dello stesso atto.', 'R012 '
         '/firmadichiarante/annulla-link; ANSC_STATO_ATTO (stato 0, COD_FASE IN_LAVORAZIONE); '
         'firmatari'],
        ['CONTINUA', 'tutte le firme dei dichiaranti raccolte', '(1) rilegge lo stato con R005 '
         'e registra 4 FIRMATO DAL DICHIARANTE come restituito da ANSC; (2) la chip «Firme '
         'dichiaranti» diventa verde; (3) apre l’Attestazione di conformità se l’atto ha '
         'documenti da attestare, altrimenti la Firma dell’USC.', 'R005; ANSC_STATO_ATTO '
         '(ID_STATO 4); ANSC_LOG_AUDIT'],
    ])
    voce(d, 'La firma elettronica nei parti gemellari.', 'La guida ANSC la esclude per i parti '
         'gemellari sulla WebApp [A3]; nel caso 1 la pagina la prevede tramite R012, e va '
         'provata sulle bozze prenotate (GE-28).')

    h(d, 3, 'Attestazione di conformità')
    figura(d, png('gem12_s_conformita.png'), LARGO, 'La pagina Attestazione di conformità del '
           'gemello 2: attestato generato e credenziali inserite (ipotesi)')
    par(d, 'Si apre quando l’atto ha documenti da attestare: il modulo firmato su carta e gli '
        'altri documenti caricati. Senza documenti la chip dice «Conformità: non serve». '
        'L’ufficiale attesta che le copie per immagine sono conformi agli originali. Le '
        'credenziali sono quelle del servizio di firma remota (utenza, password, codice OTP), '
        'non l’OTP della sessione ANSC della testata; la modalità «in chiaro» non è accettata in '
        'produzione.')
    pulsanti(d, [
        ['Includi (per documento)', 'prima della firma', '(1) tutti preselezionati, il modulo '
         'firmato su carta sempre incluso; (2) a ogni modifica aggiorna «n documenti '
         'selezionati» e invalida l’attestato già generato.', 'ALLEGATO.fg_incluso_att_conformita'],
        ['GENERA ATTESTATO DI CONFORMITÀ', 'almeno un documento selezionato', '(1) chiede ad '
         'ANSC l’anteprima dell’attestazione con i documenti selezionati; (2) la mostra nel '
         'riquadro «Anteprima attestato»; (3) abilita FIRMA.', 'R010 /anteprima/attestazione; '
         'ANSC_LOG_AUDIT (ANTEPRIMA)'],
        ['FIRMA', 'attestato generato, credenziali compilate', '(1) chiama R007 con gli allegati '
         'e il loro flagAttConformita e le credenziali di firma remota; (2) esito positivo: '
         'registra 11 FIRMATO PER CONFORMITÀ, la chip «Conformità» diventa verde e a destra si '
         'apre la Firma dell’USC, con il messaggio «Attestazione di conformità firmata»; '
         '(3) errore con codice (406001 OTP non valido, 406002 OTP scaduto, 406004 firma): '
         'resta nella pagina con il messaggio, si ripete con un nuovo codice; (4) esito incerto: '
         'chip rossa e VERIFICA IN ANSC (M8).', 'R007 /attestazione/firma; ANSC_STATO_ATTO '
         '(ID_STATO 11, ULTIMO_ERRORE); ANSC_LOG_AUDIT (FIRMA_CONFORMITA)'],
        ['CONTINUA', 'attestazione firmata', 'apre la Firma dell’USC (come dopo l’esito '
         'positivo di FIRMA).', '—'],
        ['TORNA ALLA COMPILAZIONE', 'prima della firma per conformità', 'come nella pagina Firme '
         'dei dichiaranti.', 'come sopra'],
    ])

    h(d, 3, 'Firma dell’Ufficiale di Stato Civile')
    figura(d, png('gem12_s_firma_usc.png'), LARGO, 'La pagina Firma dell’Ufficiale di Stato '
           'Civile del gemello 2, con la conferma «Attenzione!»; il gemello 1 è già definito '
           '(ipotesi)')
    par(d, 'È la pagina di oggi: in alto l’esito del passo precedente, poi il riquadro '
        '«Comunicazione anagrafica» con la casella e la data di validità dell’evento, le '
        'credenziali di firma e FIRMA. La firma forma l’atto in ANSC e basta: la chip «Firmato '
        'USC» diventa verde, mentre «Definito in SIPO» resta grigia finché non si esegue '
        'DEFINISCI IN SIPO. In SIPO l’atto resta in lavorazione fino a quel momento.')
    pulsanti(d, [
        ['Comunicazione anagrafica, Data validità evento', 'prima della firma', 'come nella '
         'pagina di oggi: la casella è proposta selezionata, la data è proposta uguale alla data '
         'di formazione e si può cambiare. [DA VERIFICARE: con quali campi del servizio di firma '
         'viaggiano, come nella pagina di oggi.]', '—'],
        ['FIRMA', 'credenziali compilate', '(1) apre la conferma «Attenzione! Confermi la firma '
         'dell’atto? Dopo la firma l’atto non potrà più essere modificato.» con SÌ e NO.', '—'],
        ['SÌ', 'conferma aperta', '(1) chiama R007 per la firma dell’USC; (2) esito positivo: '
         'registra 5 FIRMATO DA USC, la chip «Firmato USC» diventa verde, la pagina mostra '
         'l’atto in sola lettura, DEFINISCI IN SIPO si abilita e CANCELLA PRATICA si disabilita; '
         '(3) errore con codice: resta nella pagina, si ripete con un nuovo codice; (4) esito '
         'incerto: chip rossa e VERIFICA IN ANSC (M8).', 'R007 /firma_usc; ANSC_STATO_ATTO '
         '(ID_STATO 5, COD_FASE FIRMATO, ULTIMO_ERRORE); ANSC_LOG_AUDIT (FIRMA_USC)'],
        ['NO', 'conferma aperta', 'chiude la conferma e torna alla pagina, senza chiamare ANSC.',
         '—'],
    ])
    voce(d, 'Dopo la firma.', 'Non si torna più ai dati. Si passa a un altro gemello dalla sua '
         'card; DEFINISCI IN SIPO può attendere che tutti siano firmati.')

    h(d, 3, 'M8 · Verifica in ANSC')
    voce(d, 'Verifica in ANSC.', 'Dopo un esito incerto della validazione o di una firma legge '
         'lo stato dell’atto con R005 per idAnsc, lo scrive nello store (ID_STATO, STATO; '
         'ANSC_LOG_AUDIT RICONCILIAZIONE) e riapre a destra la pagina del passo corrispondente: '
         'se è 5 FIRMATO DA USC l’atto è pronto per DEFINISCI IN SIPO; se è ancora 11 o 4 la '
         'firma si può ripetere.')


def caso_2(d):
    h(d, 2, 'Gemelli in stato eterogeneo (caso 2): i dati per la WebApp e il recupero')
    par(d, 'Gli atti sono prenotati con il caso d’uso di servizio 11999999 e si completano e si '
        'firmano sulla WebApp, perché quel caso d’uso non si completa tramite servizi '
        'cooperativi [A7]. La pagina è la stessa del caso 1, con la stessa testata e gli stessi '
        'comandi; non va oltre: prepara i dati per la WebApp e recupera l’atto firmato. Sulla '
        'card ci sono anche l’UC del gemello e la tipologia di nascita, e tre chip: Da fare in '
        'WebApp, Recuperato da ANSC, Definito in SIPO.')
    tabella(d, [
        ['Stato del gemello', 'Pagina che si apre a destra'],
        ['da fare in WebApp (1 BOZZA in ANSC, o firmato ma non ancora recuperato)', 'Dati per la '
         'WebApp, con RECUPERA DA ANSC'],
        ['recuperato, non definito in SIPO', 'Recupero da ANSC (esito, in sola lettura)'],
        ['definito in SIPO', 'atto concluso, in sola lettura'],
    ], [3.3, 3.0])

    h(d, 3, 'Dati per la WebApp')
    figura(d, png('gem12_s_dati_webapp.png'), LARGO, 'La pagina Dati per la WebApp del '
           'gemello 2: i dati di SIPO nella forma della WebApp, con la copia per campo (ipotesi)')
    par(d, 'Riporta, riquadro per riquadro e nell’ordine della WebApp, i valori che l’ufficiale '
        'deve inserire nella bozza prenotata. In testa «Dati per la WebApp dell’atto: ID ANSC … '
        '- Usecase: 11999999 - Caso d’uso di servizio (dichiarazioni nascita)». Non scrive nulla '
        'su ANSC.')
    tabella(d, [
        ['Riquadro', 'Campi (mapping Dic_Nasc_999)', 'Fonte in SIPO'],
        ['Formazione atto', 'numero comunale; data di formazione; ora e minuti',
         'ANSC_STATO_ATTO.NUMERO_ATTO; data e ora della pratica'],
        ['Dati generali', 'tipologia di nascita (ANSC_107); motivo del recupero (ANSC_96, '
         'GE-29); data e ora di decorrenza; atto secretato', 'ANSC_SOGGETTO_ATTO.ID_TIPO_NASCITA; '
         'ATTO_NASCITA_SOGGETTO'],
        ['Soggetto (intestatario)', 'cognome e nome, sesso, data, ora e minuto, stato e comune di '
         'nascita, luogo, assegnazione del cognome, posizione nel parto («2° di 3»)',
         'ATTO_NASCITA_SOGGETTO, ATTO_NASCITA; ANSC_SOGGETTO_ATTO.NUM_PROGRESSIVO_GEMELLO'],
        ['Madre, Padre, Dichiarante', 'anagrafica, nascita, nazionalità, residenza, flag '
         'dichiarante, comparente, firmatario', 'SOGGETTO dei genitori; firmatari'],
        ['Composizione libera', 'il testo dell’atto composto da SIPO', 'ANSC_SOGGETTO_ATTO.'
         'TXT_TESTO_ATTO'],
        ['Allegati', 'i documenti del Riepilogo, da scaricare', 'MATR_USR.ALLEGATO'],
    ], [1.4, 2.7, 2.2])
    voce(d, 'Come si ricavano i valori.', 'Dalle righe di ANSC_CFG_CAMPO dell’UC 11999999, con '
         'la colonna SIPO (ALIAS_CAMPO_SIPO), già nella forma della WebApp: descrizioni delle '
         'decodifiche, date e ore separate.')
    pulsanti(d, [
        ['Copia (icona accanto a ogni campo)', 'sempre', '(1) copia negli appunti il valore del '
         'campo, nella forma che la WebApp accetta; (2) segnala la copia con un messaggio breve.',
         'nessuna chiamata'],
        ['COPIA TESTO', 'sempre', 'copia negli appunti l’intero testo dell’atto, da incollare '
         'nella composizione libera della bozza.', 'ANSC_SOGGETTO_ATTO.TXT_TESTO_ATTO in lettura'],
        ['STAMPA LA SCHEDA', 'sempre', 'genera un PDF con tutti i riquadri della pagina e '
         'l’idAnsc della bozza, per chi compila la WebApp su un’altra postazione.',
         'nessuna chiamata ad ANSC'],
        ['APRI WEBAPP', 'sempre', '(1) apre la WebApp ANSC in una nuova scheda del browser; '
         '(2) registra che il gemello è stato lavorato sulla WebApp, per la ripresa.',
         'ANSC_STATO_ATTO.COD_PAGINA_RIPRESA (WEBAPP)'],
        ['RECUPERA DA ANSC', 'sempre; è il comando da usare dopo la firma sulla WebApp',
         'si veda «Recupero da ANSC».', 'R005'],
    ])

    h(d, 3, 'La WebApp')
    par(d, 'Fuori da SIPO l’ufficiale ritrova la bozza prenotata (per identificativo), la '
        'completa con i dati della pagina, incolla il testo nella composizione libera, carica i '
        'documenti se non sono già in ANSC (GE-30), acquisisce la firma su carta del dichiarante '
        'e firma come ufficiale. SIPO non vede la WebApp: l’esito lo accerta il recupero.')

    h(d, 3, 'Recupero da ANSC')
    figura(d, png('gem12_s_recupero.png'), LARGO, 'La pagina Recupero da ANSC del gemello 1: '
           'l’atto letto in ANSC, i controlli superati e ciò che è stato registrato (ipotesi)')
    par(d, 'Il recupero è un passo solo e non chiede conferme: legge l’atto in ANSC, lo controlla '
        'e, se i controlli passano, lo registra nelle tabelle dell’integrazione. Non confronta i '
        'campi e non riscrive l’atto di SIPO: i dati li ha inseriti l’ufficiale copiandoli da '
        'SIPO, e i controlli coprono quelli che identificano l’atto. Una correzione fatta sulla '
        'WebApp dopo la copia non torna in SIPO (GE-34).')
    pulsanti(d, [
        ['RECUPERA DA ANSC', 'sempre, finché il gemello non è definito in SIPO; si può ripetere',
         '(1) disabilita la pagina; (2) chiama R005 per l’idAnsc del gemello; (3) esegue i '
         'quattro controlli della tabella che segue; (4) se l’atto è FIRMATO DA USC e i controlli '
         'passano registra stato, data di formazione e fase in ANSC_STATO_ATTO e, in '
         'ANSC_SOGGETTO_ATTO, l’idAnsc confermato, l’identificativo del soggetto e la '
         'composizione letta da ANSC come testo dell’atto; (5) mostra a destra la pagina Recupero '
         'da ANSC con l’atto letto, i controlli e ciò che è stato registrato; (6) accende la chip '
         '«Recuperato da ANSC» e abilita DEFINISCI IN SIPO. Ripetuto, rilegge ANSC e riscrive le '
         'stesse righe.', 'R005 /consultazione/ansc/evento per idAnsc; ANSC_STATO_ATTO '
         '(ID_STATO 5, STATO, TS_FORMAZIONE, COD_FASE RECUPERATO, ULTIMO_ERRORE); '
         'ANSC_SOGGETTO_ATTO (ID_ANSC, ID_ANSC_SOGGETTO, TXT_TESTO_ATTO); ANSC_LOG_AUDIT '
         '(RICONCILIAZIONE)'],
    ])
    tabella(d, [
        ['Controllo', 'Come'],
        ['Numero comunale', 'l’idAnsc restituito contiene il numero comunale del gemello'],
        ['Stato', 'in ANSC l’atto è 5 FIRMATO DA USC'],
        ['Intestatario', 'nome e sesso dell’intestatario coincidono con il nato in SIPO'],
        ['Tipologia di nascita', 'la tipologia indicata nei dati generali è coerente con l’UC del '
         'gemello (1, 2 o 3 di ANSC_107)'],
    ], [1.6, 4.7])
    figura(d, png('gem12_s_esiti.png'), LARGO, 'Stato eterogeneo: gli esiti del recupero, la '
           'pagina che si apre per ciascuno stato e i comandi di testata (ipotesi)')
    tabella(d, [
        ['Esito', 'Che cosa succede'],
        ['RECUPERATO', 'controlli passati: si registra; chip «Da fare in WebApp» e «Recuperato da '
         'ANSC» verdi; si definisce con DEFINISCI IN SIPO.'],
        ['NON FIRMATO', 'l’atto esiste ma non è FIRMATO DA USC: nulla si registra, la chip «Da '
         'fare in WebApp» resta di turno; si completa la firma sulla WebApp e si ripete.'],
        ['INCOERENTE', 'numero comunale, intestatario o tipologia non coincidono: nulla si '
         'registra, chip rossa, si verifica l’atto sulla WebApp.'],
        ['NON TROVATO', 'R005 non restituisce l’atto per quell’idAnsc: nulla si registra, chip '
         'rossa, si verifica l’idAnsc della prenotazione.'],
        ['esito incerto', 'errore di rete o tempo scaduto: nulla si registra, si ripete il '
         'recupero.'],
    ], [1.6, 4.7])
    voce(d, 'Anagrafe.', 'Per l’atto completato sulla WebApp la comunicazione anagrafica la '
         'genera ANSC: se la /finalizzaAtto lanciata da DEFINISCI IN SIPO debba ancora chiamare '
         'l’iscrizione ANPR è GE-16.')


def transizioni(d):
    h(d, 2, 'Le transizioni e i cambi di stato')
    par(d, 'Lo stato di un gemello vive in tre posti: lo stato in ANSC (ANSC_11, in '
        'ANSC_STATO_ATTO.ID_STATO e STATO), la fase dell’integrazione (COD_FASE) e lo stato della '
        'pratica in SIPO (ATTO.ID_STATO_PRATICA). Le chip della card ne mostrano la sintesi.')
    figura(d, png('gem12_stati_1.pptx.png'), LARGO, 'Gemelli in stato omogeneo: gli stati del '
           'gemello, le pagine e i comandi che li fanno avanzare')
    tabella(d, [
        ['Da', 'Evento', 'A (chip)', 'ANSC_11', 'COD_FASE', 'SIPO'],
        ['—', 'divisione riuscita', 'BOZZA (prenotato)', '1 BOZZA', 'PRENOTATO',
         '1 IN LAVORAZIONE'],
        ['BOZZA', 'VALIDA, esito positivo o forzato', 'CONFERMATO · Validato', '2 CONFERMATO',
         'VALIDATO', '1'],
        ['CONFERMATO', 'firme raccolte (R012, R006) e CONTINUA', 'FIRMATO DAL DICHIARANTE · '
         'Firme dichiaranti', '4 FIRMATO DAL DICHIARANTE', 'VALIDATO', '1'],
        ['CONFERMATO o FIRMATO DAL DICHIARANTE', 'TORNA ALLA COMPILAZIONE', 'BOZZA', '1 BOZZA '
         '(stato 0 per SIPO)', 'IN_LAVORAZIONE', '1'],
        ['firme raccolte, con documenti da attestare', 'FIRMA dell’attestazione',
         'FIRMATO PER CONFORMITÀ · Conformità', '11 FIRMATO PER CONFORMITÀ', 'VALIDATO', '1'],
        ['FIRMATO PER CONFORMITÀ, o firme raccolte senza documenti da attestare', 'FIRMA e SÌ '
         'nella Firma dell’USC', 'FIRMATO DA USC · Firmato USC', '5 FIRMATO DA USC', 'FIRMATO',
         '1 IN LAVORAZIONE'],
        ['FIRMATO DA USC', 'DEFINISCI IN SIPO, definizione riuscita', 'DEFINITO · Definito in '
         'SIPO', '5', 'FIRMATO', '2 DEFINITO'],
        ['FIRMATO DA USC', 'DEFINISCI IN SIPO, definizione non riuscita', 'chip «Definito in '
         'SIPO» rossa', '5', 'FIRMATO', '1'],
        ['qualunque passo', 'esito incerto', 'chip rossa; VERIFICA IN ANSC (M8)', 'letto con '
         'R005', 'invariato', '1'],
        ['qualunque, nessun atto del parto a 5', 'CANCELLA PRATICA', 'cancellato',
         '9 CANCELLATO', 'ANNULLATO', 'pratica cancellata'],
    ], [1.3, 1.3, 1.2, 1.0, 0.8, 0.7])
    figura(d, png('gem12_stati_2.pptx.png'), LARGO, 'Gemelli in stato eterogeneo: l’atto si '
           'forma sulla WebApp, si recupera in un passo e si definisce in SIPO')
    tabella(d, [
        ['Da', 'Evento', 'A (chip)', 'ANSC_11', 'COD_FASE', 'SIPO'],
        ['—', 'divisione riuscita', 'Da fare in WebApp (di turno)', '1 BOZZA (11999999)',
         'PRENOTATO', '1 IN LAVORAZIONE'],
        ['da fare in WebApp', 'RECUPERA DA ANSC, atto a 5 e controlli superati', 'Da fare in '
         'WebApp e Recuperato da ANSC verdi', '5 FIRMATO DA USC', 'RECUPERATO', '1'],
        ['da fare in WebApp', 'RECUPERA DA ANSC, atto non a 5 o esito incerto', 'invariato',
         'come letto in ANSC', 'PRENOTATO', '1'],
        ['da fare in WebApp', 'RECUPERA DA ANSC, INCOERENTE o NON TROVATO', 'chip rossa',
         'come letto in ANSC', 'PRENOTATO', '1'],
        ['recuperato', 'DEFINISCI IN SIPO, definizione riuscita', 'Definito in SIPO verde', '5',
         'RECUPERATO', '2 DEFINITO'],
        ['recuperato', 'DEFINISCI IN SIPO, definizione non riuscita', 'chip «Definito in SIPO» '
         'rossa', '5', 'RECUPERATO', '1'],
        ['qualunque, nessun atto del parto a 5', 'CANCELLA PRATICA', 'cancellato',
         '9 CANCELLATO', 'ANNULLATO', 'pratica cancellata'],
    ], [1.3, 1.3, 1.2, 1.0, 0.8, 0.7])
    par(d, 'Le transizioni fra le pagine: le pagine dei passi si aprono dentro la pagina del '
        'parto, nell’area di destra.')
    tabella(d, [
        ['Da', 'Comando o evento', 'A', 'Condizione'],
        ['Maschera dei gemelli', 'conferma («la pratica verrà divisa in N atti»)', 'divisione '
         'automatica, poi Riepilogo per gemello (P1)', 'divisione riuscita; numeri e '
         'prenotazione riusciti o da recuperare (M3)'],
        ['Riepilogo (P1)', 'CONFERMA', 'Parto plurimo (P2), primo gemello selezionato', 'ogni '
         'gemello ha i documenti obbligatori del suo UC'],
        ['Dettaglio o ricerca di un gemello', 'apertura dell’atto', 'P2 sul primo gemello non '
         'concluso; P1 se il Riepilogo non è confermato', 'atto di un parto diviso'],
        ['P2', 'clic su una card', 'P2, a destra la pagina del passo di quel gemello', 'nessuna '
         'chiamata in corso'],
        ['P3 Anteprima Atto', 'INDIETRO', 'maschera dei gemelli, sul gemello', 'atto in BOZZA'],
        ['P3 Anteprima Atto', 'VALIDA, esito positivo', 'P4, o P5 o P6 se non ci sono dichiaranti',
         'caso 1'],
        ['P4 Firme dei dichiaranti', 'CONTINUA', 'P5 se ci sono documenti da attestare, '
         'altrimenti P6', 'tutte le firme raccolte'],
        ['P4, P5', 'TORNA ALLA COMPILAZIONE', 'P3, atto riportato in BOZZA', 'tutti i firmatari '
         'possono firmare di nuovo'],
        ['P5 Attestazione di conformità', 'FIRMA riuscita, o CONTINUA', 'P6', 'caso 1'],
        ['P6 Firma dell’USC', 'SÌ, firma riuscita', 'P6 in sola lettura', 'caso 1'],
        ['P7 Dati per la WebApp', 'APRI WEBAPP', 'WebApp ANSC (nuova scheda del browser)',
         'caso 2'],
        ['P7 Dati per la WebApp', 'RECUPERA DA ANSC', 'P8 Recupero da ANSC con l’esito', 'caso 2'],
        ['P2', 'DEFINISCI IN SIPO', 'M1 se non tutti gli atti sono firmati, poi P2 con le chip '
         'aggiornate', 'almeno un atto da definire'],
        ['P2', 'CANCELLA PRATICA riuscita', 'ricerca degli atti', 'nessun atto a 5; pratica '
         'cancellata'],
    ], [1.4, 1.6, 1.8, 1.5])
    par(d, 'La definizione in SIPO non cambia COD_FASE: lo stato «definito» si legge su '
        'ATTO.ID_STATO_PRATICA. COD_FASE riceve due valori nuovi, PRENOTATO e RECUPERATO, e '
        'COD_PAGINA_RIPRESA i valori DATI_WEBAPP e WEBAPP; ANSC_LOG_AUDIT la fase PRENOTAZIONE '
        '(GE-14).')


def errori(d):
    h(d, 2, 'Quando qualcosa non va a buon fine')
    par(d, 'Vale la regola dell’analisi di integrazione [R1]: un esito certo si tratta, un esito '
        'incerto prima si verifica con R005 e poi si decide, mai un secondo tentativo alla '
        'cieca. Ogni errore resta sulla card del suo gemello, come chip rossa: gli altri gemelli '
        'si lavorano.')
    tabella(d, [
        ['Dove si ferma', 'Che cosa resta', 'Che cosa offre la pagina'],
        ['Divisione', 'la pratica, come oggi', 'si resta sulla maschera dei gemelli, come oggi'],
        ['Riepilogo con documenti obbligatori mancanti', 'gli atti divisi e prenotati',
         'CONFERMA inibita; il riquadro dice che cosa manca, gemello per gemello'],
        ['Stacco dei numeri', 'N atti in SIPO, nessun numero', 'avviso e RECUPERA NUMERI E '
         'PRENOTAZIONE'],
        ['Prenotazione rifiutata (codice)', 'numeri staccati, nessun atto in ANSC (righe a '
         'UC_DETERMINATO, ULTIMO_ERRORE sul gemello 1)', 'RECUPERA NUMERI E PRENOTAZIONE, con gli '
         'stessi numeri'],
        ['Prenotazione dall’esito incerto', 'non si sa se gli atti esistano', 'R005 per numero '
         'comunale; si prenota di nuovo solo se non c’è nulla (GE-13)'],
        ['Meno identificativi dei gemelli', 'alcuni gemelli senza atto', 'quelli abbinati '
         'proseguono; gli altri in errore e in supervisione'],
        ['VALIDA con errori', 'atto in BOZZA', 'gli errori nella pagina; si correggono i dati con '
         'INDIETRO e si valida di nuovo; se la correzione cambia l’UC, GE-20'],
        ['Firma (dichiarante, conformità, USC) con codice', 'lo stato raggiunto', 'si riprova '
         'dalla stessa pagina, con un nuovo OTP se scaduto'],
        ['Firma dall’esito incerto', 'non si sa se l’atto sia avanzato', 'chip rossa e VERIFICA '
         'IN ANSC (M8)'],
        ['Recupero NON FIRMATO, INCOERENTE, NON TROVATO o incerto (caso 2)', 'nessuna scrittura',
         'l’esito nella pagina; si torna alla WebApp o si ripete il recupero'],
        ['Definizione in SIPO', 'atto 5 in ANSC, 1 in SIPO', 'chip «Definito in SIPO» rossa; si '
         'ripete DEFINISCI IN SIPO, che tratta i soli atti non definiti (GE-21)'],
        ['Sessione OTP scaduta a metà', 'lo stato del passo in corso', 'nuovo codice dalla '
         'testata e si ripete lo stesso passo (GE-12)'],
        ['Stato inatteso all’apertura (3, 9, 10 o idAnsc diverso)', 'atto toccato fuori dalla '
         'pagina', 'card bloccata; il parto compare nella supervisione [R1]'],
    ], [2.0, 2.0, 2.3])
    voce(d, 'Chi riprende.', 'Anche un ufficiale diverso, con la propria sessione OTP, riaprendo '
         'la pratica dalla ricerca; la firma del dichiarante, se manca, richiede di nuovo la sua '
         'presenza (GE-22).')


# ═══════════════════════════════════════════════ main
def main():
    d = docx.Document(IN)
    fatti = []

    # ── A. riscrittura del capitolo: due blocchi, la divisione resta in mezzo
    a = heading(d, 'Le pagine da costruire', 2)
    b = heading(d, 'La divisione: numeri comunali e prenotazione', 2)
    fatti.append('tolti %d elementi (pagine e percorso)' % togli_da_a(d, a, b))
    scrivi_prima(d, b, lambda: pagine_e_percorso(d))
    c = heading(d, 'Il Riepilogo per gemello: documenti e firmatari', 2)
    e = heading(d, 'Le trascrizioni da ospedale', 2)
    fatti.append('tolti %d elementi (Riepilogo … errori)' % togli_da_a(d, c, e))

    def resto():
        recupera_numeri(d)
        riepilogo(d)
        pagina_parto(d)
        caso_1(d)
        caso_2(d)
        transizioni(d)
        errori(d)
    scrivi_prima(d, e, resto)

    # ── B. introduzione del capitolo e divisione
    D.testo_di(para_che_inizia(d, 'Questo capitolo è il riferimento per chi sviluppa'),
               'Questo capitolo è il riferimento per chi sviluppa l’integrazione dei parti '
               'plurimi. Descrive le pagine da costruire e, per ogni pulsante, quando è attivo, '
               'che cosa deve fare in ordine, quali servizi chiama, quali tabelle legge e scrive '
               'e come cambiano gli stati dell’atto in SIPO e in ANSC. Le pagine sono quelle '
               'della proposta accettata [P1].')
    D.testo_di(para_che_inizia(d, 'I casi restano due e non li sceglie l’operatore'),
               'I casi restano due e non li sceglie l’operatore: li decide l’UC dei nati. Se '
               'tutti i gemelli hanno lo stesso UC (gemelli in stato omogeneo) si segue il caso '
               '1, tutto con i servizi cooperativi e con le pagine del workflow SIPO-ANSC '
               'standard; se gli UC differiscono (gemelli in stato eterogeneo) il caso 2, in cui '
               'gli atti si formano sulla WebApp. In entrambi i casi SIPO divide la pratica, '
               'stacca i numeri comunali e prenota gli atti in ANSC; poi, dopo il Riepilogo per '
               'gemello, apre la stessa pagina, «Parto plurimo», con la stessa testata, e alla '
               'fine definisce in SIPO gli atti firmati con lo stesso comando. Cambiano le '
               'pagine di destra: nel caso 1 i dati vanno da SIPO ad ANSC con la validazione, '
               'nel caso 2 l’ufficiale li porta sulla WebApp e SIPO recupera l’atto firmato.')
    rifai_voce(d, para_che_inizia(d, 'Dopo la divisione.'), 'Dopo la divisione.', 'Si apre il '
               'Riepilogo per gemello: documenti e firmatari si registrano sugli atti appena '
               'creati.')
    D.sostituisci(d, 'il pulsante «indietro» dell’anteprima deve essere rimosso.', 'il pulsante '
                  '«indietro» dell’anteprima della maschera dei gemelli, che oggi annulla la '
                  'divisione, deve essere rimosso.', attese=1, fatti=fatti)

    D.sostituisci(d, 'COD_FASE PRENOTATO, TXT_EVENTO;', 'COD_FASE PRENOTATO; '
                  'ANSC_PAYLOAD.TXT_PAYLOAD (modello evento);', attese=1, fatti=fatti)

    # ── C. In sintesi, Scopo, confronto, refusi della parte iniziale
    rifai_voce(d, para_che_inizia(d, 'Due casi che sono decisi dallo stato dei nati.'),
               'Due casi che sono decisi dallo stato dei nati.', 'La prenotazione accetta un '
               'solo caso d’uso e le bozze si completano con quello. Se tutti i gemelli hanno '
               'lo stesso UC si prenota con l’UC specifico e ciascuna bozza si completa da SIPO '
               'con i servizi cooperativi: è il caso 1 [A9]. Se gli UC sono diversi si prenota '
               'con il caso d’uso di servizio 11999999, con la tipologia di nascita nei dati '
               'generali [A10]: la prenotazione avviene tramite servizi cooperativi, il '
               'completamento solo sulla WebApp [A7]. È il caso 2.')
    rifai_voce(d, para_che_inizia(d, 'Divisione, Riepilogo per gemello e una sola pagina.'),
               'Divisione, Riepilogo per gemello e una sola pagina.', 'La conferma di oggi '
               'divide la pratica, stacca i numeri comunali e prenota gli atti; il Riepilogo ha '
               'poi una linguetta per gemello con documenti e firmatari. Si apre infine la '
               'pagina «Parto plurimo»: una testata con il riquadro dello UC, DEFINISCI IN SIPO e '
               'CANCELLA PRATICA, una card per gemello con chip di stato e, a destra, la pagina '
               'del passo a cui il gemello selezionato è arrivato. I gemelli si lavorano in '
               'qualsiasi ordine; riaprire la pratica dalla ricerca è già riprendere.')
    rifai_voce(d, para_che_inizia(d, 'Due conclusioni opposte.'), 'Due vie verso ANSC, una '
               'conclusione.', 'Nel caso 1 il gemello si valida e si firma nelle pagine di SIPO '
               'di oggi (Anteprima Atto con VALIDA, Firme dei dichiaranti, Attestazione di '
               'conformità, Firma dell’Ufficiale di Stato Civile): i dati vanno da SIPO ad ANSC. '
               'Nel caso 2 l’atto si completa e si firma sulla WebApp con i dati e il testo che '
               'SIPO prepara nella pagina Dati per la WebApp; poi RECUPERA DA ANSC legge l’atto '
               'firmato, lo controlla e lo registra in un passo solo, senza riscrivere l’atto di '
               'SIPO. In entrambi i casi DEFINISCI IN SIPO definisce gli atti firmati.')
    rifai_voce(d, para_che_inizia(d, 'Il testo dell’atto. Lo compone SIPO'), 'Il testo '
               'dell’atto.', 'Lo compone SIPO con gli identificativi nazionali dei fratelli, '
               'noti in entrambi i casi dalla prenotazione, e lo conserva in ANSC_SOGGETTO_ATTO: '
               'nel caso 1 viaggia con la validazione, nel caso 2 si copia nella composizione '
               'libera della bozza sulla WebApp.')
    D.sostituisci(d, 'pratica unica ovvero Un record nella tabella', 'pratica unica, ovvero un '
                  'record nella tabella', attese=1, fatti=fatti)
    rifai_voce(d, para_che_inizia(d, 'Con quale testo.'), 'Con quale testo.', 'Sulla WebApp la '
               'minuta è composta dall’ufficiale con le formule ministeriali del parto gemellare '
               '(35, 36, 37 secondo la guida) e con gli identificativi assegnati dalla '
               'prenotazione. SIPO genera automaticamente il testo, che può essere inserito nel '
               'payload.')
    voce_bozza = para_che_inizia(d, 'Come si riconosce la bozza.')
    testo = voce_bozza.text[len('Come si riconosce la bozza.'):].strip()
    assert '; Un caso reale' in testo
    rifai_voce(d, voce_bozza, 'Come si riconosce la bozza.', testo.replace('; Un caso reale',
                                                                           '; un caso reale'))
    conf = tabella_con(d, 'Aspetto', 'SIPO oggi', 'ANSC', 'Conseguenza per l’integrazione')
    cella(conf, 'Definizione', 3, 'Ciascun gemello si forma in ANSC da solo, alla firma '
          'dell’ufficiale (nel caso 2 sulla WebApp); in SIPO gli atti firmati si definiscono con '
          'DEFINISCI IN SIPO, in entrambi i casi.')
    cella(conf, 'Firma del dichiarante', 3, 'Caso 1: su carta (R006) o elettronica (R012), da '
          'verificare (GE-28); caso 2: su carta, sulla WebApp.')
    # paragrafi vuoti in serie: se ne lascia uno solo
    tolti = 0
    for p in list(d.paragraphs):
        if p.text.strip() or p._p.xpath('.//w:drawing|.//w:pict|.//w:sectPr'):
            continue
        prec = p._p.getprevious()
        if prec is not None and prec.tag == p._p.tag and not Paragraph(prec, d).text.strip() \
                and not prec.xpath('.//w:drawing|.//w:pict|.//w:sectPr') \
                and p.style.name == Paragraph(prec, d).style.name:
            assert not D.ha_commenti(p._p)
            p._p.getparent().remove(p._p)
            tolti += 1
    fatti.append('paragrafi vuoti doppi tolti: %d' % tolti)

    # ── D. tabelle: ANSC_SOGGETTO_ATTO, righe azione per azione, interventi
    sa = [t for t in d.tables if t.rows[0].cells[0].text == 'Colonna'
          and any(r.cells[0].text == 'TXT_TESTO_ATTO' for r in t.rows)]
    assert len(sa) == 1
    cella(sa[0], 'TXT_TESTO_ATTO', 2, 'Il testo dell’atto composto da SIPO; nel caso 2 il '
          'recupero vi registra la composizione letta da ANSC. La definizione genera il PDF da '
          'qui.')
    ra = tabella_con(d, 'Momento', 'ANSC_STATO_ATTO', 'ANSC_SOGGETTO_ATTO', 'Altre tabelle')
    r = riga_di(ra, 'Composizione del testo; SALVA TESTO')
    D.riscrivi_cella(r.cells[0], 'Composizione del testo')
    r = riga_di(ra, 'Anteprima · Validazione (caso 1)')
    D.riscrivi_cella(r.cells[0], 'VALIDA (caso 1)')
    D.riscrivi_cella(r.cells[1], 'riga k: 2 CONFERMATO, VALIDATO, TS_VALIDAZIONE')
    D.riscrivi_cella(r.cells[3], 'ALLEGATO; ANSC_PAYLOAD; forzatura_validazione; audit')
    r = riga_di(ra, 'Recupero (caso 2)')
    D.riscrivi_cella(r.cells[1], 'riga k: 5 FIRMATO DA USC, TS_FORMAZIONE, RECUPERATO')
    D.riscrivi_cella(r.cells[2], 'ID_ANSC confermato, ID_ANSC_SOGGETTO, TXT_TESTO_ATTO = '
                     'composizione letta da ANSC')
    agg = riga_di(ra, 'Aggiornamento (caso 2)')
    D.riscrivi_cella(agg.cells[0], 'DEFINISCI IN SIPO (caso 2)')
    D.riscrivi_cella(agg.cells[1], '—')
    D.riscrivi_cella(agg.cells[2], 'ID_SOGGETTO')
    D.riscrivi_cella(agg.cells[3], 'ATTO, ATTO_SCANSIONATO; audit')
    cella(ra, 'Apertura della pagina; RECUPERA PRATICA', 0, 'Apertura della pagina; clic su una '
          'card')
    r = riga_di(ra, 'Prenotazione')
    D.riscrivi_cella(r.cells[1], 'tutte: ID_ANSC, 1 BOZZA, PRENOTATO')
    D.riscrivi_cella(r.cells[3], 'ANSC_PAYLOAD; ANSC_LOG_AUDIT (PRENOTAZIONE); '
                     'DATI_ATTO_ESTERNO (2 Utilizzato)')

    it = tabella_con(d, 'Componente', 'Intervento')
    r = riga_di(it, 'Pagina «Gemelli del parto» (statocivile-web) e modali M1…M3, M8, M10…M13')
    D.riscrivi_cella(r.cells[0], 'Pagina «Parto plurimo» (statocivile-web) e modali M1, M2, M3, '
                     'M8')
    D.riscrivi_cella(r.cells[1], 'Nuova: testata con il riquadro dello UC, DEFINISCI IN SIPO e '
                     'CANCELLA PRATICA; card con chip di stato; area di destra per le pagine del '
                     'gemello; raggiungibile anche dal dettaglio e dalla ricerca di un gemello.')
    r = riga_di(it, 'Pagine del workflow standard (Anteprima · Validazione, Firme dei '
                'dichiaranti, Attestazione di conformità, Firma dell’USC)')
    D.riscrivi_cella(r.cells[0], 'Pagine di SIPO di oggi (Anteprima Atto, Firme dei '
                     'dichiaranti, Attestazione di conformità, Firma dell’Ufficiale di Stato '
                     'Civile)')
    D.riscrivi_cella(r.cells[1], 'Si riusano dentro la pagina del parto, per il caso 1: si '
                     'aprono per il gemello selezionato, al termine aggiornano le chip e aprono il '
                     'passo successivo nella stessa area; la validazione parte da VALIDA; la '
                     'Firma dell’USC non definisce l’atto in SIPO. La pagina Firme dei dichiaranti '
                     'va confermata (GE-28).')
    nuova = D.clona_riga(it, ('Pagine «Dati per la WebApp» e «Recupero da ANSC» '
                              '(statocivile-web)', 'Nuove, per il caso 2, nell’area di destra '
                              'della pagina del parto: i dati del gemello nella forma della '
                              'WebApp con la copia per campo, COPIA TESTO, STAMPA LA SCHEDA, APRI '
                              'WEBAPP; il recupero in un passo con quattro controlli.'))
    r._tr.addnext(nuova._tr)
    cella(it, 'all-ansc-sipo', 1, 'Operazioni nuove da aggiungere al contratto ansc-v1.yaml: '
          'prenotazione del parto (numeri, R009 /prenota/evento, store e ANSC_SOGGETTO_ATTO in '
          'una sola azione), lettura del parto con rilettura dello stato, firme R012/R006/R007 '
          'per atto, recupero da ANSC del caso 2 (R005, controlli e registrazione), '
          'cancellazione del parto.')
    cella(it, '/finalizzaAtto', 1, 'Richiamata da DEFINISCI IN SIPO per ciascun atto firmato '
          '(caso 1) o recuperato (caso 2) e non ancora definito, uno alla volta; PDF da '
          'TXT_TESTO_ATTO invece che dal formulario (GE-16).')

    # ── E. Riferimenti e punti aperti
    rif = D.trova_tabella(d, 'riferimento', 'natura')
    cella(rif, '[P1]', 1, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.7.pptx e '
          'DIMOSTRATORE_Pagina-Gemelli_SIPO-ANSC_v0.1.html — la pagina «Parto plurimo» per i '
          'gemelli in stato omogeneo ed eterogeneo: testata con il riquadro dello UC, card con '
          'chip di stato e a destra le pagine del gemello; mockup su dati fittizi (il '
          'dimostratore è fermo alla proposta v0.4 e non mostra queste pagine).')
    cella(rif, '[R5]', 1, 'WORKFLOW_Interfacce-SIPO-ANSC (versione corrente) — le pagine del '
          'workflow SIPO-ANSC dell’atto singolo: Riepilogo, Anteprima Atto e validazione, Firme '
          'dei dichiaranti, Attestazione di conformità, Firma dell’Ufficiale di Stato Civile, '
          'Definisci.')
    op = D.trova_tabella(d, 'tema', 'questione')
    agg = {
        'GE-16': 'Per un atto completato sulla WebApp la comunicazione anagrafica la genera '
                 'ANSC. Va deciso se la /finalizzaAtto lanciata da DEFINISCI IN SIPO per un atto '
                 'recuperato chiami ancora l’iscrizione ANPR di SIPO.',
        'GE-18': 'Va verificato in preproduzione che R005 per idAnsc restituisca, per le bozze '
                 'prenotate con 11999999 e completate sulla WebApp, stato, intestatario, '
                 'tipologia di nascita e composizione, che il recupero controlla e registra.',
        'GE-22': 'La ripresa (l’apertura della pagina dalla ricerca o dal dettaglio) può farla '
                 'un ufficiale diverso con la propria sessione OTP; la firma del dichiarante, se '
                 'manca, richiede di nuovo la sua presenza. Va deciso se un parto possa restare '
                 'aperto oltre la giornata, anche con atti firmati e non definiti in SIPO.',
        'GE-25': 'Nel caso 2 il testo in ANSC può differire da quello copiato da SIPO. Il '
                 'recupero registra in TXT_TESTO_ATTO la composizione letta con R005 e la '
                 'definizione genera il PDF da quella: va verificato che R005 la restituisca '
                 'completa.',
        'GE-28': 'La guida esclude la firma elettronica per i parti gemellari [A3], la pagina la '
                 'prevede nel caso 1 (R012). Da verificare: se R012 è ammessa sulle bozze '
                 'prenotate da gestionale; se lo stesso atto ammette una firma elettronica e una '
                 'su carta; come ANSC porta a FIRMATO DAL DICHIARANTE un atto senza dichiaranti. '
                 'La pagina Firme dei dichiaranti non è fra gli esempi di SIPO di oggi: va '
                 'confermata.',
        'GE-30': 'Va provato se R001 carica i documenti sulla bozza prenotata con 11999999; '
                 'altrimenti l’ufficiale li scarica dalla pagina «Dati per la WebApp» e li carica '
                 'sulla WebApp.',
    }
    for k, q in agg.items():
        D.riscrivi_cella(riga_di(op, k).cells[2], q)
    r = riga_di(op, 'GE-32')
    D.riscrivi_cella(r.cells[2], 'Superato: come nelle pagine di oggi la validazione parte da '
                     'VALIDA nella pagina Anteprima Atto; aprire la pagina o cambiare gemello non '
                     'chiama R009.')
    D.riscrivi_cella(r.cells[3], 'Chiuso')
    D.clona_riga(op, ('GE-33', 'UC del gemello nel caso 2', 'Nel caso 2 lo store porta per tutti '
                      'i gemelli 11999999, mentre la card e il controllo della tipologia di '
                      'nascita usano l’UC specifico del gemello, determinato alla divisione. Va '
                      'stabilito dove conservarlo (per esempio una colonna di ANSC_SOGGETTO_ATTO) '
                      'o se ricalcolarlo dalla configurazione.', 'Aperto'))
    D.clona_riga(op, ('GE-34', 'Correzioni fatte sulla WebApp', 'Il recupero non riscrive l’atto '
                      'di SIPO: una correzione fatta sulla WebApp dopo la copia dei dati (per '
                      'esempio l’ora di nascita) non torna in SIPO, mentre il testo firmato sì. Va '
                      'deciso se basti, o se riportare almeno alcuni campi.', 'Aperto'))

    # ── F. termini superati e grafie, nel resto del documento
    D.sostituisci(d, 'dalla modale «Dati per la web app»', 'dalla pagina «Dati per la WebApp»',
                  fatti=fatti)
    n = 0
    for p in list(d.paragraphs) + [p for t in d.tables for r in t.rows for c in r.cells
                                   for p in c.paragraphs]:
        if 'web app' in p.text and not p.style.name.startswith('Heading'):
            for run in p.runs:
                if 'web app' in run.text:
                    run.text = run.text.replace('web app', 'WebApp')
                    n += 1
    fatti.append('«web app» → «WebApp» nei run: %d' % n)

    # ── G. figure rinumerate, scopo, frontespizio, storia
    D.sostituisci(d, 'Per i gemelli in stato omogeneo il percorso riusa le pagine del workflow '
                  'SIPO-ANSC standard.', 'Il percorso si svolge in una pagina sola, «Parto '
                  'plurimo»: per i gemelli in stato omogeneo con le pagine del workflow SIPO-ANSC '
                  'standard, per i gemelli in stato eterogeneo con la WebApp e il recupero '
                  'dell’atto firmato.', attese=1, fatti=fatti)
    n = 0
    for p in d.paragraphs:
        m = re.match(r'Figura \d+ – ', p.text)
        if m:
            n += 1
            D.testo_di(p, 'Figura %d – ' % n + p.text[m.end():])
    fatti.append('figure: %d' % n)
    fatti += D.frontespizio(d, '1.2', NOME, DATA)
    D.storia(d, DATA, '1.2', 'In sintesi · Riferimenti · La modalità di integrazione · Le '
             'tabelle · Punti aperti',
             'Allineamento alla proposta della pagina «Parto plurimo» per entrambi i casi: '
             'testata con il riquadro dello UC, senza RECUPERA PRATICA; stato omogeneo con le '
             'pagine di SIPO di oggi e la validazione da VALIDA; stato eterogeneo con le pagine '
             'Dati per la WebApp e Recupero da ANSC, recupero in un passo senza riscrittura '
             'dell’atto SIPO. Per ogni pulsante: abilitazione, passi, servizi e tabelle. GE-32 '
             'chiuso, GE-33 e GE-34; refusi corretti.')
    d.save(OUT)
    for f in fatti:
        print(' ·', f)
    print('salvato', OUT)


if __name__ == '__main__':
    main()
