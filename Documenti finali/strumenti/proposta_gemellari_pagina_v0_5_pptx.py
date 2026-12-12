# -*- coding: utf-8 -*-
"""Proposta della pagina dei gemelli, v0.5 (11/12/2026), dal FILE REALE della v0.4 (ritoccato a
mano dall'utente: non rieseguire proposta_gemellari_pagina_v0_4_pptx.py).

Richieste dell'utente per i gemelli in stato omogeneo (caso 1), riusando il più possibile il
workflow SIPO-ANSC standard:
  1. il Riepilogo ha una linguetta per gemello («Gemello k · nome») con documenti e firmatari,
     come nel workflow standard; la divisione avviene PRIMA (decisione dell'11/12), così
     documenti e firmatari si registrano sull'atto di ciascun gemello; salvataggio per linguetta;
     le mancanze si trattano come nel Riepilogo standard (non si prosegue);
  2. la pagina «Gemelli del parto»:
     - CANCELLA PRATICA attivo solo se nessun atto è firmato dall'USC;
     - DEFINISCI IN SIPO salva in SIPO gli atti conclusi in ANSC; se non tutti sono firmati,
       un messaggio di conferma e si prosegue;
     - RECUPERA PRATICA riporta alla pagina dell'atto non concluso da terminare;
     - a sinistra card più piccole, senza pulsanti, con chip di stato;
     - a destra, in sequenza, le pagine di SIPO del workflow (validazione, firme dei
       dichiaranti, conformità, firma USC), che aggiornano le chip;
     - si cambia gemello dalla card; i gemelli possono essere in stati diversi;
     - eliminato RIEPILOGO NUMERI.
Le slide del caso 2 (stato eterogeneo) restano quelle della v0.4: saranno riviste a parte.

    /Library/Developer/CommandLineTools/usr/bin/python3 proposta_gemellari_pagina_v0_5_pptx.py
"""
import os
import sys

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proposta_gemellari_pagina_pptx as P                           # noqa: E402
import proposta_gemellari_pagina_v0_4_pptx as P4                     # noqa: E402
from proposta_gemellari_pagina_pptx import (box, txt, freccia, titolo, elenco, btn, pill,  # noqa
                                            tabella, testata, ROSSO, ROSSO_F, INK, MUTED,
                                            GRIGIO, GRIGIO_F, VERDE, VERDE_F, BLU, BLU_F,
                                            GIALLO, GIALLO_F, BIANCO)

