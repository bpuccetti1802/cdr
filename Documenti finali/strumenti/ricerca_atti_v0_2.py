# -*- coding: utf-8 -*-
"""v0.2 di ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC, dal FILE REALE della v0.1 (03/12/2026).

Decisione dell'utente e dei colleghi: le ricerche sono DUE, con esiti diversi.
  1) pratiche ancora in lavorazione — le pagine di ricerca dei registri di oggi (Thymeleaf):
     la ripresa riporta al punto in cui il lavoro si è fermato, qualunque sia la fase; se si
     arriva su un atto già firmato lo si mostra solo con la ricerca ANSC e ogni azione di
     modifica è inibita;
  2) atti «firmati in ANSC» (pratiche chiuse, per esempio per le certificazioni) — gli atti si
     vedono solo con le funzioni ANSC; la ricerca sta nel menu iniziale di SIPO ed è realizzata
     con le tecnologie nuove (Angular), non con Thymeleaf.
La v0.1 trattava solo la prima senza dichiararlo.

Figure: diagramma_ricerche_ansc_pptx.py (due_modalita.pptx, logica_ricerca.pptx, PNG con
qlmanage), schermate_ricerca_atti_firmati.py (raf_*), schermate_ricerche_ansc.py (ric_*).

    /Library/Developer/CommandLineTools/usr/bin/python3 strumenti/ricerca_atti_v0_2.py
"""
import copy
import os
import re
import sys

import docx

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import docx_comune as D               # noqa: E402

BASE = os.path.dirname(QUI)
SRC = os.path.join(BASE, 'ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC_v0.1.docx')
OUT = os.path.join(BASE, 'ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC_v0.2.docx')
IMG = os.path.join(QUI, 'img', 'ricerche_ansc')
DATA = '03/12/2026'
FATTI = []


def sost(doc, vecchio, nuovo, attese=1):
    D.sostituisci(doc, vecchio, nuovo, attese=attese, fatti=FATTI)


def riga_dopo_riga(t, indice, valori):
    """Riga nuova (formattazione dell'ultima) spostata subito dopo la riga «indice»."""
    riga = D.clona_riga(t, valori)
    t.rows[indice]._tr.addnext(riga._tr)


def h(doc, livello, testo):
    return D.h(doc, livello, testo)._p


# ---------------------------------------------------------------- testata del documento
def testa(doc):
    sost(doc, 'Le pagine di ricerca degli atti di stato civile: identificativi ANSC e ANPR, '
              'standard di rappresentazione, logiche e interventi pagina per pagina',
         'Le due modalità di ricerca degli atti di stato civile — pratiche in lavorazione e '
         'atti firmati in ANSC: identificativi ANSC e ANPR, standard di rappresentazione, '
         'logiche e interventi')
    sost(doc, 'Il documento dice, punto per punto, che cosa fare perché le pagine di ricerca di '
              'stato civile di SIPO trovino e mostrino gli atti digitali, cioè gli atti che '
              'hanno un identificativo ANSC.',
         'Il documento dice, punto per punto, che cosa fare perché SIPO trovi e mostri gli atti '
         'digitali, cioè gli atti che hanno un identificativo ANSC. Le ricerche sono due, con '
         'esiti diversi: la ricerca delle pratiche in lavorazione, nelle pagine di ricerca dei '
         'registri di oggi, che riporta al punto in cui il lavoro si è fermato; e la ricerca '
         'degli atti firmati in ANSC, una pagina nuova raggiunta dal menu iniziale di SIPO, che '
         'mostra gli atti solo con le funzioni di ANSC (capitolo «Le due modalità di ricerca»).')
    sost(doc, 'Tre cose si aggiungono rispetto a [R1]:',
         'Per la prima modalità tre cose si aggiungono rispetto a [R1]:')
    ancora = next(p for p in doc.paragraphs
                  if p.text.startswith('Il codice è stato letto, non modificato'))._p
    D.para(doc, ancora,
           'La seconda modalità è nuova: una pagina realizzata con le tecnologie delle '
           'applicazioni nuove, non con Thymeleaf, che cerca e mostra gli atti chiusi '
           'interrogando ANSC (capitolo «La ricerca degli atti firmati in ANSC»).')


