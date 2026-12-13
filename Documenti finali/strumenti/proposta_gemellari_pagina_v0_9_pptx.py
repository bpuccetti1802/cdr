# -*- coding: utf-8 -*-
"""Proposta della pagina dei gemelli, v0.9 (12/12/2026), dalla v0.8 approvata dall'utente.

Richiesta: spiegare come si ottengono i dati che tengono aggiornate le card della pagina
«Parto plurimo» mentre il workflow di firma va avanti. Due slide nuove dopo «Chip di stato e
cambio di gemello»: il meccanismo (chi scrive, chi rilegge, quando) e la fonte di ogni chip.
La slide 2 riceve una voce in più.

    /Library/Developer/CommandLineTools/usr/bin/python3 proposta_gemellari_pagina_v0_9_pptx.py
"""
import os
import sys

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proposta_gemellari_pagina_pptx as P                           # noqa: E402
import proposta_gemellari_pagina_v0_8_pptx as P8                     # noqa: E402
from proposta_gemellari_pagina_pptx import (box, txt, freccia, titolo, tabella, elenco,  # noqa
                                            ROSSO, ROSSO_F, INK, MUTED, GRIGIO, GRIGIO_F,
                                            VERDE, VERDE_F, BLU, BLU_F, GIALLO, GIALLO_F,
                                            BIANCO)

