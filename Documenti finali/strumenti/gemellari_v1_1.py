# -*- coding: utf-8 -*-
"""Analisi delle nascite gemellari, v1.1 (11/12/2026), dal FILE REALE della v1.0.

Richiesta dell'utente (11/12/2026), per i soli GEMELLI IN STATO OMOGENEO (caso 1): riusare il
più possibile il workflow SIPO-ANSC standard.
- La divisione avviene PRIMA del Riepilogo; il Riepilogo ha una linguetta per gemello
  («Gemello k · nome») con Documenti e Firmatari; SALVA FIRMATARI per linguetta; CONFERMA
  inibita, come nel Riepilogo standard, finché mancano documenti obbligatori.
- Pagina «Gemelli del parto»: card piccole con chip di stato e senza pulsanti; a destra le pagine
  di SIPO del passo (Anteprima · Validazione, Firme dei dichiaranti, Attestazione di conformità,
  Firma dell'USC); cambio di gemello con un clic; in testata RECUPERA PRATICA, DEFINISCI IN SIPO
  (conferma se non tutti firmati), CANCELLA PRATICA (solo senza atti firmati dall'USC);
  RIEPILOGO NUMERI eliminato.
Il caso 2 (stato eterogeneo) resta com'è, da rivedere.
Figure: diagrammi_gemellari_v1_1_pptx.py (gem11_*), dalla proposta
PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.5.pptx (proposta_gemellari_pagina_v0_5_pptx.py).

    /Library/Developer/CommandLineTools/usr/bin/python3 gemellari_v1_1.py
"""
import os
import re
import sys

import docx
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import docx_comune as D                                             # noqa: E402
from genera_testo_libero import par, voce, tabella                 # noqa: E402
from gemellari_v0_2 import in_coda, sposta_prima, para_che_inizia, figura  # noqa: E402
from gemellari_v0_4 import rifai_voce, riga_di                     # noqa: E402

BASE = os.path.dirname(QUI)
IN = os.path.join(BASE, 'ANALISI_Nascite-Gemellari_SIPO-ANSC_v1.0.docx')
OUT = os.path.join(BASE, 'ANALISI_Nascite-Gemellari_SIPO-ANSC_v1.1.docx')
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
    """Esegue `funzione` (che scrive in coda) e sposta il risultato prima di `ancora`."""
    racc = in_coda(d)
    funzione()
    nuovi = racc()
    sposta_prima(nuovi, ancora)
    return nuovi


def via(elementi):
    for e in elementi:
        assert not D.ha_commenti(e)
        e.getparent().remove(e)


def sostituisci_tabella(d, vecchia, righe, larghezze):
    scrivi_prima(d, vecchia._tbl, lambda: tabella(d, righe, larghezze))
    # tabella() aggiunge un paragrafo vuoto dopo la tabella: la vecchia ne aveva già uno
    vuoto = vecchia._tbl.getprevious()
    if Paragraph(vuoto, d).text == '':
        vuoto.getparent().remove(vuoto)
    vecchia._tbl.getparent().remove(vecchia._tbl)


# ════════════════════════════════════════════ le parti nuove del capitolo
def pagine_da_costruire(d):
    h(d, 2, 'Le pagine da costruire')
    par(d, 'Per i gemelli in stato omogeneo (caso 1) si riusa il più possibile il workflow '
        'SIPO-ANSC dell’atto singolo [R5]: le pagine di validazione e di firma sono le stesse, e '
        'cambia il luogo in cui si aprono. Una pagina esistente si modifica, il Riepilogo, che '
        'dopo la divisione ha una linguetta per gemello; una è nuova, «Gemelli del parto», che a '
        'sinistra riassume lo stato di ciascun gemello e a destra accoglie la pagina del passo a '
        'cui il gemello selezionato è arrivato. Le modali restano poche. La colonna «Sezione» '
        'rimanda al punto del capitolo che le descrive.')
    tabella(d, [
        ['#', 'Pagina o modale', 'Tipo', 'Caso', 'Si apre da', 'Sezione'],
        ['P1', 'Riepilogo per gemello: documenti e firmatari', 'pagina esistente, modificata',
         '1 e 2', 'divisione riuscita', 'Il Riepilogo per gemello'],
        ['P2', 'Gemelli del parto', 'pagina nuova', '1 e 2', 'CONFERMA di P1; dettaglio o '
         'ricerca di un gemello', 'La pagina «Gemelli del parto»'],
        ['P3', 'Anteprima · Validazione', 'pagina del workflow standard, nell’area di destra '
         'di P2', '1', 'gemello in BOZZA selezionato', 'Le pagine del gemello'],
        ['P4', 'Firme dei dichiaranti', 'come P3', '1', 'gemello CONFERMATO selezionato; '
         'PROSEGUI di P3', 'Le pagine del gemello'],
        ['P5', 'Attestazione di conformità', 'come P3', '1', 'gemello FIRMATO DAL DICHIARANTE '
         'con firme su carta', 'Le pagine del gemello'],
        ['P6', 'Firma dell’USC', 'come P3', '1', 'gemello FIRMATO PER CONFORMITÀ, o FIRMATO DAL '
         'DICHIARANTE senza firme su carta', 'Le pagine del gemello'],
        ['M1', 'Definisci in SIPO', 'modale', '1', 'DEFINISCI IN SIPO in testata, se non tutti '
         'gli atti sono firmati dall’USC', 'DEFINISCI IN SIPO'],
        ['M2', 'Cancella pratica', 'modale', '1 e 2', 'testata di P2', 'La testata'],
        ['M3', 'Recupera numeri e prenotazione', 'modale', '1 e 2', 'avviso dopo la divisione, '
         'solo se numeri o prenotazione non sono completi', 'La divisione'],
        ['M8', 'Verifica in ANSC', 'modale', '1', 'chip rossa dopo un esito incerto',
         'Le pagine del gemello'],
        ['M10', 'Dati per la web app', 'modale', '2', 'pulsante Dati per la web app o '
         'collegamento DETTAGLIO', 'Caso 2'],
        ['M11', 'Recupera da ANSC', 'modale', '2', 'pulsante Recupera da ANSC', 'Caso 2'],
        ['M12', 'Aggiorna SIPO da ANSC', 'modale', '2', 'pulsante Aggiorna SIPO o M11', 'Caso 2'],
        ['M13', 'Anteprima ANSC', 'modale', '1', 'Anteprima · Validazione, atto validato',
         'Il testo dell’atto'],
    ], [0.45, 1.6, 1.3, 0.5, 1.45, 1.0])
    par(d, 'I codici M4…M7 e M9 non si usano più: le modali di validazione e di firma sono '
        'diventate le pagine P3…P6, e nel caso 1 il salvataggio in SIPO è passato a DEFINISCI IN '
        'SIPO. Nel caso 2 RIPROVA IL SALVATAGGIO resta un collegamento della card.')
    figura(d, png('gem11_navigazione.pptx.png'), LARGO, 'Gemelli in stato omogeneo: le pagine, '
           'le modali e i comandi, dalla divisione alla definizione in SIPO')
    par(d, 'Il percorso dei due casi, pagina per pagina; è la slide della proposta che riassume '
        'il flusso [P1].')
    figura(d, png('gem11_s_percorso.png'), LARGO, 'Il percorso pagina per pagina: gemelli in '
           'stato omogeneo e, invariato, in stato eterogeneo')


