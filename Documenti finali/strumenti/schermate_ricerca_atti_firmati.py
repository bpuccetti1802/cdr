# -*- coding: utf-8 -*-
"""La ricerca degli atti firmati in ANSC (modalità 2) — ipotesi di schermata per
ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC v0.2 (03/12/2026).

La pagina è nuova, raggiunta dal menu iniziale di SIPO e realizzata con le tecnologie nuove
(Angular sulla libreria condivisa), non con Thymeleaf: per questo la cornice è quella di Roma
Capitale delle applicazioni nuove (wireframe_bo), non lo stile delle maschere di SIPO.

  · raf_ricerca.png    — criteri di ricerca e risultati (solo funzioni ANSC, R005)
  · raf_dettaglio.png  — la visualizzazione dell'atto in sola lettura

Nomi, codici fiscali e identificativi sono inventati.

    /Library/Developer/CommandLineTools/usr/bin/python3 schermate_ricerca_atti_firmati.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wireframe_bo as W                      # noqa: E402
from pagine_bo_recupero import testata_otp    # noqa: E402

L, X = 1240, 24
C = L - 2 * X
DEST = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img', 'ricerche_ansc')
BRICIOLE = ['Home', 'Stato Civile', 'Atti firmati in ANSC']
MENU = ('Home', 'Atti firmati in ANSC')


def pagina(alt, briciole, titolo, **k):
    im, dr, y = W.pagina(L, alt, briciole, titolo, **k)
    testata_otp(dr, 128)
    return im, dr, y


def ricerca(dest=DEST):
    im, dr, y = pagina(1500, BRICIOLE, 'Atti firmati in ANSC',
                       sotto='Ricerca degli atti chiusi: si consultano solo con le funzioni '
                             'di ANSC, in sola lettura.')
    y = W.schede(dr, X, y, C, ['Per atto', 'Per soggetto'], attiva=0)
    y = W.riga_campi(dr, X, y + 8, C, [
        ('Identificativo ANSC dell’atto', '', 'testo', 4),
        ('Numero comunale', '', 'testo', 2), ('Tipo evento', 'Nascita', 'select', 2),
        ('Formato dal', '01/03/2027', 'data', 2), ('Formato al', '13/03/2027', 'data', 2)])
    y = W.riga_campi(dr, X, y, C, [
        ('Comune di registrazione', 'ROMA', 'select', 4),
        ('Stato dell’atto', 'Firmati (5 FIRMATO DA USC)', 'select', 4),
        ('', None, 'testo', 4)])
    y = W.bottoni_dx(dr, X + C, y - 6, [('PULISCI', W.MUTED), ('CERCA', W.BLU, True)])
    y = W.nota(dr, X, y, C,
               'La ricerca interroga ANSC con R005 (consultazione sintetica degli eventi o dei '
               'soggetti) tramite il concentratore, con l’OTP della sessione. R005 non filtra '
               'per stato: il filtro sullo stato lo applica SIPO sulla risposta.')
    y += 4
    y = W.pannello(dr, X, y, C, 'Risultati — 4 atti')
    y = W.tabella(dr, X, y, C,
                  ['Identificativo ANSC', 'Numero', 'Formato il', 'Caso d’uso', 'Intestatario',
                   'Comune', 'Stato ANSC', 'In SIPO', 'Azioni'],
                  [150, 80, 100, 180, 190, 90, 150, 140, 112], [
                      ['2027-0091734-4812-058091', '004812', '13/03/2027', 'Dic_Nasc_008',
                       'KOWALSKA ZOFIA', 'ROMA', ('FIRMATO DA USC', W.VERDE),
                       ('PRESENTE', W.MUTED), ['vedi']],
                      ['2027-0091702-4790-058091', '004790', '11/03/2027', 'Dic_Nasc_001',
                       'GALLI SOFIA', 'ROMA', ('FIRMATO DA USC', W.VERDE),
                       ('PRESENTE', W.MUTED), ['vedi']],
                      ['2027-0091655-4761-058091', '004761', '08/03/2027', 'Dic_Nasc_002',
                       'FERRI LUCA', 'ROMA', ('FIRMATO DA USC', W.VERDE),
                       ('NON PRESENTE', W.GIALLO), ['vedi']],
                      ['2027-0091612-4733-058091', '004733', '05/03/2027', 'Dic_Nasc_001',
                       'MARINI ELENA', 'ROMA', ('FIRMATO DA USC', W.VERDE),
                       ('PRESENTE', W.MUTED), ['vedi']],
                  ])
    y = W.paginazione(dr, X, y + 4, C, totale='4', pagine=1)
    W.nota(dr, X, y - 4, C,
           'L’unica azione è l’occhio: apre la visualizzazione dell’atto, letta da ANSC. La '
           'colonna «In SIPO» è informativa e non porta alla pratica di SIPO: un atto firmato '
           'non si modifica da qui né dalle pagine dei registri.', W.GIALLO)
    return W.salva(im, dest, 'raf_ricerca.png', voci_menu=MENU)


def dettaglio(dest=DEST):
    im, dr, y = pagina(1300, BRICIOLE + ['Atto'],
                       'Atto ANSC 2027-0091734-4812-058091',
                       distintivo=('SOLA LETTURA', True),
                       sotto='Dati letti da ANSC all’apertura della pagina (R005, '
                             'consultazione dell’evento).')
    y = W.pannello(dr, X, y, C, 'L’atto in ANSC', alt=128)
    y = W.righe_etichette(dr, X + 16, y, [
        ('Identificativo ANSC', '2027-0091734-4812-058091'), ('Numero comunale', '004812'),
        ('Anno', '2027'), ('Caso d’uso', '11114000 · Dic_Nasc_008'),
        ('Stato', '5 FIRMATO DA USC'), ('Formato il', '13/03/2027 11:42'),
        ('Comune', 'ROMA'), ('Decorrenza', '13/03/2027'), ('Secretato', 'No')], C - 32)
    y += 14
    y = W.schede(dr, X, y, C, ['Dati dell’atto', 'Intestatari', 'Annotazioni',
                               'Documento'], attiva=0)
    y = W.accordion(dr, X, y, C, [(t, None) for t in (
        'Dati generali dell’evento', 'Madre', 'Padre', 'Soggetto (il nato)', 'Dichiarante',
        'Luogo e formazione')])
    y += 10
    y = W.nota(dr, X, y, C,
               'Le sezioni seguono il modello evento restituito da ANSC; nessun campo è '
               'modificabile. Il documento dell’atto si mostra con la funzione ANSC che lo '
               'produce (da verificare quale, per un atto firmato). Le correzioni di un atto '
               'firmato non partono da questa pagina.', W.GIALLO)
    W.bottoni_dx(dr, X + C, y, [('TORNA ALLA RICERCA', W.MUTED),
                                ('RILASCIA CERTIFICATO', W.BLU, True)])
    return W.salva(im, dest, 'raf_dettaglio.png', voci_menu=MENU)


if __name__ == '__main__':
    for f in (ricerca, dettaglio):
        print(f())
