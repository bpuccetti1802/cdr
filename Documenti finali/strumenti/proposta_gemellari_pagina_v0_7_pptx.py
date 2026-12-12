# -*- coding: utf-8 -*-
"""Proposta della pagina dei gemelli, v0.7 (11/12/2026), dal file reale della v0.6.

Richiesta dell'utente per i gemelli in STATO ETEROGENEO (caso 2): stessa grafica del caso 1
(pagina «Parto plurimo», testata, card piccole con chip, pagine di SIPO a destra) ma senza andare
oltre, perché gli atti si formano sulla WebApp: si adatta la vecchia interfaccia (la modale «Dati
per la web app» diventa la pagina di destra) e si semplifica il recupero da ANSC (un passo solo:
R005 per idAnsc, controlli, registrazione; niente confronto campo per campo né modale «Aggiorna
SIPO»).

    /Library/Developer/CommandLineTools/usr/bin/python3 proposta_gemellari_pagina_v0_7_pptx.py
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
from proposta_gemellari_pagina_pptx import (box, txt, freccia, titolo, btn, pill,  # noqa
                                            tabella, ROSSO, ROSSO_F, INK, MUTED,
                                            GRIGIO, GRIGIO_F, VERDE, VERDE_F,
                                            GIALLO, GIALLO_F, BIANCO)
from proposta_gemellari_pagina_v0_6_pptx import (nt, sbtn, fieldset, esito, narrow,  # noqa
                                                 RX, RY, RW, RH, SIPO, CORNICE, NARROW)

CARTELLA = os.path.dirname(P.OUT)
SRC = os.path.join(CARTELLA, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.6.pptx')
OUT = os.path.join(CARTELLA, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.7.pptx')

SERVIZIO = ('11999999', 'Caso d’uso di servizio (dichiarazioni nascita)')
GEM = [  # posizione, nome, sesso, UC del gemello, tipologia, numero, idAnsc
    ('1', 'NATO 1 — COGNOME NOME', 'M', '11111000', '1 · nato vivo', '13640',
     '2026-10531102-13640-058091'),
    ('2', 'NATO 2 — COGNOME NOME', 'F', '11111100', '2 · nato morto', '13641',
     '2026-10531103-13641-058091'),
    ('3', 'NATO 3 — COGNOME NOME', 'M', '11111200', '3 · nato vivo poi deceduto', '13642',
     '2026-10531104-13642-058091')]
CHIP = ['Da fare in WebApp', 'Recuperato da ANSC', 'Definito in SIPO']


# ───────────────────────────────────────────── testata e card del caso eterogeneo
def testata(sl, y, cancella, definisci):
    box(sl, 0.3, y, 12.73, 1.05, fill=GRIGIO_F, line=GRIGIO)
    txt(sl, 0.4, y + 0.05, 3.6, 0.25, 'Dichiarazione di nascita · parto plurimo (3 nati)',
        pt=9, bold=True, col=ROSSO)
    for i, (k, v) in enumerate((('Madre', 'COGNOME NOME · CF ****************'),
                                ('Padre', 'COGNOME NOME · CF ****************'),
                                ('Dichiarante', 'il padre · presente in sala'))):
        txt(sl, 0.4, y + 0.3 + i * 0.2, 0.8, 0.2, k + ':', pt=8, bold=True)
        txt(sl, 1.2, y + 0.3 + i * 0.2, 2.9, 0.2, v, pt=8, col=MUTED)
    box(sl, 4.2, y + 0.1, 5.3, 0.6, fill=BIANCO, line=GIALLO, lw=1.5,
        forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(sl, 4.3, y + 0.13, 1.6, 0.25, 'Casi d’uso ANSC', pt=7, col=MUTED)
    txt(sl, 4.3, y + 0.3, 1.6, 0.38, 'UC diversi', pt=16, bold=True, col=GIALLO,
        anc=MSO_ANCHOR.MIDDLE)
    txt(sl, 6.0, y + 0.13, 3.45, 0.55, [('Atti da formare sulla WebApp', {'pt': 11,
                                                                         'bold': True}),
                                       ('in ANSC caso di servizio 11999999 · lo UC di ciascun '
                                        'gemello è sulla sua card', {'pt': 7, 'col': MUTED})],
        anc=MSO_ANCHOR.MIDDLE)
    txt(sl, 4.2, y + 0.77, 5.3, 0.2, '18/11/2026 · Roma, Policlinico · gemelli · Modello 30 · '
        'pratica divisa in 3 atti · numeri e prenotazione alla divisione', pt=7, col=MUTED)
    pill(sl, 9.75, y + 0.1, 3.18, 'OTP ANSC valido · 3 h 12 min', VERDE, VERDE_F, pt=8, h=0.26)
    xb = 13.03 - 0.1
    for t, att, prim in reversed((('DEFINISCI IN SIPO', definisci, definisci),
                                  ('CANCELLA PRATICA', cancella, False))):
        bw = 0.22 + 0.075 * len(t)
        xb -= bw
        btn(sl, xb, y + 0.7, bw, t, att, prim, h=0.28)
        xb -= 0.1


def card(sl, y, g, stati, sel=False, nota=None, h=1.42):
    x, w = P5.LX, P5.LW
    pos, nome, sesso, uc, tip, num, ida = g
    box(sl, x, y, w, h, fill='fffafb' if sel else BIANCO, line=ROSSO if sel else GRIGIO,
        lw=2.25 if sel else 0.75, forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(sl, x + 0.08, y + 0.05, 1.9, 0.22, 'Gemello ' + pos + ' · ' + sesso, pt=9, bold=True)
    txt(sl, x + 0.08, y + 0.26, 2.1, 0.2, nome, pt=7, col=MUTED)
    txt(sl, x + w - 1.1, y + 0.04, 1.02, 0.15, 'n. comunale', pt=6, col=MUTED, al=PP_ALIGN.RIGHT)
    txt(sl, x + w - 1.1, y + 0.15, 1.02, 0.3, num, pt=15, bold=True, col=ROSSO,
        al=PP_ALIGN.RIGHT)
    txt(sl, x + 0.08, y + 0.47, w - 0.16, 0.22, [('UC ' + uc + '  ', {'pt': 9, 'bold': True,
                                                                       'col': ROSSO}),
                                                 ], pt=9)
    txt(sl, x + 1.05, y + 0.49, w - 1.1, 0.2, tip, pt=7, bold=True)
    P4.idansc(sl, x + 0.08, y + 0.7, w - 0.16, ida, pt=6)
    cw = (w - 0.16 - 0.08) / 3
    for i, (t, st) in enumerate(zip(CHIP, stati)):
        P5.chip(sl, x + 0.08 + i * (cw + 0.04), y + 0.98, cw, t, st)
    if nota:
        txt(sl, x + 0.08, y + 1.24, w - 0.16, 0.15, nota, pt=6, col=MUTED, it=True)


def pagina(sl, tit, sotto, stati, sel, cancella, definisci, note=(None, None, None)):
    titolo(sl, tit, sotto)
    testata(sl, 1.15, cancella, definisci)
    for k in range(3):
        card(sl, 2.3 + k * 1.52, GEM[k], stati[k], sel=(k == sel), nota=note[k])
    box(sl, RX, RY, RW, RH, fill=BIANCO, line=GRIGIO)


def intestazione(sl, etich, ida):
    s = txt(sl, RX + 0.12, RY + 0.1, RW - 0.24, 0.24, '', pt=8)
    p = s.text_frame.paragraphs[0]
    for t in (etich + '   ', 'ID ANSC: ' + ida + '  -  ',
              'Usecase: ' + SERVIZIO[0] + '  -  ' + SERVIZIO[1]):
        r = p.add_run()
        r.text = t
        r.font.size = P.Pt(8)
        r.font.name = NARROW
        r.font.color.rgb = P.rgb(INK)
    box(sl, RX + 0.12, RY + 0.4, RW - 0.24, 0.012, fill=CORNICE, line=None)


def riga(sl, x, y, we, wv, etich, valore, copia=True, h=0.22):
    nt(sl, x, y + 0.03, we, h, etich, pt=7)
    narrow(box(sl, x + we, y, wv, h, valore, fill='e9e8e2', line=CORNICE, pt=7, marg=0.05,
               anc=MSO_ANCHOR.MIDDLE))
    if copia:
        box(sl, x + we + wv + 0.04, y, 0.24, h, '⧉', fill=SIPO, line=None, col=BIANCO, pt=8,
            al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE, marg=0)


def voce_ok(sl, x, y, w, t, ok=True):
    narrow(box(sl, x, y, w, 0.22, ('✓  ' if ok else '✕  ') + t, fill=VERDE_F if ok else ROSSO_F,
               line=VERDE if ok else ROSSO, pt=7, marg=0.06, anc=MSO_ANCHOR.MIDDLE))


# ───────────────────────────────────────────── slide
def s_richieste(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Che cosa cambia rispetto alla v0.6',
           'Gemelli in stato eterogeneo · stessa grafica del caso omogeneo, ma gli atti si formano '
           'sulla WebApp')
    tabella(sl, 0.4, 1.25, 12.5, [
        ['Elemento', 'Come è nella v0.7'],
        ['Pagina', '«Parto plurimo», come nel caso omogeneo: testata, card piccole a sinistra, '
         'pagina di SIPO a destra per il gemello selezionato.'],
        ['Testata', 'Il riquadro dell’UC dice «UC diversi · atti da formare sulla WebApp»; lo UC '
         'di ciascun gemello sta sulla sua card. Comandi: DEFINISCI IN SIPO e CANCELLA PRATICA, '
         'come nel caso omogeneo. RIEPILOGO NUMERI eliminato.'],
        ['Card', 'Senza pulsanti: UC e tipologia di nascita del gemello, numero comunale, idAnsc '
         'della bozza prenotata e tre chip: Da fare in WebApp · Recuperato da ANSC · Definito in '
         'SIPO.'],
        ['Dati per la WebApp', 'La vecchia modale diventa la pagina di destra del gemello: i '
         'campi già nella forma della WebApp, ciascuno con il tasto di copia, e il testo '
         'dell’atto con COPIA TESTO; STAMPA LA SCHEDA e APRI WEBAPP.'],
        ['Recupero da ANSC', 'Un passo solo: RECUPERA DA ANSC legge l’atto (R005 per idAnsc), fa '
         'i controlli e, se passano, registra in SIPO. Tolti il confronto campo per campo e la '
         'modale «Aggiorna SIPO».'],
        ['Definizione in SIPO', 'Come nel caso omogeneo: DEFINISCI IN SIPO in testata, per gli '
         'atti recuperati; conferma se non tutti lo sono.'],
    ], [3.2, 9.3], pt=10, h_riga=0.66)


def s_dati_webapp(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    pagina(sl, 'Parto plurimo · Dati per la WebApp',
           'Stato eterogeneo · gemello 2 selezionato, da fare in WebApp: i dati SIPO del gemello '
           'nella forma della WebApp, da copiare nella bozza prenotata',
           [('fatto', 'fatto', 'dafare'), ('corso', 'dafare', 'dafare'),
            ('corso', 'dafare', 'dafare')], 1, False, True,
           note=('recuperato il 19/11 alle 11.15', None, None))
    g = GEM[1]
    intestazione(sl, 'Dati per la WebApp dell’atto:', g[6])
    x0, w0 = RX + 0.2, RW - 0.4
    cw = (w0 - 0.2) / 2
    xa, xb = x0, x0 + cw + 0.2
    we, wv = 1.3, cw - 1.3 - 0.4
    fieldset(sl, xa, RY + 0.6, cw, 0.95, 'Formazione atto')
    for i, (e, v) in enumerate((('Numero comunale', g[5]), ('Data formazione', '18/11/2026'),
                                ('Ora · minuti', '11 · 20'))):
        riga(sl, xa + 0.12, RY + 0.72 + i * 0.26, we, wv, e, v)
    fieldset(sl, xa, RY + 1.72, cw, 1.21, 'Dati generali')
    for i, (e, v) in enumerate((('Tipologia nascita', '2 · nato morto (ANSC_107)'),
                                ('Motivo recupero', '[DA VERIFICARE] (ANSC_96)'),
                                ('Data · ora decorrenza', '18/11/2026 · 10.43'),
                                ('Atto secretato', 'no'))):
        riga(sl, xa + 0.12, RY + 1.84 + i * 0.26, we, wv, e, v)
    fieldset(sl, xb, RY + 0.6, cw, 2.33, 'Soggetto (intestatario)')
    for i, (e, v) in enumerate((('Cognome · nome', 'COGNOME · NOME'), ('Sesso', 'F'),
                                ('Data nascita', '18/11/2026'), ('Ora · minuto', '10 · 43'),
                                ('Stato · comune', 'ITALIA · ROMA (RM)'),
                                ('Luogo nascita', 'Policlinico'),
                                ('Assegnazione cognome', 'cognome del padre'),
                                ('Nel parto', '2° di 3'))):
        riga(sl, xb + 0.12, RY + 0.72 + i * 0.26, we, wv, e, v)
    fieldset(sl, x0, RY + 3.1, w0, 1.0, 'Composizione libera · testo dell’atto composto da SIPO')
    narrow(box(sl, x0 + 0.12, RY + 3.22, w0 - 1.6, 0.76, [
        ('ATTO DI NASCITA n. 13641 · parte I · serie A', {'bold': True}),
        ('L’anno duemilaventisei, addì diciotto del mese di novembre, nella casa comunale, avanti '
         'a me, Ufficiale dello Stato Civile, è comparso COGNOME NOME, il quale mi ha dichiarato '
         'che … dalla sua unione con COGNOME NOME è nata morta una bambina, seconda di un parto '
         'gemellare [formula 36] … Gli atti dei gemelli: 2026-10531102-13640-058091, '
         '2026-10531104-13642-058091.', {})], fill='e9e8e2', line=CORNICE, pt=7, marg=0.06))
    sbtn(sl, x0 + w0 - 1.35, RY + 3.22, 1.25, 'COPIA TESTO', h=0.26)
    nt(sl, x0, RY + 4.18, 5.5, 0.2, 'Madre, Padre, Dichiarante e Allegati: stesse righe più sotto '
       'nella pagina, nell’ordine della WebApp.', pt=7, col=MUTED, it=True)
    sbtn(sl, RX + RW - 0.2 - 1.3 - 0.1 - 1.0 - 0.1 - 1.25, RY + 4.62, 1.25, 'STAMPA LA SCHEDA')
    sbtn(sl, RX + RW - 0.2 - 1.3 - 0.1 - 1.0, RY + 4.62, 1.0, 'APRI WEBAPP')
    sbtn(sl, RX + RW - 0.2 - 1.3, RY + 4.62, 1.3, 'RECUPERA DA ANSC')


def s_recupero(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    pagina(sl, 'Parto plurimo · Recupero da ANSC',
           'Stato eterogeneo · gemello 1: un solo passo, RECUPERA DA ANSC legge l’atto (R005 per '
           'idAnsc), controlla e registra in SIPO · niente confronto campo per campo',
           [('fatto', 'fatto', 'dafare'), ('corso', 'dafare', 'dafare'),
            ('corso', 'dafare', 'dafare')], 0, False, True)
    g = GEM[0]
    intestazione(sl, 'Recupero da ANSC dell’atto:', g[6])
    esito(sl, RY + 0.52, 'Operazione eseguita con successo',
          'Atto recuperato da ANSC e registrato in SIPO. Si definisce con DEFINISCI IN SIPO.')
    x0, w0 = RX + 0.2, RW - 0.4
    cw = (w0 - 0.2) / 2
    xa, xb = x0, x0 + cw + 0.2
    fieldset(sl, xa, RY + 1.25, cw, 1.88, 'L’atto in ANSC (R005)')
    for i, (e, v) in enumerate((('ID ANSC', g[6]), ('Stato', '5 · FIRMATO DA USC'),
                                ('Caso d’uso', '11999999 · tipologia 1 · nato vivo'),
                                ('Intestatario', 'NATO 1 — COGNOME NOME · M'),
                                ('Data formazione', '19/11/2026 · 11.02'),
                                ('Firmato da', 'COGNOME NOME (USC)'))):
        riga(sl, xa + 0.12, RY + 1.37 + i * 0.27, 1.15, cw - 1.4, e, v, copia=False)
    fieldset(sl, xb, RY + 1.25, cw, 1.88, 'Controlli')
    for i, t in enumerate(('Numero comunale nell’idAnsc: 13640, quello del gemello',
                           'Stato in ANSC: FIRMATO DA USC',
                           'Intestatario: nome e sesso coincidono con SIPO',
                           'Tipologia di nascita coerente con lo UC del gemello (11111000)')):
        voce_ok(sl, xb + 0.12, RY + 1.4 + i * 0.32, cw - 0.24, t)
    fieldset(sl, x0, RY + 3.3, w0, 1.0, 'Registrato in SIPO')
    nt(sl, x0 + 0.15, RY + 3.42, w0 - 0.3, 0.8, [
        ('ANSC_STATO_ATTO: stato 5 FIRMATO DA USC, data di formazione, COD_FASE RECUPERATO', {}),
        ('ANSC_SOGGETTO_ATTO: idAnsc confermato, idAnsc dei gemelli adiacenti, testo dell’atto '
         'firmato in ANSC', {}),
        ('I dati dell’atto SIPO non si riscrivono: si definisce con DEFINISCI IN SIPO.', {})],
       pt=7)
    sbtn(sl, RX + RW - 0.2 - 1.3, RY + 4.62, 1.3, 'RECUPERA DA ANSC')
    nt(sl, RX + 0.2, RY + 4.62, 6, 0.26, 'Il recupero si può ripetere: rilegge ANSC e '
       'riscrive le stesse righe.', pt=7, col=MUTED, it=True)


def s_regole(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Stato eterogeneo: esiti del recupero, chip e comandi',
           'Il recupero non chiede conferme: se i controlli passano registra, altrimenti non '
           'scrive nulla e lo dice')
    tabella(sl, 0.4, 1.25, 7.3, [
        ['Esito di RECUPERA DA ANSC', 'Che cosa succede'],
        ['RECUPERATO', 'Controlli passati: si registra in SIPO; chip «Da fare in WebApp» e '
         '«Recuperato da ANSC» verdi.'],
        ['NON FIRMATO', 'L’atto esiste ma non è FIRMATO DA USC: nulla si registra, la chip «Da '
         'fare in WebApp» resta di turno; si completa la firma sulla WebApp e si ripete.'],
        ['INCOERENTE', 'Numero comunale, intestatario o tipologia non coincidono: nulla si '
         'registra, chip rossa, si verifica l’atto sulla WebApp.'],
        ['NON TROVATO', 'R005 non restituisce l’atto per quell’idAnsc: chip rossa, si verifica '
         'l’idAnsc della prenotazione.'],
        ['Esito incerto', 'Errore di rete o tempo scaduto: nulla si registra, si ripete il '
         'recupero.'],
    ], [2.2, 5.1], pt=9, h_riga=0.62)
    tabella(sl, 7.9, 1.25, 5.0, [
        ['Stato del gemello', 'Pagina a destra'],
        ['da fare in WebApp', 'Dati per la WebApp, con RECUPERA DA ANSC'],
        ['recuperato, non definito', 'Recupero da ANSC (esito, sola lettura)'],
        ['definito in SIPO', 'Atto concluso, in sola lettura'],
    ], [2.1, 2.9], pt=9, h_riga=0.5)
    tabella(sl, 7.9, 3.55, 5.0, [
        ['Comando di testata', 'Abilitato'],
        ['DEFINISCI IN SIPO', 'almeno un atto recuperato e non definito; conferma se non tutti '
         'lo sono'],
        ['CANCELLA PRATICA', 'nessun atto FIRMATO DA USC (R005 sulle bozze prima di cancellare)'],
    ], [2.1, 2.9], pt=9, h_riga=0.55)
    txt(sl, 0.4, 5.3, 7.3, 1.2, [
        ('Che cosa non fa più il recupero.', {'bold': True, 'pt': 10}),
        ('Non confronta i campi e non riscrive l’atto SIPO: i dati li ha inseriti l’operatore '
         'copiandoli da SIPO, e i controlli coprono quelli che identificano l’atto. Una '
         'correzione fatta sulla WebApp dopo la copia non torna in SIPO.', {'pt': 9})])


def s_percorso(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Il percorso, pagina per pagina')
    for (yy, tit, col, fon, seq, nota) in (
            (1.3, 'Stato omogeneo (stesso UC) · servizi cooperativi', ROSSO, ROSSO_F,
             ['Conferma della divisione · numeri e prenotazione',
              'Riepilogo per gemello · documenti e firmatari',
              'Anteprima Atto · VALIDA (R001 + R009)', 'Firme dei dichiaranti (R012 o R006)',
              'Attestazione di conformità (R010 + R007)', 'Firma dell’USC (R007)',
              'DEFINISCI IN SIPO (/finalizzaAtto)'],
             'le pagine dall’Anteprima Atto alla firma dell’USC si aprono a destra nella pagina '
             '«Parto plurimo», per il gemello selezionato, in qualsiasi ordine fra i gemelli'),
            (3.8, 'Stato eterogeneo (UC diversi) · WebApp', GIALLO, GIALLO_F,
             ['Conferma della divisione · numeri e prenotazione (11999999)',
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
        ('In entrambi i casi: divisione prima del Riepilogo, testata con lo UC, CANCELLA PRATICA e '
         'DEFINISCI IN SIPO; niente RECUPERA PRATICA né RIEPILOGO NUMERI.', {'pt': 10})])


# ───────────────────────────────────────────── ritocchi alle slide conservate
def sostituisci_run(sl, vecchio, nuovo):
    for sh in sl.shapes:
        if not sh.has_text_frame:
            continue
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                if vecchio in r.text:
                    r.text = r.text.replace(vecchio, nuovo)
                    return
    raise SystemExit('testo non trovato: ' + vecchio)


def ritocca_punti(sl):
    for sh in sl.shapes:
        if not sh.has_text_frame:
            continue
        ps = sh.text_frame.paragraphs
        for i, p in enumerate(ps):
            if p.runs and p.runs[0].text.startswith('• F. Recupera e Aggiorna distinti'):
                p.runs[0].text = '• F. Recupero da ANSC in un passo. '
                for r in ps[i + 1].runs[1:]:
                    r.text = ''
                ps[i + 1].runs[0].text = ('   Stato eterogeneo: R005 per idAnsc, controlli, '
                                          'registrazione; nessun confronto campo per campo e '
                                          'nessuna riscrittura dell’atto SIPO.')
                return
    raise SystemExit('punto F non trovato')


def costruisci():
    prs = Presentation(SRC)
    if len(prs.slides) != 14:
        raise SystemExit('la v0.6 non ha 14 slide: controllare prima di procedere')
    vecchie = list(prs.slides._sldIdLst)
    sostituisci_run(prs.slides[0], 'v0.6, la pagina «Parto plurimo» con le pagine di SIPO di oggi '
                                   '(gemelli in stato omogeneo)',
                    'v0.7, la pagina «Parto plurimo» per i gemelli in stato omogeneo ed '
                    'eterogeneo')
    ritocca_punti(prs.slides[13])
    sostituisci_run(prs.slides[13], 'D-G restano dalla v0.3; H e I nascono dalle modali',
                    'D, G, H e I restano aperti; E e F sono le scelte di questa versione')
    sostituisci_run(prs.slides[13], 'dalla modale «Dati per la web app»',
                    'dalla pagina «Dati per la WebApp»')
    for f in (s_richieste, s_dati_webapp, s_recupero, s_regole, s_percorso):
        f(prs)
    nuove = list(prs.slides._sldIdLst)[14:]
    ids = prs.slides._sldIdLst
    for e in list(ids):
        ids.remove(e)
    # 1 titolo · 2 novità v0.7 · 3 Riepilogo · 4-9 caso omogeneo (v0.6) · 10-12 caso eterogeneo
    # · 13 percorso · 14 punti
    tieni = [vecchie[0], nuove[0]] + vecchie[2:9] + nuove[1:4] + [nuove[4], vecchie[13]]
    togli = [vecchie[i] for i in (1, 9, 10, 11, 12)]
    for e in tieni:
        ids.append(e)
    for e in togli:
        prs.part.drop_rel(e.rId)
    prs.save(OUT)
    return OUT


if __name__ == '__main__':
    print(costruisci())
