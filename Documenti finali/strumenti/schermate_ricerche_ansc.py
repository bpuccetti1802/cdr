# -*- coding: utf-8 -*-
"""Schermate del documento «ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC» (28/11/2026).

Lo standard delle pagine di ricerca degli atti di stato civile adeguate ad ANSC, ricavato dal
capitolo 5 dell'analisi su annullamento, cancellazione e rettifiche (v0.4) e dalle decisioni
dell'utente del 28/11/2026:
  · «Estremi pratica»: campo aggiuntivo «Identificativo ANSC dell'atto» (non la casella che
    cambia il significato di Numero Atto);
  · «Estremi anagrafici»: ricerca per identificativo nazionale del soggetto (identificativo ANSC
    del soggetto, identificativo della scheda ANPR, identificativo unico nazionale);
  · se in SIPO non si trova nulla, si propone la consultazione di ANSC (R005), con l'OTP.

Le pagine sono ridisegnate nello stile di SIPO (Sezione Nascite come esempio), dati di fantasia.

    /Library/Developer/CommandLineTools/usr/bin/python3 schermate_ricerche_ansc.py
"""
import os

import schermate_sipo_wf as S
from schermate_sipo_wf import BORDO, INK, M, MUTED, N_BLD, N_ITA, N_REG, ROSSO, W, campo, \
    casella, f, lx
from schermate_ricerca_idansc import (EVIDENZA, GIALLO_BORDO, ROSSO_CHIARO, campo_spento,
                                      evidenzia, pastiglia)

OUT = os.path.join(S.IMG, 'ricerche_ansc')
ID_ANSC = '2026-0000731-124-058091'
ID_SOGG = '245912'
LINGUETTE = ["Estremi anagrafici", "Codice fiscale", "Codice individuale", "Estremi pratica"]
COL = [M + 60, M + 480, M + 900]
WC = 330


def _linguette(dr, y, attiva):
    fl = f(N_BLD, 14)
    larg = [lx(dr, v, fl) + 36 for v in LINGUETTE]
    x = (W - sum(larg) - 12) // 2
    for v, w in zip(LINGUETTE, larg):
        dr.rectangle([x, y, x + w, y + 32], fill=ROSSO if v == attiva else S.GRIGIO_TAB)
        dr.text((x + 18, y + 7), v, font=fl, fill='white')
        x += w + 4
    return y + 46


def _testa(titolo, attiva, alt=1200):
    im, dr, y = S.pagina(titolo, alt=alt)
    dr.text((M, y), "Sezione Nascite", font=f(N_BLD, 16), fill=INK)
    y += 34
    dr.text((M + 20, y + 2), "Ricerca", font=f(N_BLD, 15), fill=INK)
    y = _linguette(dr, y + 36, attiva)
    return im, dr, y


def _note(dr, y, righe):
    dr.line([(M, y), (W - M, y)], fill=BORDO, width=1)
    y += 14
    fr = f(N_REG, 15)
    for n, t in righe:
        pastiglia(dr, M + 14, y + 10, n)
        rr = S.avvolgi(dr, t, fr, W - 2 * M - 50)
        for k, r in enumerate(rr):
            dr.text((M + 38, y + 1 + k * 20), r, font=fr, fill=INK)
        y += 10 + 20 * len(rr)
    return y


def _cerca(dr, y, x_fine=W - M - 60):
    fb = f(N_BLD, 13)
    w = lx(dr, "CERCA", fb) + 28 + 8 + lx(dr, "ANNULLA", fb) + 28
    x = S.bottone(dr, x_fine - w, y, "CERCA")
    S.bottone(dr, x + 8, y, "ANNULLA")
    return y + 30


