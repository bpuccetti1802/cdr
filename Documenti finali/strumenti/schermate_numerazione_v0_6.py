# -*- coding: utf-8 -*-
"""Schermate del PROCESSO_Numerazione-Comunale v0.6 (27/11/2026), sui servizi realizzati.

Dalla descrizione dei servizi di be-ansc-numerazione-comunale («SERVIZI numeratore.md»):
  · PUT /utilizza chiede l'identificativo nazionale (obbligatorio): la finestra lo chiede;
  · Scartato non è più finale: PUT /ritorna-disponibile lo riporta a Disponibile (icona
    «freccia» sulle righe scartate);
  · GET /riepilogo dà la situazione delle serie dell'anno precedente e del corrente: la
    pagina di ricerca la mostra in testa.
La mattonella del menu non cambia (pr_num_menu.png di schermate_processi_side.py).

    /Library/Developer/CommandLineTools/usr/bin/python3 schermate_numerazione_v0_6.py
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wireframe_bo as W                     # noqa: E402
from schermate_processi_side import (        # noqa: E402
    ANNO, BRICIOLE, C, IMG, L, SOTTO, X, idansc)

SERVIZIO = 'be-ansc-numerazione-comunale'


def ic_ritorna(dr, x, y, c=W.BLU):
    """Freccia circolare: lo scarto si annulla."""
    dr.arc([x, y, x + 14, y + 14], start=40, end=320, fill=c, width=2)
    dr.polygon([(x + 12, y - 1), (x + 15, y + 5), (x + 9, y + 5)], fill=c)


def _ritorna_su(dr, x_tab, y_tab, larghezze, col, righe_idx, alt=30):
    cx = x_tab + 10 + sum(larghezze[:col])
    for i in righe_idx:
        ic_ritorna(dr, cx, y_tab + 30 + i * alt + 8)


def richiesta(dest):
    im, dr, y = W.pagina(L, 960, BRICIOLE + ['Richiesta'], 'Numerazione comunale — richiesta',
                         distintivo=('OTP', True), sotto=SOTTO)
    y = W.riga_campi(dr, X, y, (C - 200) * 4 // 7, [('Anno', ANNO, 'select', 2),
                                                  ('Numero di elementi', '3', 'testo', 2)])
    W.bottoni_dx(dr, X + C, y - 52, [('RICHIEDI', W.BLU, True)])
    y += 2
    righe = [['90211', 'admin', '27/11/2026', ANNO, n, '—', '—', ('DISPONIBILE', W.VERDE),
              ['ok', 'no']] for n in ('118.402', '118.403', '118.404')]
    y = W.tabella(dr, X, y, C, ['ID richiesta', 'Operatore', 'Data richiesta', 'Anno',
                                'Numero', 'ID ANSC', 'Atto SIPO', 'Stato', 'Azioni'],
                  [110, 170, 130, 70, 100, 250, 110, 140, 112], righe)
    y = W.nota(dr, X, y + 4, C,
               'I tre numeri di un parto trigemino escono consecutivi: gli stacchi sono '
               'serializzati (POST /richiesta). La spunta segna il numero come Utilizzato '
               '(PUT /utilizza) e chiede l’identificativo nazionale, obbligatorio, e l’atto di '
               'SIPO, facoltativo; la croce lo segna come Scartato (PUT /scarta), dopo conferma. '
               'Uno scarto si annulla dalla pagina di ricerca (PUT /ritorna-disponibile). '
               'L’operatore della richiesta è oggi sempre «admin».')
    y += 6
    W.nota(dr, X, y, C,
           'Registrazione a posteriori di un numero usato sulla web app mentre SIPO non era '
           f'disponibile: il servizio {SERVIZIO} non ha ancora un’operazione per farla (OP-79 '
           'dell’analisi). La pagina la accoglierà quando l’operazione esisterà.', W.GIALLO)
    return W.salva(im, dest, 'pr6_num_richiesta.png')


def utilizzato(dest):
    larg, alt = 760, 350
    im = Image.new('RGB', (larg, alt), '#8a8d93')
    dr = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 30, 24, larg - 30, alt - 24
    dr.rounded_rectangle([x0, y0, x1, y1], radius=6, fill='white')
    dr.text((x0 + 24, y0 + 20), 'Segna come utilizzato', font=W.fnt(W.F_BLD, 18), fill=W.INK)
    dr.line([(x0, y0 + 56), (x1, y0 + 56)], fill=W.RIGA)
    y = W.riga_campi(dr, x0 + 24, y0 + 80, x1 - x0 - 48, [
        ('Anno', ANNO, 'lettura', 1), ('Numero comunale', '118.402', 'lettura', 1)])
    y = W.riga_campi(dr, x0 + 24, y + 14, x1 - x0 - 48, [
        ('Identificativo nazionale *', idansc('118.402'), 'testo', 3),
        ('Atto SIPO (facoltativo)', '4581330', 'testo', 2)])
    dr.text((x0 + 24, y + 6), 'L’identificativo nazionale è obbligatorio: PUT /utilizza lo '
            'registra sul numero.', font=W.fnt(W.F_ITA, 13), fill=W.MUTED)
    W.bottoni_dx(dr, x1 - 24, y + 40, [('ANNULLA', W.MUTED), ('CONFERMA', W.BLU, True)])
    dest = os.path.join(dest, 'pr6_num_utilizzato.png')
    im.save(dest)
    return dest


def ricerca(dest):
    im, dr, y = W.pagina(L, 1330, BRICIOLE + ['Ricerca e consultazione'],
                         'Numerazione comunale — ricerca e consultazione',
                         distintivo=('OTP', True), sotto=SOTTO)
    dr.text((X, y), 'Le serie (GET /riepilogo)', font=W.fnt(W.F_BLD, 15), fill=W.INK)
    y += 28
    y = W.tabella(dr, X, y, C, ['Anno', 'Prossimo numero', 'Disponibili', 'Utilizzati',
                                'Scartati', 'Buchi'],
                  [160, 220, 200, 200, 200, 212], [
                      ['2025', '139.877', '0', '2.311', '52', '137.512'],
                      [ANNO, '118.405', '4', '1.204', '37', '117.159']])
    y += 22
    y = W.pannello(dr, X, y, C, 'Filtri di ricerca (GET /ricerca)', alt=150)
    y = W.riga_campi(dr, X + 16, y + 6, C - 32, [
        ('Richieste da *', '27/11/2026', 'data', 3), ('Richieste a *', '27/11/2026', 'data', 3),
        ('Operatore', 'admin', 'select', 3), ('Stato', 'Tutti', 'select', 2),
        ('Numero', '', 'testo', 2), ('Atto SIPO', '', 'testo', 2)])
    y = W.bottoni_dx(dr, X + C - 16, y - 6, [('PULISCI', W.MUTED), ('CERCA', W.BLU, True)])
    y += 28
    larghezze = [100, 120, 120, 60, 90, 290, 100, 150, 162]
    y_tab = y
    y = W.tabella(dr, X, y, C,
                  ['ID richiesta', 'Operatore', 'Data richiesta', 'Anno', 'Numero', 'ID ANSC',
                   'Atto SIPO', 'Stato', 'Azioni'], larghezze, [
                      ['90211', 'admin', '27/11/2026', ANNO, '118.402', '—', '—',
                       ('DISPONIBILE', W.VERDE), ['ok', 'no']],
                      ['90207', 'admin', '27/11/2026', ANNO, '118.400', idansc('118.400'),
                       '4581270', ('UTILIZZATO', W.BLU), []],
                      ['90204', 'admin', '27/11/2026', ANNO, '118.399', '—', '—',
                       ('SCARTATO', W.MUTED), []],
                      ['90198', 'admin', '27/11/2026', ANNO, '118.398', idansc('118.398'),
                       '—', ('UTILIZZATO', W.BLU), []],
                  ])
    _ritorna_su(dr, X, y_tab, larghezze, 8, [2])
    y = W.paginazione(dr, X, y + 4, C, totale='37', pagine=8)
    y = W.nota(dr, X, y, C,
               'Prima la richiesta più recente, poi il numero; una colonna si ordina con un clic. '
               'Spunta e croce valgono sui soli numeri Disponibili, la freccia sui soli '
               'Scartati (PUT /ritorna-disponibile): il servizio non controlla lo stato di '
               'partenza, il vincolo lo pone la pagina. Lo stato Evento acquisito non compare: '
               'nessuna operazione lo imposta.')
    y += 6
    W.nota(dr, X, y, C,
           'I numeri degli atti formati in SIPO non sono in tabella: il concentratore li stacca '
           'con lo stacco diretto (POST /numeratore), che non li registra. Per questo il '
           'riepilogo li conta fra i buchi della serie (OP-106 dell’analisi). La creazione della '
           'riga di un anno nuovo non ha un’operazione: si fa a mano (OP-79).', W.GIALLO)
    return W.salva(im, dest, 'pr6_num_ricerca.png')


def disegna_tutte(dest=IMG):
    return [richiesta(dest), utilizzato(dest), ricerca(dest)]


if __name__ == '__main__':
    for f in disegna_tutte():
        print(f)