def percorso_in_sintesi(d):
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
        ['Pagine del gemello, caso 1', 'P2 con P3…P6 nell’area di destra',
         'R001, R009, R010, R012, R006, R007', 'store, ALLEGATO, firmatari, '
         'forzatura_validazione, ANSC_SOGGETTO_ATTO, ANSC_LOG_AUDIT',
         'per gemello: 1 · 1 → 5 FIRMATO DA USC'],
        ['Definizione, caso 1', 'DEFINISCI IN SIPO in testata di P2 (M1 se non tutti firmati)',
         '/finalizzaAtto per ciascun atto firmato e non definito', 'ATTO, ATTO_SCANSIONATO, '
         'ANSC_SOGGETTO_ATTO', 'per gemello: 1 → 2 DEFINITO · 5'],
        ['Lavoro sulle card, caso 2', 'P2, M10…M12 e web app', 'R005, /finalizzaAtto',
         'store, tabelle dell’atto in MATR_USR, ANSC_SOGGETTO_ATTO, ATTO_SCANSIONATO',
         'per gemello: 1 → 2 DEFINITO · 1 → 5 sulla web app'],
        ['Parto concluso', 'P2, tutti i gemelli definiti', '—', '—',
         'tutti 2 DEFINITO · 5 FIRMATO DA USC'],
    ], [1.15, 1.3, 1.35, 1.6, 1.0])


def riepilogo(d):
    h(d, 2, 'Il Riepilogo per gemello: documenti e firmatari')
    par(d, 'È la pagina Riepilogo del workflow standard [R5], con i firmatari e i documenti '
        'richiesti dall’UC, che per il parto plurimo si apre dopo la divisione e mostra una '
        'linguetta per ciascun gemello. Gli atti esistono già: documenti e firmatari si '
        'registrano sull’atto del gemello, come per l’atto singolo, senza tabelle di appoggio. '
        'L’UC è quello determinato alla divisione, lo stesso per tutti i gemelli nel caso 1.')
    figura(d, png('gem11_s_riepilogo.png'), LARGO, 'Il Riepilogo per gemello: una linguetta per '
           'ciascun atto, con documenti e firmatari, e il riquadro delle mancanze (ipotesi)')
    voce(d, 'Linguette.', 'Una per gemello, nell’ordine di nascita (POS_GEMELLO), con l’etichetta '
         '«GEMELLO k · COGNOME NOME». Dentro ci sono solo Documenti e Firmatari: i dati del nato '
         'restano nella maschera dei gemelli.')
    voce(d, 'Documenti.', 'L’elenco richiesto dall’UC del gemello, letto da ALLEGATI_USECASE con '
         'la presenza (obbligatorio, facoltativo, condizionato): per il nato morto e per il nato '
         'vivo poi deceduto compare il certificato medico. Ogni documento si carica in SIPO (stato '
         '0, locale) e va in ANSC con R001 all’apertura della pagina Anteprima · Validazione, come '
         'nel workflow standard.')
    voce(d, 'Firmatari.', 'Dichiarante e altri soggetti che firmano l’atto, proposti da '
         'SOGGETTI_USECASE (fg_firmatario) e dai dati della pratica: uno, due o nessun '
         'dichiarante. SALVA FIRMATARI registra quelli della sola linguetta attiva. Il modo di '
         'firma (elettronico o su carta) non si sceglie qui ma nella pagina Firme dei dichiaranti.')
    voce(d, 'Mancanze.', 'Come nel Riepilogo standard: CONFERMA resta inibita finché un gemello '
         'non ha tutti i documenti obbligatori del suo UC. Un riquadro elenca, gemello per '
         'gemello, che cosa manca.')
    voce(d, 'Conferma.', 'CONFERMA apre la pagina «Gemelli del parto» con il gemello 1 '
         'selezionato e, a destra, la sua Anteprima · Validazione.')
    voce(d, 'Nel caso 2.', '[DA VERIFICARE: se il Riepilogo per gemello valga anche per i gemelli '
         'in stato eterogeneo va confermato nella revisione del caso 2, in particolare per i '
         'documenti, che sulla web app si caricano a mano (GE-30).]')
    tabella(d, [
        ['Azione', 'Servizi', 'Tabelle lette', 'Tabelle scritte', 'Effetto'],
        ['Scelta della linguetta', '—', 'ATTO_NASCITA_SOGGETTO; ANSC_STATO_ATTO (UC del gemello); '
         'ALLEGATI_USECASE; SOGGETTI_USECASE; ALLEGATO; firmatari', '—',
         'documenti e firmatari del gemello'],
        ['CARICA un documento (+)', 'caricamento in SIPO', '—', 'MATR_USR.ALLEGATO sull’atto del '
         'gemello (cd_stato 0)', 'documento del gemello'],
        ['ELIMINA un documento', '—', '—', 'MATR_USR.ALLEGATO, solo in stato 0',
         'documento tolto'],
        ['SALVA FIRMATARI', '—', 'SOGGETTO, SOGGETTI_USECASE', 'ANSC_USR.firmatari dell’atto '
         'della linguetta (ty_soggetto, cd_stato_firma da firmare)', 'firmatari del gemello'],
        ['CONFERMA', '—', 'ALLEGATO e ALLEGATI_USECASE di tutti i gemelli', '—',
         'apre «Gemelli del parto»; inibita finché mancano documenti obbligatori'],
    ], [1.2, 0.9, 1.7, 1.5, 1.1])


