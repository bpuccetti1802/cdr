# -*- coding: utf-8 -*-
"""Figure dell'analisi delle nascite gemellari v1.1 (11/12/2026): gemelli in stato omogeneo.

1. Diagrammi nativi e modificabili in PowerPoint (img/gemellari/gem11_*.pptx + PNG):
   - gem11_navigazione: conferma della divisione, Riepilogo per gemello, pagina «Gemelli del
     parto» con i comandi di testata e le pagine dell'area di destra;
   - gem11_stati_1: gli stati di un gemello in stato omogeneo e le pagine che li fanno avanzare,
     con DEFINISCI IN SIPO come passo distinto.
2. I ritagli delle slide di PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.5.pptx: img/gemellari/gem11_s*.png.

    /Library/Developer/CommandLineTools/usr/bin/python3 diagrammi_gemellari_v1_1_pptx.py
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image
from pptx import Presentation
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from proposta_gemellari_pagina_pptx import (box, txt, freccia, INK, MUTED,  # noqa: E402
                                            ROSSO, ROSSO_F, GRIGIO, GRIGIO_F, VERDE, VERDE_F,
                                            BLU, BLU_F, GIALLO, GIALLO_F, BIANCO)
import diagrammi_gemellari_v1_0_pptx as D10                         # noqa: E402
import proposta_gemellari_pagina_v0_5_pptx as P5                    # noqa: E402

IMG = D10.IMG
nuova, nodo, stato, etichetta = D10.nuova, D10.nodo, D10.stato, D10.etichetta


def esporta(prs, nome):
    return D10.esporta(prs, nome)


def navigazione():
    prs, sl = nuova(13.333, 7.5)
    passi = [(0.2, 2.05, 'Maschera dei gemelli', 'compilazione come oggi', GRIGIO, GRIGIO_F),
             (2.55, 2.35, 'Conferma della divisione', '«la pratica verrà divisa in N atti»',
              GRIGIO, GRIGIO_F),
             (5.2, 2.5, 'Divisione automatica', 'N atti · N numeri · prenotazione', ROSSO,
              ROSSO_F),
             (8.0, 2.25, 'Riepilogo per gemello', 'una linguetta per atto · documenti e '
              'firmatari', ROSSO, ROSSO_F),
             (10.55, 2.6, 'Pagina «Gemelli del parto»', 'card con chip · pagine del passo a '
              'destra', ROSSO, BIANCO)]
    for i, (x, w, t, s, c, f) in enumerate(passi):
        nodo(sl, x, 0.4, w, 1.0, t, s, c, f, pt=11 if i < 4 else 12)
        if i:
            px, pw = passi[i - 1][0], passi[i - 1][1]
            freccia(sl, px + pw, 0.9, x, 0.9)
    etichetta(sl, 5.0, 1.45, 3.0, 'numeri o prenotazione non riusciti: RECUPERA NUMERI E '
              'PRENOTAZIONE dalla testata', pt=7, col=ROSSO)
    etichetta(sl, 10.55, 1.45, 2.6, 'si apre anche dal dettaglio o dalla ricerca di un gemello',
              pt=7, col=MUTED)
    col = [(0.3, 'Testata', GRIGIO, GRIGIO_F, ['Cancella pratica', 'Definisci in SIPO',
                                               'Recupera pratica',
                                               'Recupera numeri e prenotazione']),
           (3.4, 'Area di destra · stato omogeneo', ROSSO, ROSSO_F,
            ['Anteprima · Validazione', 'Firme dei dichiaranti', 'Attestazione di conformità',
             'Firma dell’USC', 'Verifica in ANSC (modale)']),
           (6.9, 'Card · stato eterogeneo', GIALLO, GIALLO_F,
            ['Dati per la web app', 'Web app ANSC (esterna)', 'Recupera da ANSC',
             'Aggiorna SIPO da ANSC']),
           (10.2, 'Testo · stato eterogeneo', BLU, BLU_F, ['Salva testo', 'Stampa',
                                                           'Copia testo'])]
    box(sl, 0.2, 2.15, 12.95, 5.05, '', fill=None, line=GRIGIO, dash=True)
    txt(sl, 0.3, 2.2, 8, 0.3, 'Dalla pagina «Gemelli del parto»: comandi, pagine e modali',
        pt=10, bold=True, col=ROSSO)
    for x, t, c, f, voci in col:
        nodo(sl, x, 2.6, 2.8, 0.5, t, None, c, f, pt=10)
        for i, v in enumerate(voci):
            est = 'esterna' in v or 'modale' in v
            nodo(sl, x + 0.15, 3.3 + i * 0.62, 2.5, 0.48, v, None, c, BIANCO, pt=9, tratt=est)
            if i and t.startswith(('Area', 'Card')) and 'modale' not in v:
                freccia(sl, x + 1.4, 3.3 + i * 0.62 - 0.14, x + 1.4, 3.3 + i * 0.62, col=c)
    etichetta(sl, 0.3, 6.82, 12.6, 'Stato omogeneo: le pagine si aprono a destra per il gemello '
              'selezionato e la conformità si salta senza firme su carta · stato eterogeneo: '
              'invariato, da rivedere', pt=7, col=MUTED)
    return esporta(prs, 'gem11_navigazione')


def stati_1():
    prs, sl = nuova(13.333, 5.6)
    S = [('BOZZA (prenotato)', '1 BOZZA', 'PRENOTATO', '1 IN LAVORAZIONE', BLU, BLU_F),
         ('CONFERMATO', '2 CONFERMATO', 'VALIDATO', '1 IN LAVORAZIONE', ROSSO, ROSSO_F),
         ('FIRMATO DAL DICHIARANTE', '4 FIRMATO DAL DICH.', 'VALIDATO', '1 IN LAVORAZIONE',
          ROSSO, ROSSO_F),
         ('FIRMATO PER CONFORMITÀ', '11 FIRMATO PER CONF.', 'VALIDATO', '1 IN LAVORAZIONE',
          ROSSO, ROSSO_F),
         ('FIRMATO DA USC', '5 FIRMATO DA USC', 'FIRMATO', '1 IN LAVORAZIONE', VERDE, VERDE_F),
         ('DEFINITO IN SIPO', '5 FIRMATO DA USC', 'FIRMATO', '2 DEFINITO', VERDE, VERDE_F)]
    w, gap = 1.95, 0.25
    xs = [0.2 + i * (w + gap) for i in range(6)]
    y = 1.3
    for x, s in zip(xs, S):
        stato(sl, x, y, w, *s)
    lab = ['Anteprima · Validazione\nR001 + R009', 'Firme dei dichiaranti\nR012 / R006',
           'Conformità\nR010 + R007', 'Firma dell’USC\nR007', 'DEFINISCI IN SIPO\n/finalizzaAtto']
    for i in range(5):
        freccia(sl, xs[i] + w, y + 0.52, xs[i + 1], y + 0.52, col=INK)
        txt(sl, xs[i] + w - 0.55, y - 0.62, 1.35, 0.6, lab[i], pt=7, al=PP_ALIGN.CENTER,
            anc=MSO_ANCHOR.BOTTOM)
    # salto della conformità: da FIRMATO DAL DICHIARANTE a FIRMATO DA USC
    xa, xb = xs[2] + w / 2, xs[4] + w / 2
    freccia(sl, xa, y + 1.05, xa, y + 1.45, col=VERDE)
    freccia(sl, xa, y + 1.45, xb, y + 1.45, col=VERDE)
    freccia(sl, xb, y + 1.45, xb, y + 1.05, col=VERDE)
    txt(sl, xs[3] + w / 2 + 0.1, y + 1.47, 2.1, 0.45, 'nessuna firma su carta (o nessun '
        'dichiarante): Firma dell’USC subito', pt=7, col=VERDE)
    # ritorno ai dati
    xr, x0 = xs[2] + 0.4, xs[0] + w / 2
    freccia(sl, xr, y + 1.05, xr, y + 2.0, col=ROSSO, dash=True)
    freccia(sl, xr, y + 2.0, x0, y + 2.0, col=ROSSO, dash=True)
    freccia(sl, x0, y + 2.0, x0, y + 1.05, col=ROSSO, dash=True)
    txt(sl, x0 + 0.15, y + 2.02, 2.8, 0.4, 'TORNA AI DATI (dalle pagine di firma): stato 0, '
        'nuova validazione', pt=7, col=ROSSO)
    # eccezioni
    nodo(sl, xs[3], 4.2, w, 0.85, 'Esito incerto', 'VERIFICA IN ANSC (R005)', GIALLO, GIALLO_F,
         pt=9)
    freccia(sl, xs[3] + w / 2, y + 1.05, xs[3] + w / 2, 4.2, col=GIALLO, dash=True)
    nodo(sl, xs[5], 4.2, w, 0.85, 'Definizione non riuscita', 'chip rossa · DEFINISCI IN SIPO '
         'di nuovo', ROSSO, ROSSO_F, pt=9)
    freccia(sl, xs[5] + w / 2, 4.2, xs[5] + w / 2, y + 1.05, col=ROSSO, dash=True)
    nodo(sl, 0.2, 4.2, 4.0, 0.85, 'CANCELLA PRATICA (testata)', 'solo se nessun gemello è '
         'FIRMATO DA USC: R011 → 9 CANCELLATO', GRIGIO, GRIGIO_F, pt=9)
    txt(sl, 0.2, 0.1, 12.9, 0.4, 'Stato omogeneo · gli stati di un gemello e le pagine che li '
        'fanno avanzare', pt=13, bold=True, col=ROSSO)
    return esporta(prs, 'gem11_stati_1')


RITAGLI = {   # slide (1-based) della v0.5: (nome, x0, y0, x1, y1) in pollici
    3: ('gem11_s_riepilogo', 0.3, 1.15, 13.05, 7.4),
    4: ('gem11_s_validazione', 0.25, 1.1, 13.1, 7.45),
    5: ('gem11_s_firma_dich', 0.25, 1.1, 13.1, 7.45),
    6: ('gem11_s_conformita', 0.25, 1.1, 13.1, 7.45),
    7: ('gem11_s_firma_usc', 0.25, 1.1, 13.1, 7.45),
    8: ('gem11_s_definisci', 2.3, 2.0, 11.0, 6.1),
    9: ('gem11_s_regole', 0.35, 1.15, 13.0, 6.75),
    13: ('gem11_s_percorso', 0.35, 1.25, 12.95, 6.05),
}


def ritagli():
    fatti = []
    with tempfile.TemporaryDirectory() as tmp:
        for n, (nome, x0, y0, x1, y1) in RITAGLI.items():
            prs = Presentation(P5.OUT)
            ids = prs.slides._sldIdLst
            for j, s in reversed(list(enumerate(list(ids)))):
                if j != n - 1:
                    ids.remove(s)
            f = os.path.join(tmp, 's%02d.pptx' % n)
            prs.save(f)
            subprocess.run(['qlmanage', '-t', '-s', '2400', '-o', tmp, f], capture_output=True)
            im = Image.open(f + '.png')
            k = im.width / 13.333
            out = os.path.join(IMG, nome + '.png')
            im.crop((int(x0 * k), int(y0 * k), int(x1 * k), int(y1 * k))).save(out)
            fatti.append(out)
    return fatti


if __name__ == '__main__':
    print(navigazione())
    print(stati_1())
    for f in ritagli():
        print(f)