CARTELLA = os.path.dirname(P.OUT)
SRC = os.path.join(CARTELLA, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.8.pptx')
OUT = os.path.join(CARTELLA, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.9.pptx')


def nodo(sl, x, y, w, h, tit, righe, col, fondo, tratt=False):
    box(sl, x, y, w, h, '', fill=fondo, line=col, lw=1.25, dash=tratt,
        forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(sl, x + 0.1, y + 0.06, w - 0.2, h - 0.1,
        [(tit, {'bold': True, 'pt': 10, 'col': col})] + [(r, {'pt': 8}) for r in righe])


# ───────────────────────────────────────────── slide
def s_novita(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Che cosa cambia rispetto alla v0.7',
           'Documenti e firmatari dei nati nella pagina «Riepilogo Atto»; come si aggiornano le '
           'card')
    elenco(sl, 0.5, 1.4, 12.3, 5.8, [
        ('Niente più pagina a linguette.',
         'Il contenuto della slide «Riepilogo per gemello» della v0.7 entra nella pagina che '
         'SIPO già mostra per confermare la divisione, «Riepilogo Atto - Dichiarazione Nascita '
         'Figli Gemelli».'),
        ('Prima della conferma.',
         'Dati Atto, avviso «la pratica verrà divisa in N atti» e CONFERMA; i nati compaiono '
         'chiusi, perché i loro atti nascono con la divisione.'),
        ('Dopo la conferma: un accordion, un pannello per nato.',
         'Intestazione con nato, numero comunale, UC e stato; aperto, Documenti e Firmatari del '
         'Riepilogo standard sull’atto del gemello.'),
        ('AVANTI porta a «Parto plurimo».',
         'Si abilita quando ogni nato ha i documenti obbligatori e i firmatari salvati.'),
        ('Come si aggiornano le card.',
         'Le card sono la lettura delle tabelle dell’integrazione, che il concentratore aggiorna '
         'con l’esito di ogni chiamata ad ANSC; la pagina le rilegge in momenti precisi e '
         'non interroga ANSC a intervalli (slide 12 e 13).'),
        ('Invariato.',
         'Le pagine di destra dei due casi, DEFINISCI IN SIPO e CANCELLA PRATICA.'),
    ], pt=13)
    return sl


def s_aggiornamento(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Come si aggiornano le card',
           'La card non chiede nulla ad ANSC per disegnarsi: legge le tabelle dell’integrazione, '
           'che il concentratore aggiorna con l’esito di ogni passo')
    x, w = 0.4, 6.9
    nodo(sl, x, 1.35, w, 0.62, '1 · Pagina di destra: un pulsante del passo',
         ['VALIDA, CARICA FILE, AGGIORNA STATO, FIRMA, SÌ, RECUPERA DA ANSC; invia l’atto del '
          'gemello e il TS_UPD letto con la card'], ROSSO, ROSSO_F)
    nodo(sl, x, 2.27, w, 0.95, '2 · Concentratore (all-ansc-sipo)',
         ['controlla che la riga dell’atto non sia cambiata (TS_UPD); se è cambiata non chiama '
          'ANSC e risponde «stato cambiato»',
          'chiama ANSC e, con l’esito, scrive in una sola transazione: ANSC_STATO_ATTO '
          '(ID_STATO, STATO, COD_FASE, ULTIMO_ERRORE, TS_UPD), firmatari, ALLEGATO, '
          'ANSC_LOG_AUDIT'], BLU, BLU_F)
    nodo(sl, x, 3.52, w, 0.6, '3 · Risposta alla pagina',
         ['l’esito del passo e la riga aggiornata del gemello, nella stessa forma della lettura '
          'del parto: nessuna chiamata in più'], BLU, BLU_F)
    nodo(sl, x, 4.42, w, 0.75, '4 · Pagina «Parto plurimo»',
         ['sostituisce la card del gemello, ricalcola le chip e i comandi di testata '
          '(DEFINISCI IN SIPO, CANCELLA PRATICA) e apre a destra la pagina del passo successivo'],
         VERDE, VERDE_F)
    for y1, y2 in ((1.97, 2.27), (3.22, 3.52), (4.12, 4.42)):
        freccia(sl, x + w / 2, y1, x + w / 2, y2)
    nodo(sl, 7.65, 2.27, 1.15, 0.95, 'ANSC', ['R009, R006, R012, R007, R005'], GRIGIO,
         GRIGIO_F)
    freccia(sl, x + w, 2.62, 7.65, 2.62)
    freccia(sl, 7.65, 2.87, x + w, 2.87)
    nodo(sl, x, 5.47, w, 0.8, 'Ciò che cambia fuori da SIPO non arriva da solo',
         ['firma elettronica del dichiarante (R012), atto completato sulla WebApp (caso 2), un '
          'altro operatore sulla stessa pratica: si vede alla prossima rilettura, al clic sulla '
          'card, con AGGIORNA STATO o con RECUPERA DA ANSC'], GIALLO, GIALLO_F, tratt=True)
    tabella(sl, 9.05, 1.35, 3.95, [
        ['Quando la pagina rilegge', 'Che cosa · ANSC'],
        ['Apertura della pagina', 'tutte le card · R005 per ogni idAnsc'],
        ['Esito di un pulsante', 'la card del gemello · no, l’ha già scritta il concentratore'],
        ['Clic su una card', 'la card del gemello · R005 per il suo idAnsc'],
        ['AGGIORNA STATO (firma elettronica)', 'firmatari del gemello · R012 stato della presa '
         'visione'],
        ['RECUPERA DA ANSC (caso 2)', 'la card del gemello · R005'],
        ['DEFINISCI IN SIPO', 'tutte le card · no'],
        ['Risposta «stato cambiato»', 'la card del gemello · no'],
    ], [1.7, 2.25], pt=8, h_riga=0.6)
    txt(sl, 9.05, 6.45, 3.95, 0.9, [('Niente polling.', {'bold': True, 'pt': 9}),
                                   ('La pagina non interroga ANSC a intervalli: ogni lettura '
                                    'nasce da un gesto dell’operatore.', {'pt': 8,
                                                                          'col': MUTED})])
    return sl


def s_fonti(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Da dove viene ogni chip',
           'Una sola interrogazione dà tutte le card del parto; la stessa, filtrata sull’atto, '
           'ne dà una')
    tabella(sl, 0.4, 1.3, 12.55, [
        ['Chip', 'Verde quando', 'Di turno quando', 'Chi scrive il dato, e quando'],
        ['Validato', 'ID_STATO 2, 4, 11 o 5', 'ID_STATO 1 BOZZA (o 0 dopo TORNA ALLA '
         'COMPILAZIONE)', 'concentratore, esito di VALIDA (R009): ID_STATO 2, COD_FASE VALIDATO'],
        ['Firme dichiaranti', 'ID_STATO 4, 11 o 5; tratteggiata se l’atto non ha dichiaranti',
         'ID_STATO 2 con dichiaranti; la nota dice «firme n di m»', 'concentratore: CARICA FILE '
         '(R006) e AGGIORNA STATO (R012) scrivono firmatari.CD_STATO_FIRMA; CONTINUA rilegge con '
         'R005 e scrive ID_STATO 4'],
        ['Conformità', 'ID_STATO 11 o 5; «non serve» se l’atto non ha documenti in ALLEGATO',
         'firme raccolte e documenti da attestare', 'concentratore, FIRMA dell’attestazione '
         '(R007): ID_STATO 11'],
        ['Firmato USC', 'ID_STATO 5', 'passi precedenti conclusi', 'concentratore, SÌ della Firma '
         'dell’USC (R007): ID_STATO 5, COD_FASE FIRMATO'],
        ['Definito in SIPO', 'MATR_USR.ATTO.ID_STATO_PRATICA 2', 'ID_STATO 5 e pratica 1',
         '/finalizzaAtto, lanciata da DEFINISCI IN SIPO'],
        ['Da fare in WebApp (caso 2)', 'atto recuperato a 5 FIRMATO DA USC', 'COD_FASE '
         'PRENOTATO', 'concentratore, RECUPERA DA ANSC (R005)'],
        ['Recuperato da ANSC (caso 2)', 'COD_FASE RECUPERATO', 'atto firmato sulla WebApp, non '
         'ancora recuperato', 'concentratore, RECUPERA DA ANSC: ID_STATO 5, COD_FASE RECUPERATO'],
        ['Qualsiasi, rossa con la croce', '—', 'ANSC_STATO_ATTO.ULTIMO_ERRORE valorizzato sul '
         'passo di turno', 'concentratore, esito incerto o errore; lo azzera il primo esito '
         'positivo successivo'],
    ], [2.0, 3.0, 3.1, 4.45], pt=9, h_riga=0.5)
    txt(sl, 0.4, 6.05, 12.55, 1.2, [
        ('Le tabelle della lettura.', {'bold': True, 'pt': 10}),
        ('ANSC_SOGGETTO_ATTO (parto, posizione, tipologia) · ANSC_STATO_ATTO (ID_STATO, STATO, '
         'COD_FASE, NUMERO_ATTO, ID_ANSC, ULTIMO_ERRORE, TS_UPD) · MATR_USR.ATTO '
         '(ID_STATO_PRATICA) · firmatari (dichiaranti e firme raccolte) · MATR_USR.ALLEGATO '
         '(documenti da attestare). Le chip si calcolano da queste colonne, sempre con le '
         'stesse regole, in un solo punto del codice.', {'pt': 9, 'col': MUTED})])
    return sl


def costruisci():
    prs = Presentation(SRC)
    if len(prs.slides) != 16:
        raise SystemExit('la v0.8 non ha 16 slide: controllare prima di procedere')
    vecchie = list(prs.slides._sldIdLst)
    P8.sostituisci_testo(prs.slides[0], 'v0.8', 'v0.9')
    for f in (s_novita, s_aggiornamento, s_fonti):
        f(prs)
    nuove = list(prs.slides._sldIdLst)[16:]
    ids = prs.slides._sldIdLst
    for e in list(ids):
        ids.remove(e)
    # 1 titolo · 2 novità · 3-5 Riepilogo Atto · 6-11 caso omogeneo · 12-13 aggiornamento delle
    # card · 14-16 caso eterogeneo · 17 percorso · 18 punti
    tieni = [vecchie[0], nuove[0]] + vecchie[2:11] + nuove[1:] + vecchie[11:]
    for e in tieni:
        ids.append(e)
    prs.part.drop_rel(vecchie[1].rId)
    prs.save(OUT)
    return OUT


if __name__ == '__main__':
    print(costruisci())