def pagina_parto(d, fig9, testo):
    h(d, 2, 'La pagina «Gemelli del parto»')
    par(d, 'La pagina ha tre zone: una testata con i dati del parto e i comandi del parto; a '
        'sinistra una card per ciascun gemello, piccola e senza pulsanti, con chip di stato; a '
        'destra la pagina di SIPO del passo a cui è arrivato il gemello selezionato. Nel caso 1 '
        'le pagine di destra sono quelle del workflow standard, in sequenza, e ogni esito '
        'aggiorna le chip della card. I gemelli possono essere in stati diversi e si lavorano in '
        'qualsiasi ordine.')
    figura(d, png('gem11_s_firma_dich.png'), LARGO, 'Gemelli in stato omogeneo: il gemello 1 '
           'definito, il gemello 2 selezionato alle firme dei dichiaranti, il gemello 3 ancora '
           'da validare (ipotesi)')
    par(d, 'Nel caso 2 la pagina resta, per ora, quella con le card a pulsanti e il testo '
        'dell’atto a destra. [DA VERIFICARE: da riallineare a chip e pagine nella revisione del '
        'caso 2.]')
    for e in fig9:
        d.element.body.find(qn('w:sectPr')).addprevious(e)

    h(d, 3, 'Quando si apre')
    voce(d, 'Dopo la CONFERMA del Riepilogo.', 'Con il gemello 1 selezionato e la sua Anteprima · '
         'Validazione a destra.')
    voce(d, 'Dal dettaglio o dalla ricerca di un gemello.', 'Qualunque atto con '
         'ID_LAVORAZIONE_PADRE, o che lo è per altri, porta alla pagina del suo parto, che si '
         'apre come RECUPERA PRATICA: sul primo gemello non concluso e sulla pagina del suo '
         'passo. Se il Riepilogo non è stato confermato si apre il Riepilogo. Aprire la pagina è '
         'già riprendere: non c’è una pagina di ripresa separata.')
    voce(d, 'Che cosa legge all’apertura.', 'Le righe del parto (l’interrogazione è in «Le '
         'tabelle») e, per ciascuna riga con identificativo, lo stato in ANSC con R005: se lo '
         'store è rimasto indietro, per esempio dopo una chiusura del browser, vale lo stato '
         'letto in ANSC, che si riscrive nello store. Un atto a 3 ANNULLATO, 9 CANCELLATO o 10 '
         'INEFFICACE, o con un identificativo diverso da quello registrato, blocca la card e '
         'compare nella supervisione [R1].')

    h(d, 3, 'La testata')
    par(d, 'Riporta genitori e dichiarante (codici fiscali mascherati), data e luogo, tipo atto e '
        'caso, lo stato della sessione OTP verso ANSC e tre comandi: RECUPERA PRATICA, '
        'DEFINISCI IN SIPO, CANCELLA PRATICA. Il riepilogo dei numeri non c’è più: numero '
        'comunale e idAnsc stanno sulle card.')
    tabella(d, [
        ['Comando', 'Abilitato', 'Che cosa fa', 'Servizi', 'Tabelle scritte'],
        ['RECUPERA PRATICA', 'almeno un gemello non concluso', 'seleziona il primo gemello non '
         'concluso nell’ordine di nascita, ne rilegge lo stato in ANSC e apre a destra la pagina '
         'del suo passo', 'R005 per idAnsc', 'ANSC_STATO_ATTO (ID_STATO, STATO se cambiati); '
         'ANSC_LOG_AUDIT (RICONCILIAZIONE)'],
        ['DEFINISCI IN SIPO (M1)', 'almeno un atto FIRMATO DA USC non ancora definito in SIPO',
         'definisce in SIPO gli atti firmati; se non tutti lo sono chiede conferma (M1) e '
         'prosegue con quelli firmati', '/finalizzaAtto per ciascun atto',
         'ATTO (ID_STATO_PRATICA 2, DATA_DEFINIZIONE_ATTO); ATTO_SCANSIONATO; '
         'ANSC_SOGGETTO_ATTO.ID_SOGGETTO'],
        ['CANCELLA PRATICA (M2)', 'solo se nessun atto del parto è FIRMATO DA USC', 'cancella '
         'le bozze in ANSC, scarta i numeri, cancella la pratica in SIPO', 'R011 /evento/elimina '
         'per gemello; PUT /scarta; /cancellaAnnullaAtto (ANNULLAMENTOPRATICA)',
         'ANSC_STATO_ATTO (ID_STATO 9, COD_FASE ANNULLATO)'],
        ['Stato OTP', 'sempre', 'tempo residuo della sessione; RICHIEDI o RINNOVA OTP',
         'PUT /ansc/v1/sessione [R1]', '—'],
    ], [1.25, 1.25, 1.75, 1.15, 1.25])
    voce(d, 'CANCELLA PRATICA e un esito incerto.', 'Se R011 non risponde per un gemello, la '
         'modale non ripete la chiamata: legge lo stato con R005 e cancella solo ciò che è '
         'ancora in bozza.')
    voce(d, 'RECUPERA NUMERI E PRENOTAZIONE (M3).', 'Non è un comando della testata: compare come '
         'avviso, con il solo comando, quando la divisione non ha completato numeri o '
         'prenotazione (si veda «La divisione»).')

    h(d, 3, 'Le card e le chip')
    par(d, 'Una card per gemello, nell’ordine di nascita. Dice chi è il gemello e dove è arrivato, '
        'con cinque chip: Validato, Firme dichiaranti, Conformità, Firmato USC, Definito in SIPO. '
        'Le chip non si cliccano: il clic sulla card seleziona il gemello e apre a destra la '
        'pagina del suo passo.')
    figura(d, png('gem11_s_regole.png'), LARGO, 'Le chip della card, la pagina che si apre per '
           'ciascuno stato e l’abilitazione dei comandi di testata (ipotesi)')
    tabella(d, [
        ['Elemento della card', 'Fonte'],
        ['Gemello k · sesso · nome', 'ANSC_SOGGETTO_ATTO.NUM_PROGRESSIVO_GEMELLO; '
         'ATTO_NASCITA_SOGGETTO'],
        ['Numero comunale, in grande', 'ANSC_STATO_ATTO.NUMERO_ATTO'],
        ['idAnsc, con il numero comunale evidenziato', 'ANSC_STATO_ATTO.ID_ANSC'],
        ['Chip Validato', 'ANSC_STATO_ATTO.ID_STATO 2 o successivo, COD_FASE VALIDATO'],
        ['Chip Firme dichiaranti', 'ANSC_STATO_ATTO.ID_STATO 4 o successivo; '
         'firmatari.cd_stato_firma'],
        ['Chip Conformità', 'ID_STATO 11; «non serve» se nessuna riga di firmatari ha ty_firma '
         'CARTA'],
        ['Chip Firmato USC', 'ID_STATO 5'],
        ['Chip Definito in SIPO', 'MATR_USR.ATTO.ID_STATO_PRATICA = 2; rossa se la '
         '/finalizzaAtto non è riuscita'],
        ['Chip rossa su un passo', 'esito incerto (ANSC_STATO_ATTO.ULTIMO_ERRORE): VERIFICA IN '
         'ANSC (M8)'],
        ['Nota sotto le chip', 'stato in parole, per esempio «firmato, da definire in SIPO» o '
         '«2 DEFINITO il …»'],
    ], [2.2, 4.1])
    par(d, 'La chip ha cinque aspetti: verde con la spunta (passo concluso), rossa con il punto '
        '(passo di turno: è la pagina aperta a destra), grigia (passo successivo), tratteggiata '
        '(«Conformità: non serve», senza firme su carta), rossa con la croce (esito da '
        'verificare o definizione non riuscita). La pagina che si apre a destra dipende dallo '
        'stato del gemello:')
    tabella(d, [
        ['Stato del gemello (ANSC_11 · COD_FASE)', 'Pagina che si apre a destra'],
        ['1 BOZZA · PRENOTATO, o dopo TORNA AI DATI', 'Anteprima · Validazione (la validazione '
         'parte all’apertura)'],
        ['2 CONFERMATO · VALIDATO', 'Firme dei dichiaranti'],
        ['4 FIRMATO DAL DICHIARANTE, con firme su carta', 'Attestazione di conformità'],
        ['4 senza firme su carta, oppure 11 FIRMATO PER CONFORMITÀ', 'Firma dell’USC'],
        ['5 FIRMATO DA USC, non definito in SIPO', 'atto firmato, da definire: DEFINISCI IN SIPO '
         'in testata'],
        ['5 FIRMATO DA USC e 2 DEFINITO in SIPO', 'atto concluso, in sola lettura (APRI IL PDF, '
         'STAMPA)'],
    ], [3.0, 3.3])
    voce(d, 'Cambio di gemello.', 'Il clic su un’altra card seleziona quel gemello e apre a '
         'destra la pagina del suo passo; i dati non salvati della pagina lasciata si perdono, '
         'come lasciando una pagina del workflow standard. Non si cambia gemello mentre la '
         'pagina di destra sta chiamando un servizio.')
    voce(d, 'Un’azione alla volta.', 'Mentre una pagina o una modale chiama un servizio i suoi '
         'pulsanti e le card si disabilitano: nessuna chiamata parte due volte.')
    voce(d, 'Sessione OTP.', 'Se la sessione verso ANSC manca o è sotto la soglia di guardia, la '
         'pagina di destra invita l’utente a richiederla o a rinnovarla dalla testata.')

    h(d, 3, 'Il testo dell’atto')
    for e in testo:
        d.element.body.find(qn('w:sectPr')).addprevious(e)


