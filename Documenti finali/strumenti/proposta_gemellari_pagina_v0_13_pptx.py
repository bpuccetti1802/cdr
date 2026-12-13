# -*- coding: utf-8 -*-
"""Proposta della pagina dei gemelli, v0.13 (13/12/2026), dal file reale della v0.12.

Decisione dell'utente: la tabella ANSC_SOGGETTO_ATTO non si crea. Il parto si legge in join
(vista V_ANSC_PARTO_PLURIMO su MATR_USR.ATTO, ATTO_NASCITA_SOGGETTO e ANSC_STATO_ATTO); alla
divisione si creano, per ogni atto, la riga di ANSC_STATO_ATTO già prenotata, i soggetti in
ANSC_SOGGETTO_IDENTIFICATIVI e i documenti da allegare in ALLEGATO. Cambiano solo i testi delle
slide 3, 12 e 15.

    /Library/Developer/CommandLineTools/usr/bin/python3 proposta_gemellari_pagina_v0_13_pptx.py
"""
import os

from pptx import Presentation

QUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(QUI)
IN = os.path.join(BASE, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.12.pptx')
OUT = os.path.join(BASE, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.13.pptx')

SOSTITUZIONI = [
    (3, '5. scrive ANSC_STATO_ATTO e ANSC_SOGGETTO_ATTO, una riga per gemello.',
     '5. registra per ogni atto la riga di ANSC_STATO_ATTO (idAnsc della prenotazione, 1 BOZZA, '
     'PRENOTATO), i soggetti in ANSC_SOGGETTO_IDENTIFICATIVI e i documenti da allegare in '
     'ALLEGATO.'),
    (12, 'ANSC_SOGGETTO_ATTO (parto, posizione, tipologia) · ',
     'V_ANSC_PARTO_PLURIMO (parto, posizione, tipologia e gemelli adiacenti, in join su '
     'MATR_USR.ATTO, ATTO_NASCITA_SOGGETTO e ANSC_STATO_ATTO) · '),
    (15, 'ANSC_SOGGETTO_ATTO: idAnsc confermato, idAnsc dei gemelli adiacenti, testo dell’atto '
     'firmato in ANSC',
     'ANSC_SOGGETTO_IDENTIFICATIVI: identificativo ANSC del nato · ANSC_PAYLOAD e '
     'ATTO_TESTO_FORMULATO: l’atto e il testo firmati in ANSC'),
]


def sostituisci(slide, vecchio, nuovo):
    n = 0
    for sh in slide.shapes:
        if not sh.has_text_frame:
            continue
        for p in sh.text_frame.paragraphs:
            testo = ''.join(r.text for r in p.runs)
            if vecchio not in testo:
                continue
            # il testo può stare su più run: si riscrive nel run in cui comincia
            inizio = testo.index(vecchio)
            pos = 0
            for i, r in enumerate(p.runs):
                if pos <= inizio < pos + len(r.text):
                    break
                pos += len(r.text)
            resto = testo[pos:].replace(vecchio, nuovo, 1)
            p.runs[i].text = resto
            for r in p.runs[i + 1:]:
                r.text = ''
            n += 1
    assert n == 1, (vecchio, n)


def main():
    prs = Presentation(IN)
    for numero, vecchio, nuovo in SOSTITUZIONI:
        sostituisci(prs.slides[numero - 1], vecchio, nuovo)
    prs.save(OUT)
    print('salvato', OUT)


if __name__ == '__main__':
    main()
