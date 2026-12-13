# -*- coding: utf-8 -*-
"""Proposta della pagina dei gemelli, v0.10 (13/12/2026), dal file reale della v0.9.

Richiesta dell'utente: anticipare una fase ed evitare il Riepilogo Atto ad accordion della v0.9.
  1. finito l'inserimento dei dati (pagina «Dichiarazione Nascita Figli Gemelli»), AVANTI chiede
     di confermare la divisione degli atti;
  2. confermata la divisione si atterra sulla pagina «Parto plurimo» (slide 6 della v0.9), per
     convenzione sul primo gemello;
  3. il Riepilogo (firmatari e documenti) si fa nella parte destra di «Parto plurimo», per il
     singolo gemello; andando avanti il workflow prosegue come al solito (Anteprima Atto…).

Conseguenze: le slide 3-5 della v0.9 (Riepilogo Atto ad accordion) escono; le card del caso
omogeneo hanno una chip in più, «Riepilogo», e le slide delle pagine di destra si rigenerano con
le funzioni della v0.6; le slide del caso eterogeneo restano come sono.

    /Library/Developer/CommandLineTools/usr/bin/python3 proposta_gemellari_pagina_v0_10_pptx.py
"""
import os
import sys

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proposta_gemellari_pagina_pptx as P                           # noqa: E402
import proposta_gemellari_pagina_v0_4_pptx as P4                     # noqa: E402
import proposta_gemellari_pagina_v0_5_pptx as P5                     # noqa: E402
import proposta_gemellari_pagina_v0_6_pptx as P6                     # noqa: E402
import proposta_gemellari_pagina_v0_8_pptx as P8                     # noqa: E402
import proposta_gemellari_pagina_v0_9_pptx as P9                     # noqa: E402
from proposta_gemellari_pagina_pptx import (box, txt, freccia, titolo, tabella, elenco,  # noqa
                                            ROSSO, ROSSO_F, INK, MUTED, GRIGIO, GRIGIO_F,
                                            VERDE, VERDE_F, BLU, BLU_F, GIALLO, GIALLO_F,
                                            BIANCO)
from proposta_gemellari_pagina_v0_6_pptx import (nt, sbtn, fieldset, narrow, input_,  # noqa
                                                 SIPO, CORNICE, RX, RY, RW, RH, UC, UC_DESC)