def pagine_gemello(d):
    h(d, 2, 'Gemelli in stato omogeneo (caso 1): le pagine del gemello')
    par(d, 'Le pagine sono quelle del workflow SIPO-ANSC dell’atto singolo [R5]: Anteprima · '
        'Validazione, Firme dei dichiaranti, Attestazione di conformità, Firma dell’USC. Per il '
        'parto plurimo cambiano tre cose: si aprono nell’area di destra della pagina del parto, '
        'per il gemello selezionato, con in alto la sequenza dei passi; l’esito di un passo '
        'aggiorna le chip della card e apre nella stessa area la pagina del passo successivo; '
        'la Firma dell’USC non definisce l’atto in SIPO, perché la definizione si fa per il '
        'parto con DEFINISCI IN SIPO.')

    h(d, 3, 'Anteprima · Validazione')
    figura(d, png('gem11_s_validazione.png'), LARGO, 'La pagina Anteprima · Validazione del '
           'gemello 3, con un esito di anomalie superabili (ipotesi)')
    par(d, 'Come nel workflow standard la validazione parte all’apertura della pagina: R001 per '
        'i documenti ancora in stato 0, poi R009 con il modello evento del gemello. La pagina '
        'mostra il modello per sezioni con l’esito di ciascuna, il testo dell’atto e l’esito '
        'nella forma della risposta di ANSC.')
    tabella(d, [
        ['Azione', 'Servizi', 'Tabelle lette', 'Tabelle scritte', 'Stato dopo'],
        ['apertura della pagina (gemello in BOZZA)', 'R001 per ogni documento in stato 0 '
         '(attesa di ANSC_08 = 3 Inserito); R009 /validazione/evento con l’UC comune',
         'ALLEGATO; ANSC_CFG_CAMPO; ANSC_SOGGETTO_ATTO (testo, fratelli); tabelle dell’atto',
         'ALLEGATO (cd_stato, id_ansc_allegato); ANSC_STATO_ATTO (TXT_EVENTO, TS_VALIDAZIONE, '
         'ID_STATO, STATO, COD_FASE VALIDATO); ANSC_LOG_AUDIT (VALIDAZIONE)',
         'esito positivo: CONFERMATO; chip Validato verde'],
        ['esito con errori', '—', '—', 'ANSC_STATO_ATTO.ULTIMO_ERRORE', 'resta BOZZA; si '
         'correggono i dati e si riapre la pagina'],
        ['FORZA LA VALIDAZIONE (solo USC)', 'seconda R009 con il forcingCode', 'risposta '
         'precedente', 'forzatura_validazione; store come per l’esito positivo', 'CONFERMATO'],
        ['PROSEGUI', '—', '—', '—', 'apre Firme dei dichiaranti per lo stesso gemello'],
        ['ANTEPRIMA ANSC (M13)', 'R010 /anteprima/evento con presaVisione', '—',
         'ANSC_LOG_AUDIT (ANTEPRIMA)', '—'],
    ], [1.2, 1.4, 1.25, 1.5, 0.95])
    voce(d, 'Il modello evento.', 'Il concentratore valorizza i campi che nessun mapping '
         'dichiara: partoGemellare, numeroGemelli, progressivoGemello, gli elenchi dei fratelli e '
         'lo stato del nato (natoMorto, natoVivoMaDeceduto) dai flag di SIPO; '
         'composizioneCompleta è TXT_TESTO_ATTO. La combinazione dei due flag entrambi a S si '
         'respinge prima della chiamata.')
    voce(d, 'L’identificativo.', 'La validazione deve riconoscere la bozza prenotata (GE-02): se '
         'restituisce un idAnsc diverso, si riallineano lo store, la riga del gemello e i '
         'riferimenti dei due fratelli adiacenti.')
    voce(d, 'La validazione al cambio di gemello.', 'Selezionare un gemello in BOZZA apre la sua '
         'Anteprima · Validazione e quindi chiama R009, come riaprire la pagina nel workflow '
         'standard. Passando più volte fra i gemelli la validazione si ripete (GE-32).')
    voce(d, 'Esito incerto.', 'La pagina non ripete R009: la chip diventa rossa e si offre '
         'VERIFICA IN ANSC (M8).')

    h(d, 3, 'Firme dei dichiaranti')
    figura(d, png('gem11_s_firma_dich.png'), LARGO, 'La pagina Firme dei dichiaranti del gemello '
           '2: il padre con la firma elettronica, la madre su carta (ipotesi)')
    par(d, 'Elenca i dichiaranti registrati nel Riepilogo per quel gemello: uno, due o nessuno. '
        'Per ciascuno si sceglie il modo di firma e la firma si chiede nella pagina. Senza '
        'dichiaranti la pagina lo dice e PROSEGUI apre la Firma dell’USC (GE-28).')
    tabella(d, [
        ['Azione', 'Servizi', 'Tabelle scritte', 'Effetto'],
        ['Scelta del modo, per dichiarante', '—', '—', 'elettronica o su carta; non si cambia '
         'dopo l’invio del link o il caricamento'],
        ['INVIA LINK (elettronica)', 'R012 /firmadichiarante/invio-email', 'firmatari (ty_firma '
         'ELETTRONICA, ds_email_notifica_firma, id_presa_visione)', 'il dichiarante riceve il '
         'link all’anteprima'],
        ['AGGIORNA STATO', 'R012 /firmadichiarante/pooling-statoatto', 'firmatari.cd_stato_firma '
         '(1 visionato → FIRMATO, 2 annullato)', 'stato della presa visione'],
        ['ANNULLA LINK', 'R012 /firmadichiarante/annulla-link', 'firmatari.cd_stato_firma',
         'si può scegliere di nuovo il modo'],
        ['STAMPA MODULO (carta)', 'R010 /anteprima/evento con presaVisione', '—', 'il PDF di '
         'ANSC da far firmare in sala'],
        ['CARICA FILE FIRMATO (carta)', 'R006 /firmadichiarante/upload, un file con '
         'listaFirmatari di tutti i dichiaranti su carta', 'ALLEGATO (processo verbale, ANSC_09 '
         '999); firmatari (ty_firma CARTA, cd_stato_firma FIRMATO)', 'firma acquisita'],
        ['CONFERMA LE FIRME', '—', 'ANSC_STATO_ATTO (ID_STATO 4 come restituito da ANSC)',
         'FIRMATO DAL DICHIARANTE, chip verde; si apre la Conformità se c’è una firma su carta, '
         'altrimenti la Firma dell’USC'],
        ['TORNA AI DATI', 'R012 annulla-link per i link aperti', 'ANSC_STATO_ATTO (stato 0, '
         'COD_FASE IN_LAVORAZIONE); firmatari azzerati', 'si torna a BOZZA: nuova validazione '
         'dello stesso atto'],
    ], [1.35, 1.6, 1.85, 1.5])
    voce(d, 'Il ritorno ai dati dopo una firma.', 'Ammesso solo se tutti i firmatari possono '
         'firmare di nuovo: la pagina lo chiede prima di procedere.')
    voce(d, 'La firma elettronica nei parti gemellari.', 'La guida ANSC la esclude per i parti '
         'gemellari sulla web app [A3]; nel caso 1 la pagina la prevede tramite R012, e va '
         'provata sulle bozze prenotate (GE-28).')

    h(d, 3, 'Attestazione di conformità')
    figura(d, png('gem11_s_conformita.png'), LARGO, 'La pagina Attestazione di conformità '
           '(ipotesi)')
    par(d, 'Si apre solo se almeno un dichiarante ha firmato su carta; altrimenti la chip dice '
        '«Conformità: non serve». L’ufficiale attesta che le copie per immagine dei documenti '
        'cartacei sono conformi agli originali: il modulo firmato su carta è sempre incluso, gli '
        'altri documenti sono preselezionati e l’ufficiale può escluderli (i P7M sono già '
        'firmati digitalmente).')
    tabella(d, [
        ['Azione', 'Servizi', 'Tabelle scritte', 'Stato dopo'],
        ['Selezione dei documenti', '—', 'ALLEGATO.fg_incluso_att_conformita', '—'],
        ['ANTEPRIMA ATTESTAZIONE', 'R010 /anteprima/attestazione', 'ANSC_LOG_AUDIT (ANTEPRIMA)',
         '—'],
        ['FIRMA PER CONFORMITÀ', 'R007 /attestazione/firma con gli allegati e il loro '
         'flagAttConformita; credenziali di firma remota', 'ANSC_STATO_ATTO (ID_STATO 11); '
         'ANSC_LOG_AUDIT (FIRMA_CONFORMITA)', 'FIRMATO PER CONFORMITÀ, chip verde; si apre la '
         'Firma dell’USC'],
        ['errore di firma (406001, 406002, 406004)', '—', 'ANSC_STATO_ATTO.ULTIMO_ERRORE',
         'invariato; si riprova, anche con un nuovo OTP di firma'],
    ], [1.5, 1.9, 1.6, 1.3])
    voce(d, 'Le credenziali.', 'Utente, PIN e OTP sono quelli del servizio di firma remota, non '
         'l’OTP della sessione ANSC della testata; la modalità «in chiaro» non è accettata in '
         'produzione.')

    h(d, 3, 'Firma dell’USC')
    figura(d, png('gem11_s_firma_usc.png'), LARGO, 'La pagina Firma dell’USC del gemello 2; il '
           'gemello 1 è firmato e attende la definizione in SIPO (ipotesi)')
    par(d, 'Riepiloga l’atto (numero, idAnsc, intestatario, firme raccolte), offre l’anteprima di '
        'ANSC e chiede la conferma di lettura e le credenziali di firma remota. FIRMA L’ATTO firma '
        'in ANSC e basta: la chip «Firmato USC» diventa verde, mentre «Definito in SIPO» resta '
        'grigia finché non si esegue DEFINISCI IN SIPO dalla testata. In SIPO l’atto resta in '
        'lavorazione fino a quel momento.')
    tabella(d, [
        ['Passo', 'Servizi', 'Tabelle scritte', 'Stato dopo'],
        ['ANTEPRIMA ATTO', 'R010 /anteprima/evento con presaVisione', 'ANSC_LOG_AUDIT '
         '(ANTEPRIMA)', '—'],
        ['FIRMA L’ATTO', 'R007 /firma_usc', 'ANSC_STATO_ATTO (ID_STATO 5, COD_FASE FIRMATO); '
         'ANSC_LOG_AUDIT (FIRMA_USC)', 'FIRMATO DA USC: non si torna più ai dati; si abilita '
         'DEFINISCI IN SIPO'],
        ['errore di firma con codice', '—', 'ANSC_STATO_ATTO.ULTIMO_ERRORE', 'invariato; si '
         'riprova'],
        ['firma senza risposta', '—', '—', 'chip rossa e VERIFICA IN ANSC (M8)'],
    ], [1.3, 1.6, 2.0, 1.4])

    h(d, 3, 'DEFINISCI IN SIPO')
    figura(d, png('gem11_s_definisci.png'), LARGO, 'DEFINISCI IN SIPO con un atto non ancora '
           'firmato: la modale dice che cosa si definisce e che cosa resta (ipotesi)')
    par(d, 'È il «Definisci» del workflow standard portato al parto: per ciascun atto FIRMATO DA '
        'USC e non ancora definito esegue la /finalizzaAtto, uno alla volta, nell’ordine di '
        'nascita. Se tutti gli atti del parto sono firmati non chiede nulla; se qualcuno non lo '
        'è apre la modale M1, che elenca per ogni gemello numero, stato in ANSC e che cosa '
        'succede, e prosegue con PROSEGUI. I gemelli non firmati restano in lavorazione e si '
        'riprendono con RECUPERA PRATICA; il comando si può eseguire più volte.')
    tabella(d, [
        ['Passo', 'Servizi', 'Tabelle scritte', 'Stato dopo'],
        ['PROSEGUI (o nessuna modale)', '/finalizzaAtto per ciascun atto a 5 non definito',
         'ATTO (ID_STATO_PRATICA 2, DATA_DEFINIZIONE_ATTO); ATTO_SCANSIONATO (PDF da '
         'TXT_TESTO_ATTO); ANSC_SOGGETTO_ATTO.ID_SOGGETTO dopo l’iscrizione ANPR',
         '2 DEFINITO; chip «Definito in SIPO» verde'],
        ['ANNULLA', '—', '—', 'invariato'],
        ['definizione non riuscita', '—', '—', 'resta 1 in SIPO, chip rossa; si ripete DEFINISCI '
         'IN SIPO, che tratta i soli atti non definiti (GE-21)'],
    ], [1.4, 1.6, 2.0, 1.3])

    h(d, 3, 'M8 · Verifica in ANSC')
    voce(d, 'Verifica in ANSC.', 'Dopo un esito incerto della validazione o di una firma legge lo '
         'stato dell’atto con R005 per idAnsc, lo scrive nello store (ID_STATO, STATO; '
         'ANSC_LOG_AUDIT RICONCILIAZIONE) e riapre a destra la pagina del passo corrispondente: '
         'se è 5 FIRMATO DA USC l’atto è pronto per DEFINISCI IN SIPO; se è ancora 11 o 4 la '
         'firma si può ripetere.')