def riferimenti(doc):
    sost(doc, 'ANALISI_Integrazione-ANSC_v3.66 — ANSC_STATO_ATTO,',
         'ANALISI_Integrazione-ANSC_v3.67 — ANSC_STATO_ATTO, la ripresa di una redazione '
         'interrotta,')
    t = D.trova_tabella(doc, 'riferimento', 'natura')
    i6 = next(i for i, r in enumerate(t.rows) if r.cells[0].text.strip() == '[R6]')
    riga_dopo_riga(t, i6, (
        '[R8]', 'ANALISI_Identita-Profilazione-IAM_v0.13 — l’autenticazione delle applicazioni '
        'nuove sulla piattaforma comune; il vecchio ambiente lasciato com’è.',
        'Documento di progetto'))
    riga_dopo_riga(t, i6, (
        '[R7]', 'ANALISI_Front-End-Angular_v0.6 — il front-end Angular sulla libreria '
        'condivisa, i micro-frontend, la cornice delle pagine nuove.', 'Documento di progetto'))
    clone = D.clona_riga(t, (
        '[S3]', 'Menu iniziale di SIPO: pagina iniziale di AnagrafeWeb; voci di primo livello '
        'in common/commo-web/CommonWeb/src/main/resources/templates/fragments/header.html, voci '
        'interne da CONF_AREE_TEMATICHE e CONF_FUNZIONALITA.', 'Sorgente applicativo'))
    assert clone is not None


def glossario(doc):
    t = D.trova_tabella(doc, 'termine', 'significato')
    for v in (
        ('Modalità 1 — ricerca delle pratiche in lavorazione',
         'Le pagine di ricerca dei registri di oggi, adeguate agli identificativi ANSC: '
         'trovano le pratiche per lavorarle e le riprendono dal punto in cui il lavoro si è '
         'fermato.'),
        ('Modalità 2 — ricerca degli atti firmati in ANSC',
         'La pagina nuova del menu iniziale di SIPO, realizzata con le tecnologie nuove: '
         'trova gli atti chiusi e li mostra solo con le funzioni di ANSC, in sola lettura.'),
        ('Visualizzazione ANSC',
         'La pagina della modalità 2 che mostra un atto letto da ANSC; la si apre anche dalle '
         'pagine della modalità 1 con VISUALIZZA IN ANSC.')):
        D.clona_riga(t, v)


def decisioni(doc):
    t = D.trova_tabella(doc, 'tema', 'decisione', 'conseguenza')
    for v in (
        ('Due modalità di ricerca', 'Pratiche in lavorazione (modalità 1) e atti firmati in '
         'ANSC (modalità 2), con esiti diversi.', 'Le pagine dei registri sono la modalità 1; '
         'la modalità 2 è una pagina nuova (capitolo «Le due modalità di ricerca»).'),
        ('Esito della modalità 1', 'La ripresa riporta al punto in cui il lavoro si è '
         'fermato, qualunque sia la fase.', 'RIPRENDI LAVORAZIONE apre la pagina registrata, '
         'dopo il riallineamento con ANSC se l’atto ha l’identificativo (S-18).'),
        ('Atto firmato raggiunto dalla modalità 1', 'Si mostra solo con la ricerca ANSC; ogni '
         'azione di modifica è inibita.', 'VISUALIZZA IN ANSC al posto del dettaglio; tutti i '
         'pulsanti che modificano sono disabilitati (S-17).'),
        ('Modalità 2', 'Nel menu iniziale di SIPO, con le tecnologie nuove (Angular), non con '
         'Thymeleaf; gli atti si vedono solo con le funzioni di ANSC.', 'Nessuna lettura delle '
         'tabelle delle pratiche per mostrare l’atto; capitolo «La ricerca degli atti firmati in '
         'ANSC».')):
        D.clona_riga(t, v)


