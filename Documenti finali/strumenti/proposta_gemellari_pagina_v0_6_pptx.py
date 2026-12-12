# -*- coding: utf-8 -*-
"""Proposta della pagina dei gemelli, v0.6 (11/12/2026), dal FILE REALE della v0.5 (l'utente ha
rinominato la pagina «Parto plurimo» a mano: non rieseguire proposta_gemellari_pagina_v0_5_pptx.py).

Richieste dell'utente (seconda tornata dell'11/12, gemelli in stato omogeneo):
  1. la pagina si chiama «Parto plurimo»;
  2. niente chip di sequenza sulla parte destra: bastano quelle delle card;
  3./6. a destra le pagine di SIPO come oggi si mostrano per gli altri UC: esempio fornito
     dall'utente = atto di morte UC 2102 su sipotest (Anteprima Atto con INDIETRO/VALIDA,
     Attestazione di conformità con documenti, anteprima dell'attestato e credenziali di firma,
     Firma dell'USC con comunicazione anagrafica, credenziali e conferma «Attenzione!»);
  4. niente RECUPERA PRATICA;
  5. lo UC più visibile.
Nell'esempio non c'è la pagina delle firme dei dichiaranti (decesso in ospedale): è resa nello
stesso stile e marcata da confermare.
Le slide del caso 2 (stato eterogeneo) e il Riepilogo restano quelli della v0.5.

    /Library/Developer/CommandLineTools/usr/bin/python3 proposta_gemellari_pagina_v0_6_pptx.py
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
from proposta_gemellari_pagina_pptx import (box, txt, freccia, titolo, btn, pill,  # noqa
                                            tabella, ROSSO, ROSSO_F, INK, MUTED,
                                            GRIGIO, GRIGIO_F, VERDE, VERDE_F, BLU,
                                            GIALLO, GIALLO_F, BIANCO)

CARTELLA = os.path.dirname(P.OUT)
SRC = os.path.join(CARTELLA, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.5.pptx')
OUT = os.path.join(CARTELLA, 'PROPOSTA_Pagina-Gemelli_SIPO-ANSC_v0.6.pptx')

UC = '11111000'
UC_DESC = 'Dichiarazione entro i 10 giorni – resa dal padre'
RX, RY, RW, RH = P5.RX, P5.RY, P5.RW, P5.RH
SIPO = '990022'          # rosso delle pagine di SIPO (barra, bottoni, intestazioni di tabella)
SIPO_OFF = 'c97b8a'      # bottone non abilitato
CORNICE = 'c9c9c9'
NARROW = 'Arial Narrow'
IDA = {2: '2026-10527619-13618-058091', 3: '2026-10527620-13619-058091'}


# ───────────────────────────────────────────── primitive nello stile delle pagine di SIPO
def narrow(s):
    for p in s.text_frame.paragraphs:
        for r in p.runs:
            r.font.name = NARROW
    return s


def nt(sl, x, y, w, h, t, **kw):
    kw.setdefault('pt', 8)
    return narrow(txt(sl, x, y, w, h, t, **kw))


def sbtn(sl, x, y, w, t, attivo=True, h=0.26):
    return narrow(box(sl, x, y, w, h, t, fill=SIPO if attivo else SIPO_OFF, line=None,
                      col=BIANCO, pt=7, bold=True, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE,
                      marg=0.02))


def fieldset(sl, x, y, w, h, legenda):
    box(sl, x, y, w, h, fill=None, line=CORNICE)
    nt(sl, x + 0.06, y - 0.09, 0.14 + 0.055 * len(legenda), 0.17, legenda, pt=7, col=MUTED,
       fill=BIANCO)


def input_(sl, x, y, w, etich, valore='', h=0.24, chiaro=False):
    nt(sl, x, y, w, 0.17, etich, pt=7)
    narrow(box(sl, x, y + 0.18, w, h, valore, fill=BIANCO if chiaro else 'e9e8e2', line=CORNICE,
               pt=7, marg=0.05, anc=MSO_ANCHOR.MIDDLE))


def check(sl, x, y, on=True):
    box(sl, x, y, 0.11, 0.11, '✓' if on else '', fill=BLU if on else BIANCO, line=BLU, col=BIANCO,
        pt=6, bold=True, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE, marg=0)


def intestazione(sl, etich, ida=None):
    """Riga di testa della pagina di SIPO: «<pagina>: ID ANSC … - Usecase: … - descrizione»."""
    parti = [(etich + '   ', {'pt': 8})]
    if ida:
        parti.append(('ID ANSC: ' + ida + '  -  ', {'pt': 8}))
    parti.append(('Usecase: ' + UC + '  -  ' + UC_DESC, {'pt': 8}))
    s = txt(sl, RX + 0.12, RY + 0.1, RW - 0.24, 0.24, '', pt=8)
    p = s.text_frame.paragraphs[0]
    for t, kw in parti:
        r = p.add_run()
        r.text = t
        r.font.size = P.Pt(kw['pt'])
        r.font.name = NARROW
        r.font.color.rgb = P.rgb(INK)
    box(sl, RX + 0.12, RY + 0.4, RW - 0.24, 0.012, fill=CORNICE, line=None)


def esito(sl, y, titolo_, testo, giallo=False, h=0.5):
    col = GIALLO if giallo else '43a047'
    box(sl, RX + 0.12, y, 0.05, h, fill=col, line=None)
    if giallo:
        narrow(box(sl, RX + 0.25, y + 0.06, 0.2, 0.18, '!', fill=None, line=INK, pt=7, bold=True,
                   forma=MSO_SHAPE.ISOSCELES_TRIANGLE, al=PP_ALIGN.CENTER,
                   anc=MSO_ANCHOR.BOTTOM, marg=0))
    else:
        nt(sl, RX + 0.24, y + 0.02, 0.25, 0.25, '✓', pt=13, bold=True)
    nt(sl, RX + 0.55, y + 0.03, 6, 0.24, titolo_, pt=10)
    nt(sl, RX + 0.55, y + 0.27, 8, 0.2, testo, pt=7)


def pagina(sl, tit, sotto, stati, sel, cancella, definisci, note=(None, None, None),
           marca=None):
    titolo(sl, tit, sotto)
    testata(sl, 1.15, cancella, definisci)
    P5.colonna(sl, stati, sel, note)
    box(sl, RX, RY, RW, RH, fill=BIANCO, line=GRIGIO)
    if marca:
        box(sl, RX + 0.12, RY + RH - 0.4, 3.2, 0.26, marca, fill=GIALLO_F, line=GIALLO, col=INK,
            pt=7, it=True, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE, dash=True, marg=0.02)


# ───────────────────────────────────────────── testata: UC in evidenza, senza RECUPERA PRATICA
def testata(sl, y, cancella, definisci):
    box(sl, 0.3, y, 12.73, 1.05, fill=GRIGIO_F, line=GRIGIO)
    txt(sl, 0.4, y + 0.05, 3.6, 0.25, 'Dichiarazione di nascita · parto plurimo (3 nati)',
        pt=9, bold=True, col=ROSSO)
    for i, (k, v) in enumerate((('Madre', 'COGNOME NOME · CF ****************'),
                                ('Padre', 'COGNOME NOME · CF ****************'),
                                ('Dichiarante', 'il padre · presente in sala'))):
        txt(sl, 0.4, y + 0.3 + i * 0.2, 0.8, 0.2, k + ':', pt=8, bold=True)
        txt(sl, 1.2, y + 0.3 + i * 0.2, 2.9, 0.2, v, pt=8, col=MUTED)
    # lo UC: un riquadro grande, non una riga fra le altre
    box(sl, 4.2, y + 0.1, 5.3, 0.6, fill=BIANCO, line=ROSSO, lw=1.5,
        forma=MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(sl, 4.3, y + 0.13, 1.6, 0.25, 'Caso d’uso ANSC', pt=7, col=MUTED)
    txt(sl, 4.3, y + 0.3, 1.6, 0.38, 'UC ' + UC, pt=16, bold=True, col=ROSSO,
        anc=MSO_ANCHOR.MIDDLE)
    txt(sl, 6.0, y + 0.13, 3.45, 0.55, [(UC_DESC, {'pt': 11, 'bold': True}),
                                       ('lo stesso per i 3 gemelli · stato omogeneo',
                                        {'pt': 7, 'col': MUTED})], anc=MSO_ANCHOR.MIDDLE)
    txt(sl, 4.2, y + 0.77, 5.3, 0.2, '18/11/2026 · Roma, Policlinico · gemelli · Modello 30 · '
        'pratica divisa in 3 atti', pt=7, col=MUTED)
    pill(sl, 9.75, y + 0.1, 3.18, 'OTP ANSC valido · 3 h 12 min', VERDE, VERDE_F, pt=8, h=0.26)
    xb = 13.03 - 0.1
    for t, att, prim in reversed((('DEFINISCI IN SIPO', definisci, definisci),
                                  ('CANCELLA PRATICA', cancella, False))):
        bw = 0.22 + 0.075 * len(t)
        xb -= bw
        btn(sl, xb, y + 0.7, bw, t, att, prim, h=0.28)
        xb -= 0.1


# ───────────────────────────────────────────── slide
def s_richieste(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Che cosa cambia rispetto alla v0.5',
           'Gemelli in stato omogeneo · la pagina «Parto plurimo» con a destra le pagine di SIPO '
           'come sono oggi')
    tabella(sl, 0.4, 1.25, 12.5, [
        ['Richiesta', 'Come è recepita'],
        ['Nome della pagina', '«Parto plurimo».'],
        ['Niente chip sulla parte destra', 'Tolta la fila delle quattro pagine in testa all’area '
         'di destra: lo stato del gemello si legge solo dalle chip della sua card.'],
        ['A destra le pagine di SIPO, come per gli altri UC',
         'Riprese dalle pagine già inserite nel percorso dell’atto di morte (UC 2102): Anteprima '
         'Atto con INDIETRO e VALIDA · Attestazione di conformità con i documenti da attestare, '
         'l’anteprima dell’attestato e le credenziali di firma · Firma dell’Ufficiale di Stato '
         'Civile con la comunicazione anagrafica, le credenziali e la conferma «Attenzione!». '
         'Adattate alla nascita: UC 11111000, testo del gemello, documenti della nascita.'],
        ['Firme dei dichiaranti', 'Nell’esempio non c’è (decesso in ospedale, senza '
         'dichiarante): la pagina è resa nello stesso stile ed è marcata da confermare.'],
        ['La validazione', 'Parte dal bottone VALIDA dell’Anteprima Atto, come nella pagina '
         'vera, e non più all’apertura: il cambio di gemello non ripete la validazione.'],
        ['RECUPERA PRATICA', 'Tolto. Si riprende un gemello selezionandone la card.'],
        ['UC più visibile', 'In testata un riquadro con codice e descrizione dell’UC; lo '
         'ripete la riga di testa di ogni pagina di destra.'],
    ], [3.2, 9.3], pt=10, h_riga=0.62)


def s_anteprima(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    pagina(sl, 'Parto plurimo · Anteprima Atto',
           'Gemello 3 selezionato, prenotato in bozza · VALIDA chiama R009: con esito positivo la '
           'chip «Validato» diventa verde e a destra si apre la pagina successiva',
           [('fatto', 'corso', 'dafare', 'dafare', 'dafare'),
            ('fatto', 'dafare', 'dafare', 'dafare', 'dafare'),
            ('corso', 'dafare', 'dafare', 'dafare', 'dafare')], 2, True, False)
    intestazione(sl, 'Anteprima Atto:')
    x, y, w, h = RX + 0.25, RY + 0.55, RW - 0.5, 3.85
    box(sl, x, y, w, h, fill=BIANCO, line=SIPO, lw=1.25)
    nt(sl, x + 0.25, y + 0.3, 2.6, 1.2, [('ATTI DI NASCITA - Parte 1 Serie A', {'pt': 7}),
                                         ('Numero 13619', {'pt': 7}),
                                         ('C: COGNOME', {'pt': 7}), ('N: NOME', {'pt': 7}),
                                         ('S: F', {'pt': 7})])
    box(sl, x + 2.95, y + 0.08, 0.008, h - 0.16, fill=CORNICE, line=None)
    nt(sl, x + 3.3, y + 0.3, w - 3.6, 2.6, [
        ('L’anno DUEMILAVENTISEI, addì DICIOTTO del mese di NOVEMBRE nella casa Comunale', {}),
        ('avanti a me COGNOME NOME, Ufficiale dello Stato Civile di Roma Capitale per delegazione '
         'avuta, è comparso COGNOME NOME, il quale mi ha dichiarato che', {}),
        ('il giorno DICIOTTO del mese di NOVEMBRE dell’anno DUEMILAVENTISEI alle ore DIECI e '
         'minuti QUARANTATRÉ, nel Policlinico,', {}),
        ('dalla sua unione con COGNOME NOME è nata una bambina di sesso FEMMINILE,', {}),
        ('terza di un parto gemellare, a cui è dato il nome NOME.', {}),
        ('Gli atti dei gemelli sono iscritti con i numeri 13617 e 13618', {}),
        ('(ID ANSC 2026-10527618-13617-058091 e 2026-10527619-13618-058091).', {})], pt=7)
    nt(sl, x + w - 2.3, y + h - 0.65, 2.1, 0.4, [('L’Ufficiale dello Stato Civile', {}),
                                                 ('COGNOME NOME', {})], pt=7, al=PP_ALIGN.RIGHT)
    box(sl, RX + 0.25, RY + 4.5, RW - 0.5, 0.012, fill=CORNICE, line=None)
    sbtn(sl, RX + 0.25, RY + 4.6, 0.6, 'INDIETRO')
    sbtn(sl, RX + RW - 0.25 - 0.6, RY + 4.6, 0.6, 'VALIDA')


def s_firma_dich(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    pagina(sl, 'Parto plurimo · Firme dei dichiaranti',
           'Gemello 1 concluso e definito · gemello 2 selezionato, validato · gemello 3 validato · '
           'CANCELLA PRATICA inibito (un atto è firmato dall’USC)',
           [('fatto', 'fatto', 'fatto', 'fatto', 'fatto'),
            ('fatto', 'corso', 'dafare', 'dafare', 'dafare'),
            ('fatto', 'dafare', 'dafare', 'dafare', 'dafare')], 1, False, False,
           note=('2 DEFINITO il 18/11 alle 12.10', None, None),
           marca='pagina non presente nell’esempio: da confermare')
    intestazione(sl, 'Firme dei dichiaranti per l’atto:', IDA[2])
    x, w = RX + 0.2, RW - 0.4
    fieldset(sl, x, RY + 0.62, w, 2.25, 'Dichiaranti')
    nt(sl, x + 0.2, RY + 0.78, 7, 0.2, 'Per ciascun dichiarante scegli come firma e raccogli la '
       'firma.', pt=7)
    cols = [(1.9, 'Dichiarante'), (2.2, 'Modalità di firma'), (2.4, 'Stato'), (2.2, 'Azioni')]
    xx = x + 0.2
    for cw, t in cols:
        narrow(box(sl, xx, RY + 1.1, cw, 0.26, t, fill=SIPO, line=INK, col=BIANCO, pt=7,
                   bold=True, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE))
        xx += cw
    righe = (('Padre · COGNOME NOME', 'Firma elettronica (link via email)',
              'Link inviato alle 11.20 · in attesa', ('INVIA LINK', 'AGGIORNA STATO')),
             ('Madre · COGNOME NOME', 'Firma su carta (modulo stampato)',
              'File firmato caricato', ('STAMPA MODULO', 'CARICA FILE')))
    for k, riga in enumerate(righe):
        xx = x + 0.2
        yy = RY + 1.36 + k * 0.42
        for i, (cw, _) in enumerate(cols):
            box(sl, xx, yy, cw, 0.42, fill=BIANCO, line=INK, lw=0.5)
            if i < 3:
                nt(sl, xx + 0.05, yy + 0.1, cw - 0.1, 0.22, riga[i], pt=7, al=PP_ALIGN.CENTER)
            else:
                b1, b2 = riga[3]
                sbtn(sl, xx + 0.06, yy + 0.09, 0.95, b1, h=0.24)
                sbtn(sl, xx + 1.07, yy + 0.09, 1.05, b2, h=0.24)
            xx += cw
    nt(sl, x + 0.2, RY + 2.3, 8.5, 0.4, [
        ('Firma elettronica = R012 (presa visione del dichiarante) · firma su carta = R006 '
         '(caricamento del modulo firmato, che diventa un documento da attestare).', {}),
        ('Senza dichiaranti la pagina non si apre: dopo VALIDA si passa all’attestazione o alla '
         'firma dell’USC.', {})], pt=7, col=MUTED)
    nt(sl, x + 0.2, RY + 3.1, 8.5, 0.3, '1 firma su 2 raccolta', pt=7)
    box(sl, RX + 0.25, RY + 4.5, RW - 0.5, 0.012, fill=CORNICE, line=None)
    sbtn(sl, RX + RW - 0.2 - 1.55 - 0.1 - 0.75, RY + 4.6, 1.55, 'TORNA ALLA COMPILAZIONE')
    sbtn(sl, RX + RW - 0.2 - 0.75, RY + 4.6, 0.75, 'CONTINUA', attivo=False)


def s_conformita(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    pagina(sl, 'Parto plurimo · Attestazione di conformità',
           'Gemello 2: attestato generato e credenziali inserite · FIRMA chiama R007: la chip '
           '«Conformità» diventa verde e a destra si apre la firma dell’USC',
           [('fatto', 'fatto', 'fatto', 'fatto', 'fatto'),
            ('fatto', 'fatto', 'corso', 'dafare', 'dafare'),
            ('fatto', 'dafare', 'dafare', 'dafare', 'dafare')], 1, False, False,
           note=('2 DEFINITO il 18/11 alle 12.10', None, None))
    intestazione(sl, 'Attestazione di conformità per l’atto:', IDA[2])
    x, w = RX + 0.2, RW - 0.4
    fieldset(sl, x, RY + 0.58, w, 1.4, 'Documenti da attestare')
    nt(sl, x + 0.2, RY + 0.7, 6, 0.18, 'Seleziona i documenti da includere nell’attestato di '
       'conformità.', pt=7)
    narrow(box(sl, x + 0.2, RY + 0.93, 1.1, 0.24, 'Includi', fill=SIPO, line=INK, col=BIANCO,
               pt=7, bold=True, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE))
    narrow(box(sl, x + 1.3, RY + 0.93, w - 1.5, 0.24, 'Descrizione tipo allegato', fill=SIPO,
               line=INK, col=BIANCO, pt=7, bold=True, al=PP_ALIGN.CENTER,
               anc=MSO_ANCHOR.MIDDLE))
    for k, t in enumerate(('Attestazione di nascita', 'Modulo firmato dalla madre')):
        yy = RY + 1.17 + k * 0.24
        box(sl, x + 0.2, yy, 1.1, 0.24, fill=BIANCO, line=INK, lw=0.5)
        check(sl, x + 0.7, yy + 0.065)
        narrow(box(sl, x + 1.3, yy, w - 1.5, 0.24, t, fill=BIANCO, line=INK, lw=0.5, pt=7,
                   al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE))
    nt(sl, x + 0.2, RY + 1.74, 2, 0.18, '2 documenti selezionati', pt=7)
    sbtn(sl, x + w - 2.0, RY + 1.7, 1.85, 'GENERA ATTESTATO DI CONFORMITÀ', h=0.24)
    fieldset(sl, x, RY + 2.1, w, 1.58, 'Anteprima attestato')
    box(sl, x + 0.1, RY + 2.18, w - 0.2, 1.44, fill='2b2b2b', line=None)
    box(sl, x + 0.1, RY + 2.18, w - 0.2, 0.24, fill='3c3c3c', line=None)
    txt(sl, x + 0.2, RY + 2.2, 3, 0.2, 'Attestazione di conformità', pt=7, bold=True,
        col=BIANCO)
    txt(sl, x + w / 2 - 0.4, RY + 2.2, 1.2, 0.2, '1 / 1     75%', pt=7, col=BIANCO)
    box(sl, x + 0.25, RY + 2.5, 0.5, 0.62, fill=BIANCO, line=BLU, lw=1.25)
    box(sl, x + 2.4, RY + 2.48, 4.4, 1.12, [
        ('Attestazione di conformità', {'bold': True, 'pt': 8}),
        ('Comune di ROMA (Provincia di RM)', {'pt': 6}),
        ('COGNOME NOME, ufficiale dello stato civile, attesta che le copie allegate ed elencate '
         'nella sezione Allegati sono conformi ai sensi di legge.', {'pt': 6}),
        ('Evento · Intestatari: NATO 2 — COGNOME NOME · ID atto: ' + IDA[2], {'pt': 6}),
        ('Codice caso d’uso: ' + UC + ' · Comune formazione: ROMA (RM)', {'pt': 6})],
        fill=BIANCO, line=None, marg=0.08)
    fieldset(sl, x, RY + 3.77, w, 0.62, 'Credenziali di firma')
    tw = (w - 0.6) / 3
    for i, (e, v) in enumerate((('Utente', 'utente.firma'), ('Password', '••••••••'),
                                ('Codice OTP', '······'))):
        input_(sl, x + 0.15 + i * (tw + 0.15), RY + 3.83, tw, e, v, h=0.2, chiaro=True)
    sbtn(sl, RX + RW - 0.2 - 3.0, RY + 4.62, 1.55, 'TORNA ALLA COMPILAZIONE')
    sbtn(sl, RX + RW - 0.2 - 1.35, RY + 4.62, 0.7, 'CONTINUA', attivo=False)
    sbtn(sl, RX + RW - 0.2 - 0.55, RY + 4.62, 0.55, 'FIRMA')


def s_firma_usc(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    pagina(sl, 'Parto plurimo · Firma dell’Ufficiale di Stato Civile',
           'Gemello 2: SÌ chiama R007, l’atto passa a FIRMATO DA USC e la chip «Firmato USC» '
           'diventa verde · in SIPO resta in lavorazione fino a DEFINISCI IN SIPO',
           [('fatto', 'fatto', 'fatto', 'fatto', 'fatto'),
            ('fatto', 'fatto', 'fatto', 'corso', 'dafare'),
            ('fatto', 'dafare', 'dafare', 'dafare', 'dafare')], 1, False, False,
           note=('2 DEFINITO il 18/11 alle 12.10', None, None))
    intestazione(sl, 'Firma dell’Ufficiale di Stato Civile per registrare l’atto:', IDA[2])
    esito(sl, RY + 0.52, 'Operazione eseguita con successo', 'Attestazione di conformità firmata.')
    esito(sl, RY + 1.12, 'Attenzione!', 'Confermi la firma dell’atto? Dopo la firma l’atto non '
          'potrà più essere modificato.', giallo=True, h=0.78)
    sbtn(sl, RX + 0.55, RY + 1.6, 0.3, 'SÌ', h=0.24)
    narrow(box(sl, RX + 0.95, RY + 1.6, 0.3, 0.24, 'NO', fill=SIPO, line=BLU, lw=1.5, col=BIANCO,
               pt=7, bold=True, al=PP_ALIGN.CENTER, anc=MSO_ANCHOR.MIDDLE, marg=0))
    x, w = RX + 0.2, RW - 0.4
    fieldset(sl, x, RY + 2.1, w, 0.72, 'Comunicazione anagrafica')
    check(sl, x + 0.25, RY + 2.4)
    nt(sl, x + 0.4, RY + 2.35, 2, 0.2, 'Comunicazione anagrafica', pt=7)
    input_(sl, x + w / 2 - 0.3, RY + 2.18, 1.6, 'Data validità evento', '18/11/2026', h=0.24,
           chiaro=True)
    fieldset(sl, x, RY + 2.98, w, 0.72, 'Credenziali di firma')
    tw = 1.6
    for i, (e, v) in enumerate((('Utenza', 'utente.firma'), ('Password', '••••••••'),
                                ('OTP', '······'))):
        input_(sl, x + 0.15 + i * (w - 0.3 - tw) / 2, RY + 3.06, tw, e, v, h=0.24,
               chiaro=(i == 2))
    sbtn(sl, RX + RW - 0.2 - 0.55, RY + 3.85, 0.55, 'FIRMA')
    nt(sl, RX + 0.25, RY + 4.35, RW - 0.5, 0.55, [
        ('Come nella pagina di oggi: FIRMA mostra la conferma «Attenzione!»; SÌ firma, NO torna '
         'alla pagina.', {}),
        ('Dopo la firma la pagina di destra mostra l’atto in sola lettura; si passa a un altro '
         'gemello dalla sua card.', {})], pt=7, col=MUTED, it=True)


def s_definisci(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'DEFINISCI IN SIPO, con un atto non firmato',
           'Gemelli 1 e 2 firmati dall’USC, gemello 3 validato: la conferma dice che cosa si '
           'definisce e che cosa resta')
    testata(sl, 1.15, False, True)
    P5.colonna(sl, [('fatto', 'fatto', 'fatto', 'fatto', 'dafare'),
                    ('fatto', 'fatto', 'fatto', 'fatto', 'dafare'),
                    ('fatto', 'corso', 'dafare', 'dafare', 'dafare')], 2)
    box(sl, RX, RY, RW, RH, fill=BIANCO, line=GRIGIO)
    box(sl, 0.3, 1.15, 12.73, 6.25, fill='cfcfcf', line=None)
    txt(sl, 0.4, 1.2, 4, 0.2, 'la pagina «Parto plurimo», oscurata', pt=7, col='7a7a7a', it=True)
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
         'riprende selezionandone la card nella pagina «Parto plurimo».', {'pt': 8}),
        ('Proseguire?', {'pt': 9, 'bold': True})],
        fill=GIALLO_F, line=GIALLO, marg=0.08)
    P4.piede(sl, m, [('ANNULLA', True, False), ('PROSEGUI', True, True)],
             nota='Se tutti gli atti sono firmati la conferma non compare')


def s_regole(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Chip di stato e cambio di gemello',
           'La pagina di destra è sempre quella del passo a cui il gemello selezionato è fermo')
    txt(sl, 0.4, 1.25, 4.0, 0.3, 'Le chip della card', pt=12, bold=True, col=ROSSO)
    for i, (st, d) in enumerate((('fatto', 'passo concluso'),
                                 ('corso', 'passo di turno: è la pagina aperta a destra'),
                                 ('dafare', 'passo successivo'),
                                 ('nonserve', 'nessun documento da attestare'),
                                 ('errore', 'esito da verificare o definizione non riuscita'))):
        P5.chip(sl, 0.4, 1.7 + i * 0.36, 1.3, 'Passo', st, h=0.26)
        txt(sl, 1.8, 1.7 + i * 0.36, 2.7, 0.26, d, pt=9, anc=MSO_ANCHOR.MIDDLE)
    txt(sl, 0.4, 3.7, 4.2, 2.8, [
        ('Cambio di gemello.', {'bold': True, 'pt': 10}),
        ('Clic sulla card: si seleziona il gemello, si rilegge il suo stato in ANSC (R005) e a '
         'destra si apre la pagina del suo passo. Non si cambia gemello mentre una pagina sta '
         'chiamando un servizio.', {'pt': 9}),
        ('All’apertura della pagina.', {'bold': True, 'pt': 10}),
        ('È selezionato il primo gemello non concluso, nell’ordine di nascita. Non c’è un '
         'comando per riprendere: la riapertura della pratica dalla ricerca porta qui.',
         {'pt': 9})])
    tabella(sl, 4.9, 1.25, 8.0, [
        ['Stato del gemello (ANSC_11 · COD_FASE)', 'Pagina che si apre a destra'],
        ['1 BOZZA · PRENOTATO', 'Anteprima Atto (VALIDA chiama R009)'],
        ['2 CONFERMATO · VALIDATO, con dichiaranti', 'Firme dei dichiaranti'],
        ['firme raccolte, con documenti da attestare', 'Attestazione di conformità'],
        ['senza documenti da attestare, oppure 11 FIRMATO PER CONFORMITÀ',
         'Firma dell’Ufficiale di Stato Civile'],
        ['5 FIRMATO DA USC, non definito in SIPO', 'Atto in sola lettura · DEFINISCI IN SIPO in '
         'testata'],
        ['5 FIRMATO DA USC e 2 DEFINITO in SIPO', 'Atto concluso, in sola lettura'],
    ], [3.6, 4.4], pt=9, h_riga=0.5)
    tabella(sl, 4.9, 5.0, 8.0, [
        ['Comando di testata', 'Abilitato'],
        ['CANCELLA PRATICA', 'nessun atto del parto FIRMATO DA USC'],
        ['DEFINISCI IN SIPO', 'almeno un atto FIRMATO DA USC non ancora definito in SIPO'],
    ], [3.6, 4.4], pt=9, h_riga=0.38)


def s_percorso(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    titolo(sl, 'Il percorso, pagina per pagina')
    for (yy, tit, col, fon, seq, nota) in (
            (1.3, 'Stato omogeneo (stesso UC) · servizi cooperativi', ROSSO, ROSSO_F,
             ['Conferma della divisione · numeri e prenotazione',
              'Riepilogo per gemello · documenti e firmatari',
              'Anteprima Atto · VALIDA (R001 + R009)', 'Firme dei dichiaranti (R012 o R006)',
              'Attestazione di conformità (R010 + R007)', 'Firma dell’USC (R007)',
              'DEFINISCI IN SIPO (/finalizzaAtto)'],
             'le pagine dall’Anteprima Atto alla firma dell’USC si aprono a destra nella pagina '
             '«Parto plurimo», per il gemello selezionato, in qualsiasi ordine fra i gemelli · '
             'DEFINISCI IN SIPO vale per tutti gli atti firmati'),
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
        ('Stato omogeneo: la divisione avviene prima del Riepilogo; in testata lo UC in evidenza, '
         'CANCELLA PRATICA e DEFINISCI IN SIPO; niente RECUPERA PRATICA né RIEPILOGO NUMERI.',
         {'pt': 10})])


# ───────────────────────────────────────────── ritocchi alle slide conservate
def ritocca_titolo(sl):
    for sh in sl.shapes:
        if not sh.has_text_frame:
            continue
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                if 'v0.5, con le richieste dell’11/12/2026' in r.text:
                    r.text = r.text.replace('v0.5, con le richieste dell’11/12/2026 sui gemelli '
                                            'in stato omogeneo',
                                            'v0.6, la pagina «Parto plurimo» con le pagine di '
                                            'SIPO di oggi (gemelli in stato omogeneo)')
                    return
    raise SystemExit('sottotitolo della slide 1 non trovato')


def costruisci():
    prs = Presentation(SRC)
    if len(prs.slides) != 14:
        raise SystemExit('la v0.5 non ha 14 slide: controllare prima di procedere')
    t4 = [sh.text_frame.text for sh in prs.slides[3].shapes if sh.has_text_frame]
    if not any(t.startswith('Parto plurimo') for t in t4):
        raise SystemExit('la slide 4 della v0.5 non porta il titolo «Parto plurimo» dell’utente')
    vecchie = list(prs.slides._sldIdLst)
    ritocca_titolo(prs.slides[0])
    for f in (s_richieste, s_anteprima, s_firma_dich, s_conformita, s_firma_usc, s_definisci,
              s_regole, s_percorso):
        f(prs)
    nuove = list(prs.slides._sldIdLst)[14:]
    ids = prs.slides._sldIdLst
    for e in list(ids):
        ids.remove(e)
    # 1 titolo · 2 nuova · 3 Riepilogo (v0.5) · 4-9 nuove · 10-12 caso 2 · 13 percorso · 14 punti
    tieni = [vecchie[0], nuove[0], vecchie[2]] + nuove[1:7] + vecchie[9:12] + [nuove[7],
                                                                               vecchie[13]]
    togli = [vecchie[i] for i in (1, 3, 4, 5, 6, 7, 8, 12)]
    for e in tieni:
        ids.append(e)
    for e in togli:
        prs.part.drop_rel(e.rId)
    prs.save(OUT)
    return OUT


if __name__ == '__main__':
    print(costruisci())
