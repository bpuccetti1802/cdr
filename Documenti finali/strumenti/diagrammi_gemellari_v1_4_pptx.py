# -*- coding: utf-8 -*-
"""Figure dell'analisi delle nascite gemellari v1.4 (13/12/2026), dalla proposta v0.13.

1. gem14_navigazione (PowerPoint modificabile + PNG): AVANTI della pagina dei dati chiede la
   conferma della divisione; si atterra su «Parto plurimo», gemello 1, con a destra il suo
   Riepilogo.
2. gem14_erd (PowerPoint modificabile + PNG): le tabelle del parto plurimo senza
   ANSC_SOGGETTO_ATTO; il parto si legge in join con la vista V_ANSC_PARTO_PLURIMO.
3. I ritagli delle slide di PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.13.pptx: img/gemellari/gem14_s*.png.
Le figure degli stati restano quelle della v1.2 (gem12_stati_*).

    /Library/Developer/CommandLineTools/usr/bin/python3 diagrammi_gemellari_v1_4_pptx.py
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from proposta_gemellari_pagina_pptx import (box, txt, freccia, MUTED,  # noqa: E402
                                            ROSSO, ROSSO_F, GRIGIO, GRIGIO_F,
                                            BLU, BLU_F, GIALLO, GIALLO_F, BIANCO)
import diagrammi_gemellari_v1_0_pptx as D10                         # noqa: E402
import diagramma_workflow_pptx as B                                 # noqa: E402
from diagramma_annotazioni_erd_pptx import etichetta as et, lega, tabella   # noqa: E402

IMG = D10.IMG
PROPOSTA = os.path.join(os.path.dirname(QUI), 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.13.pptx')
nuova, nodo, etichetta, esporta = D10.nuova, D10.nodo, D10.etichetta, D10.esporta


def navigazione():
    prs, sl = nuova(13.333, 7.5)
    passi = [(0.2, 2.2, 'Inserimento dei dati', 'maschera dei gemelli · AVANTI', GRIGIO,
              GRIGIO_F),
             (2.75, 2.35, 'Conferma divisione', 'nati, tipologia e UC · CONFERMA', ROSSO,
              ROSSO_F),
             (5.45, 2.75, 'Divisione automatica', 'N atti · N numeri · prenotazione · righe '
              'dello store, soggetti, documenti', ROSSO, ROSSO_F),
             (8.55, 2.0, '«Parto plurimo»', 'gemello 1 selezionato', ROSSO, BIANCO),
             (10.9, 2.25, 'Riepilogo del gemello', 'documenti e firmatari · AVANTI', ROSSO,
              ROSSO_F)]
    for i, (x, w, t, s, c, f) in enumerate(passi):
        nodo(sl, x, 0.4, w, 1.0, t, s, c, f, pt=11)
        if i:
            px, pw = passi[i - 1][0], passi[i - 1][1]
            freccia(sl, px + pw, 0.9, x, 0.9)
    etichetta(sl, 5.3, 1.45, 3.1, 'numeri o prenotazione non riusciti: avviso e RECUPERA NUMERI '
              'E PRENOTAZIONE', pt=7, col=ROSSO)
    etichetta(sl, 2.6, 1.45, 2.6, 'ANNULLA: si resta sulla pagina dei dati', pt=7, col=MUTED)
    etichetta(sl, 8.4, 1.45, 2.3, 'si apre anche dal dettaglio o dalla ricerca di un gemello',
              pt=7, col=MUTED)
    etichetta(sl, 10.8, 1.45, 2.45, 'INDIETRO: pagina dei dati, sul gemello', pt=7, col=MUTED)
    col = [(0.3, 'Testata (entrambi i casi)', GRIGIO, GRIGIO_F,
            ['Riquadro dello UC', 'Stato OTP ANSC', 'DEFINISCI IN SIPO (conferma)',
             'CANCELLA PRATICA (conferma)']),
           (3.4, 'A destra · stato omogeneo', ROSSO, ROSSO_F,
            ['Riepilogo del gemello', 'Anteprima Atto · VALIDA', 'Firme dei dichiaranti',
             'Attestazione di conformità', 'Firma dell’Ufficiale di Stato Civile',
             'Verifica in ANSC (modale)']),
           (6.9, 'A destra · stato eterogeneo', GIALLO, GIALLO_F,
            ['Riepilogo del gemello', 'Dati per la WebApp', 'WebApp ANSC (esterna)',
             'Recupero da ANSC']),
           (10.2, 'Card (entrambi i casi)', BLU, BLU_F,
            ['clic: seleziona il gemello', 'rilettura dello stato (R005)',
             'chip dalle tabelle dell’integrazione', '6 chip (omogeneo) · 4 (eterogeneo)'])]
    box(sl, 0.2, 2.15, 12.95, 5.2, '', fill=None, line=GRIGIO, dash=True)
    txt(sl, 0.3, 2.2, 8, 0.3, 'Nella pagina «Parto plurimo»: comandi, pagine di destra e card',
        pt=10, bold=True, col=ROSSO)
    for x, t, c, f, voci in col:
        nodo(sl, x, 2.6, 2.8, 0.5, t, None, c, f, pt=10)
        for i, v in enumerate(voci):
            est = 'esterna' in v or 'modale' in v
            nodo(sl, x + 0.15, 3.25 + i * 0.6, 2.5, 0.46, v, None, c, BIANCO, pt=9, tratt=est)
            if i and t.startswith('A destra') and 'modale' not in v:
                freccia(sl, x + 1.4, 3.25 + i * 0.6 - 0.14, x + 1.4, 3.25 + i * 0.6, col=c)
    etichetta(sl, 0.3, 7.0, 12.6, 'Il primo passo di ogni gemello è il suo Riepilogo · stato '
              'omogeneo: poi le pagine del workflow standard · stato eterogeneo: l’atto si forma '
              'sulla WebApp e si recupera in un passo', pt=7, col=MUTED)
    return esporta(prs, 'gem14_navigazione')


def erd():
    W, H = 16.0, 9.0
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    sl.background.fill.solid()
    sl.background.fill.fore_color.rgb = B.rgb('ffffff')
    B.testo(sl, 0.3, 0.15, W - 0.6, 0.35, 'Parto plurimo: le righe create alla divisione e i '
            'loro legami', 15, True, '1b3a5c', PP_ALIGN.CENTER)
    B.testo(sl, 0.3, 0.5, W - 0.6, 0.25, 'Nessuna tabella nuova: per ogni atto una riga dello '
            'store, i soggetti e i documenti da allegare; il parto si legge in join', 9.5, False,
            B.MUTED, PP_ALIGN.CENTER, corsivo=True)
    grigio, blu, verde = B.PAL['grigio'][0], B.PAL['blu'][0], B.PAL['verde'][0]
    for x, w, t, c in ((0.3, 7.6, 'SIPO — stato civile', 'grigio'),
                       (8.2, 7.5, 'Integrazione con ANSC', 'blu')):
        s = B.riquadro(sl, x, 0.9, w, 7.75, c, [('', 6, False, None)],
                       forma=MSO_SHAPE.RECTANGLE, tratteggio=True)
        s.fill.background()
        B.testo(sl, x + 0.1, 0.95, w - 0.2, 0.2, t, 9, True, B.PAL[c][0])

    atto = tabella(sl, 0.6, 1.35, 3.3, 'grigio', 'ATTO', [
        ('PK', 'ID_ATTO'), ('FK', 'ID_LAVORAZIONE_PADRE  → ATTO'),
        ('', 'NUMERO_ATTO · ANNO · PARTE · SERIE'), ('', 'ID_STATO_PRATICA'),
    ], nota='gemello 1 = atto della pratica; 2…N puntano a lui')
    an = tabella(sl, 0.6, 3.45, 3.3, 'grigio', 'ATTO_NASCITA', [
        ('PK', 'ID_ATTO_NASCITA  = ATTO.ID_ATTO'), ('', 'FLG_PARTO_PLURIMO · N_TOT_GEMELLI'),
    ], nota='una per atto')
    ans = tabella(sl, 0.6, 4.9, 3.3, 'grigio', 'ATTO_NASCITA_SOGGETTO', [
        ('PK', 'ID'), ('FK', 'ID_ATTO_NASCITA  → ATTO_NASCITA'),
        ('', 'POS_GEMELLO · NOME · SESSO · DATA'), ('', 'FLG_NATO_MORTO · FLG_MORTO_PREDENUNCIA'),
        ('', 'ID_SOGGETTO_INTERESSATO'),
    ], nota='il nato e il suo stato')
    tf = tabella(sl, 4.3, 1.35, 3.3, 'grigio', 'ATTO_TESTO_FORMULATO', [
        ('PK', 'ID_ATTO_TESTO_FORMULATO'), ('UK', 'ID_ATTO  → ATTO'),
        ('', 'INTESTAZIONE · TESTO_CORPO_PRINCIPALE'), ('', 'TESTO_SPALLA · FIRMA'),
    ], nota='il testo dell’atto del gemello')
    al = tabella(sl, 4.3, 3.45, 3.3, 'grigio', 'ALLEGATO', [
        ('PK', 'ID_ALLEGATO'), ('', 'ID_ATTO_SIPO'), ('', 'TY_ALLEGATO · DS_TIPO_ALLEGATO'),
        ('', 'OJ_ALLEGATO · CD_STATO · ID_ANSC_ALLEGATO'),
    ], nota='i documenti da allegare, uno per riga')
    tabella(sl, 4.3, 5.4, 3.3, 'grigio', 'ALLEGATI_USECASE · SOGGETTI_USECASE', [
        ('', 'CD_USECASE · TY_ALLEGATO / CD_SOGGETTO'), ('', 'TY_PRESENZA · FG_FIRMATARIO …'),
    ], nota='configurazione: che cosa creare per l’UC')
    sogg = tabella(sl, 0.6, 7.1, 3.3, 'grigio', 'SOGGETTO', [('PK', 'ID_SOGGETTO')],
                   nota='del nato: solo dopo l’iscrizione ANPR')

    stato = tabella(sl, 8.5, 1.35, 3.4, 'blu', 'ANSC_STATO_ATTO', [
        ('PK', 'ID_ATTO_SIPO  = ATTO.ID_ATTO'), ('', 'ID_UC_ANSC · NUMERO_ATTO · ID_ANSC'),
        ('', 'ID_STATO · STATO · COD_FASE'), ('', 'COD_PAGINA_RIPRESA · ULTIMO_ERRORE · TS_UPD'),
    ], nota='una riga per gemello, creata alla divisione')
    audit = tabella(sl, 8.5, 3.45, 3.4, 'blu', 'ANSC_LOG_AUDIT · ANSC_PAYLOAD', [
        ('', 'ID_ATTO_SIPO'), ('', 'FASE · RICHIESTA · RISPOSTA / TXT_PAYLOAD'),
    ], nota='prenotazione sulla riga del gemello 1')
    si = tabella(sl, 12.2, 1.35, 3.3, 'blu', 'ANSC_SOGGETTO_IDENTIFICATIVI', [
        ('PK', 'ID_SOGGETTO_IDENTIFICATIVI'), ('', 'ID_ATTO_SIPO · ID_SOGGETTO_SIPO'),
        ('', 'ID_ANSC_SOGGETTO · COD_ESITO_RICERCA_ANSC'),
        ('', 'CD_SOGGETTO · TY_SOGGETTO · TY_PRESENZA'),
        ('', 'FG_DICHIARANTE · FG_FIRMATARIO'), ('', 'NOME · COGNOME · SESSO · DATA'),
    ], nota='i soggetti dell’atto: nato, genitori, dichiarante')
    fi = tabella(sl, 12.2, 3.85, 3.3, 'blu', 'FIRMATARI', [
        ('PK', 'ID_SOGGETTO_IDENTIFICATIVI'), ('', 'ID_ATTO_SIPO · TY_SOGGETTO'),
        ('', 'TY_FIRMA · CD_STATO_FIRMA'),
    ], nota='scritti da SALVA FIRMATARI nel Riepilogo')
    v = tabella(sl, 8.5, 5.4, 4.6, 'verde', 'V_ANSC_PARTO_PLURIMO', [
        ('', 'ID_PARTO = NVL(ID_LAVORAZIONE_PADRE, ID_ATTO)'),
        ('', 'ID_ATTO · ID_NASCITA_SOGGETTO · POS_GEMELLO'),
        ('', 'ID_TIPO_NASCITA  (dai due flag del nato)'),
        ('', 'ID_UC_ANSC · NUMERO_ATTO · ID_ANSC · ID_STATO · COD_FASE'),
        ('', 'ID_ANSC_GEMELLO_PREC / _SUCC  (LAG / LEAD)'),
        ('', 'NUMERO_GEMELLI  (COUNT sul parto)'),
    ], nota='join di ATTO, ATTO_NASCITA_SOGGETTO e ANSC_STATO_ATTO', nuova=True)

    lega(sl, an, 0, atto, 2, grigio)
    et(sl, 2.3, 3.15, '1:1', grigio, w=0.5)
    lega(sl, ans, 0, an, 2, grigio)
    et(sl, 2.3, 4.6, '1:N', grigio, w=0.5)
    lega(sl, tf, 1, atto, 3, grigio)
    et(sl, 3.85, 1.75, 'FK · 1:1', grigio, w=0.5)
    lega(sl, sogg, 0, ans, 2, grigio, tratteggio=True)
    et(sl, 2.3, 6.8, 'ID_SOGGETTO_INTERESSATO', grigio, w=1.6)
    lega(sl, al, 1, atto, 3, grigio, tratteggio=True)
    et(sl, 3.95, 3.05, 'ID_ATTO_SIPO · 1:N', grigio, w=1.2)
    lega(sl, stato, 0, atto, 0, blu, tratteggio=True)
    et(sl, 5.2, 0.98, 'ID_ATTO_SIPO per valore · 1:1', blu, w=2.2)
    lega(sl, audit, 0, stato, 2, blu)
    et(sl, 10.25, 3.1, '1:N', blu, w=0.5)
    lega(sl, si, 1, stato, 3, blu, tratteggio=True)
    et(sl, 11.25, 2.55, 'ID_ATTO_SIPO · 1:N', blu, w=1.1)
    lega(sl, fi, 0, si, 2, blu)
    et(sl, 13.9, 3.55, '1:0..1', blu, w=0.6)

    y = 8.35
    for k, (c, t) in enumerate((('verde', 'vista nuova'), ('blu', 'tabella dell’integrazione'),
                                ('grigio', 'tabella di SIPO'))):
        B.riquadro(sl, 8.5 + k * 2.4, y, 0.22, 0.14, c, [('', 6, False, None)],
                   forma=MSO_SHAPE.RECTANGLE)
        B.testo(sl, 8.78 + k * 2.4, y - 0.01, 2.1, 0.16, t, 8)
    B.testo(sl, 0.6, y - 0.01, 7.0, 0.18, 'linea piena = FK dichiarata · tratteggio = '
            'riferimento per valore', 8, False, B.MUTED, corsivo=True)
    percorso = os.path.join(IMG, 'gem14_erd.pptx')
    prs.save(percorso)
    subprocess.run(['qlmanage', '-t', '-s', '2400', '-o', IMG, percorso], capture_output=True)
    return percorso + '.png'


PIENA = (0.25, 1.1, 13.1, 7.45)
RITAGLI = {   # slide (1-based) della v0.13: (nome, x0, y0, x1, y1) in pollici
    3: ('gem14_s_conferma',) + PIENA,
    4: ('gem14_s_riepilogo',) + PIENA,
    5: ('gem14_s_anteprima',) + PIENA,
    6: ('gem14_s_firma_dich',) + PIENA,
    7: ('gem14_s_conformita',) + PIENA,
    8: ('gem14_s_firma_usc',) + PIENA,
    9: ('gem14_s_definisci', 2.3, 2.0, 11.1, 6.1),
    10: ('gem14_s_regole', 0.35, 1.15, 13.0, 7.2),
    11: ('gem14_s_aggiornamento', 0.35, 1.2, 13.05, 6.95),
    12: ('gem14_s_chip_fonti', 0.35, 1.2, 13.0, 6.95),
    13: ('gem14_s_riepilogo_2',) + PIENA,
    14: ('gem14_s_dati_webapp',) + PIENA,
    15: ('gem14_s_recupero',) + PIENA,
    16: ('gem14_s_esiti', 0.35, 1.15, 13.0, 7.2),
    17: ('gem14_s_percorso', 0.35, 1.25, 12.95, 6.4),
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
    print(erd())
    for f in ritagli():
        print(f)