# ---------------------------------------------------------------- il capitolo delle due modalità
def capitolo_modalita(doc):
    ancora = h(doc, 1, 'Le pagine di ricerca di SIPO oggi')
    modello = D.trova_tabella(doc, 'tema', 'decisione', 'conseguenza')
    D.para(doc, ancora, 'Le due modalità di ricerca', stile='Heading 1')
    D.para(doc, ancora,
           'Un atto si cerca per due ragioni diverse: per lavorarlo, finché non è firmato, o per '
           'consultarlo quando è chiuso. Le due ricerche hanno esiti diversi e stanno in posti '
           'diversi.')
    D.tabella(doc, ancora, [
        ('Aspetto', 'Modalità 1 — pratiche in lavorazione', 'Modalità 2 — atti firmati in ANSC'),
        ('A che cosa serve', 'Trovare una pratica per lavorarla o riprenderla.',
         'Trovare un atto chiuso per consultarlo: certificazione, verifiche, risposte al '
         'cittadino.'),
        ('Dove sta', 'Le pagine di ricerca dei registri di oggi (P1-P15), adeguate.',
         'Una pagina nuova, raggiunta dal menu iniziale di SIPO.'),
        ('Tecnologia', 'Thymeleaf, come oggi.', 'Le tecnologie nuove: Angular sulla libreria '
         'condivisa [R7]; non Thymeleaf.'),
        ('Dove si cerca', 'Nelle tabelle di SIPO; in ANSC solo dopo una ricerca vuota per '
         'identificativo.', 'Solo in ANSC, con R005 tramite il concentratore.'),
        ('Esito per la pratica in lavorazione', 'Ripresa dal punto in cui il lavoro si è '
         'fermato, qualunque sia la fase.', 'Non mostrata: si lavora nella modalità 1.'),
        ('Esito per l’atto firmato', 'Solo visualizzazione con le funzioni di ANSC; ogni azione '
         'di modifica inibita.', 'Visualizzazione con le funzioni di ANSC, in sola lettura.'),
        ('Atto tradizionale (cartaceo)', 'Come oggi.', 'Non si applica: non è in ANSC.'),
        ('Codice OTP', 'Per la consultazione di ANSC e per il riallineamento alla ripresa.',
         'Sempre: ogni ricerca e ogni visualizzazione chiamano ANSC.'),
    ], modello, larghezze=[1.5, 2.5, 2.5])
    D.immagine(doc, ancora, os.path.join(IMG, 'due_modalita.pptx.png'), 6.3,
               'Figura 1 — Le due modalità di ricerca (il diagramma è in PowerPoint, '
               'modificabile: img/ricerche_ansc/due_modalita.pptx).')
    D.para(doc, ancora, 'Come si incontrano', stile='Heading 2')
    D.voce(doc, ancora, 'Lo stesso atto, due ingressi. ',
           'Un atto firmato si può raggiungere da entrambe: dalla modalità 2, perché è chiuso; '
           'dalla modalità 1, perché è stato cercato fra le pratiche del registro. In questo '
           'caso la pagina del registro non apre il proprio dettaglio ma la visualizzazione '
           'della modalità 2 (VISUALIZZA IN ANSC): la visualizzazione di un atto firmato è una '
           'sola e non si duplica in Thymeleaf.')
    D.voce(doc, ancora, 'Nessuna modifica su un atto firmato. ',
           'In nessuna delle due modalità un atto firmato si modifica. Le correzioni di un atto '
           'firmato (annullamento, annotazioni rettificative, i due percorsi di [R1]) non '
           'partono dalle pagine di ricerca (RA-14).')
    D.voce(doc, ancora, 'Quale capitolo per quale modalità. ',
           'I capitoli «Le pagine di ricerca di SIPO oggi», «Lo standard di rappresentazione», '
           '«Le logiche applicative», «Gli interventi pagina per pagina» e «Gli interventi '
           'comuni» riguardano la modalità 1; il capitolo «La ricerca degli atti firmati in '
           'ANSC» la modalità 2. Il capitolo «Gli identificativi e dove stanno» vale per '
           'entrambe.')