# ════════════════════════════════════════════════════════════════ main
def main():
    d = docx.Document(IN)
    fatti = []

    # ── 1. la divisione: ritocchi sul posto, poi la sezione viene spostata
    D.sostituisci(d, 'Alla conferma SIPO esegue in sequenza quattro passi.',
                  'Alla conferma di oggi («la pratica verrà divisa in N atti») SIPO esegue in '
                  'sequenza cinque passi, prima del Riepilogo.', attese=1, fatti=fatti)
    rifai_voce(d, para_che_inizia(d, 'Se un passo non riesce.'), 'Se un passo non riesce.',
               'Se fallisce il passo 1 si resta sulla maschera dei gemelli, come oggi. Se '
               'falliscono i passi 3 o 4 la divisione resta: si apre il Riepilogo con un avviso e '
               'il solo comando RECUPERA NUMERI E PRENOTAZIONE (M3), che prima legge in ANSC con '
               'R005, per numero comunale, che cosa esiste già e poi completa solo ciò che manca, '
               'con gli stessi numeri. Un esito incerto della prenotazione non si ripete mai alla '
               'cieca (GE-13).')
    divisione = D.sezione(d, 'La divisione: numeri comunali e prenotazione', 2)
    assert divisione
    scrivi_prima(d, divisione[-1].getnext(), lambda: voce(
        d, 'Dopo la divisione.', 'Si apre il Riepilogo per gemello: documenti e firmatari si '
        'registrano sugli atti appena creati.'))
    divisione = D.sezione(d, 'La divisione: numeri comunali e prenotazione', 2)

    # ── 2. il testo dell'atto: ritocchi sul posto
    D.sostituisci(d, 'Il pannello di destra mostra il testo dell’atto del gemello selezionato. ',
                  'Nel caso 1 il testo dell’atto del gemello si vede nella pagina Anteprima · '
                  'Validazione, nell’area di destra; nel caso 2 nel pannello di destra della '
                  'pagina. ', attese=1, fatti=fatti)
    rifai_voce(d, para_che_inizia(d, 'Fino a quando è modificabile.'),
               'Fino a quando è modificabile.', 'Nel caso 1 fino alla validazione, che lo invia; '
               'dopo, si modifica solo tornando ai dati dalla pagina delle firme dei dichiaranti, '
               'e la nuova validazione lo invia di nuovo. Nel caso 2 finché l’atto non è '
               'recuperato da ANSC.')
    rifai_voce(d, para_che_inizia(d, 'Che cosa resta in SIPO.'), 'Che cosa resta in SIPO.',
               'Nel caso 1 DEFINISCI IN SIPO genera il PDF da TXT_TESTO_ATTO, cioè dal testo '
               'inviato ad ANSC. Nel caso 2 AGGIORNA SIPO DA ANSC sostituisce TXT_TESTO_ATTO con '
               'la composizione letta da ANSC e il PDF nasce da quella (GE-25).')
    cmd = tabella_con(d, 'Comando', 'Caso', 'Abilitato', 'Che cosa fa', 'Tabelle')
    cella(cmd, 'ANTEPRIMA ANSC (M13)', 1, '1, nella pagina Anteprima · Validazione')
    testo = D.sezione(d, 'Il testo dell’atto', 3)[1:]

    # ── 3. la figura del caso 2
    cap9 = para_che_inizia(d, 'Figura 9 – Caso 2')
    fig9 = [cap9._p.getprevious(), cap9._p]
    assert '<pic:pic' in fig9[0].xml

    # ── 4. via il vecchio corpo, dalle «pagine da costruire» al caso 2 escluso
    inizio = D.h(d, 2, 'Le pagine da costruire')._p
    fine = D.h(d, 2, 'Caso 2: i passi della card')._p
    conservati = divisione + testo + fig9
    vecchi, e = [], inizio
    while e is not fine:
        vecchi.append(e)
        e = e.getnext()
    for x in conservati:
        assert any(x is v for v in vecchi), 'elemento conservato fuori dall’intervallo'
    for x in vecchi:
        assert not D.ha_commenti(x)
        x.getparent().remove(x)
    fatti.append('capitolo: tolti %d elementi, conservati %d' % (len(vecchi) - len(conservati),
                                                               len(conservati)))

    # ── 5. il corpo nuovo
    def nuovo():
        pagine_da_costruire(d)
        percorso_in_sintesi(d)
        for x in divisione:
            d.element.body.find(qn('w:sectPr')).addprevious(x)
        riepilogo(d)
        pagina_parto(d, fig9, testo)
        pagine_gemello(d)
    n = scrivi_prima(d, fine, nuovo)
    fatti.append('capitolo: %d elementi scritti' % len(n))

    # ── 6. caso 2: titolo e avviso
    D.testo_di(Paragraph(fine, d), 'Gemelli in stato eterogeneo (caso 2): i passi della card e '
               'le loro modali')
    scrivi_prima(d, fine.getnext(), lambda: par(
        d, '[DA VERIFICARE: il caso 2 non è stato ancora rivisto sulla pagina con chip e pagine '
        'del gemello; resta come descritto qui, con le card a pulsanti e le modali M10…M12.]'))

    D.sostituisci(d, 'la card offre RIPROVA IL SALVATAGGIO, come nel caso 1.', 'la card offre '
                  'RIPROVA IL SALVATAGGIO.', attese=1, fatti=fatti)

    # ── 7. introduzione del capitolo
    D.sostituisci(d, 'I casi restano due e non li sceglie l’operatore: li decide l’UC dei nati. '
                  'Se tutti i gemelli hanno lo stesso UC si segue il caso 1, tutto con i servizi '
                  'cooperativi; se gli UC differiscono il caso 2, in cui gli atti si completano '
                  'sulla web app.',
                  'I casi restano due e non li sceglie l’operatore: li decide l’UC dei nati. Se '
                  'tutti i gemelli hanno lo stesso UC (gemelli in stato omogeneo) si segue il '
                  'caso 1, tutto con i servizi cooperativi e con le pagine del workflow SIPO-ANSC '
                  'standard; se gli UC differiscono (gemelli in stato eterogeneo) il caso 2, in '
                  'cui gli atti si completano sulla web app.', attese=1, fatti=fatti)
    D.sostituisci(d, 'poi apre la stessa pagina, «Gemelli del parto». Cambiano i passi delle '
                  'card', 'poi, dopo il Riepilogo per gemello, apre la stessa pagina, «Gemelli del '
                  'parto». Cambiano le pagine dei passi', attese=1, fatti=fatti)

    # ── 8. transizioni e cambi di stato
    D.sostituisci_immagine(d, 'Figura 17 – Caso 1', png('gem11_stati_1.pptx.png'))
    D.testo_di(para_che_inizia(d, 'Figura 17 – Caso 1'), 'Figura 17 – Gemelli in stato '
               'omogeneo: gli stati del gemello, le pagine e i comandi che li fanno avanzare')
    D.sostituisci(d, 'La card ne mostra la sintesi.', 'Nel caso 1 le chip della card ne mostrano '
                  'la sintesi.', attese=1, fatti=fatti)
    stati = [t for t in d.tables if [c.text for c in t.rows[0].cells][:2] == ['Da (card)',
                                                                             'Evento']]
    assert len(stati) == 2
    sostituisci_tabella(d, stati[0], [
        ['Da', 'Evento', 'A (chip)', 'ANSC_11', 'COD_FASE', 'SIPO'],
        ['—', 'divisione riuscita', 'BOZZA (prenotato)', '1 BOZZA', 'PRENOTATO',
         '1 IN LAVORAZIONE'],
        ['BOZZA', 'apertura di Anteprima · Validazione, esito positivo o forzato', 'CONFERMATO · '
         'Validato', '2 CONFERMATO', 'VALIDATO', '1'],
        ['CONFERMATO', 'firme acquisite (R012, R006) e CONFERMA LE FIRME', 'FIRMATO DAL '
         'DICHIARANTE · Firme dichiaranti', '4 FIRMATO DAL DICHIARANTE', 'VALIDATO', '1'],
        ['CONFERMATO o FIRMATO DAL DICHIARANTE', 'TORNA AI DATI', 'BOZZA', '1 BOZZA (stato 0 per '
         'SIPO)', 'IN_LAVORAZIONE', '1'],
        ['FIRMATO DAL DICHIARANTE', 'FIRMA PER CONFORMITÀ (con firme su carta)', 'FIRMATO PER '
         'CONFORMITÀ · Conformità', '11 FIRMATO PER CONFORMITÀ', 'VALIDATO', '1'],
        ['FIRMATO PER CONFORMITÀ, o FIRMATO DAL DICHIARANTE senza carta', 'FIRMA L’ATTO '
         'riuscita', 'FIRMATO DA USC · Firmato USC', '5 FIRMATO DA USC', 'FIRMATO',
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
    D.sostituisci(d, 'Le transizioni fra le pagine sono poche, perché quasi tutto avviene nelle '
                  'modali della stessa pagina:', 'Le transizioni fra le pagine: nel caso 1 le '
                  'pagine dei passi si aprono dentro la pagina del parto, nel caso 2 le modali.',
                  attese=1, fatti=fatti)
    sostituisci_tabella(d, tabella_con(d, 'Da', 'Comando o evento', 'A', 'Condizione'), [
        ['Da', 'Comando o evento', 'A', 'Condizione'],
        ['Maschera dei gemelli', 'conferma («la pratica verrà divisa in N atti»)', 'divisione '
         'automatica, poi Riepilogo per gemello (P1)', 'divisione riuscita; numeri e '
         'prenotazione riusciti o da recuperare (M3)'],
        ['Riepilogo (P1)', 'CONFERMA', 'Gemelli del parto (P2), gemello 1 selezionato',
         'ogni gemello ha i documenti obbligatori del suo UC'],
        ['Dettaglio o ricerca di un gemello', 'apertura dell’atto', 'P2 sul primo gemello non '
         'concluso; P1 se il Riepilogo non è confermato', 'atto di un parto diviso'],
        ['P2', 'clic su una card', 'P2, a destra la pagina del passo di quel gemello (P3…P6)',
         'nessuna chiamata in corso'],
        ['P3…P6', 'esito del passo (PROSEGUI, CONFERMA LE FIRME, FIRMA PER CONFORMITÀ)',
         'la pagina del passo successivo, per lo stesso gemello', 'caso 1'],
        ['P2', 'RECUPERA PRATICA', 'P2 sul primo gemello non concluso, con la pagina del suo '
         'passo', 'almeno un gemello non concluso'],
        ['P2', 'DEFINISCI IN SIPO', 'M1 se non tutti gli atti sono firmati, poi P2 con le chip '
         'aggiornate', 'almeno un atto a 5 non definito'],
        ['P2', 'CANCELLA PRATICA riuscita', 'ricerca degli atti', 'nessun atto a 5; pratica '
         'cancellata'],
        ['P2', 'pulsante di una card', 'modale M10…M12', 'caso 2'],
        ['P2', 'Web app', 'web app ANSC (nuova scheda del browser)', 'caso 2'],
    ], [1.4, 1.6, 1.8, 1.5])
    D.sostituisci(d, 'COD_FASE riceve due valori nuovi', 'Nel caso 1 la definizione in SIPO non '
                  'cambia COD_FASE: lo stato «definito» si legge su ATTO.ID_STATO_PRATICA. '
                  'COD_FASE riceve due valori nuovi', attese=1, fatti=fatti)

    # ── 9. quando qualcosa non va
    nv = tabella_con(d, 'Dove si ferma', 'Che cosa resta', 'Che cosa offre la pagina')
    cella(nv, 'Divisione', 2, 'si resta sulla maschera dei gemelli, come oggi')
    cella(nv, 'Firma (dichiarante, conformità, USC) con codice', 2, 'si riprova dalla stessa '
          'pagina, con un nuovo OTP se scaduto')
    cella(nv, 'Firma dall’esito incerto', 2, 'chip rossa e VERIFICA IN ANSC (M8)')
    r = riga_di(nv, 'Salvataggio in SIPO')
    D.riscrivi_cella(r.cells[0], 'Definizione in SIPO')
    D.riscrivi_cella(r.cells[2], 'chip «Definito in SIPO» rossa; si ripete DEFINISCI IN SIPO, '
                     'che tratta i soli atti non definiti (GE-21)')
    nuova = D.clona_riga(nv, ('Riepilogo con documenti obbligatori mancanti', 'gli atti divisi e '
                              'prenotati', 'CONFERMA inibita; il riquadro dice che cosa manca, '
                              'gemello per gemello'))
    riga_di(nv, 'Divisione')._tr.addnext(nuova._tr)
    D.sostituisci(d, 'Ogni errore resta sulla card del suo gemello: gli altri gemelli si '
                  'lavorano.', 'Ogni errore resta sulla card del suo gemello, come chip rossa: '
                  'gli altri gemelli si lavorano.', attese=1, fatti=fatti)

    # ── 10. le righe, azione per azione
    ra = tabella_con(d, 'Momento', 'ANSC_STATO_ATTO', 'ANSC_SOGGETTO_ATTO', 'Altre tabelle')
    r = riga_di(ra, 'Riepilogo')
    D.riscrivi_cella(r.cells[3], 'ALLEGATO, firmatari, sull’atto di ciascun gemello')
    riga_di(ra, 'Composizione del testo; SALVA TESTO')._tr.addnext(r._tr)
    cella(ra, 'Validazione (caso 1)', 0, 'Anteprima · Validazione (caso 1)')
    r = riga_di(ra, 'Firma USC e salvataggio (caso 1)')
    D.riscrivi_cella(r.cells[0], 'Firma USC (caso 1)')
    D.riscrivi_cella(r.cells[2], '—')
    D.riscrivi_cella(r.cells[3], 'audit')
    nuova = D.clona_riga(ra, ('DEFINISCI IN SIPO (caso 1)', '—', 'ID_SOGGETTO', 'ATTO, '
                              'ATTO_SCANSIONATO; audit'))
    r._tr.addnext(nuova._tr)
    cella(ra, 'Apertura della pagina', 0, 'Apertura della pagina; RECUPERA PRATICA')

    # ── 11. gli interventi
    it = tabella_con(d, 'Componente', 'Intervento')
    cella(it, 'Riepilogo della pratica (front-end e back-end delle nascite)', 1, 'Dopo la '
          'divisione, una linguetta per gemello con documenti e firmatari registrati sull’atto '
          'del gemello; SALVA FIRMATARI per linguetta; CONFERMA inibita finché mancano documenti '
          'obbligatori, come nel Riepilogo standard.')
    r = riga_di(it, 'Pagina «Gemelli del parto» (statocivile-web) e modali M1…M13')
    D.riscrivi_cella(r.cells[0], 'Pagina «Gemelli del parto» (statocivile-web) e modali M1…M3, '
                     'M8, M10…M13')
    D.riscrivi_cella(r.cells[1], 'Nuova: card con chip di stato, area di destra per le pagine '
                     'del gemello, comandi RECUPERA PRATICA, DEFINISCI IN SIPO e CANCELLA '
                     'PRATICA; raggiungibile anche dal dettaglio e dalla ricerca di un gemello.')
    nuova = D.clona_riga(it, ('Pagine del workflow standard (Anteprima · Validazione, Firme dei '
                              'dichiaranti, Attestazione di conformità, Firma dell’USC)',
                              'Si riusano dentro la pagina del parto: si aprono per il gemello '
                              'selezionato, al termine aggiornano le chip e aprono il passo '
                              'successivo nella stessa area; la Firma dell’USC non definisce '
                              'l’atto in SIPO.'))
    r._tr.addnext(nuova._tr)
    cella(it, '/performAttiPlurigemellari (statocivile-be)', 1, 'Avviata dalla conferma della '
          'divisione, prima del Riepilogo; dopo la divisione chiama il concentratore per numeri e '
          'prenotazione; dopo la prenotazione l’annullamento della divisione non si offre più.')
    cella(it, '/finalizzaAtto', 1, 'Richiamata da DEFINISCI IN SIPO per ciascun atto firmato e '
          'non ancora definito, uno alla volta; PDF da TXT_TESTO_ATTO invece che dal formulario; '
          'nel caso 2 dopo l’aggiornamento da ANSC (GE-16).')

    # ── 12. In sintesi, Riferimenti
    rifai_voce(d, para_che_inizia(d, 'Una sola pagina dopo la divisione.'),
               'Divisione, Riepilogo per gemello e una sola pagina.', 'La conferma di oggi '
               'divide la pratica, stacca i numeri comunali e prenota gli atti; il Riepilogo ha '
               'poi una linguetta per gemello con documenti e firmatari. Si apre infine la pagina '
               '«Gemelli del parto»: una testata con RECUPERA PRATICA, DEFINISCI IN SIPO e '
               'CANCELLA PRATICA, una card per gemello con chip di stato e, a destra, la pagina '
               'del workflow standard a cui il gemello selezionato è arrivato. I gemelli si '
               'lavorano in qualsiasi ordine e aprire la pagina è già riprendere un atto '
               'interrotto.')
    rifai_voce(d, para_che_inizia(d, 'Due conclusioni opposte.'), 'Due conclusioni opposte.',
               'Nel caso 1 la firma dell’ufficiale forma il gemello in ANSC e DEFINISCI IN SIPO '
               'definisce in SIPO gli atti firmati: i dati vanno da SIPO ad ANSC. Nel caso 2 '
               'l’atto si completa e si firma sulla web app con i dati e il testo preparati da '
               'SIPO; poi RECUPERA DA ANSC e AGGIORNA SIPO DA ANSC riportano in SIPO i campi '
               'obbligatori in ANSC: i dati vanno da ANSC a SIPO.')
    rif = D.trova_tabella(d, 'riferimento', 'natura')
    cella(rif, '[P1]', 1, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.5.pptx e '
          'DIMOSTRATORE_Pagina-Gemelli_SIPO-ANSC_v0.1.html — la pagina «Gemelli del parto»: per '
          'i gemelli in stato omogeneo card con chip di stato e pagine del gemello a destra; '
          'mockup e dimostratore su dati fittizi (il dimostratore è fermo alla proposta v0.4).')
    nuova = D.clona_riga(rif, ('[R5]', 'WORKFLOW_Interfacce-SIPO-ANSC (versione corrente) — le '
                               'pagine del workflow SIPO-ANSC dell’atto singolo: Riepilogo, '
                               'Anteprima · Validazione, Firme dei dichiaranti, Attestazione di '
                               'conformità, Firma dell’USC, Definisci.', 'Documento di progetto'))
    riga_di(rif, '[R4]')._tr.addnext(nuova._tr)

    # ── 13. punti aperti
    op = D.trova_tabella(d, 'tema', 'questione')
    agg = {
        'GE-21': ('Se la /finalizzaAtto fallisce in DEFINISCI IN SIPO, l’atto è formato in ANSC e '
                  'non definito in SIPO. Va verificato che la /finalizzaAtto si possa ripetere '
                  'senza effetti doppi (PDF, iscrizione ANPR), e stabilito se DEFINISCI IN SIPO '
                  'si fermi al primo errore o prosegua con gli altri atti.', 'Aperto'),
        'GE-22': ('La ripresa (RECUPERA PRATICA, o l’apertura della pagina dalla ricerca) può '
                  'farla un ufficiale diverso con la propria sessione OTP; la firma del '
                  'dichiarante, se manca, richiede di nuovo la sua presenza. Va deciso se un parto '
                  'possa restare aperto oltre la giornata, anche con atti firmati e non definiti '
                  'in SIPO.', 'Aperto'),
        'GE-27': ('Superato: la divisione avviene prima del Riepilogo, quindi documenti e '
                  'firmatari si registrano direttamente sull’atto di ciascun gemello.', 'Chiuso'),
    }
    for k, (q, s) in agg.items():
        r = riga_di(op, k)
        D.riscrivi_cella(r.cells[2], q)
        D.riscrivi_cella(r.cells[3], s)
    D.clona_riga(op, ('GE-32', 'Validazione al cambio di gemello', 'Come nel workflow standard la '
                      'validazione parte all’apertura di Anteprima · Validazione: selezionando '
                      'più volte un gemello in BOZZA si ripete R009. Va deciso se basti, o se la '
                      'pagina debba riusare l’ultimo esito finché i dati del gemello non cambiano '
                      '(per esempio confrontando TXT_EVENTO).', 'Aperto'))

    # ── 14. figure rinumerate, scopo, frontespizio, storia
    D.sostituisci(d, 'le transizioni fra le pagine e i cambi di stato.', 'le transizioni fra le '
                  'pagine e i cambi di stato. Per i gemelli in stato omogeneo il percorso riusa '
                  'le pagine del workflow SIPO-ANSC standard.', attese=1, fatti=fatti)
    n = 0
    for p in d.paragraphs:
        m = re.match(r'Figura \d+ – ', p.text)
        if m:
            n += 1
            D.testo_di(p, 'Figura %d – ' % n + p.text[m.end():])
    fatti.append('figure: %d' % n)
    fatti += D.frontespizio(d, '1.1', NOME, DATA)
    D.storia(d, DATA, '1.1', 'Scopo e perimetro · Riferimenti · In sintesi · La modalità di '
             'integrazione · Punti aperti',
             'Gemelli in stato omogeneo sul workflow SIPO-ANSC standard: divisione prima del '
             'Riepilogo, Riepilogo con una linguetta per gemello, pagina «Gemelli del parto» con '
             'card a chip di stato e a destra le pagine di validazione e firma; comandi RECUPERA '
             'PRATICA, DEFINISCI IN SIPO e CANCELLA PRATICA, eliminato il riepilogo dei numeri; '
             'transizioni e stati riscritti. GE-27 chiuso, GE-32. Il caso dei gemelli in stato '
             'eterogeneo resta da rivedere.')
    d.save(OUT)
    for f in fatti:
        print(' ·', f)
    print('salvato', OUT)


if __name__ == '__main__':
    main()
