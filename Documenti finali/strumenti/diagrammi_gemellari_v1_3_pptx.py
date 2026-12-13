# -*- coding: utf-8 -*-
"""Figure dell'analisi delle nascite gemellari v1.3 (12/12/2026), dalla proposta v0.9.

1. gem13_navigazione (PowerPoint modificabile + PNG): dal Riepilogo Atto alla pagina «Parto
   plurimo»; la conferma e la raccolta per nato stanno nella stessa pagina.
2. I ritagli delle slide di PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.9.pptx: img/gemellari/gem13_s*.png.
Le altre figure restano quelle della v1.2 (gem12_*).

    /Library/Developer/CommandLineTools/usr/bin/python3 diagrammi_gemellari_v1_3_pptx.py
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image
from pptx import Presentation

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from proposta_gemellari_pagina_pptx import (box, txt, freccia, MUTED,  # noqa: E402
                                            ROSSO, ROSSO_F, GRIGIO, GRIGIO_F,
                                            BLU, BLU_F, GIALLO, GIALLO_F, BIANCO)
import diagrammi_gemellari_v1_0_pptx as D10                         # noqa: E402

IMG = D10.IMG
PROPOSTA = os.path.join(os.path.dirname(QUI), 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.9.pptx')
nuova, nodo, etichetta, esporta = D10.nuova, D10.nodo, D10.etichetta, D10.esporta


def navigazione():
    prs, sl = nuova(13.333, 7.5)
    passi = [(0.2, 2.05, 'Maschera dei gemelli', 'compilazione come oggi', GRIGIO, GRIGIO_F),
             (2.55, 2.35, 'Riepilogo Atto · CONFERMA', '«la pratica verrà divisa in N atti»',
              GRIGIO, GRIGIO_F),
             (5.2, 2.5, 'Divisione automatica', 'N atti · N numeri · prenotazione', ROSSO,
              ROSSO_F),
             (8.0, 2.25, 'Riepilogo Atto · AVANTI', 'un pannello per nato · documenti e '
              'firmatari', ROSSO, ROSSO_F),
             (10.55, 2.6, 'Pagina «Parto plurimo»', 'card con chip · a destra la pagina del '
              'passo', ROSSO, BIANCO)]
    for i, (x, w, t, s, c, f) in enumerate(passi):
        nodo(sl, x, 0.4, w, 1.0, t, s, c, f, pt=11 if i < 4 else 12)
        if i:
            px, pw = passi[i - 1][0], passi[i - 1][1]
            freccia(sl, px + pw, 0.9, x, 0.9)
    etichetta(sl, 5.0, 1.45, 3.0, 'numeri o prenotazione non riusciti: avviso e RECUPERA NUMERI '
              'E PRENOTAZIONE', pt=7, col=ROSSO)
    etichetta(sl, 10.55, 1.45, 2.6, 'si apre anche dal dettaglio o dalla ricerca di un gemello',
              pt=7, col=MUTED)
    col = [(0.3, 'Testata (entrambi i casi)', GRIGIO, GRIGIO_F,
            ['Riquadro dello UC', 'Stato OTP ANSC', 'DEFINISCI IN SIPO (conferma)',
             'CANCELLA PRATICA (conferma)']),
           (3.4, 'A destra · stato omogeneo', ROSSO, ROSSO_F,
            ['Anteprima Atto · VALIDA', 'Firme dei dichiaranti', 'Attestazione di conformità',
             'Firma dell’Ufficiale di Stato Civile', 'Verifica in ANSC (modale)']),
           (6.9, 'A destra · stato eterogeneo', GIALLO, GIALLO_F,
            ['Dati per la WebApp', 'WebApp ANSC (esterna)', 'Recupero da ANSC']),
           (10.2, 'Card (entrambi i casi)', BLU, BLU_F,
            ['clic: seleziona il gemello', 'rilettura dello stato (R005)',
             'chip dalle tabelle dell’integrazione', 'aggiornata dall’esito di ogni passo'])]
    box(sl, 0.2, 2.15, 12.95, 5.05, '', fill=None, line=GRIGIO, dash=True)
    txt(sl, 0.3, 2.2, 8, 0.3, 'Nella pagina «Parto plurimo»: comandi, pagine di destra e card',
        pt=10, bold=True, col=ROSSO)
    for x, t, c, f, voci in col:
        nodo(sl, x, 2.6, 2.8, 0.5, t, None, c, f, pt=10)
        for i, v in enumerate(voci):
            est = 'esterna' in v or 'modale' in v
            nodo(sl, x + 0.15, 3.3 + i * 0.62, 2.5, 0.48, v, None, c, BIANCO, pt=9, tratt=est)
            if i and t.startswith('A destra') and 'modale' not in v:
                freccia(sl, x + 1.4, 3.3 + i * 0.62 - 0.14, x + 1.4, 3.3 + i * 0.62, col=c)
    etichetta(sl, 0.3, 6.82, 12.6, 'Stato omogeneo: le pagine del workflow standard si aprono a '
              'destra per il gemello selezionato · stato eterogeneo: gli atti si formano sulla '
              'WebApp e si recuperano in un passo', pt=7, col=MUTED)
    return esporta(prs, 'gem13_navigazione')


RITAGLI = {   # slide (1-based) della v0.9: (nome, x0, y0, x1, y1) in pollici
    3: ('gem13_s_riepilogo_prima', 0.25, 1.1, 13.1, 7.45),
    4: ('gem13_s_riepilogo_dopo', 0.25, 1.1, 13.1, 7.45),
    5: ('gem13_s_accordion', 0.35, 1.15, 13.05, 6.95),
    12: ('gem13_s_aggiornamento', 0.35, 1.2, 13.05, 6.95),
    13: ('gem13_s_chip_fonti', 0.35, 1.2, 13.0, 6.95),
    17: ('gem13_s_percorso', 0.35, 1.25, 12.95, 6.4),
}


def ritagli():
    fatti = []
    with tempfile.TemporaryDirectory() as tmp:
        for n, (nome, x0, y0, x1, y1) in RITAGLI.items():
            prs = Presentation(PROPOSTA)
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
    for f in ritagli():
        print(f)