# ---------------------------------------------------------------- modalità 1
def modalita_1(doc):
    sost(doc, 'Le pagine con le linguette «Estremi anagrafici» o «Estremi pratica» sono 22,',
         'Sono le pagine della modalità 1. Le pagine con le linguette «Estremi anagrafici» o '
         '«Estremi pratica» sono 22,')
    sost(doc, 'Lo standard vale per tutte le pagine di classe «Atti»;',
         'Lo standard è quello della modalità 1 e vale per tutte le pagine di classe «Atti»;')
    sost(doc, 'I pulsanti sotto l’elenco seguono lo stato ANSC dell’atto selezionato, secondo '
              'le regole di [R1]:',
         'I pulsanti sotto l’elenco seguono lo stato ANSC dell’atto selezionato, secondo le '
         'regole di [R1] e le due regole della modalità 1: la pratica in lavorazione si '
         'riprende dal punto in cui il lavoro si è fermato, qualunque sia la fase; l’atto '
         'firmato si mostra solo con le funzioni di ANSC e ogni azione di modifica è inibita.')

    t = D.trova_tabella(doc, 'stato ansc (ansc_11)', 'riprendi lavorazione')
    D.riscrivi_cella(t.rows[0].cells[4], 'Dettaglio pratica / visualizzazione')
    nuove = {
        1: ('nessun identificativo, pratica del nuovo percorso (anche in attesa della web app)',
            None, None, 'dal punto in cui il lavoro si è fermato (S-18)', None),
        2: (None, None, None, 'dal punto in cui il lavoro si è fermato, dopo il riallineamento '
            'con R005 (S-18)', 'binario dell’atto digitale: riquadro «Dati ANSC», '
            'modificabile come oggi'),
        3: (None, None, 'disabilitato', 'disabilitato', 'VISUALIZZA IN ANSC: visualizzazione '
            'della modalità 2, sola lettura; ogni altra azione di modifica disabilitata (S-17)'),
        4: (None, None, None, None, 'VISUALIZZA IN ANSC, sola lettura (S-17)'),
        5: (None, None, None, None, 'VISUALIZZA IN ANSC, sola lettura (S-17)'),
    }
    for i, valori in nuove.items():
        for j, v in enumerate(valori):
            if v is not None:
                D.riscrivi_cella(t.rows[i].cells[j], v)
    FATTI.append('tabella dei pulsanti riscritta su 5 righe')

    ancora = h(doc, 2, 'Il dettaglio')
    D.voce(doc, ancora, 'S-17 Atto firmato o chiuso: nessuna azione di modifica. ',
           'Per gli stati 5, 3, 9, 10, 6, 7 e 8 sono disabilitati tutti i pulsanti che '
           'modificano la pratica o l’atto, non solo Cancella pratica e Riprendi lavorazione: '
           'FINALIZZA ATTO, RETTIFICA ATTO, ANNULLA SOSPENSIONE e ogni salvataggio raggiungibile '
           'dalla pagina. Resta VISUALIZZA IN ANSC. Il back-end del registro rifiuta comunque '
           'un’operazione di modifica su un atto in quegli stati, letto da ANSC_STATO_ATTO: il '
           'front-end non è l’unica difesa.')
    D.voce(doc, ancora, 'S-18 La ripresa. ',
           'RIPRENDI LAVORAZIONE porta sempre alla pagina in cui il lavoro si è fermato, '
           'qualunque sia la fase: per le pagine del percorso ANSC è '
           'ANSC_STATO_ATTO.COD_PAGINA_RIPRESA, per le pagine che precedono il dettaglio fa fede '
           'il segnalibro dell’atto di SIPO, come stabilisce [R2]. Se l’atto ha l’identificativo '
           'ANSC, prima di riaprire se ne rilegge lo stato con R005 (leggiEventoAnsc), perché '
           'nel frattempo può essere stato firmato o cancellato fuori da SIPO: lo stato letto '
           'prevale su quello registrato. Se risulta firmato o chiuso la ripresa non si apre e '
           'si passa a VISUALIZZA IN ANSC. Senza un OTP valido si chiede il codice con la '
           'finestra di [R4] (RA-15).')

    sost(doc, 'Il dettaglio della pratica segue il doppio binario di [R1]: per l’atto digitale '
              'un riquadro «Dati ANSC» con identificativo, stato, caso d’uso, data di '
              'validazione e numero comunale ANSC, sopra i dati di oggi. Il riquadro si legge da '
              'ANSC_STATO_ATTO; nessuna chiamata ad ANSC all’apertura.',
         'Il dettaglio della pratica segue il doppio binario di [R1], distinto per stato. Per '
         'l’atto digitale ancora in lavorazione, un riquadro «Dati ANSC» con identificativo, '
         'stato, caso d’uso, data di validazione e numero comunale ANSC, sopra i dati di oggi; '
         'il riquadro si legge da ANSC_STATO_ATTO, nessuna chiamata ad ANSC all’apertura. Per '
         'l’atto firmato o chiuso il dettaglio di SIPO non si apre: VISUALIZZA IN ANSC apre la '
         'visualizzazione della modalità 2 con l’identificativo dell’atto, in una nuova scheda '
         'del browser (capitolo «La ricerca degli atti firmati in ANSC»). Nessuna pagina '
         'Thymeleaf ripete quella visualizzazione.')

    sost(doc, 'Il principio: l’identificativo nuovo non apre una ricerca parallela.',
         'Il principio della modalità 1: l’identificativo nuovo non apre una ricerca parallela.')
    D.sostituisci_immagine(doc, 'Figura 4 —', os.path.join(IMG, 'logica_ricerca.pptx.png'))
    sost(doc, 'La logica della ricerca con gli identificativi ANSC (il diagramma',
         'La logica della ricerca con gli identificativi ANSC nella modalità 1 (il diagramma')
    D.sostituisci_immagine(doc, 'Figura 3 —', os.path.join(IMG, 'ric_risultati.png'))
    D.sostituisci_immagine(doc, 'Figura 5 —', os.path.join(IMG, 'ric_ansc.png'))
    sost(doc, 'atto già in ANSC_STATO_ATTO → si apre la pratica;',
         'atto già in ANSC_STATO_ATTO → si riprende la pratica se è in lavorazione, si apre la '
         'visualizzazione della modalità 2 se è firmato;')

    t = D.trova_tabella(doc, 'operazione', 'dove', 'che cosa fa')
    i = next(k for k, r in enumerate(t.rows) if r.cells[0].text.strip() == 'cercaEventiAnsc')
    riga_dopo_riga(t, i, (
        'leggiEventoAnsc', 'Concentratore all-ansc-sipo [R3]', 'R005 /consultazione/ansc/evento '
        '(idAnsc): il modello evento dell’atto', 'Per la visualizzazione della modalità 2 e '
        'per il riallineamento alla ripresa (S-18); non accessibile con il solo permesso '
        'SCCPA.'))
    sost(doc, '(tabella dei pulsanti, S-15, S-16)', '(tabella dei pulsanti, S-15…S-18)',
         attese=5)

    t = D.trova_tabella(doc, '#', 'intervento', 'dettaglio')
    D.clona_riga(t, ('C9', 'Visualizza in ANSC', 'Il pulsante VISUALIZZA IN ANSC e la regola '
                     'S-17 nelle pagine dei registri, con il controllo nel back-end; apre la '
                     'visualizzazione della modalità 2 con l’identificativo dell’atto.'))
    D.clona_riga(t, ('C10', 'Ripresa', 'La regola S-18 in un punto comune: rilettura dello '
                     'stato con R005, apertura della pagina registrata o passaggio alla '
                     'visualizzazione.'))


