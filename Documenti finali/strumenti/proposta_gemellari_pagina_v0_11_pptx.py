# -*- coding: utf-8 -*-
"""Proposta della pagina dei gemelli, v0.11 (13/12/2026), dal file reale della v0.10.

Decisioni dell'utente sulla v0.10: (1) numeri e prenotazione alla conferma della divisione, OK;
(2) INDIETRO del Riepilogo del gemello torna alla pagina di inserimento dei dati, OK;
(3) anche nel caso eterogeneo c'è il Riepilogo per gemello (documenti e firmatari in SIPO) prima
dei Dati per la WebApp.

Slide nuove o rifatte: 2 (che cosa cambia), 13 (Riepilogo del gemello, caso eterogeneo), 14-16
(pagine e regole del caso eterogeneo con la chip «Riepilogo»), 17 (percorso). Ritocchi di testo
alle slide 1, 3, 4 e 12.

    /Library/Developer/CommandLineTools/usr/bin/python3 proposta_gemellari_pagina_v0_11_pptx.py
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
import proposta_gemellari_pagina_v0_7_pptx as P7                     # noqa: E402
import proposta_gemellari_pagina_v0_8_pptx as P8                     # noqa: E402
import proposta_gemellari_pagina_v0_10_pptx as P10                   # noqa: E402
from proposta_gemellari_pagina_pptx import (box, txt, freccia, titolo, tabella, elenco,  # noqa
                                            ROSSO, ROSSO_F, INK, MUTED, GRIGIO, GRIGIO_F,
                                            VERDE, VERDE_F, GIALLO, GIALLO_F, BIANCO)
from proposta_gemellari_pagina_v0_6_pptx import (nt, sbtn, fieldset, narrow,  # noqa: E402
                                                 SIPO, CORNICE, RX, RY, RW, RH)

CARTELLA = os.path.dirname(P.OUT)
SRC = os.path.join(CARTELLA, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.10.pptx')
OUT = os.path.join(CARTELLA, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.11.pptx')

# ───────────────────────────────────────────── card del caso eterogeneo: quattro chip su due righe
P7.CHIP = ['Riepilogo', 'Da fare in WebApp', 'Recuperato da ANSC', 'Definito in SIPO']


def card4(sl, y, g, stati, sel=False, nota=None, h=1.42):
    x, w = P5.LX, P5.LW
    pos, nome, sesso, uc, tip, num, ida = g
    if len(stati) == 3:
        stati = ('fatto',) + tuple(stati)
    box(sl, x, y, w, h, fill='fffafb' if sel else BIANCO, line=ROSSO if sel else GRIGIO,
        lw=2.25 if sel else 0.75, forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(sl, x + 0.08, y + 0.05, 1.9, 0.22, 'Gemello ' + pos + ' · ' + sesso, pt=9, bold=True)
    txt(sl, x + 0.08, y + 0.24, 2.1, 0.2, nome, pt=7, col=MUTED)
    txt(sl, x + w - 1.1, y + 0.04, 1.02, 0.15, 'n. comunale', pt=6, col=MUTED, al=PP_ALIGN.RIGHT)
    txt(sl, x + w - 1.1, y + 0.15, 1.02, 0.3, num, pt=15, bold=True, col=ROSSO,
        al=PP_ALIGN.RIGHT)
    txt(sl, x + 0.08, y + 0.43, 1.0, 0.2, 'UC ' + uc, pt=8, bold=True, col=ROSSO)
    txt(sl, x + 1.05, y + 0.44, w - 1.1, 0.2, tip, pt=7, bold=True)
    P4.idansc(sl, x + 0.08, y + 0.63, w - 0.16, ida, pt=6)
    cw = (w - 0.16 - 0.04) / 2
    for i, (t, st) in enumerate(zip(P7.CHIP, stati)):
        r, c = divmod(i, 2)
        P5.chip(sl, x + 0.08 + c * (cw + 0.04), y + 0.88 + r * 0.26, cw, t, st)


P7.card = card4


# ───────────────────────────────────────────── slide
def s_novita(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Che cosa cambia rispetto alla v0.9',
           'Si arriva su «Parto plurimo» subito dopo l’inserimento dei dati; il Riepilogo è il '
           'primo passo di ciascun gemello, in entrambi i casi')
    elenco(sl, 0.5, 1.4, 12.3, 5.8, [
        ('La divisione si conferma da AVANTI.',
         'Alla fine dell’inserimento dei dati («Dichiarazione Nascita Figli Gemelli») AVANTI '
         'apre la finestra di conferma: la pratica si divide in un atto per nato, si staccano i '
         'numeri comunali e si prenotano gli atti in ANSC (slide 3).'),
        ('Niente più pagina «Riepilogo Atto» ad accordion.',
         'Confermata la divisione si atterra direttamente su «Parto plurimo», con il primo '
         'gemello selezionato.'),
        ('Il Riepilogo è la prima pagina di destra, per il singolo gemello.',
         'Dati del nato, Documenti e Firmatari come nel Riepilogo standard; INDIETRO torna alla '
         'pagina di inserimento dei dati. Stato omogeneo: AVANTI apre l’Anteprima Atto e il '
         'workflow prosegue come per gli altri UC (slide 4). Stato eterogeneo: AVANTI apre i '
         'Dati per la WebApp, che riportano firmatari e documenti raccolti (slide 13).'),
        ('Una chip in più sulle card.',
         '«Riepilogo» in testa: sei chip nel caso omogeneo, quattro nel caso eterogeneo.'),
        ('Invariato.',
         'Le pagine dall’Anteprima Atto alla Firma dell’USC, Dati per la WebApp, Recupero da '
         'ANSC, DEFINISCI IN SIPO, CANCELLA PRATICA e il modo in cui si aggiornano le card.'),
    ], pt=13)
    return sl


def s_riepilogo_eterogeneo(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    P7.pagina(sl, 'Parto plurimo · Riepilogo del gemello (stato eterogeneo)',
              'Gemello 2 selezionato · documenti e firmatari si raccolgono in SIPO anche quando '
              'l’atto si forma sulla WebApp · AVANTI apre i Dati per la WebApp',
              [('fatto', 'corso', 'dafare', 'dafare'), ('corso', 'dafare', 'dafare', 'dafare'),
               ('dafare', 'dafare', 'dafare', 'dafare')], 1, True, False)
    g = P7.GEM[1]
    P7.intestazione(sl, 'Riepilogo Atto:', g[6])
    x, w = RX + 0.2, RW - 0.4
    fieldset(sl, x, RY + 0.62, w, 0.55, 'Dati del gemello')
    P8.runs(sl, x + 0.15, RY + 0.75, w - 0.3, 0.2, [
        ('Gemello : ', {}), ('2 di 3', {'col': P8.BLU_V}), ('        Sesso : ', {}),
        ('F', {'col': P8.BLU_V}), ('        Nome : ', {}), ('COGNOME NOME', {'col': P8.BLU_V}),
        ('        Tipologia : ', {}), ('nato morto', {'col': P8.BLU_V}),
        ('        UC : ', {}), (g[3], {'col': P8.BLU_V}),
        ('        Numero comunale : ', {}), (g[5], {'col': SIPO, 'bold': True}),
        ('        Stato in ANSC : ', {}), ('1 BOZZA (prenotato, 11999999)', {'col': P8.BLU_V})],
        pt=7)
    P8.runs(sl, x + 0.15, RY + 0.95, w - 0.3, 0.2, [
        ('L’atto si forma sulla WebApp: quello che si raccoglie qui passa nei Dati per la WebApp.',
         {'col': MUTED, 'it': True})], pt=6.5)
    fieldset(sl, x, RY + 1.35, w, 1.15, 'Documenti')
    nt(sl, x + 0.15, RY + 1.45, 7.5, 0.16, 'Documenti richiesti dal caso d’uso del gemello '
       '(11111100). La dimensione del file non può superare 10 MB.', pt=6, col=MUTED)
    for i, (doc, file_, obbl) in enumerate((
            ('Certificato di assistenza al parto', 'cedap_gemello2.pdf', True),
            ('Documento di identità del dichiarante', 'documento_dichiarante.pdf', False))):
        yy = RY + 1.72 + i * 0.32
        nt(sl, x + 0.15, yy, 2.8, 0.2, doc + (' *' if obbl else ''), pt=7)
        box(sl, x + 3.05, yy - 0.01, 0.2, 0.2, '+', fill=SIPO, line=None, col=BIANCO, pt=8,
            bold=True, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE, forma=MSO_SHAPE.OVAL, marg=0)
        nt(sl, x + 3.35, yy, 2.9, 0.2, file_, pt=7, col=SIPO)
        narrow(box(sl, x + 6.3, yy - 0.01, 0.2, 0.2, '🗑', fill=BIANCO, line=SIPO, col=SIPO,
                   pt=6, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE, marg=0))
        nt(sl, x + 6.6, yy, 1.8, 0.2, 'Caricato in SIPO', pt=7, col=MUTED)
    fieldset(sl, x, RY + 2.68, w, 1.3, 'Firmatari')
    nt(sl, x + 0.15, RY + 2.78, 7.5, 0.16, 'Chi firma l’atto di questo gemello. Le firme si '
       'raccolgono sulla WebApp.', pt=6, col=MUTED)
    for i, (ruolo, nome, on) in enumerate((('Madre', 'COGNOME NOME', False),
                                          ('Padre', 'COGNOME NOME', False),
                                          ('Dichiarante', 'COGNOME NOME (il padre)', True))):
        yy = RY + 3.02 + i * 0.27
        P4.spunta(sl, x + 0.15, yy, ruolo, on, w=1.2)
        nt(sl, x + 1.55, yy, 2.5, 0.18, nome, pt=7)
    sbtn(sl, x + w - 1.45, RY + 3.62, 1.3, 'SALVA FIRMATARI', h=0.24)
    box(sl, RX + 0.25, RY + 4.5, RW - 0.5, 0.012, fill=CORNICE, line=None)
    sbtn(sl, RX + 0.25, RY + 4.6, 0.65, 'INDIETRO')
    nt(sl, RX + 1.0, RY + 4.62, 6.4, 0.24, 'Documenti obbligatori caricati e firmatari salvati: '
       'AVANTI apre i Dati per la WebApp', pt=7, col=MUTED, it=True)
    sbtn(sl, RX + RW - 0.25 - 0.65, RY + 4.6, 0.65, 'AVANTI')
    return sl


def s_regole_eterogeneo(prs):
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
        ['documenti o firmatari da completare', 'Riepilogo del gemello'],
        ['da fare in WebApp', 'Dati per la WebApp, con RECUPERA DA ANSC'],
        ['recuperato, non definito', 'Recupero da ANSC (esito, sola lettura)'],
        ['definito in SIPO', 'Atto concluso, in sola lettura'],
    ], [2.1, 2.9], pt=9, h_riga=0.45)
    tabella(sl, 7.9, 3.75, 5.0, [
        ['Comando di testata', 'Abilitato'],
        ['DEFINISCI IN SIPO', 'almeno un atto recuperato e non definito; conferma se non tutti '
         'lo sono'],
        ['CANCELLA PRATICA', 'nessun atto FIRMATO DA USC (R005 sulle bozze prima di cancellare)'],
    ], [2.1, 2.9], pt=9, h_riga=0.55)
    txt(sl, 0.4, 5.3, 7.3, 1.6, [
        ('Che cosa non fa più il recupero.', {'bold': True, 'pt': 10}),
        ('Non confronta i campi e non riscrive l’atto SIPO: i dati li ha inseriti l’operatore '
         'copiandoli da SIPO, e i controlli coprono quelli che identificano l’atto. Una '
         'correzione fatta sulla WebApp dopo la copia non torna in SIPO.', {'pt': 9}),
        ('Il Riepilogo nel caso eterogeneo.', {'bold': True, 'pt': 10}),
        ('Documenti e firmatari restano in SIPO e passano nei Dati per la WebApp; come i '
         'documenti arrivino sulla bozza prenotata resta il punto D.', {'pt': 9})])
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
              'Riepilogo del gemello · documenti e firmatari',
              'Dati per la WebApp · copia dei campi e del testo',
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
         'dati, si atterra su «Parto plurimo» sul gemello 1 e il primo passo di ogni gemello è '
         'il suo Riepilogo.', {'pt': 10})])
    return sl


def cella_riepilogo(sl):
    for sh in sl.shapes:
        if sh.has_table:
            c = sh.table.cell(1, 0)
            if c.text_frame.text.strip() != 'Riepilogo':
                raise SystemExit('riga del Riepilogo non trovata nella tabella delle chip')
            c.text_frame.paragraphs[0].runs[0].text = 'Riepilogo (entrambi i casi)'
            return
    raise SystemExit('tabella delle chip non trovata')


# ───────────────────────────────────────────── costruzione
def costruisci():
    prs = Presentation(SRC)
    if len(prs.slides) != 17:
        raise SystemExit('la v0.10 non ha 17 slide: controllare prima di procedere')
    vecchie = list(prs.slides._sldIdLst)
    P8.sostituisci_testo(prs.slides[0], 'v0.10', 'v0.11')
    P8.sostituisci_testo(prs.slides[2], 'nel caso eterogeneo (slide 13-15)',
                         'nel caso eterogeneo (slide 13-16)')
    cella_riepilogo(prs.slides[11])
    n0 = len(prs.slides)
    for f in (s_novita, s_riepilogo_eterogeneo, P7.s_dati_webapp, P7.s_recupero,
              s_regole_eterogeneo, s_percorso):
        f(prs)
    nuove = list(prs.slides._sldIdLst)[n0:]
    ids = prs.slides._sldIdLst
    for e in list(ids):
        ids.remove(e)
    # 1 titolo · 2 novità · 3 conferma · 4 Riepilogo (omogeneo) · 5-9 pagine del caso omogeneo ·
    # 10 chip · 11-12 aggiornamento delle card · 13 Riepilogo (eterogeneo) · 14-16 caso
    # eterogeneo · 17 percorso · 18 punti
    tieni = [vecchie[0], nuove[0]] + vecchie[2:12] + nuove[1:] + [vecchie[16]]
    for e in tieni:
        ids.append(e)
    for i in (1, 12, 13, 14, 15):
        prs.part.drop_rel(vecchie[i].rId)
    prs.save(OUT)
    return OUT


if __name__ == '__main__':
    print(costruisci())