def _separatore(dr, y, testo):
    ft = f(N_BLD, 14)
    w = lx(dr, testo, ft)
    dr.line([(COL[0], y), (W // 2 - w // 2 - 14, y)], fill='#9a9a9a', width=1)
    dr.text((W // 2 - w // 2, y - 9), testo, font=ft, fill=MUTED)
    dr.line([(W // 2 + w // 2 + 14, y), (W - M - 60, y)], fill='#9a9a9a', width=1)


# =========================================================== 1) Estremi anagrafici
def anagrafici(dest):
    im, dr, y = _testa("Ricerca atto — «Estremi anagrafici» con l’identificativo nazionale del "
                       "soggetto", "Estremi anagrafici")
    ybox = y
    y0 = y + 20
    campo_spento(dr, COL[0], y0, WC, "Cognome")
    campo_spento(dr, COL[1], y0, 250, "Nome")
    casella(dr, COL[1] + 262, y0 + 25, "parziale", attiva=False)
    campo_spento(dr, COL[2], y0, WC, "Sesso", 'select')
    y1 = y0 + 62
    campo_spento(dr, COL[0], y1, 250, "Data di nascita (Da)")
    campo_spento(dr, COL[1], y1, 250, "Data di nascita (A)")
    campo_spento(dr, COL[2], y1, 250, "Anno nascita")
    y2 = y1 + 82
    _separatore(dr, y2, "oppure, per identificativo nazionale del soggetto")
    y3 = y2 + 22
    box = (COL[0] - 10, y3 - 8, W - M - 70, y3 + 84)
    dr.rectangle(box, fill=EVIDENZA)
    campo(dr, COL[0], y3, WC, "Tipo identificativo", "Identificativo ANSC del soggetto",
          'select')
    campo(dr, COL[1], y3, WC, "Identificativo", ID_SOGG)
    fi = f(N_ITA, 13)
    dr.text((COL[0], y3 + 52), "ANSC del soggetto · scheda ANPR · unico nazionale",
            font=fi, fill=MUTED)
    dr.text((COL[1], y3 + 52), "solo il valore, senza spazi", font=fi, fill=MUTED)
    dr.text((COL[2], y3 + 2), "Ruolo nell’atto", font=f(N_BLD, 14), fill=INK)
    S.radio(dr, COL[2], y3 + 26, "Intestatario", scelto=True)
    S.radio(dr, COL[2] + 120, y3 + 26, "Qualsiasi ruolo")
    evidenzia(dr, box)
    pastiglia(dr, box[2], box[1], 1)
    pastiglia(dr, COL[2] + 300, y3 + 34, 2)
    y4 = y3 + 104
    dr.rectangle([COL[0], y4, W - M - 70, y4 + 34], fill=EVIDENZA, outline=GIALLO_BORDO)
    dr.text((COL[0] + 12, y4 + 8), "Con l’identificativo valorizzato la ricerca avviene solo su "
            "quello: cognome, nome, sesso e date sono disabilitati.", font=f(N_REG, 15),
            fill=INK)
    pastiglia(dr, W - M - 70, y4, 3)
    yb = _cerca(dr, y4 + 54)
    dr.rectangle([M + 30, ybox, W - M - 30, yb + 18], outline='#8f8f8f', width=2)
    yf = _note(dr, yb + 50, [
        (1, "Blocco nuovo nella linguetta «Estremi anagrafici», sotto i campi di oggi: tipo di "
            "identificativo e valore, obbligatori insieme."),
        (2, "Ruolo nell’atto: per difetto l’intestatario, come la ricerca di oggi; «Qualsiasi "
            "ruolo» trova anche gli atti in cui il soggetto è genitore, dichiarante o "
            "testimone, solo per gli atti che hanno i soggetti registrati per ANSC."),
        (3, "I campi di oggi si spengono mentre l’identificativo è valorizzato e tornano attivi "
            "svuotandolo: le due ricerche non si combinano.")])
    S.ritaglia(im, yf, dest)
    return dest


# =========================================================== 2) Estremi pratica
def pratica(dest):
    im, dr, y = _testa("Ricerca atto — «Estremi pratica» con l’identificativo ANSC dell’atto",
                       "Estremi pratica")
    ybox = y
    y0 = y + 20
    campo_spento(dr, COL[0], y0, WC, "Tipo Atto", 'select')
    campo_spento(dr, COL[1], y0, 150, "Numero Atto")
    campo_spento(dr, COL[2], y0, WC, "Parte e Serie", 'select')
    y1 = y0 + 62
    campo_spento(dr, COL[0], y1, 80, "Esponente")
    campo_spento(dr, COL[1], y1, 120, "Anno")
    campo_spento(dr, COL[2], y1, 200, "Stato", 'select')
    y2 = y1 + 82
    _separatore(dr, y2, "oppure, per identificativo ANSC dell’atto")
    y3 = y2 + 22
    box = (COL[0] - 10, y3 - 8, COL[1] + WC + 10, y3 + 72)
    dr.rectangle(box, fill=EVIDENZA)
    campo(dr, COL[0], y3, 2 * WC + 90, "Identificativo ANSC dell’atto", ID_ANSC)
    dr.text((COL[0], y3 + 52), "anno-progressivo nazionale-progressivo comunale-codice ISTAT "
            "(quattro parti separate da trattino)", font=f(N_ITA, 13), fill=MUTED)
    evidenzia(dr, box)
    pastiglia(dr, box[2], box[1], 1)
    pastiglia(dr, box[2] + 30, y3 + 36, 2)
    y4 = y3 + 92
    dr.rectangle([COL[0], y4, W - M - 70, y4 + 34], fill=EVIDENZA, outline=GIALLO_BORDO)
    dr.text((COL[0] + 12, y4 + 8), "Con l’identificativo ANSC valorizzato la ricerca avviene "
            "solo su quello: gli estremi tradizionali sono disabilitati.", font=f(N_REG, 15), fill=INK)
    pastiglia(dr, W - M - 70, y4, 3)
    yb = _cerca(dr, y4 + 54)
    dr.rectangle([M + 30, ybox, W - M - 30, yb + 18], outline='#8f8f8f', width=2)
    yf = _note(dr, yb + 50, [
        (1, "Campo nuovo: l’identificativo ANSC dell’atto. Lo standard è il campo aggiuntivo; "
            "Numero Atto conserva il suo significato."),
        (2, "Il formato si controlla prima di cercare (anno, progressivo nazionale, "
            "progressivo comunale, codice ISTAT); spazi e minuscole si normalizzano."),
        (3, "Gli estremi tradizionali si spengono mentre l’identificativo è valorizzato e tornano "
            "attivi svuotandolo: le due ricerche non si combinano.")])
    S.ritaglia(im, yf, dest)
    return dest


# =========================================================== 3) elenco dei risultati
RIGHE = [
    ('07/03/2026', '2026', '5001184', 'ROSSI', 'GIULIA', '04/03/2026', 'DEFINITO',
     '00124/1A21/2026', ID_ANSC, '5 · FIRMATO DA USC', 'firmato'),
    ('27/11/2026', '2026', '5001977', 'ROSSI', 'GIULIA', '25/11/2026', 'IN LAVORAZIONE',
     '00118/1A21/2026', '2026-0001022-118-058091', '1 · BOZZA', 'bozza'),
    ('27/11/2026', '2026', '', 'ROSSI', 'GIULIA', '26/11/2026', 'IN LAVORAZIONE',
     '908241/2802/2026', None, 'non ancora in ANSC', 'locale'),
    ('12/02/2020', '2020', '6108891', 'ROSSI', 'GIULIA', '04/02/2020', 'DEFINITO',
     '00093/1A21/2020', None, None, 'cartaceo'),
]


def risultati(dest):
    im, dr, y = S.pagina("Elenco dei risultati — lo standard della colonna «Numero Atto Esteso» "
                         "e lo stato ANSC", alt=1100)
    teste = ['', 'Data\nPratica', 'Anno', 'Codice\nIndividuale', 'Cognome', 'Nome',
             'Data\nNascita', 'Stato', 'Numero Atto Esteso', 'Stato ANSC']
    lw = [36, 96, 60, 100, 110, 100, 100, 130, 300, 200]
    xs = [M]
    for w in lw:
        xs.append(xs[-1] + w)
    ht = 50
    dr.rectangle([M, y, xs[-1], y + ht], fill=ROSSO)
    fh = f(N_BLD, 13)
    for i, t in enumerate(teste):
        rr = t.split('\n')
        for k, r in enumerate(rr):
            dr.text(((xs[i] + xs[i + 1]) / 2, y + ht / 2 + (k - (len(rr) - 1) / 2) * 16), r,
                    font=fh, fill='white', anchor='mm')
    y += ht
    fr, fb, fi = f(N_REG, 13), f(N_BLD, 14), f(N_ITA, 13)
    for n, (dp, an, ci, co, no, dn, st, est, ida, sta, caso) in enumerate(RIGHE):
        hr = 70
        dr.rectangle([M, y, xs[-1], y + hr], outline=BORDO, fill='white')
        for xi in xs[1:-1]:
            dr.line([(xi, y), (xi, y + hr)], fill=BORDO)
        cy = y + hr / 2
        dr.ellipse([M + 11, cy - 7, M + 25, cy + 7], outline=INK, fill='white')
        for i, v in zip(range(1, 8), (dp, an, ci, co, no, dn, st)):
            dr.text(((xs[i] + xs[i + 1]) / 2, cy), v, font=fr, fill=INK, anchor='mm')
        xc = (xs[8] + xs[9]) / 2
        box = (int(xs[8]) + 4, int(y) + 5, int(xs[10]) - 4, int(y + hr) - 5)
        if caso in ('firmato', 'bozza'):
            dr.rectangle(box, fill=EVIDENZA)
            dr.text((xc, cy - 12), '(' + est + ')', font=fr, fill=MUTED, anchor='mm')
            dr.text((xc, cy + 12), ida, font=fb if caso == 'firmato' else fi, fill=INK,
                    anchor='mm')
            col = '#2e7d32' if caso == 'firmato' else '#b26a00'
            dr.text(((xs[9] + xs[10]) / 2, cy), sta, font=f(N_BLD, 13), fill=col, anchor='mm')
        elif caso == 'locale':
            dr.rectangle(box, fill=EVIDENZA)
            dr.text((xc, cy), est, font=fr, fill=INK, anchor='mm')
            dr.text(((xs[9] + xs[10]) / 2, cy), sta, font=fi, fill=MUTED, anchor='mm')
        else:
            dr.text((xc, cy), est, font=fr, fill=INK, anchor='mm')
            dr.text(((xs[9] + xs[10]) / 2, cy), '—', font=fr, fill=MUTED, anchor='mm')
        if caso != 'cartaceo':
            evidenzia(dr, box)
        pastiglia(dr, box[2], box[1], n + 1)
        y += hr
    y += 24
    dr.rectangle([W // 2 - 16, y, W // 2 + 16, y + 30], fill=ROSSO_CHIARO)
    dr.text((W // 2, y + 15), "1", font=f(N_BLD, 14), fill='white', anchor='mm')
    yf = _note(dr, y + 56, [
        (1, "Atto firmato in ANSC: numero tradizionale tra parentesi, identificativo ANSC in "
            "grassetto, stato ANSC in verde; si apre solo con VISUALIZZA IN ANSC, ogni "
            "modifica è inibita."),
        (2, "Atto con identificativo ma non ancora firmato: identificativo in corsivo, stato "
            "ANSC in arancio; Riprendi lavorazione riporta al punto in cui il lavoro si è fermato."),
        (3, "Pratica del nuovo percorso non ancora depositata in ANSC: numero provvisorio come "
            "oggi, «non ancora in ANSC» nella colonna dello stato."),
        (4, "Atto tradizionale (cartaceo): la cella resta com’è oggi, lo stato ANSC è un "
            "trattino.")])
    S.ritaglia(im, yf, dest)
    return dest


# =========================================================== 4) consultazione di ANSC
def ansc(dest):
    im, dr, y = S.pagina("Nessun atto in SIPO — la consultazione di ANSC (R005)", alt=1100)
    y = S.avviso(dr, y, "Nessun atto trovato in SIPO per l’identificativo ANSC del soggetto "
                 "245912 (intestatario).", 'attenzione')
    box = (M, y - 4, W - M, y + 46)
    dr.rectangle(box, fill=EVIDENZA)
    dr.text((M + 12, y + 8), "La ricerca può proseguire in ANSC. Serve il codice OTP della "
            "sessione:", font=f(N_REG, 15), fill=INK)
    dr.text((M + 470, y + 8), "valido · 2 h 41 min", font=f(N_BLD, 15), fill='#2e7d32')
    S.bottone(dr, W - M - 150, y + 6, "CERCA IN ANSC")
    evidenzia(dr, box)
    pastiglia(dr, box[2], box[1], 1)
    y += 74
    dr.text((M, y), "Atti trovati in ANSC (R005 /consultazione/ansc/soggetto/sintetico)",
            font=f(N_BLD, 15), fill=INK)
    y += 30
    teste = ['Identificativo ANSC', 'Registro', 'Caso d’uso', 'Data formazione', 'Comune',
             'Stato ANSC', 'In SIPO']
    lw = [240, 110, 330, 130, 150, 170, 202]
    righe = [
        [ID_ANSC, 'Nascita', 'Dichiarazione entro i 10 giorni – resa dal padre', '07/03/2026',
         'ROMA', '5 · FIRMATO DA USC', 'Sì · visualizza in ANSC'],
        ['2026-0004410-87-058091', 'Nascita', 'Dichiarazione resa dalla madre', '02/06/2026',
         'ROMA', '5 · FIRMATO DA USC', 'No · Recupero Atto ANSC'],
        ['2025-0091202-512-015146', 'Matrimonio', 'Celebrazione in casa comunale', '14/09/2025',
         'MILANO', '5 · FIRMATO DA USC', 'Atto di altro comune'],
    ]
    y0 = y
    y = S.tabella(dr, y, teste, lw, righe)
    for k, n in ((0, 2), (1, 3), (2, 4)):
        yy = y0 + 34 * (k + 1)
        evidenzia(dr, (M + sum(lw[:6]) + 2, yy + 2, M + sum(lw) - 2, yy + 32))
        pastiglia(dr, M + sum(lw) - 2, yy + 2, n)
    yf = _note(dr, y + 20, [
        (1, "Il pulsante compare solo dopo una ricerca vuota per identificativo (dell’atto o "
            "del soggetto). La consultazione è una chiamata ad ANSC e chiede l’OTP della "
            "sessione: se manca o è scaduto si apre la finestra del codice."),
        (2, "Atto già in SIPO (riconosciuto da ANSC_STATO_ATTO.ID_ANSC o "
            "ANAG_USR.ATTO.ID_ATTO_ANSC). Se è firmato, come qui, si apre la visualizzazione in "
            "sola lettura della modalità 2; se è ancora in lavorazione, si riprende la pratica."),
        (3, "Atto di Roma che SIPO non conosce (formato sulla web app): rinvio alla pagina di "
            "recupero, che lo aggancia o lo acquisisce."),
        (4, "Atto di un altro comune: solo consultazione, nessuna azione in SIPO.")])
    S.ritaglia(im, yf, dest)
    return dest


def disegna_tutte():
    os.makedirs(OUT, exist_ok=True)
    out = []
    for nome, fn in (('ric_anagrafici.png', anagrafici), ('ric_pratica.png', pratica),
                     ('ric_risultati.png', risultati), ('ric_ansc.png', ansc)):
        out.append(fn(os.path.join(OUT, nome)))
    return out


if __name__ == '__main__':
    for p in disegna_tutte():
        print(p)