# ---------------------------------------------------------------- modalità 2
def capitolo_modalita_2(doc):
    ancora = h(doc, 1, 'Difetti incontrati nella ricognizione')
    modello = D.trova_tabella(doc, '#', 'intervento', 'dettaglio')
    P = lambda t: D.para(doc, ancora, t)                          # noqa: E731
    V = lambda a, b: D.voce(doc, ancora, a, b)                    # noqa: E731

    D.para(doc, ancora, 'La ricerca degli atti firmati in ANSC', stile='Heading 1')
    P('È la modalità 2: serve a chi deve consultare un atto chiuso — per rilasciarne un '
      'certificato, per una verifica, per rispondere a un cittadino — non a chi deve lavorarlo. '
      'Gli atti si vedono solo con le funzioni di ANSC: la pagina non legge le tabelle delle '
      'pratiche di SIPO per mostrare l’atto, e le usa solo per dire se l’atto vi è presente.')

    D.para(doc, ancora, 'Dove sta e con che cosa si realizza', stile='Heading 2')
    V('L’ingresso. ',
      'Dal menu iniziale di SIPO, la pagina iniziale di AnagrafeWeb. Le voci di primo livello '
      'della barra sono scritte nel frammento header.html di common/commo-web, quelle interne '
      'vengono da CONF_AREE_TEMATICHE e CONF_FUNZIONALITA [S3]. La proposta è una voce «Atti '
      'firmati in ANSC» nel menu «Stato Civile»; la collocazione va confermata (RA-16).')
    V('La tecnologia. ',
      'Non Thymeleaf. È una pagina Angular sulla libreria condivisa, come le altre pagine '
      'nuove [R7], nella cornice di Roma Capitale. La voce del menu di SIPO apre l’applicazione '
      'nuova; la pagina non ha una controparte nei front-end dei registri.')
    V('L’accesso. ',
      'Le applicazioni nuove si autenticano con la piattaforma descritta in [R8], mentre il '
      'vecchio ambiente resta com’è. Il passaggio dal menu di SIPO alla pagina nuova non deve '
      'chiedere un secondo accesso e deve portare con sé le abilitazioni dell’operatore: come, '
      'è RA-17.')
    V('Il back-end. ',
      'Nessun servizio nuovo: il concentratore all-ansc-sipo, con cercaEventiAnsc per la '
      'ricerca e leggiEventoAnsc per la visualizzazione [R3]. Il concentratore, che conosce '
      'ANSC_STATO_ATTO, aggiunge alla risposta se l’atto è presente in SIPO.')

    D.para(doc, ancora, 'La ricerca', stile='Heading 2')
    D.immagine(doc, ancora, os.path.join(IMG, 'raf_ricerca.png'), 6.3,
               'Figura 7 — La ricerca degli atti firmati in ANSC (ipotesi di schermata, dati di '
               'fantasia).')
    V('M2-1 Per atto. ',
      'Identificativo ANSC, numero comunale, tipo evento (ANSC_01), intervallo di date di '
      'formazione, comune di registrazione: sono i criteri della consultazione sintetica degli '
      'eventi, CriteriRicercaEventoSintetico [A1].')
    V('M2-2 Per soggetto. ',
      'Tipo di identificativo e valore (identificativo ANSC del soggetto, scheda ANPR, '
      'identificativo unico nazionale), oppure codice fiscale, oppure cognome, nome, sesso e '
      'data di nascita: sono i criteri della consultazione sintetica dei soggetti, '
      'CriteriRicercaSoggetto [A1]. La consultazione per soggetto chiede il permesso SCCPA '
      '(RA-11).')
    V('M2-3 Lo stato. ',
      'R005 non filtra per stato: il filtro lo applica SIPO sulla risposta. Per difetto la '
      'pagina mostra solo gli atti in stato 5 FIRMATO DA USC; un filtro permette di vedere '
      'anche gli annullati e gli inefficaci (3, 10). Gli atti in lavorazione non si mostrano: '
      'si cercano nella modalità 1.')
    V('M2-4 L’ambito. ',
      'Il comune di registrazione è Roma per difetto. La consultazione di ANSC è nazionale: se '
      'l’operatore possa vedere gli atti di altri comuni è RA-12.')
    V('M2-5 L’elenco. ',
      'Identificativo ANSC, numero comunale, data di formazione, caso d’uso, intestatario, '
      'comune, stato ANSC e la colonna «In SIPO», che è informativa: non apre la pratica di '
      'SIPO. L’unica azione di riga è la visualizzazione.')
    V('M2-6 L’OTP. ',
      'Ogni ricerca chiama ANSC e chiede il codice della sessione; lo stato del codice e il '
      'pulsante per richiederlo stanno nella testata, come in [R4].')

    D.para(doc, ancora, 'La visualizzazione dell’atto', stile='Heading 2')
    D.immagine(doc, ancora, os.path.join(IMG, 'raf_dettaglio.png'), 6.3,
               'Figura 8 — La visualizzazione di un atto firmato, in sola lettura (ipotesi di '
               'schermata, dati di fantasia).')
    V('M2-7 La lettura. ',
      'All’apertura leggiEventoAnsc chiama R005 /consultazione/ansc/evento con '
      'l’identificativo: torna il modello evento completo. Nessun dato viene dalle tabelle '
      'della pratica di SIPO.')
    V('M2-8 Il contenuto. ',
      'La testata dell’atto (identificativo, numero comunale, anno, caso d’uso, stato, data di '
      'formazione, comune, decorrenza, secretazione) e, in schede, i dati dell’atto per sezioni '
      'del modello evento, gli intestatari, le annotazioni, il documento.')
    V('M2-9 Il documento. ',
      'Quale funzione di ANSC restituisca il documento di un atto firmato senza consumare una '
      'firma non è dichiarato: l’anteprima R010 vuole il modello evento intero, che si ha da '
      'R005, ma l’anteprima senza filigrana è prevista per l’atto confermato; il certificato '
      'di copia integrale (R002) chiede la firma dell’ufficiale [R3]. [DA VERIFICARE: il '
      'servizio da usare per il documento di un atto firmato] (RA-18).')
    V('M2-10 Sola lettura. ',
      'Nessun campo modificabile, nessun pulsante di modifica. Le azioni sono due: tornare '
      'alla ricerca e, per chi ne ha l’abilitazione, passare al rilascio del certificato '
      '[R3].')
    V('M2-11 L’ingresso dalla modalità 1. ',
      'VISUALIZZA IN ANSC apre questa pagina direttamente sull’atto, con l’identificativo '
      'nell’indirizzo, senza passare dalla ricerca.')

    D.para(doc, ancora, 'Il rapporto con la pagina «Certificati ANSC»', stile='Heading 2')
    P('[R3] prevede nel menu Municipi, area «Certificati», la voce «Certificati ANSC», con la '
      'ricerca dell’atto in ANSC e il rilascio del certificato. È la stessa ricerca: si realizza '
      'una volta, in questa pagina, e la certificazione ne diventa un uso (RILASCIA '
      'CERTIFICATO). Se la voce dei certificati resti un ingresso a sé, aperto sulla stessa '
      'pagina, o confluisca nella voce del menu iniziale è RA-16.')

    D.para(doc, ancora, 'Gli interventi', stile='Heading 2')
    D.tabella(doc, ancora, [
        ('#', 'Intervento', 'Dettaglio'),
        ('M1', 'Voce di menu', 'Una riga in CONF_FUNZIONALITA per la voce del menu «Stato '
         'Civile», o una voce in header.html se di primo livello; collegamento all’applicazione '
         'nuova.'),
        ('M2', 'Applicazione Angular', 'Ricerca, elenco e visualizzazione con i componenti della '
         'libreria condivisa [R7]; ingresso diretto con l’identificativo dell’atto.'),
        ('M3', 'Accesso', 'Passaggio dell’identità e delle abilitazioni dal menu di SIPO alla '
         'pagina nuova (RA-17).'),
        ('M4', 'Concentratore', 'cercaEventiAnsc con i criteri dell’atto e del soggetto, '
         'leggiEventoAnsc, presenza in SIPO; nel contratto ansc-v1.yaml (RA-06).'),
        ('M5', 'Pagine dei registri', 'VISUALIZZA IN ANSC al posto del dettaglio per gli atti '
         'firmati o chiusi (S-17, intervento comune C9).'),
        ('M6', 'Prove', 'Atto firmato di Roma presente e non presente in SIPO; atto di un altro '
         'comune; ricerca per soggetto; ricerca senza OTP; ingresso dalla modalità 1; atto '
         'annullato con il filtro dello stato.'),
    ], modello, larghezze=[0.5, 1.5, 4.5])


