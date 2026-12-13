# -*- coding: utf-8 -*-
"""Proposta della pagina dei gemelli, v0.8 (12/12/2026), dal file reale della v0.7.

Richiesta dell'utente: la slide 3 «Riepilogo per gemello» (a linguette) non è piaciuta. La
raccolta di documenti e firmatari per ciascun nato va integrata nella pagina reale di SIPO
«Riepilogo Atto - Dichiarazione Nascita Figli Gemelli» (quella che in sipotest chiede la conferma
della divisione), SOTTO i Dati Atto, dopo la divisione in N atti, e prima della pagina «Parto
plurimo». Forma proposta: un accordion, un pannello per nato.

Slide nuove: 2 (che cosa cambia), 3 (Riepilogo Atto prima della conferma), 4 (dopo la conferma,
con l'accordion), 5 (regole dell'accordion). Ritocco: slide del percorso.

    /Library/Developer/CommandLineTools/usr/bin/python3 proposta_gemellari_pagina_v0_8_pptx.py
"""
import os
import sys

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proposta_gemellari_pagina_pptx as P                           # noqa: E402
import proposta_gemellari_pagina_v0_4_pptx as P4                     # noqa: E402
from proposta_gemellari_pagina_pptx import (box, txt, titolo, pill, tabella, elenco,  # noqa
                                            ROSSO, INK, MUTED, GRIGIO, VERDE, VERDE_F,
                                            GIALLO, GIALLO_F, BIANCO, ROSSO_F)
from proposta_gemellari_pagina_v0_6_pptx import (nt, sbtn, fieldset, narrow,  # noqa: E402
                                                 SIPO, CORNICE, NARROW)

