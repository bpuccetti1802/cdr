# -*- coding: utf-8 -*-
"""Proposta della pagina dei gemelli, v0.12 (13/12/2026), dal file reale della v0.11.

Richiesta dell'utente: nella slide 3 (conferma della divisione) lo sfondo è la schermata vera
della pagina di inserimento dei dati, «Sorgenti Documentali/Immagini sipo/Parto plurimo/Plurimo
raccolta dati.png», al posto dello schema disegnato. Si rigenera la sola slide 3.

    /Library/Developer/CommandLineTools/usr/bin/python3 proposta_gemellari_pagina_v0_12_pptx.py
"""
import os
import sys

from pptx import Presentation
from pptx.util import Inches

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proposta_gemellari_pagina_pptx as P                           # noqa: E402
import proposta_gemellari_pagina_v0_8_pptx as P8                     # noqa: E402
import proposta_gemellari_pagina_v0_10_pptx as P10                   # noqa: E402
from proposta_gemellari_pagina_pptx import box, txt, GRIGIO, GIALLO  # noqa: E402

CARTELLA = os.path.dirname(P.OUT)
SRC = os.path.join(CARTELLA, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.11.pptx')
OUT = os.path.join(CARTELLA, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.12.pptx')
SFONDO = os.path.join(CARTELLA, '..', 'Sorgenti Documentali', 'Immagini sipo', 'Parto plurimo',
                      'Plurimo raccolta dati.png')
PX_W, PX_H = 425, 467                    # dimensioni della schermata
AVANTI_PX = (404, 454, 420, 463)         # riquadro del bottone AVANTI nella schermata


def pagina_dati(sl):
    """La schermata vera, centrata nell'area della pagina, velata come sotto una finestra."""
    ax, ay, aw, ah = 0.3, 1.15, 8.55, 6.2
    h = ah
    w = h * PX_W / PX_H
    x = ax + (aw - w) / 2
    box(sl, ax, ay, aw, ah, fill='f4f4f4', line=GRIGIO)
    sl.shapes.add_picture(SFONDO, Inches(x), Inches(ay), Inches(w), Inches(h))
    velo = box(sl, ax, ay, aw, ah, fill='000000', line=None)
    P10._trasparenza(velo, 55)
    x1, y1, x2, y2 = AVANTI_PX
    k = w / PX_W
    box(sl, x + x1 * k - 0.05, ay + y1 * k - 0.05, (x2 - x1) * k + 0.1, (y2 - y1) * k + 0.1,
        fill=None, line=GIALLO, lw=2.25)
    txt(sl, x + w + 0.05, ay + y1 * k - 0.1, 0.9, 0.3, '◀ AVANTI', pt=9, bold=True, col=GIALLO)


P10._pagina_dati = pagina_dati


def costruisci():
    if not os.path.exists(SFONDO):
        raise SystemExit('schermata non trovata: ' + SFONDO)
    prs = Presentation(SRC)
    if len(prs.slides) != 18:
        raise SystemExit('la v0.11 non ha 18 slide: controllare prima di procedere')
    vecchie = list(prs.slides._sldIdLst)
    P8.sostituisci_testo(prs.slides[0], 'v0.11', 'v0.12')
    P10.s_conferma(prs)
    P8.sostituisci_testo(prs.slides[-1], 'nel caso eterogeneo (slide 13-15)',
                         'nel caso eterogeneo (slide 13-16)')
    nuova = list(prs.slides._sldIdLst)[-1]
    ids = prs.slides._sldIdLst
    ids.remove(nuova)
    vecchie[2].addprevious(nuova)
    ids.remove(vecchie[2])
    prs.part.drop_rel(vecchie[2].rId)
    prs.save(OUT)
    return OUT


if __name__ == '__main__':
    print(costruisci())