# ---------------------------------------------------------------- figure, punti aperti, ordine
def figure(doc):
    """Le figure 1…5 della v0.1 diventano 2…6: la figura nuova delle due modalità è la 1."""
    n = 0
    for p in doc.paragraphs:
        m = re.match(r'Figura (\d) — ', p.text)
        if m and 'Le due modalità di ricerca' not in p.text and int(m.group(1)) <= 5:
            D.testo_di(p, p.text.replace('Figura %s — ' % m.group(1),
                                         'Figura %d — ' % (int(m.group(1)) + 1), 1))
            n += 1
    if n != 5:
        raise SystemExit('didascalie rinumerate: %d invece di 5' % n)
    FATTI.append('didascalie rinumerate: 5')


def punti_aperti(doc):
    t = D.trova_tabella(doc, '#', 'punto aperto', 'con chi')
    for v in (
        ('RA-14', 'Da dove partono le correzioni di un atto firmato (annullamento, annotazioni '
         'rettificative, i due percorsi di [R1]), ora che nessuna delle due modalità di ricerca '
         'ammette modifiche su un atto firmato: da una pagina dedicata, dalla visualizzazione '
         'della modalità 2 con un ingresso a parte, o solo dalla web app.', 'Comune'),
        ('RA-15', 'La rilettura con R005 alla ripresa chiede l’OTP: se manca, chiedere il codice '
         'prima di riprendere oppure riprendere sullo stato registrato e riallineare alla prima '
         'chiamata ad ANSC.', 'Comune'),
        ('RA-16', 'Collocazione della ricerca degli atti firmati nel menu iniziale (menu «Stato '
         'Civile» o voce di primo livello) e rapporto con la voce «Certificati ANSC» del menu '
         'Municipi di [R3].', 'Comune'),
        ('RA-17', 'Accesso alla pagina Angular dal menu di SIPO: come l’operatore, autenticato '
         'nel vecchio ambiente, arriva alla pagina nuova senza un secondo accesso e con le '
         'proprie abilitazioni ([R7], [R8]); quale micro-frontend la ospita.', 'Progettazione'),
        ('RA-18', 'Il documento di un atto firmato: quale servizio di ANSC lo restituisca senza '
         'consumare una firma (l’anteprima R010 senza filigrana è prevista per l’atto '
         'confermato; il certificato di copia integrale R002 chiede la firma).', 'Sogei')):
        D.clona_riga(t, v)
    sost(doc, 'Primo — la base. Indici, risolutore, lettura dello stato ANSC e colonna «Stato '
              'ANSC» nell’elenco di nascite e decessi; regole dei pulsanti.',
         'Primo — la base. Indici, risolutore, lettura dello stato ANSC e colonna «Stato ANSC» '
         'nell’elenco di nascite e decessi; regole dei pulsanti, compresa l’inibizione delle '
         'modifiche sugli atti firmati (S-17), e ripresa dal punto salvato (S-18).')
    ancora = h(doc, 1, 'Ordine di realizzazione')
    ultimo = None
    for p in doc.paragraphs:
        if p.text.startswith('Quarto — la consultazione di ANSC.'):
            ultimo = p
    nuovo = copy.deepcopy(ultimo._p)
    ultimo._p.addnext(nuovo)
    from docx.text.paragraph import Paragraph
    D.testo_di(Paragraph(nuovo, ultimo._parent),
               'Quinto — la modalità 2. La pagina degli atti firmati in ANSC nel menu iniziale e '
               'il pulsante VISUALIZZA IN ANSC nelle pagine dei registri; fino ad allora un atto '
               'firmato trovato nella modalità 1 si consulta sulla web app di ANSC.')
    assert ancora is not None