CARTELLA = os.path.dirname(P.OUT)
SRC = os.path.join(CARTELLA, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.7.pptx')
OUT = os.path.join(CARTELLA, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.8.pptx')

BLU_V = '1f4e9a'          # valori dei campi nelle pagine di SIPO
GRIGIO_BARRA = 'f3f3f3'
X0, W0 = 0.3, 9.25        # pagina di SIPO
NX, NW = 9.75, 3.3        # colonna delle note

NATI = [  # posizione, sesso, numero comunale, tipologia
    ('1', 'M', '13617', 'nato vivo'),
    ('2', 'F', '13618', 'nato vivo'),
    ('3', 'M', '13619', 'nato vivo')]
UC = '11111000'


# ───────────────────────────────────────────── primitive
def runs(sl, x, y, w, h, parti, pt=7, al=PP_ALIGN.LEFT, anc=MSO_ANCHOR.TOP):
    s = txt(sl, x, y, w, h, '', pt=pt, al=al, anc=anc)
    p = s.text_frame.paragraphs[0]
    for t, kw in parti:
        r = p.add_run()
        r.text = t
        r.font.size = Pt(kw.get('pt', pt))
        r.font.bold = kw.get('bold', False)
        r.font.italic = kw.get('it', False)
        r.font.name = NARROW
        r.font.color.rgb = P.rgb(kw.get('col', INK))
    return s


def coppie(sl, x, y, voci, pt=7):
    """Riga di coppie «Etichetta : valore» come nei fieldset di SIPO."""
    parti = []
    for i, (e, v) in enumerate(voci):
        if i:
            parti.append(('        ', {}))
        parti += [(e + ' : ', {}), (v, {'col': BLU_V})]
    runs(sl, x, y, W0 - 0.5, 0.18, parti, pt=pt)


def cornice(sl, y, h):
    """Pagina di SIPO: barra con menu, titolo della pagina, linea."""
    box(sl, X0, y, W0, h, fill=BIANCO, line=GRIGIO)
    box(sl, X0, y, W0, 0.42, fill=SIPO, line=None)
    txt(sl, X0 + 0.25, y + 0.03, 1.0, 0.22, 'ROMA', pt=13, col=BIANCO)
    runs(sl, X0 + 0.15, y + 0.25, 6.6, 0.15, [(
        'Home     Generali ▾     Municipi ▾     Dipartimento ▾     Stato Civile ▾     '
        'Elettorale ▾     Coec ▾     Mipper ▾     Statistica ▾     Utilità ▾',
        {'col': BIANCO, 'bold': True})], pt=5.5)
    narrow(box(sl, X0 + W0 - 2.05, y + 0.22, 0.5, 0.15, 'OTP ✕', fill=None, line='f2c14e',
               col='f2c14e', pt=5.5, bold=True, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE,
               marg=0))
    runs(sl, X0 + W0 - 1.45, y + 0.22, 1.35, 0.15, [('COGNOME NOME', {'col': 'f2c14e',
                                                                    'bold': True}),
                                                   ('       ESCI', {'col': 'f2c14e',
                                                                   'bold': True})], pt=5.5)
    nt(sl, X0 + 0.15, y + 0.5, 6, 0.2, 'Riepilogo Atto - Dichiarazione Nascita Figli Gemelli',
       pt=8)
    box(sl, X0 + 0.15, y + 0.72, W0 - 0.3, 0.01, fill=CORNICE, line=None)


def dati_atto(sl, y):
    fieldset(sl, X0 + 0.15, y, W0 - 0.3, 0.72, 'Dati Atto')
    coppie(sl, X0 + 0.3, y + 0.1, [('Tipologia Atto', 'Iscrizione da Pubblico Ufficiale - '
                                    'Iscrizione da Pubblico Ufficiale gemelli nati in costanza '
                                    'di matrimonio'), ('Scansionato', 'No')])
    coppie(sl, X0 + 0.3, y + 0.28, [('Data Atto', '12/12/2026'), ('Orario Atto', '15:41'),
                                    ('Occhio', 'Sinistro'), ('Stato Pratica', 'IN LAVORAZIONE')])
    coppie(sl, X0 + 0.3, y + 0.46, [('Numero Atto', '909369'), ('Parte', '1'), ('Serie', 'A'),
                                    ('Esponente', '18'), ('Anno', '2026')])


def avviso(sl, y, h, titolo_, testo, tipo='giallo'):
    col = {'giallo': 'd4a017', 'verde': '43a047', 'rosso': 'e53935'}[tipo]
    box(sl, X0 + 0.15, y, 0.05, h, fill=col, line=None)
    segno = {'giallo': '⚠', 'verde': '✓', 'rosso': 'ⓘ'}[tipo]
    nt(sl, X0 + 0.3, y + 0.04, 0.25, 0.25, segno, pt=12)
    nt(sl, X0 + 0.62, y + 0.04, 7, 0.22, titolo_, pt=9, bold=True)
    nt(sl, X0 + 0.62, y + 0.26, W0 - 1.0, h - 0.28, testo, pt=7)


def marca(sl, x, y, n):
    box(sl, x, y, 0.22, 0.22, str(n), fill=ROSSO, line=None, col=BIANCO, pt=8, bold=True,
        forma=MSO_SHAPE.OVAL, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE, marg=0)


def note(sl, y, voci, h=0.8):
    for i, (t, d) in enumerate(voci, 1):
        yy = y + (i - 1) * h
        marca(sl, NX, yy, i)
        txt(sl, NX + 0.3, yy - 0.02, NW - 0.3, h, [(t, {'bold': True, 'pt': 9}),
                                                    (d, {'pt': 8, 'col': MUTED})])


def stato(sl, x, y, w, t, tipo):
    col, fondo = {'ok': (VERDE, VERDE_F), 'manca': (GIALLO, GIALLO_F),
                  'off': (GRIGIO, 'f2f2f2')}[tipo]
    narrow(pill(sl, x, y, w, t, col, fondo, pt=6.5, h=0.2))


def intestazione_nato(sl, y, nato, aperto, docs, firm, chiuso_ok=False, attivo=True):
    pos, sesso, num, tip = nato
    xa, wa = X0 + 0.15, W0 - 0.3
    box(sl, xa, y, wa, 0.36, fill=BIANCO if aperto else GRIGIO_BARRA, line=CORNICE)
    if aperto:
        box(sl, xa, y, 0.05, 0.36, fill=SIPO, line=None)
    col = INK if attivo else GRIGIO
    nt(sl, xa + 0.12, y + 0.07, 0.2, 0.22, '▾' if aperto else '▸', pt=10, col=SIPO if attivo
       else GRIGIO)
    runs(sl, xa + 0.35, y + 0.09, 2.9, 0.2, [('GEMELLO ' + pos + ' · ' + sesso + ' · ',
                                             {'bold': True, 'col': col}),
                                            ('COGNOME NOME', {'bold': True, 'col': col})], pt=8)
    runs(sl, xa + 2.75, y + 0.09, 1.6, 0.2, [('n. comunale ', {'col': MUTED}),
                                             (num if attivo else '—',
                                              {'bold': True, 'col': SIPO if attivo else GRIGIO,
                                               'pt': 9})], pt=7)
    runs(sl, xa + 4.2, y + 0.1, 1.8, 0.2, [('UC ', {'col': MUTED}),
                                           (UC, {'bold': True, 'col': col}),
                                           (' · ' + tip, {'col': MUTED})], pt=7)
    if docs:
        stato(sl, xa + 5.95, y + 0.08, 1.25, docs[0], docs[1])
    if firm:
        stato(sl, xa + 7.28, y + 0.08, 1.35, firm[0], firm[1])


def corpo_nato(sl, y, h):
    """Corpo del pannello aperto: Documenti e Firmatari come nel Riepilogo standard."""
    xa, wa = X0 + 0.15, W0 - 0.3
    box(sl, xa, y, wa, h, fill=BIANCO, line=CORNICE)
    box(sl, xa, y, 0.05, h, fill=SIPO, line=None)
    fieldset(sl, xa + 0.2, y + 0.15, wa - 0.35, 0.92, 'Documenti')
    nt(sl, xa + 0.32, y + 0.24, 5, 0.16, 'La dimensione del file non può superare 10 MB.', pt=6,
       col=MUTED)
    for i, (doc, file_, obbl) in enumerate((
            ('Attestazione di nascita', 'attestazione_nascita_gemello1.pdf', True),
            ('Documento di identità del dichiarante', 'documento_dichiarante.pdf', False))):
        yy = y + 0.45 + i * 0.29
        nt(sl, xa + 0.32, yy, 2.6, 0.2, doc + (' *' if obbl else ''), pt=7)
        box(sl, xa + 3.0, yy - 0.01, 0.2, 0.2, '+', fill=SIPO, line=None, col=BIANCO, pt=8,
            bold=True, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE, forma=MSO_SHAPE.OVAL, marg=0)
        nt(sl, xa + 3.3, yy, 2.6, 0.2, file_, pt=7, col=SIPO)
        narrow(box(sl, xa + 6.0, yy - 0.01, 0.2, 0.2, '🗑', fill=BIANCO, line=SIPO, col=SIPO,
                   pt=6, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE, marg=0))
        nt(sl, xa + 6.3, yy, 1.6, 0.2, 'Caricato in SIPO', pt=7, col=MUTED)
    fieldset(sl, xa + 0.2, y + 1.22, wa - 0.35, h - 1.32, 'Firmatari')
    for i, (ruolo, nome, on) in enumerate((('Madre', 'COGNOME NOME', True),
                                          ('Padre', 'COGNOME NOME', False),
                                          ('Dichiarante', 'COGNOME NOME (il padre)', True))):
        yy = y + 1.33 + i * 0.2
        P4.spunta(sl, xa + 0.32, yy, ruolo, on, w=1.2)
        nt(sl, xa + 1.7, yy, 2.5, 0.18, nome, pt=7)
    sbtn(sl, xa + 5.0, y + 1.5, 1.25, 'SALVA FIRMATARI')
    nt(sl, xa + 6.35, y + 1.53, 2.2, 0.2, 'salva i firmatari di questo nato', pt=6, col=MUTED,
       it=True)


# ───────────────────────────────────────────── slide
def s_novita(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Che cosa cambia rispetto alla v0.7',
           'Documenti e firmatari dei nati si raccolgono nella pagina «Riepilogo Atto», sotto i '
           'Dati Atto, dopo la divisione')
    elenco(sl, 0.5, 1.4, 12.3, 5.6, [
        ('Niente più pagina a linguette.',
         'La slide «Riepilogo per gemello» della v0.7 non è più una pagina a sé: il suo '
         'contenuto entra nella pagina che SIPO già mostra per confermare la divisione, '
         '«Riepilogo Atto - Dichiarazione Nascita Figli Gemelli».'),
        ('Prima della conferma.',
         'La pagina mostra i Dati Atto, l’avviso «la pratica verrà divisa in N atti» e '
         'CONFERMA. Documenti e firmatari non si raccolgono ancora: appartengono all’atto di '
         'ciascun nato, che nasce con la divisione.'),
        ('Dopo la conferma: un accordion, un pannello per nato.',
         'Sotto i Dati Atto la sezione «Riepilogo per nato». L’intestazione di ogni pannello '
         'dice nato, numero comunale, UC e che cosa manca; aperto, il pannello contiene '
         'Documenti e Firmatari come nel Riepilogo standard.'),
        ('AVANTI porta a «Parto plurimo».',
         'Si abilita quando ogni nato ha i documenti obbligatori del suo UC e i firmatari '
         'salvati: è la regola della CONFERMA inibita del Riepilogo standard.'),
        ('Invariato.',
         'La pagina «Parto plurimo», le pagine di destra dei due casi, DEFINISCI IN SIPO e '
         'CANCELLA PRATICA. L’accordion vale per i gemelli in stato omogeneo ed eterogeneo.'),
    ], pt=13)
    return sl


def s_prima(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Riepilogo Atto · prima della conferma',
           'La pagina di oggi, riordinata: prima i Dati Atto, poi l’avviso e CONFERMA')
    y = 1.2
    cornice(sl, y, 6.1)
    dati_atto(sl, y + 0.95)
    marca(sl, X0 + W0 - 0.35, y + 0.95, 1)
    avviso(sl, y + 1.85, 0.62, 'Attenzione!', 'Se si conferma, la pratica verrà divisa in 3 atti '
           'diversi, ciascuno per ogni nato. Documenti e firmatari si indicano subito dopo, per '
           'ciascun nato.')
    marca(sl, X0 + W0 - 0.35, y + 1.85, 2)
    nt(sl, X0 + 0.15, y + 2.65, 4, 0.25, 'Riepilogo per nato', pt=10, bold=True)
    nt(sl, X0 + 0.15, y + 2.9, W0 - 0.3, 0.2, 'I nati del parto, dai dati della pratica. I '
       'pannelli si aprono dopo la conferma.', pt=7)
    for k, n in enumerate(NATI):
        intestazione_nato(sl, y + 3.15 + k * 0.42, n, False, None, None, attivo=False)
    marca(sl, X0 + W0 - 0.35, y + 3.15, 3)
    sbtn(sl, X0 + 0.15, y + 4.5, 1.0, 'CONFERMA')
    nt(sl, X0 + 1.25, y + 4.53, 6, 0.2, 'divide la pratica, stacca i numeri comunali e prenota '
       'gli atti in ANSC', pt=6.5, col=MUTED, it=True)
    marca(sl, X0 + 6.0, y + 4.52, 4)
    box(sl, X0 + 0.15, y + 4.95, W0 - 0.3, 0.01, fill=CORNICE, line=None)
    sbtn(sl, X0 + 0.15, y + 5.6, 0.8, 'INDIETRO')
    sbtn(sl, X0 + W0 - 0.95, y + 5.6, 0.8, 'AVANTI', attivo=False)
    marca(sl, X0 + W0 - 1.25, y + 5.62, 5)
    note(sl, 1.3, [
        ('Dati Atto in testa.', 'I dati della pratica come oggi. In sipotest oggi stanno in '
         'fondo: si spostano in testa, così la pagina ha lo stesso ordine prima e dopo la '
         'conferma.'),
        ('Avviso della divisione.', 'Il testo di oggi, con una frase su ciò che segue.'),
        ('Elenco dei nati, chiuso.', 'Le intestazioni dei pannelli, in grigio e non apribili. '
         'Il messaggio «Non è stato possibile leggere i nati del parto» deve comparire solo '
         'se la lettura fallisce.'),
        ('CONFERMA.', 'Divisione, numeri e prenotazione come nella v0.7; poi la pagina si '
         'ricarica nello stato della slide seguente.'),
        ('AVANTI inibito.', 'Si abilita dopo la conferma, quando i pannelli sono completi.'),
    ], h=1.05)
    return sl


def s_dopo(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Riepilogo Atto · dopo la conferma: un pannello per nato',
           'Sotto i Dati Atto, l’accordion «Riepilogo per nato» · gemello 1 aperto e completo, '
           'gemello 2 da completare, gemello 3 completo')
    y = 1.2
    cornice(sl, y, 6.15)
    avviso(sl, y + 0.8, 0.45, 'La pratica è stata divisa in 3 atti, uno per ogni nato',
           'Numeri comunali 13617 · 13618 · 13619 · atti prenotati in ANSC.', tipo='verde')
    marca(sl, X0 + W0 - 0.35, y + 0.8, 1)
    dati_atto(sl, y + 1.42)
    nt(sl, X0 + 0.15, y + 2.2, 4, 0.22, 'Riepilogo per nato', pt=10, bold=True)
    intestazione_nato(sl, y + 2.45, NATI[0], True, ('Documenti 2/2', 'ok'),
                      ('Firmatari salvati', 'ok'))
    marca(sl, X0 + W0 - 0.35, y + 2.2, 2)
    corpo_nato(sl, y + 2.81, 2.0)
    marca(sl, X0 + W0 - 0.35, y + 2.92, 3)
    intestazione_nato(sl, y + 4.87, NATI[1], False, ('Documenti 1/2', 'manca'),
                      ('Firmatari da salvare', 'manca'))
    intestazione_nato(sl, y + 5.27, NATI[2], False, ('Documenti 2/2', 'ok'),
                      ('Firmatari salvati', 'ok'))
    sbtn(sl, X0 + 0.15, y + 5.77, 0.8, 'INDIETRO')
    narrow(box(sl, X0 + 1.1, y + 5.72, W0 - 2.45, 0.36,
               'Per proseguire: Gemello 2 · manca «Attestazione di nascita»; firmatari da '
               'salvare.', fill=GIALLO_F, line=GIALLO, pt=7, anc=MSO_ANCHOR.MIDDLE, marg=0.08))
    sbtn(sl, X0 + W0 - 0.95, y + 5.77, 0.8, 'AVANTI', attivo=False)
    marca(sl, X0 + W0 - 1.28, y + 5.79, 4)
    note(sl, 1.3, [
        ('Esito della divisione.', 'Al posto dell’avviso «Attenzione!» e di CONFERMA, che non '
         'ricompaiono più.'),
        ('Intestazione del pannello.', 'Sempre visibile: nato, numero comunale, UC e tipologia, '
         'stato dei documenti obbligatori e dei firmatari. Un clic apre o chiude.'),
        ('Corpo del pannello.', 'Documenti e Firmatari del Riepilogo standard, sull’atto del '
         'gemello (il suo ID_ATTO): l’elenco dei documenti viene dal suo UC.'),
        ('AVANTI → «Parto plurimo».', 'Inibito finché un pannello è giallo; il riquadro dice '
         'che cosa manca e a quale nato.'),
    ], h=1.25)
    return sl


def s_regole(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Come si comporta l’accordion',
           'Un pannello per nato, nell’ordine di nascita (POS_GEMELLO)')
    txt(sl, 0.4, 1.25, 4.0, 0.3, 'Lo stato dell’intestazione', pt=12, bold=True, col=ROSSO)
    for i, (t, tipo, d) in enumerate((
            ('Documenti 2/2', 'ok', 'tutti i documenti obbligatori dell’UC caricati'),
            ('Documenti 1/2', 'manca', 'manca un documento obbligatorio'),
            ('Firmatari salvati', 'ok', 'firmatari indicati e salvati'),
            ('Firmatari da salvare', 'manca', 'nessun salvataggio, o modifiche non salvate'),
            ('Validato · sola lettura', 'off', 'l’atto del gemello è già validato in ANSC'))):
        yy = 1.7 + i * 0.38
        pill(sl, 0.4, yy, 1.6, t, *{'ok': (VERDE, VERDE_F), 'manca': (GIALLO, GIALLO_F),
                                    'off': (GRIGIO, 'f2f2f2')}[tipo], pt=8, h=0.26)
        txt(sl, 2.1, yy, 2.6, 0.3, d, pt=9, anc=MSO_ANCHOR.MIDDLE)
    txt(sl, 0.4, 3.75, 4.3, 3.0, [
        ('Perché dopo la divisione.', {'bold': True, 'pt': 10}),
        ('Documenti e firmatari si registrano sull’atto di ciascun nato, come per l’atto '
         'singolo, senza tabelle di appoggio: prima della conferma quegli atti non esistono.',
         {'pt': 9}),
        ('Perché un accordion.', {'bold': True, 'pt': 10}),
        ('Le intestazioni mostrano insieme lo stato di tutti i nati, cosa che le linguette '
         'nascondevano; il contenuto di un pannello è il componente del Riepilogo standard, '
         'riusato tale e quale.', {'pt': 9})])
    tabella(sl, 4.9, 1.25, 8.1, [
        ['Momento o azione', 'Comportamento'],
        ['Arrivo dopo CONFERMA', 'si apre il primo nato da completare; se sono tutti completi, '
         'tutti chiusi'],
        ['Clic su un’intestazione', 'apre quel pannello e chiude quello aperto: uno alla volta'],
        ['Cambio di pannello con firmatari non salvati', 'finestra «Modifiche non salvate»: '
         'SALVA, NON SALVARE, ANNULLA'],
        ['Caricamento o cancellazione di un documento', 'immediati, come nel Riepilogo '
         'standard; l’intestazione si aggiorna subito'],
        ['SALVA FIRMATARI', 'salva i firmatari del solo pannello aperto'],
        ['AVANTI', 'abilitato quando tutti i pannelli sono verdi; apre «Parto plurimo» sul '
         'primo gemello da validare'],
        ['Ritorno da «Parto plurimo» (INDIETRO)', 'si torna qui; i pannelli dei gemelli già '
         'validati sono in sola lettura'],
        ['Ripresa della pratica dalla ricerca', 'se nessun gemello è validato si apre questa '
         'pagina, altrimenti «Parto plurimo»'],
        ['Divisione non riuscita (numeri o prenotazione)', 'resta l’avviso con RECUPERA NUMERI '
         'E PRENOTAZIONE, come nella v0.7; i pannelli restano chiusi'],
    ], [3.2, 4.9], pt=9, h_riga=0.5)
    return sl


# ───────────────────────────────────────────── ritocchi alle slide conservate
def sostituisci_testo(sl, vecchio, nuovo):
    for sh in sl.shapes:
        if not sh.has_text_frame:
            continue
        for p in sh.text_frame.paragraphs:
            if vecchio in ''.join(r.text for r in p.runs):
                testo = ''.join(r.text for r in p.runs).replace(vecchio, nuovo)
                p.runs[0].text = testo
                for r in p.runs[1:]:
                    r.text = ''
                return
    raise SystemExit('testo non trovato: ' + vecchio)


def costruisci():
    prs = Presentation(SRC)
    if len(prs.slides) != 14:
        raise SystemExit('la v0.7 non ha 14 slide: controllare prima di procedere')
    vecchie = list(prs.slides._sldIdLst)
    sostituisci_testo(prs.slides[0], 'v0.7', 'v0.8')
    perc = prs.slides[12]
    sostituisci_testo(perc, 'Conferma della divisione · numeri e prenotazione',
                      'Riepilogo Atto · CONFERMA: divisione, numeri e prenotazione')
    sostituisci_testo(perc, 'Riepilogo per gemello · documenti e firmatari',
                      'Riepilogo Atto · un pannello per nato: documenti e firmatari')
    sostituisci_testo(perc, 'divisione prima del Riepilogo',
                      'divisione e raccolta per nato nella pagina Riepilogo Atto')
    sostituisci_testo(perc, 'Conferma della divisione · numeri e prenotazione (11999999)',
                      'Riepilogo Atto · CONFERMA (11999999) e un pannello per nato')
    for f in (s_novita, s_prima, s_dopo, s_regole):
        f(prs)
    nuove = list(prs.slides._sldIdLst)[14:]
    ids = prs.slides._sldIdLst
    for e in list(ids):
        ids.remove(e)
    # 1 titolo · 2 novità · 3-5 Riepilogo Atto · 6-11 caso omogeneo · 12-14 caso eterogeneo
    # · 15 percorso · 16 punti
    tieni = [vecchie[0]] + nuove + vecchie[3:]
    for e in tieni:
        ids.append(e)
    for e in (vecchie[1], vecchie[2]):
        prs.part.drop_rel(e.rId)
    prs.save(OUT)
    return OUT


if __name__ == '__main__':
    print(costruisci())