CARTELLA = os.path.dirname(P.OUT)
SRC = os.path.join(CARTELLA, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.9.pptx')
OUT = os.path.join(CARTELLA, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.10.pptx')

# ───────────────────────────────────────────── la chip «Riepilogo» davanti alle altre
P5.CHIP = ['Riepilogo'] + [c for c in P5.CHIP if c != 'Riepilogo']
_colonna = P5.colonna


def _colonna6(sl, stati, sel, note=(None, None, None)):
    """Le slide della v0.6 passano cinque stati: il Riepilogo, che precede, è concluso."""
    stati = [s if len(s) == 6 else ('fatto',) + tuple(s) for s in stati]
    return _colonna(sl, stati, sel, note)


P5.colonna = _colonna6


# ───────────────────────────────────────────── slide nuove
def s_novita(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Che cosa cambia rispetto alla v0.9',
           'Si arriva su «Parto plurimo» subito dopo l’inserimento dei dati; il Riepilogo è il '
           'primo passo di ciascun gemello')
    elenco(sl, 0.5, 1.4, 12.3, 5.8, [
        ('La divisione si conferma da AVANTI.',
         'Alla fine dell’inserimento dei dati («Dichiarazione Nascita Figli Gemelli») AVANTI '
         'apre la finestra di conferma: la pratica si divide in un atto per nato, si staccano i '
         'numeri comunali e si prenotano gli atti in ANSC (slide 3).'),
        ('Niente più pagina «Riepilogo Atto» ad accordion.',
         'Confermata la divisione si atterra direttamente su «Parto plurimo», con il primo '
         'gemello selezionato.'),
        ('Il Riepilogo è la prima pagina di destra.',
         'Per il gemello selezionato: dati del nato, Documenti e Firmatari come nel Riepilogo '
         'standard. AVANTI apre l’Anteprima Atto e da lì il workflow prosegue come per gli '
         'altri UC (slide 4).'),
        ('Una chip in più sulle card.',
         '«Riepilogo» precede «Validato»: le card del caso omogeneo hanno sei chip.'),
        ('Invariato.',
         'Anteprima Atto, Firme dei dichiaranti, Attestazione di conformità, Firma dell’USC, '
         'DEFINISCI IN SIPO, CANCELLA PRATICA, il modo in cui si aggiornano le card e le '
         'pagine del caso eterogeneo.'),
    ], pt=13)
    return sl


def _pagina_dati(sl):
    """La pagina di inserimento dati di SIPO, resa per schema (la schermata vera è dell'utente)."""
    x0, y0, w0, h0 = 0.3, 1.15, 8.55, 6.2
    box(sl, x0, y0, w0, h0, fill=BIANCO, line=GRIGIO)
    box(sl, x0, y0, w0, 0.32, fill=SIPO, line=None)
    txt(sl, x0 + 0.15, y0 + 0.02, 1, 0.28, 'ROMA', pt=12, col=BIANCO, anc=MSO_ANCHOR.MIDDLE)
    nt(sl, x0 + 0.15, y0 + 0.38, 5, 0.2, 'Dichiarazione Nascita Figli Gemelli', pt=8)
    yy = y0 + 0.62
    for t, h in (('Dati anagrafici del Padre', 0.62), ('Dati anagrafici della Madre', 0.62),
                 ('Dati anagrafici del primo nato', 0.95), ('Dati anagrafici del secondo nato',
                                                             0.95),
                 ('Dati anagrafici del terzo nato', 0.95)):
        fieldset(sl, x0 + 0.15, yy + 0.1, w0 - 0.3, h, t)
        for k in range(4):
            box(sl, x0 + 0.35 + k * 2.0, yy + 0.3, 1.7, 0.16, fill='e9e8e2', line=CORNICE)
        if h > 0.7:
            for k in range(3):
                box(sl, x0 + 0.35 + k * 2.0, yy + 0.6, 1.7, 0.16, fill='e9e8e2', line=CORNICE)
        yy += h + 0.17
    yb = y0 + h0 - 0.38
    sbtn(sl, x0 + 0.15, yb, 0.65, 'INDIETRO', h=0.24)
    sbtn(sl, x0 + w0 / 2 - 0.5, yb, 1.0, 'GESTIONE DOC.', h=0.24)
    sbtn(sl, x0 + w0 - 0.8, yb, 0.65, 'AVANTI', h=0.24)
    box(sl, x0 + w0 - 0.86, yb - 0.06, 0.77, 0.36, fill=None, line=GIALLO, lw=2.25)
    box(sl, x0, y0, w0, h0, fill='000000', line=None)
    _trasparenza(sl.shapes[-1], 55)


def _trasparenza(shape, perc):
    """Velo semitrasparente sopra la pagina, come lo sfondo di una finestra modale."""
    from lxml import etree
    sf = shape.fill._xPr.find('{http://schemas.openxmlformats.org/drawingml/2006/main}solidFill')
    clr = sf[0]
    a = etree.SubElement(clr, '{http://schemas.openxmlformats.org/drawingml/2006/main}alpha')
    a.set('val', str((100 - perc) * 1000))


def s_conferma(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Fine dell’inserimento dei dati · AVANTI chiede la conferma della divisione',
           'Pagina «Dichiarazione Nascita Figli Gemelli» · confermando, la pratica si divide e si '
           'atterra su «Parto plurimo», sul primo gemello')
    _pagina_dati(sl)
    m = P4.modale(sl, 'Conferma divisione', 'Dichiarazione di nascita · parto plurimo (3 nati)',
                  x=1.0, y=2.35, w=7.15, h=3.6)
    x, y, w, _ = m
    tabella(sl, x + 0.15, y + 0.8, w - 0.3, [
        ['Nato', 'Tipologia', 'Caso d’uso ANSC'],
        ['1 · M · COGNOME NOME', 'nato vivo', UC],
        ['2 · F · COGNOME NOME', 'nato vivo', UC],
        ['3 · M · COGNOME NOME', 'nato vivo', UC],
    ], [2.85, 1.5, 2.4], pt=8, h_riga=0.27)
    box(sl, x + 0.15, y + 2.0, w - 0.3, 0.8, [
        ('La pratica verrà divisa in 3 atti, uno per ciascun nato.', {'bold': True, 'pt': 9}),
        ('Stesso caso d’uso per tutti i nati (stato omogeneo): si staccano 3 numeri comunali e '
         'si prenotano in ANSC i 3 atti. Dopo la divisione i dati si modificano sull’atto del '
         'singolo gemello.', {'pt': 8}),
        ('Proseguire?', {'pt': 9, 'bold': True})], fill=GIALLO_F, line=GIALLO, marg=0.08)
    P4.piede(sl, m, [('ANNULLA', True, False), ('CONFERMA', True, True)],
             nota='ANNULLA lascia la pratica com’è, sulla pagina dei dati')
    elenco(sl, 9.05, 1.25, 4.0, 6.1, [
        ('Che cosa fa CONFERMA, in ordine.',
         '1. divide la pratica (/performAttiPlurigemellari, PKG_PRATICA.CREA_ATTI_NASCITA_FIGLI); '
         '2. determina l’UC di ogni nato; 3. stacca i numeri comunali (be-ansc-numerazione-'
         'comunale, POST /api/v1/numeratore, quantità = nati); 4. prenota gli atti (R009 '
         '/prenota/evento); 5. scrive ANSC_STATO_ATTO e ANSC_SOGGETTO_ATTO, una riga per gemello.'),
        ('Dove si atterra.',
         'Pagina «Parto plurimo», gemello 1 selezionato, a destra il suo Riepilogo (slide 4).'),
        ('UC diversi fra i nati.',
         'La finestra lo dice e prenota con il caso di servizio 11999999: si atterra sulla '
         'stessa pagina, nel caso eterogeneo (slide 13-15).'),
        ('Se un passo non riesce.',
         'Divisione e numeri restano; la prenotazione si ripete dalla pagina «Parto plurimo» '
         '(esito incerto: R005 sui numeri comunali, mai una seconda prenotazione cieca).'),
    ], pt=9)
    return sl


def s_riepilogo(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    P6.pagina(sl, 'Parto plurimo · Riepilogo del gemello',
              'Si atterra qui dopo la conferma della divisione, sul gemello 1 · Documenti e '
              'Firmatari del solo gemello selezionato · AVANTI apre l’Anteprima Atto',
              [('corso', 'dafare', 'dafare', 'dafare', 'dafare', 'dafare'),
               ('dafare', 'dafare', 'dafare', 'dafare', 'dafare', 'dafare'),
               ('dafare', 'dafare', 'dafare', 'dafare', 'dafare', 'dafare')], 0, True, False)
    P6.intestazione(sl, 'Riepilogo Atto:', P4.G1[0][6])
    x, w = RX + 0.2, RW - 0.4
    fieldset(sl, x, RY + 0.62, w, 0.55, 'Dati del gemello')
    P8.runs(sl, x + 0.15, RY + 0.75, w - 0.3, 0.2, [
        ('Gemello : ', {}), ('1 di 3', {'col': P8.BLU_V}), ('        Sesso : ', {}),
        ('M', {'col': P8.BLU_V}), ('        Nome : ', {}), ('COGNOME NOME', {'col': P8.BLU_V}),
        ('        Tipologia : ', {}), ('nato vivo', {'col': P8.BLU_V}),
        ('        Numero comunale : ', {}), ('13617', {'col': SIPO, 'bold': True}),
        ('        Stato in ANSC : ', {}), ('1 BOZZA (prenotato)', {'col': P8.BLU_V})], pt=7)
    P8.runs(sl, x + 0.15, RY + 0.95, w - 0.3, 0.2, [
        ('Il nato è parte dell’atto: ai dati si torna con INDIETRO (pagina di inserimento, sul '
         'gemello selezionato).', {'col': MUTED, 'it': True})], pt=6.5)
    # Documenti
    fieldset(sl, x, RY + 1.35, w, 1.15, 'Documenti')
    nt(sl, x + 0.15, RY + 1.45, 6, 0.16, 'Documenti richiesti dal caso d’uso per questo atto. La '
       'dimensione del file non può superare 10 MB.', pt=6, col=MUTED)
    for i, (doc, file_, obbl) in enumerate((
            ('Attestazione di nascita', 'attestazione_nascita_gemello1.pdf', True),
            ('Documento di identità del dichiarante', '', False))):
        yy = RY + 1.72 + i * 0.32
        nt(sl, x + 0.15, yy, 2.8, 0.2, doc + (' *' if obbl else ''), pt=7)
        box(sl, x + 3.05, yy - 0.01, 0.2, 0.2, '+', fill=SIPO, line=None, col=BIANCO, pt=8,
            bold=True, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE, forma=MSO_SHAPE.OVAL, marg=0)
        nt(sl, x + 3.35, yy, 2.9, 0.2, file_ or 'nessun file', pt=7,
           col=SIPO if file_ else MUTED, it=not file_)
        if file_:
            narrow(box(sl, x + 6.3, yy - 0.01, 0.2, 0.2, '🗑', fill=BIANCO, line=SIPO, col=SIPO,
                       pt=6, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE, marg=0))
            nt(sl, x + 6.6, yy, 1.8, 0.2, 'Caricato in SIPO', pt=7, col=MUTED)
    # Firmatari
    fieldset(sl, x, RY + 2.68, w, 1.3, 'Firmatari')
    nt(sl, x + 0.15, RY + 2.78, 7, 0.16, 'Chi firma l’atto di questo gemello. I dichiaranti '
       'firmano nella pagina «Firme dei dichiaranti».', pt=6, col=MUTED)
    for i, (ruolo, nome, on) in enumerate((('Madre', 'COGNOME NOME', True),
                                          ('Padre', 'COGNOME NOME', False),
                                          ('Dichiarante', 'COGNOME NOME (il padre)', True))):
        yy = RY + 3.02 + i * 0.27
        P4.spunta(sl, x + 0.15, yy, ruolo, on, w=1.2)
        nt(sl, x + 1.55, yy, 2.5, 0.18, nome, pt=7)
    sbtn(sl, x + w - 1.45, RY + 3.62, 1.3, 'SALVA FIRMATARI', h=0.24)
    box(sl, RX + 0.25, RY + 4.5, RW - 0.5, 0.012, fill=CORNICE, line=None)
    sbtn(sl, RX + 0.25, RY + 4.6, 0.65, 'INDIETRO')
    nt(sl, RX + 1.0, RY + 4.62, 6.4, 0.24, 'AVANTI si abilita con i documenti obbligatori '
       'caricati e i firmatari salvati', pt=7, col=MUTED, it=True)
    sbtn(sl, RX + RW - 0.25 - 0.65, RY + 4.6, 0.65, 'AVANTI', attivo=False)
    return sl


def s_regole(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Chip di stato e cambio di gemello',
           'La pagina di destra è sempre quella del passo a cui il gemello selezionato è fermo')
    txt(sl, 0.4, 1.25, 4.0, 0.3, 'Le chip della card', pt=12, bold=True, col=ROSSO)
    for i, (st, d) in enumerate((('fatto', 'passo concluso'),
                                 ('corso', 'passo di turno: è la pagina aperta a destra'),
                                 ('dafare', 'passo successivo'),
                                 ('nonserve', 'nessun documento da attestare'),
                                 ('errore', 'esito da verificare o definizione non riuscita'))):
        P5.chip(sl, 0.4, 1.7 + i * 0.36, 1.3, 'Passo', st, h=0.26)
        txt(sl, 1.8, 1.7 + i * 0.36, 2.7, 0.26, d, pt=9, anc=MSO_ANCHOR.MIDDLE)
    txt(sl, 0.4, 3.7, 4.2, 3.3, [
        ('Sei chip, nell’ordine del workflow.', {'bold': True, 'pt': 10}),
        ('Riepilogo · Validato · Firme dichiaranti · Conformità · Firmato USC · Definito in '
         'SIPO.', {'pt': 9}),
        ('Cambio di gemello.', {'bold': True, 'pt': 10}),
        ('Clic sulla card: si seleziona il gemello, si rilegge il suo stato in ANSC (R005) e a '
         'destra si apre la pagina del suo passo. Con modifiche non salvate nel Riepilogo la '
         'pagina chiede se salvarle.', {'pt': 9}),
        ('All’apertura della pagina.', {'bold': True, 'pt': 10}),
        ('Dopo la conferma della divisione: il gemello 1. Riaprendo la pratica dalla ricerca: '
         'il primo gemello non concluso, nell’ordine di nascita.', {'pt': 9})])
    tabella(sl, 4.9, 1.25, 8.0, [
        ['Stato del gemello (ANSC_11 · COD_FASE)', 'Pagina che si apre a destra'],
        ['1 BOZZA · PRENOTATO, documenti o firmatari da completare', 'Riepilogo del gemello'],
        ['1 BOZZA · PRENOTATO, Riepilogo completo', 'Anteprima Atto (VALIDA chiama R009)'],
        ['2 CONFERMATO · VALIDATO, con dichiaranti', 'Firme dei dichiaranti'],
        ['firme raccolte, con documenti da attestare', 'Attestazione di conformità'],
        ['senza documenti da attestare, oppure 11 FIRMATO PER CONFORMITÀ',
         'Firma dell’Ufficiale di Stato Civile'],
        ['5 FIRMATO DA USC, non definito in SIPO', 'Atto in sola lettura · DEFINISCI IN SIPO in '
         'testata'],
        ['5 FIRMATO DA USC e 2 DEFINITO in SIPO', 'Atto concluso, in sola lettura'],
    ], [3.6, 4.4], pt=9, h_riga=0.46)
    tabella(sl, 4.9, 5.15, 8.0, [
        ['Comando di testata', 'Abilitato'],
        ['CANCELLA PRATICA', 'nessun atto del parto FIRMATO DA USC'],
        ['DEFINISCI IN SIPO', 'almeno un atto FIRMATO DA USC non ancora definito in SIPO'],
    ], [3.6, 4.4], pt=9, h_riga=0.38)
    return sl


def s_fonti(prs):
    """La tabella della v0.9 con la riga del Riepilogo in testa."""
    sl = P9.s_fonti(prs)
    for sh in sl.shapes:
        if sh.has_table:
            tab = sh.table
            break
    from copy import deepcopy
    tr = tab._tbl.tr_lst
    nuova = deepcopy(tr[1])
    tr[1].addprevious(nuova)
    valori = ['Riepilogo', 'documenti obbligatori in ALLEGATO e firmatari salvati',
              'ID_STATO 1 BOZZA · COD_FASE PRENOTATO, Riepilogo non completo',
              'SIPO, SALVA FIRMATARI (firmatari) e caricamento dei documenti (ALLEGATO); nessuna '
              'chiamata ad ANSC']
    for c, v in zip(nuova.findall('{http://schemas.openxmlformats.org/drawingml/2006/main}tc'),
                    valori):
        ps = c.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/main}p')
        rs = ps[0].findall('{http://schemas.openxmlformats.org/drawingml/2006/main}r')
        rs[0].find('{http://schemas.openxmlformats.org/drawingml/2006/main}t').text = v
        for r in rs[1:]:
            ps[0].remove(r)
        for p in ps[1:]:
            p.getparent().remove(p)
    return sl


def s_percorso(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Il percorso, pagina per pagina')
    for (yy, tit, col, fon, seq, nota) in (
            (1.3, 'Stato omogeneo (stesso UC) · servizi cooperativi', ROSSO, ROSSO_F,
             ['Inserimento dei dati · AVANTI',
              'Conferma divisione · numeri e prenotazione',
              'Riepilogo del gemello · documenti e firmatari',
              'Anteprima Atto · VALIDA (R001 + R009)', 'Firme dei dichiaranti (R012 o R006)',
              'Attestazione di conformità (R010 + R007)', 'Firma dell’USC (R007)',
              'DEFINISCI IN SIPO (/finalizzaAtto)'],
             'dal Riepilogo alla firma dell’USC le pagine si aprono a destra nella pagina «Parto '
             'plurimo», per il gemello selezionato, in qualsiasi ordine fra i gemelli'),
            (3.8, 'Stato eterogeneo (UC diversi) · WebApp', GIALLO, GIALLO_F,
             ['Inserimento dei dati · AVANTI',
              'Conferma divisione · numeri e prenotazione (11999999)',
              'Dati per la WebApp · pagina a destra (copia dei campi e del testo)',
              'WebApp · bozza prenotata completata e firmata',
              'RECUPERA DA ANSC (R005 per idAnsc) · controlli e registrazione',
              'DEFINISCI IN SIPO (/finalizzaAtto)'],
             'per ciascun gemello, nell’ordine in cui la WebApp li completa · stessa pagina '
             '«Parto plurimo», stessi comandi di testata')):
        box(sl, 0.4, yy, 12.5, 2.2, '', fill=BIANCO, line=GRIGIO)
        txt(sl, 0.5, yy + 0.08, 8.0, 0.3, tit, pt=12, bold=True, col=col)
        n = len(seq)
        bw = (12.3 - (n - 1) * 0.2) / n
        x = 0.5
        for i, t in enumerate(seq):
            ultimo = i == n - 1
            box(sl, x, yy + 0.55, bw, 1.0, t, fill=VERDE_F if ultimo else fon,
                line=VERDE if ultimo else col, pt=8 if n > 5 else 9, bold=True,
                al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE, forma=MSO_SHAPE.ROUNDED_RECTANGLE,
                marg=0.05)
            if not ultimo:
                freccia(sl, x + bw, yy + 1.05, x + bw + 0.2, yy + 1.05)
            x += bw + 0.2
        txt(sl, 0.5, yy + 1.7, 12.2, 0.4, nota, pt=9, col=MUTED, it=True)
    txt(sl, 0.4, 6.2, 12.5, 0.9, [
        ('In entrambi i casi: la divisione si conferma da AVANTI alla fine dell’inserimento dei '
         'dati e si atterra su «Parto plurimo», sul gemello 1; non c’è più la pagina «Riepilogo '
         'Atto» ad accordion.', {'pt': 10})])
    return sl


# ───────────────────────────────────────────── costruzione
def costruisci():
    prs = Presentation(SRC)
    if len(prs.slides) != 18:
        raise SystemExit('la v0.9 non ha 18 slide: controllare prima di procedere')
    vecchie = list(prs.slides._sldIdLst)
    P8.sostituisci_testo(prs.slides[0], 'v0.9', 'v0.10')
    P8.sostituisci_testo(prs.slides[11], 'VALIDA, CARICA FILE',
                         'SALVA FIRMATARI e AVANTI del Riepilogo, VALIDA, CARICA FILE')
    n0 = len(prs.slides)
    for f in (s_novita, s_conferma, s_riepilogo, P6.s_anteprima, P6.s_firma_dich,
              P6.s_conformita, P6.s_firma_usc, P6.s_definisci, s_regole, s_fonti, s_percorso):
        f(prs)
    nuove = list(prs.slides._sldIdLst)[n0:]
    ids = prs.slides._sldIdLst
    for e in list(ids):
        ids.remove(e)
    # 1 titolo · 2 novità · 3 conferma della divisione · 4 Riepilogo del gemello · 5-9 pagine del
    # caso omogeneo · 10 chip · 11 come si aggiornano le card (v0.9) · 12 fonti · 13-15 caso
    # eterogeneo (v0.9) · 16 percorso · 17 punti (v0.9)
    tieni = [vecchie[0]] + nuove[0:9] + [vecchie[11], nuove[9]] + vecchie[13:16] + \
        [nuove[10], vecchie[17]]
    for e in tieni:
        ids.append(e)
    for i in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 16):
        prs.part.drop_rel(vecchie[i].rId)
    prs.save(OUT)
    return OUT


if __name__ == '__main__':
    print(costruisci())