def main():
    doc = docx.Document(SRC)
    testa(doc)
    riferimenti(doc)
    glossario(doc)
    decisioni(doc)
    modalita_1(doc)          # prima di rinumerare: usa le didascalie della v0.1
    figure(doc)
    capitolo_modalita(doc)
    capitolo_modalita_2(doc)
    punti_aperti(doc)
    for f in D.frontespizio(doc, '0.2', 'ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC_v0.2', DATA) or []:
        print('  ', f)
    D.storia(doc, DATA, '0.2',
             'Scopo · Riferimenti · Glossario · Il punto di partenza · Le due modalità di '
             'ricerca (nuovo) · Lo standard di rappresentazione · Le logiche applicative · Gli '
             'interventi · La ricerca degli atti firmati in ANSC (nuovo) · Punti aperti · Ordine '
             'di realizzazione',
             'Due modalità di ricerca con esiti diversi. La modalità 1 (le pagine dei registri, '
             'già trattate nella v0.1) cerca le pratiche in lavorazione e le riprende dal punto '
             'in cui il lavoro si è fermato; un atto firmato vi si mostra solo con le funzioni '
             'di ANSC e ogni azione di modifica è inibita (S-17, S-18, tabella dei pulsanti). '
             'La modalità 2 è una pagina nuova del menu iniziale di SIPO, in Angular, che cerca '
             'e mostra gli atti firmati solo con le funzioni di ANSC. Figure delle due '
             'modalità e della pagina nuova; punti aperti RA-14…RA-18.')
    doc.save(OUT)
    for f in FATTI:
        print('  ', f)
    print('salvato', OUT, D.riepilogo(OUT))


if __name__ == '__main__':
    main()