CARTELLA = os.path.dirname(P.OUT)
SRC = os.path.join(CARTELLA, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.4.pptx')
OUT = os.path.join(CARTELLA, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.5.pptx')

G1 = P4.G1
CASO = 'stato omogeneo · stesso UC 11111000 · numeri e prenotazione alla divisione'
CHIP = ['Validato', 'Firme dichiaranti', 'Conformità', 'Firmato USC', 'Definito in SIPO']
PAGINE = ['Anteprima · Validazione', 'Firme dei dichiaranti', 'Attestazione di conformità',
          'Firma dell’USC']
LX, LW = 0.3, 3.2            # colonna delle card
RX, RY, RW, RH = 3.65, 2.3, 9.38, 5.1   # area delle pagine


def comandi(cancella, definisci, recupera=True):
    return [('RECUPERA PRATICA', recupera, False), ('DEFINISCI IN SIPO', definisci, definisci),
            ('CANCELLA PRATICA', cancella, False)]


# ───────────────────────────────────────────── card piccola con chip
def chip(sl, x, y, w, t, st, h=0.22):
    if st == 'fatto':
        return pill(sl, x, y, w, '✓ ' + t, VERDE, VERDE_F, pt=6, h=h)
    if st == 'corso':
        return pill(sl, x, y, w, '● ' + t, ROSSO, ROSSO_F, pt=6, h=h)
    if st == 'nonserve':
        return box(sl, x, y, w, h, t + ': non serve', fill=BIANCO, line=GRIGIO, col=GRIGIO,
                   pt=6, it=True, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE,
                   forma=MSO_SHAPE.ROUNDED_RECTANGLE, marg=0.01, dash=True)
    if st == 'errore':
        return box(sl, x, y, w, h, '✕ ' + t, fill=ROSSO, line=ROSSO, col=BIANCO, pt=6,
                   bold=True, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE,
                   forma=MSO_SHAPE.ROUNDED_RECTANGLE, marg=0.01)
    return pill(sl, x, y, w, t, GRIGIO, BIANCO, pt=6, h=h)


def mini(sl, y, g, stati, sel=False, nota=None, h=1.42):
    x, w = LX, LW
    pos, nome, sesso, tip, uc, num, ida = g
    box(sl, x, y, w, h, fill='fffafb' if sel else BIANCO, line=ROSSO if sel else GRIGIO,
        lw=2.25 if sel else 0.75, forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(sl, x + 0.08, y + 0.05, 1.9, 0.22, 'Gemello ' + pos + ' · ' + sesso, pt=9, bold=True)
    txt(sl, x + 0.08, y + 0.26, 2.1, 0.2, nome, pt=7, col=MUTED)
    txt(sl, x + w - 1.1, y + 0.04, 1.02, 0.15, 'n. comunale', pt=6, col=MUTED, al=PP_ALIGN.RIGHT)
    txt(sl, x + w - 1.1, y + 0.15, 1.02, 0.3, num, pt=15, bold=True, col=ROSSO,
        al=PP_ALIGN.RIGHT)
    P4.idansc(sl, x + 0.08, y + 0.48, w - 0.16, ida, pt=6)
    cw = (w - 0.16 - 0.08) / 3
    for i, (t, st) in enumerate(zip(CHIP, stati)):
        r, c = divmod(i, 3)
        chip(sl, x + 0.08 + c * (cw + 0.04), y + 0.78 + r * 0.28, cw, t, st)
    if nota:
        txt(sl, x + 0.08, y + 1.28, w - 0.16, 0.13, nota, pt=6, col=MUTED, it=True)


def colonna(sl, stati, sel, note=(None, None, None)):
    for k in range(3):
        mini(sl, 2.3 + k * 1.52, G1[k], stati[k], sel=(k == sel), nota=note[k])


# ───────────────────────────────────────────── area di destra: la pagina del passo
def area(sl, tit, corrente, fatti=()):
    """Cornice della pagina SIPO di destra con la sequenza delle quattro pagine in testa."""
    box(sl, RX, RY, RW, RH, fill=BIANCO, line=GRIGIO)
    x = RX + 0.12
    pw = (RW - 0.24 - 3 * 0.18) / 4
    for i, t in enumerate(PAGINE):
        if i == corrente:
            pill(sl, x, RY + 0.1, pw, t, BIANCO, ROSSO, pt=7, h=0.26)
        elif i in fatti or i < corrente:
            pill(sl, x, RY + 0.1, pw, '✓ ' + t, VERDE, VERDE_F, pt=7, h=0.26)
        else:
            pill(sl, x, RY + 0.1, pw, t, GRIGIO, BIANCO, pt=7, h=0.26)
        if i < 3:
            txt(sl, x + pw, RY + 0.1, 0.18, 0.26, '›', pt=12, bold=True, col=MUTED,
                al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE)
        x += pw + 0.18
    txt(sl, RX + 0.12, RY + 0.45, RW - 0.24, 0.28, tit, pt=12, bold=True)
    box(sl, RX + 0.12, RY + 0.75, RW - 0.24, 0.01, fill=GRIGIO, line=None)
    return RX + 0.12, RY + 0.85, RW - 0.24


def piede(sl, bottoni, nota=None):
    y = RY + RH - 0.42
    box(sl, RX + 0.12, y - 0.06, RW - 0.24, 0.01, fill=GRIGIO, line=None)
    xb = RX + RW - 0.12
    for t, att, prim in reversed(bottoni):
        bw = 0.25 + 0.075 * len(t)
        xb -= bw
        btn(sl, xb, y, bw, t, att, prim, h=0.28)
        xb -= 0.1
    if nota:
        txt(sl, RX + 0.12, y - 0.02, xb - RX - 0.2, 0.32, nota, pt=7, col=MUTED, it=True,
            anc=MSO_ANCHOR.MIDDLE)


def sezione(sl, x, y, w, t):
    P4.sezione(sl, x, y, w, t)


def pagina_base(sl, tit, sotto, stati, sel, cancella, definisci, note=(None, None, None)):
    sl_ = sl
    titolo(sl_, tit, sotto)
    testata(sl_, 1.15, CASO, comandi(cancella, definisci))
    colonna(sl_, stati, sel, note)


# ───────────────────────────────────────────── slide
def s_richieste(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Che cosa cambia rispetto alla v0.4',
           'Gemelli in stato omogeneo (stesso UC) · il workflow SIPO-ANSC standard riusato il più '
           'possibile')
    tabella(sl, 0.4, 1.25, 12.5, [
        ['Richiesta', 'Come è recepita'],
        ['Riepilogo con una linguetta per gemello',
         'La divisione avviene prima: dopo la conferma di oggi («la pratica verrà divisa in N '
         'atti») il Riepilogo mostra una linguetta «Gemello k · nome» per ciascun atto, con '
         'documenti e firmatari come nel Riepilogo standard. Si salva per linguetta; con un '
         'documento obbligatorio mancante non si prosegue, come nel workflow standard.'],
        ['CANCELLA PRATICA', 'Attivo solo se nessun atto del parto è firmato dall’USC.'],
        ['DEFINISCI IN SIPO', 'Nuovo comando di testata: definisce in SIPO (/finalizzaAtto) gli '
         'atti FIRMATI DA USC non ancora definiti. Se non tutti sono firmati chiede conferma e '
         'prosegue con quelli firmati.'],
        ['RECUPERA PRATICA', 'Seleziona il primo gemello non concluso e apre a destra la pagina '
         'del passo a cui si è fermato.'],
        ['Card più piccole, senza pulsanti', 'Nome, numero comunale, idAnsc e cinque chip di '
         'stato: Validato · Firme dichiaranti · Conformità · Firmato USC · Definito in SIPO.'],
        ['A destra le pagine di SIPO', 'Le pagine del workflow standard in sequenza: Anteprima · '
         'Validazione, Firme dei dichiaranti, Attestazione di conformità, Firma dell’USC. Ogni '
         'esito aggiorna le chip della card.'],
        ['Cambio di gemello', 'Clic sulla card: a destra si apre la pagina del passo di quel '
         'gemello. I gemelli possono essere in stati diversi.'],
        ['RIEPILOGO NUMERI', 'Eliminato: numero comunale e idAnsc stanno sulle card.'],
    ], [3.2, 9.3], pt=10, h_riga=0.6)


def s_riepilogo(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Riepilogo per gemello', 'Dopo la conferma della divisione · una linguetta per '
           'gemello · documenti e firmatari come nel Riepilogo standard')
    box(sl, 0.3, 1.2, 12.73, 6.15, fill=BIANCO, line=GRIGIO)
    txt(sl, 0.45, 1.27, 8, 0.25, 'Riepilogo atto di nascita · parto plurimo (3 nati)', pt=10,
        bold=True)
    box(sl, 0.45, 1.58, 12.43, 0.5, [
        ('La pratica è stata divisa in 3 atti, uno per ogni nato', {'bold': True, 'pt': 9}),
        ('Numeri comunali 13617 · 13618 · 13619 assegnati, atti prenotati in ANSC. Per ciascun '
         'gemello carica i documenti previsti dal suo UC e indica chi firma.', {'pt': 8})],
        fill=VERDE_F, line=VERDE, marg=0.06)
    # linguette
    x = 0.45
    for k, g in enumerate(G1):
        t = 'GEMELLO ' + g[0] + ' · ' + g[1].split('— ')[1]
        w = 0.3 + 0.075 * len(t)
        box(sl, x, 2.2, w, 0.32, t, fill=ROSSO if k == 0 else BIANCO, line=ROSSO,
            col=BIANCO if k == 0 else ROSSO, pt=8, bold=True, al=PP_ALIGN.CENTER,
            anc=MSO_ANCHOR.MIDDLE, marg=0.02)
        x += w + 0.08
    box(sl, 0.45, 2.52, 12.43, 0.01, fill=ROSSO, line=None)
    # documenti
    box(sl, 0.55, 2.65, 12.23, 1.55, fill='fbfbfb', line=GRIGIO)
    txt(sl, 0.65, 2.68, 3, 0.22, 'Documenti', pt=9, bold=True, col=MUTED)
    txt(sl, 0.75, 2.92, 6, 0.2, 'La dimensione del file non può superare 10 MB.', pt=7,
        col=MUTED)
    for i, (doc, file_, stato, obbl) in enumerate((
            ('Attestazione di nascita', 'attestazione_nascita_gemello1.pdf', 'Caricato in SIPO',
             True),
            ('Documento di identità del dichiarante', 'documento_dichiarante.pdf',
             'Caricato in SIPO', False))):
        yy = 3.2 + i * 0.45
        txt(sl, 0.75, yy, 3.2, 0.25, doc + (' *' if obbl else ''), pt=8)
        box(sl, 4.1, yy - 0.02, 0.28, 0.28, '+', fill=ROSSO, line=ROSSO, col=BIANCO, pt=10,
            bold=True, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE, forma=MSO_SHAPE.OVAL, marg=0)
        txt(sl, 4.5, yy, 3.6, 0.25, file_, pt=8, col=ROSSO)
        box(sl, 8.3, yy - 0.02, 0.28, 0.28, '🗑', fill=BIANCO, line=ROSSO, col=ROSSO, pt=8,
            al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE, marg=0)
        txt(sl, 8.7, yy, 2.5, 0.25, stato, pt=8, col=MUTED)
    # firmatari
    box(sl, 0.55, 4.3, 12.23, 1.6, fill='fbfbfb', line=GRIGIO)
    txt(sl, 0.65, 4.33, 3, 0.22, 'Firmatari', pt=9, bold=True, col=MUTED)
    for i, (ruolo, nome, on) in enumerate((('Madre', 'COGNOME NOME', True),
                                          ('Padre', 'COGNOME NOME', False),
                                          ('Dichiarante', 'COGNOME NOME (il padre)', True))):
        yy = 4.6 + i * 0.28
        P4.spunta(sl, 0.75, yy, ruolo, on, w=1.4)
        txt(sl, 2.3, yy, 3, 0.22, nome, pt=8)
    btn(sl, 0.75, 5.5, 1.5, 'SALVA FIRMATARI', True, True, h=0.28)
    txt(sl, 2.4, 5.5, 6, 0.28, 'salva i firmatari della sola linguetta attiva', pt=7, col=MUTED,
        it=True, anc=MSO_ANCHOR.MIDDLE)
    # verifica
    box(sl, 0.45, 6.0, 10.6, 0.88, [
        ('Prima di proseguire: mancano documenti obbligatori', {'bold': True, 'pt': 9}),
        ('Gemello 3 · COGNOME NOME: manca il documento obbligatorio «Attestazione di nascita».',
         {'pt': 8}),
        ('Si prosegue quando ogni gemello ha i documenti obbligatori del suo UC, come nel '
         'Riepilogo standard.', {'pt': 8, 'col': MUTED, 'it': True})],
        fill=GIALLO_F, line=GIALLO, marg=0.08)
    btn(sl, 11.25, 6.3, 1.6, 'CONFERMA', False, False, h=0.32, pt=9)


def s_validazione(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    pagina_base(sl, 'Gemelli del parto · Anteprima · Validazione',
                'Gemello 3 selezionato, in bozza: la validazione parte all’apertura della pagina '
                '· nessun atto firmato dall’USC, CANCELLA PRATICA attivo',
                [('fatto', 'corso', 'dafare', 'dafare', 'dafare'),
                 ('fatto', 'dafare', 'dafare', 'dafare', 'dafare'),
                 ('corso', 'dafare', 'dafare', 'dafare', 'dafare')], 2, True, False)
    x, y, w = area(sl, 'Anteprima · Validazione · gemello 3 · n. 13619', 0)
    wl = 4.35
    txt(sl, x, y, wl, 0.2, 'Testo dell’atto (composizioneCompleta)', pt=8, bold=True,
        col=ROSSO)
    box(sl, x, y + 0.24, wl, 2.85, [
        ('ATTO DI NASCITA n. 13619 · parte I · serie A', {'bold': True, 'pt': 7}),
        ('L’anno duemilaventisei, addì diciotto del mese di novembre, nella casa comunale, '
         'avanti a me, Ufficiale dello Stato Civile, è comparso COGNOME NOME, il quale mi ha '
         'dichiarato che il giorno diciotto novembre alle ore 10.43, nel Policlinico, dalla sua '
         'unione con COGNOME NOME è nata una bambina, terza di un parto gemellare [formula 36] …',
         {'pt': 7}),
        ('Gli atti dei fratelli: 2026-10527618-13617-058091, 2026-10527619-13618-058091.',
         {'pt': 7, 'col': BLU}), ('…', {'pt': 7})],
        fill=GRIGIO_F, line=GRIGIO, marg=0.08)
    xr, wr = x + wl + 0.2, w - wl - 0.2
    txt(sl, xr, y, wr, 0.2, 'Modello evento per sezioni', pt=8, bold=True, col=ROSSO)
    for i, (sez, st) in enumerate((('Formazione atto', 'ok'), ('Dati generali', 'ok'),
                                   ('Soggetto', 'ok'), ('Madre', 'ok'), ('Padre', 'ok'),
                                   ('Dichiarante', 'ok'), ('Dati di nascita', 'w'),
                                   ('Allegati · 2 Inseriti (R001)', 'ok'))):
        yy = y + 0.25 + i * 0.22
        c, f, s = ((VERDE, VERDE_F, '✓') if st == 'ok' else (GIALLO, GIALLO_F, '!'))
        box(sl, xr, yy, wr, 0.2, s + '  ' + sez, fill=f, line=c, pt=7, marg=0.04,
            anc=MSO_ANCHOR.MIDDLE)
    box(sl, xr, y + 2.08, wr, 1.0, [
        ('Esito di ANSC (R009) · anomalie superabili', {'bold': True, 'pt': 8, 'col': GIALLO}),
        ('W · evento.datiDiNascita.oraNascita · ora di nascita successiva a quella del gemello '
         'successivo', {'pt': 7}),
        ('Solo l’USC può forzare: seconda R009 con il forcingCode.', {'pt': 7, 'col': MUTED,
                                                                       'it': True})],
        fill=GIALLO_F, line=GIALLO, marg=0.06)
    piede(sl, [('TORNA AI DATI', True, False), ('FORZA LA VALIDAZIONE', True, False),
               ('PROSEGUI', False, False)],
          nota='Esito positivo: CONFERMATO, chip «Validato» verde, PROSEGUI apre le firme')


def s_firma_dich(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    pagina_base(sl, 'Gemelli del parto · Firme dei dichiaranti',
                'Gemello 1 concluso e definito · gemello 2 selezionato, validato · gemello 3 in '
                'bozza · CANCELLA PRATICA inibito (un atto è firmato dall’USC)',
                [('fatto', 'fatto', 'nonserve', 'fatto', 'fatto'),
                 ('fatto', 'corso', 'dafare', 'dafare', 'dafare'),
                 ('dafare', 'dafare', 'dafare', 'dafare', 'dafare')], 1, False, False,
                note=('2 DEFINITO il 18/11 alle 12.10', None, None))
    x, y, w = area(sl, 'Firme dei dichiaranti · gemello 2 · n. 13618', 1)
    txt(sl, x, y, w, 0.2, 'Dichiaranti dal Riepilogo: 2 · ciascuno firma in modo elettronico '
        'o su carta', pt=8, col=MUTED)
    for k, (chi, el, stato, col) in enumerate((
            ('Padre · COGNOME NOME · CF ****************', True,
             'Link inviato a p****@****.it alle 11.20 · in attesa della presa visione', GIALLO),
            ('Madre · COGNOME NOME · CF ****************', False,
             'Modulo stampato · file firmato caricato: firma_madre.pdf', VERDE))):
        yy = y + 0.28 + k * 1.3
        box(sl, x, yy, w, 1.2, fill='fbfbfb', line=GRIGIO)
        txt(sl, x + 0.1, yy + 0.05, 5, 0.22, chi, pt=9, bold=True)
        P4.radio(sl, x + 0.1, yy + 0.32, 'Firma elettronica (R012)', el)
        P4.radio(sl, x + 3.0, yy + 0.32, 'Firma su carta (R006)', not el)
        if el:
            P4.campo(sl, x + 0.1, yy + 0.6, 4.6, 'Email del dichiarante', 'p****@****.it',
                     we=1.4)
            btn(sl, x + 4.8, yy + 0.6, 1.0, 'INVIA LINK', False, h=0.22, pt=7)
            btn(sl, x + 5.9, yy + 0.6, 1.3, 'AGGIORNA STATO', True, h=0.22, pt=7)
        else:
            btn(sl, x + 0.1, yy + 0.6, 1.4, 'STAMPA MODULO', True, h=0.22, pt=7)
            btn(sl, x + 1.6, yy + 0.6, 1.9, 'CARICA FILE FIRMATO', True, h=0.22, pt=7)
        pill(sl, x + 0.1, yy + 0.9, w - 0.2, stato, col, GIALLO_F if col == GIALLO else VERDE_F,
             pt=7, h=0.22)
    txt(sl, x, y + 2.95, w, 0.45, [
        ('Con una firma su carta si abilita l’Attestazione di conformità; altrimenti la '
         'Firma dell’USC.', {'pt': 8, 'bold': True}),
        ('Nessun dichiarante: la pagina lo dice e PROSEGUI apre la firma dell’USC.',
         {'pt': 8, 'col': MUTED})])
    piede(sl, [('TORNA AI DATI', True, False), ('CONFERMA LE FIRME', False, False)],
          nota='Si abilita a firme complete · esito: chip «Firme dichiaranti» verde')


def s_conformita(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    pagina_base(sl, 'Gemelli del parto · Attestazione di conformità',
                'Gemello 2: la madre ha firmato su carta, quindi serve la conformità',
                [('fatto', 'fatto', 'nonserve', 'fatto', 'fatto'),
                 ('fatto', 'fatto', 'corso', 'dafare', 'dafare'),
                 ('dafare', 'dafare', 'dafare', 'dafare', 'dafare')], 1, False, False,
                note=('2 DEFINITO il 18/11 alle 12.10', None, None))
    x, y, w = area(sl, 'Attestazione di conformità · gemello 2 · n. 13618', 2)
    txt(sl, x, y, w, 0.2, 'L’USC attesta che le copie per immagine dei documenti cartacei sono '
        'conformi agli originali', pt=8, col=MUTED)
    sezione(sl, x, y + 0.25, w, 'Documenti inclusi nell’attestazione')
    for k, (t, on, fisso) in enumerate((
            ('Modulo firmato dalla madre (R006) · firma_madre.pdf · sempre incluso', True, True),
            ('Attestazione di nascita · PDF', True, False),
            ('Documento del dichiarante · PDF', True, False),
            ('Delega · P7M · già firmato digitalmente', False, False))):
        P4.spunta(sl, x + 0.1, y + 0.58 + k * 0.27, t, on, fisso=fisso, w=6.8)
    btn(sl, x + 0.1, y + 1.7, 2.6, 'ANTEPRIMA ATTESTAZIONE (R010)', True, h=0.26, pt=7)
    sezione(sl, x, y + 2.1, w, 'Firma remota dell’USC')
    P4.campo(sl, x + 0.1, y + 2.42, 4.6, 'Utente di firma', 'utente.firma', we=1.5)
    P4.campo(sl, x + 0.1, y + 2.7, 4.6, 'PIN', '••••••', we=1.5)
    P4.campo(sl, x + 0.1, y + 2.98, 4.6, 'OTP di firma', '', we=1.5)
    txt(sl, x + 4.9, y + 2.42, 3.8, 0.6, 'Credenziali del servizio di firma remota: non sono '
        'l’OTP della sessione ANSC in testata.', pt=7, col=MUTED, it=True)
    piede(sl, [('FIRMA PER CONFORMITÀ', True, True)],
          nota='Esito: FIRMATO PER CONFORMITÀ, chip «Conformità» verde, si apre la firma dell’USC')


def s_firma_usc(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    pagina_base(sl, 'Gemelli del parto · Firma dell’USC',
                'Gemello 2 alla firma · il salvataggio in SIPO non è più automatico: lo fa '
                'DEFINISCI IN SIPO',
                [('fatto', 'fatto', 'nonserve', 'fatto', 'dafare'),
                 ('fatto', 'fatto', 'fatto', 'corso', 'dafare'),
                 ('dafare', 'dafare', 'dafare', 'dafare', 'dafare')], 1, False, True,
                note=('firmato, da definire in SIPO', None, None))
    x, y, w = area(sl, 'Firma dell’USC · gemello 2 · n. 13618', 3)
    txt(sl, x, y, w, 0.2, 'Dopo la firma l’atto è formato: non si torna più ai dati', pt=8,
        col=MUTED)
    sezione(sl, x, y + 0.25, w, 'L’atto')
    for k, (e, v) in enumerate((('Numero comunale', '13618 · parte I · serie A'),
                                ('idAnsc', '2026-10527619-13618-058091'),
                                ('Intestatario', 'NATO 2 — COGNOME NOME · F · 1 nato vivo'),
                                ('Firme raccolte', 'padre (elettronica) · madre (su carta) · '
                                                   'conformità'))):
        P4.campo(sl, x + 0.1, y + 0.55 + k * 0.27, w - 0.2, e, v, we=1.6)
    btn(sl, x + 0.1, y + 1.68, 2.2, 'ANTEPRIMA ATTO (R010)', True, h=0.26, pt=7)
    P4.spunta(sl, x + 2.45, y + 1.7, 'Ho letto il testo dell’atto', True, w=3)
    sezione(sl, x, y + 2.05, w, 'Firma remota dell’USC')
    P4.campo(sl, x + 0.1, y + 2.37, 4.6, 'Utente di firma', 'utente.firma', we=1.5)
    P4.campo(sl, x + 0.1, y + 2.65, 4.6, 'PIN', '••••••', we=1.5)
    P4.campo(sl, x + 0.1, y + 2.93, 4.6, 'OTP di firma', '482 913', we=1.5)
    txt(sl, x + 4.9, y + 2.37, 3.8, 0.85, 'Firma in ANSC (R007): l’atto passa a FIRMATO DA '
        'USC e la chip «Firmato USC» diventa verde. In SIPO l’atto resta in lavorazione fino a '
        'DEFINISCI IN SIPO.', pt=7, col=MUTED, it=True)
    piede(sl, [('FIRMA L’ATTO', True, True)])


def s_definisci(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    pagina_base(sl, 'DEFINISCI IN SIPO, con un atto non firmato',
                'Gemelli 1 e 2 firmati dall’USC, gemello 3 validato: la conferma dice che cosa si '
                'definisce e che cosa resta',
                [('fatto', 'fatto', 'nonserve', 'fatto', 'dafare'),
                 ('fatto', 'fatto', 'fatto', 'fatto', 'dafare'),
                 ('fatto', 'dafare', 'dafare', 'dafare', 'dafare')], 2, False, True)
    area(sl, 'Firme dei dichiaranti · gemello 3 · n. 13619', 1)
    box(sl, 0.3, 1.15, 12.73, 6.25, fill='cfcfcf', line=None)
    txt(sl, 0.4, 1.2, 4, 0.2, 'la pagina dei gemelli, oscurata', pt=7, col='7a7a7a', it=True)
    m = P4.modale(sl, 'Definisci in SIPO', 'Si definiscono in SIPO gli atti firmati dall’USC',
                  x=2.4, y=2.1, w=8.5, h=3.9)
    x, y, w, _ = m
    tabella(sl, x + 0.15, y + 0.8, w - 0.3, [
        ['Gemello', 'N. comunale', 'Stato in ANSC', 'Che cosa succede'],
        ['1 · NATO 1 — COGNOME NOME', '13617', 'FIRMATO DA USC', 'si definisce in SIPO'],
        ['2 · NATO 2 — COGNOME NOME', '13618', 'FIRMATO DA USC', 'si definisce in SIPO'],
        ['3 · NATO 3 — COGNOME NOME', '13619', 'CONFERMATO', 'resta da completare'],
    ], [2.6, 1.2, 1.7, 2.7], pt=8, h_riga=0.3)
    box(sl, x + 0.15, y + 2.15, w - 0.3, 1.1, [
        ('Non tutti gli atti del parto sono firmati dall’USC.', {'bold': True, 'pt': 9}),
        ('Si definiscono in SIPO i soli atti firmati. Il gemello 3 resta in lavorazione: si '
         'riprende con RECUPERA PRATICA.', {'pt': 8}),
        ('Proseguire?', {'pt': 9, 'bold': True})],
        fill=GIALLO_F, line=GIALLO, marg=0.08)
    P4.piede(sl, m, [('ANNULLA', True, False), ('PROSEGUI', True, True)],
             nota='Se tutti gli atti sono firmati la conferma non compare')


def s_regole(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Chip di stato, cambio di gemello e RECUPERA PRATICA',
           'La pagina di destra è sempre quella del passo a cui il gemello selezionato è fermo')
    txt(sl, 0.4, 1.25, 4.0, 0.3, 'Le chip della card', pt=12, bold=True, col=ROSSO)
    for i, (st, d) in enumerate((('fatto', 'passo concluso'),
                                 ('corso', 'passo di turno: è la pagina aperta a destra'),
                                 ('dafare', 'passo successivo'),
                                 ('nonserve', 'conformità senza firme su carta'),
                                 ('errore', 'esito da verificare o definizione non riuscita'))):
        chip(sl, 0.4, 1.7 + i * 0.36, 1.3, 'Passo', st, h=0.26)
        txt(sl, 1.8, 1.7 + i * 0.36, 2.7, 0.26, d, pt=9, anc=MSO_ANCHOR.MIDDLE)
    txt(sl, 0.4, 3.7, 4.2, 2.8, [
        ('Cambio di gemello.', {'bold': True, 'pt': 10}),
        ('Clic sulla card: si seleziona il gemello e a destra si apre la pagina del suo passo. '
         'Non si cambia gemello mentre una pagina sta chiamando un servizio.', {'pt': 9}),
        ('RECUPERA PRATICA.', {'bold': True, 'pt': 10}),
        ('Seleziona il primo gemello non concluso, nell’ordine di nascita, rilegge il suo stato '
         'in ANSC (R005) e apre la pagina del passo. Fa lo stesso la riapertura della pratica '
         'dalla ricerca.', {'pt': 9})])
    tabella(sl, 4.9, 1.25, 8.0, [
        ['Stato del gemello (ANSC_11 · COD_FASE)', 'Pagina che si apre a destra'],
        ['1 BOZZA · PRENOTATO', 'Anteprima · Validazione (la validazione parte all’apertura)'],
        ['2 CONFERMATO · VALIDATO', 'Firme dei dichiaranti'],
        ['4 FIRMATO DAL DICHIARANTE, con firme su carta', 'Attestazione di conformità'],
        ['4 senza firme su carta, oppure 11 FIRMATO PER CONFORMITÀ', 'Firma dell’USC'],
        ['5 FIRMATO DA USC, non definito in SIPO', 'Atto firmato, da definire: DEFINISCI IN SIPO '
         'in testata'],
        ['5 FIRMATO DA USC e 2 DEFINITO in SIPO', 'Atto concluso, in sola lettura (APRI IL PDF, '
         'STAMPA)'],
    ], [3.6, 4.4], pt=9, h_riga=0.5)
    tabella(sl, 4.9, 5.0, 8.0, [
        ['Comando di testata', 'Abilitato'],
        ['CANCELLA PRATICA', 'nessun atto del parto FIRMATO DA USC'],
        ['DEFINISCI IN SIPO', 'almeno un atto FIRMATO DA USC non ancora definito in SIPO'],
        ['RECUPERA PRATICA', 'almeno un gemello non concluso'],
    ], [3.6, 4.4], pt=9, h_riga=0.38)


def s_percorso(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Il percorso, pagina per pagina')
    for (yy, tit, col, fon, seq, nota) in (
            (1.3, 'Stato omogeneo (stesso UC) · servizi cooperativi', ROSSO, ROSSO_F,
             ['Conferma della divisione · numeri e prenotazione',
              'Riepilogo per gemello · documenti e firmatari',
              'Anteprima · Validazione (R001 + R009)', 'Firme dei dichiaranti (R012 o R006)',
              'Conformità (R010 + R007) · solo con carta', 'Firma dell’USC (R007)',
              'DEFINISCI IN SIPO (/finalizzaAtto)'],
             'le pagine dalla validazione alla firma USC si aprono a destra, per il gemello '
             'selezionato, in qualsiasi ordine fra i gemelli · DEFINISCI IN SIPO vale per tutti '
             'gli atti firmati'),
            (3.8, 'Stato eterogeneo (UC diversi) · web app · invariato, da rivedere', GIALLO,
             GIALLO_F,
             ['Dati per la web app · modale (copia dei campi)', 'Web app · bozza prenotata, '
              'completata e firmata', 'Recupera da ANSC · modale (R005 per idAnsc)',
              'Aggiorna SIPO · modale', 'chip Salvato in SIPO (/finalizzaAtto)'],
             'per ciascun gemello, nell’ordine in cui la web app li completa')):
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
        ('Stato omogeneo: la divisione avviene prima del Riepilogo; in testata CANCELLA PRATICA, '
         'DEFINISCI IN SIPO e RECUPERA PRATICA; RIEPILOGO NUMERI eliminato.', {'pt': 10})])


# ───────────────────────────────────────────── ritocchi alle slide conservate
def ritocca_titolo(sl):
    for sh in sl.shapes:
        if not sh.has_text_frame:
            continue
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                if 'v0.4, con le richieste del 22/11/2026' in r.text:
                    r.text = r.text.replace('v0.4, con le richieste del 22/11/2026',
                                            'v0.5, con le richieste dell’11/12/2026 sui gemelli '
                                            'in stato omogeneo')
                    return
    raise SystemExit('sottotitolo della slide 1 non trovato')


def ritocca_decisioni(sl):
    fatto = False
    for sh in sl.shapes:
        if not sh.has_text_frame:
            continue
        ps = sh.text_frame.paragraphs
        for i, p in enumerate(ps):
            if p.runs and p.runs[0].text.startswith('• E. Salvataggio automatico'):
                p.runs[0].text = '• E. Definizione in SIPO non riuscita. '
                ps[i + 1].runs[0].text = ('   Stato omogeneo: chip rossa «Definito in SIPO» e '
                                          'si ripete DEFINISCI IN SIPO; nessun ritorno ai dati.')
                fatto = True
    if not fatto:
        raise SystemExit('punto E non trovato nella slide dei punti da fissare')


def costruisci():
    prs = Presentation(SRC)
    if len(prs.slides) != 12:
        raise SystemExit('la v0.4 non ha 12 slide: controllare prima di procedere')
    vecchie = list(prs.slides._sldIdLst)
    ritocca_titolo(prs.slides[0])
    ritocca_decisioni(prs.slides[11])
    for f in (s_richieste, s_riepilogo, s_validazione, s_firma_dich, s_conformita, s_firma_usc,
              s_definisci, s_regole, s_percorso):
        f(prs)
    nuove = list(prs.slides._sldIdLst)[12:]
    ids = prs.slides._sldIdLst
    for e in list(ids):
        ids.remove(e)
    tieni = [vecchie[0]] + nuove[:-1] + vecchie[7:10] + [nuove[-1], vecchie[11]]
    togli = [vecchie[i] for i in (1, 2, 3, 4, 5, 6, 10)]
    for e in tieni:
        ids.append(e)
    for e in togli:
        prs.part.drop_rel(e.rId)
    prs.save(OUT)
    return OUT


if __name__ == '__main__':
    print(costruisci())
