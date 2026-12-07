# -*- coding: utf-8 -*-
"""La formula di celebrazione: le due modalità di integrazione (stampa come oggi / pulsante nel
flusso con la finestra del testo), in PowerPoint modificabile. Analisi ANSC v3.68, 07/12/2026.

  img/formula_celebrazione/due_modalita.pptx

Fonti: matrim-web gestioneAttiMatrimonio.html (Stampe e comunicazioni, Finalizza atto),
GestioneAttiMatrimonioValidator:336, statocivile-web StampeComunicazioniController.stampa,
statocivile-be StampaDocumentoController /generaDocumento, PdfGenerator.generaDocumentoHtmlByTemplate,
matrim-web finalizzazioneAtto1/2.html.

PNG: `qlmanage -t -s 2400 -o <cartella> <file.pptx>`.
"""
import os
import sys

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diagramma_workflow_pptx import MUTED, freccia, testo  # noqa: E402
from diagrammi_versionamento_pptx import BLU, GIALLO, TITOLO, VERDE, cornice, nuova  # noqa: E402
from diagramma_ricerche_ansc_pptx import b  # noqa: E402

DEST = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img', 'formula_celebrazione')


def due_modalita(percorso):
    prs, sl = nuova(10.0, 7.85)
    testo(sl, 0.3, 0.12, 9.4, 0.32, 'La formula di celebrazione: due modalità di integrazione',
          15, True, TITOLO, PP_ALIGN.CENTER)
    testo(sl, 0.3, 0.44, 9.4, 0.22, 'Stesso modello Jasper (tabella TEMPLATE), stessi dati (i '
          'nomi): cambia il modo in cui il testo arriva all’ufficiale', 8.5, False, MUTED,
          PP_ALIGN.CENTER, corsivo=True)

    # ── modalità 1
    cornice(sl, 0.25, 0.8, 4.65, 6.85, 'blu', 'MODALITÀ 1 · LA STAMPA (COME OGGI)', BLU)
    m = [
        b(sl, 0.45, 1.15, 4.25, 0.78, 'bianco', 'Gestione atti matrimonio / unione civile',
          ['riga della pratica + «Stampe e comunicazioni»',
           'solo DEFINITO, SOSPESO, DEFINITO TEMPORANEO']),
        b(sl, 0.45, 2.15, 4.25, 0.78, 'bianco', 'Pagina «Stampe e comunicazioni»',
          ['statocivile-web: elenco delle stampe del modello atto',
           'scelta della formula (15 · 16 · 105 · 288)']),
        b(sl, 0.45, 3.15, 4.25, 0.78, 'blu', 'POST /generaDocumento',
          ['statocivile-be: modello dalla tabella TEMPLATE',
           'nomi degli sposi o delle parti → PDF']),
        b(sl, 0.45, 4.15, 4.25, 0.78, 'giallo', 'Foglio stampato',
          ['portato in sala e letto durante il rito']),
        b(sl, 0.45, 5.15, 4.25, 0.78, 'bianco', 'Dopo il rito: «Finalizza atto»',
          ['finalizzazioneAtto1 (sala, ufficiale)',
           'finalizzazioneAtto2 (testimoni, data e ora)']),
        b(sl, 0.45, 6.15, 4.25, 0.78, 'verde', 'Conferma Atto, poi il percorso ANSC',
          ['validazione R009, firme']),
    ]
    for x, y in zip(m, m[1:]):
        freccia(sl, x, 2, y, 0)
    testo(sl, 0.45, 7.1, 4.25, 0.9, 'Nessuno sviluppo. La stampa si fa fuori dal percorso '
          'dell’atto, da un’altra pagina, prima di andare in sala.', 7.5, False, MUTED,
          corsivo=True)

    # ── modalità 2
    cornice(sl, 5.1, 0.8, 4.65, 6.85, 'verde', 'MODALITÀ 2 · IL PULSANTE E LA FINESTRA', VERDE)
    n = [
        b(sl, 5.3, 1.15, 4.25, 0.78, 'bianco', 'Gestione atti · «Finalizza atto»',
          ['la pratica pronta per il rito']),
        b(sl, 5.3, 2.15, 4.25, 0.78, 'giallo', 'finalizzazioneAtto1 / 2',
          ['+ pulsante «FORMULA DI CELEBRAZIONE»',
           'solo se il tipo atto ha una formula']),
        b(sl, 5.3, 3.15, 4.25, 0.78, 'giallo', 'POST /generaDocumentoHtml (nuovo)',
          ['stesso input di /generaDocumento',
           'stesso modello, esportato in HTML']),
        b(sl, 5.3, 4.15, 4.25, 0.78, 'giallo', 'Finestra sopra la pagina',
          ['testo in carattere grande, letto dallo schermo',
           'STAMPA (riserva) · CHIUDI']),
        b(sl, 5.3, 5.15, 4.25, 0.78, 'bianco', 'Dopo il rito, nella stessa pagina',
          ['testimoni, data e ora del matrimonio']),
        b(sl, 5.3, 6.15, 4.25, 0.78, 'verde', 'Conferma Atto, poi il percorso ANSC',
          ['validazione R009, firme']),
    ]
    for x, y in zip(n, n[1:]):
        freccia(sl, x, 2, y, 0)
    testo(sl, 5.3, 7.1, 4.25, 0.9, 'Il testo si apre dove l’ufficiale già si trova; la '
          'finestra non invia la pagina, non scrive nulla, non chiama ANSC.', 7.5, False,
          MUTED, corsivo=True)
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    prs.save(percorso)
    return percorso


def finestra(percorso):
    """Ipotesi della finestra con il testo (dati di fantasia)."""
    prs, sl = nuova(8.0, 5.6)
    s = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    s.fill.solid()
    from pptx.dml.color import RGBColor
    s.fill.fore_color.rgb = RGBColor(0x9c, 0xa3, 0xaf)
    s.line.fill.background()
    b(sl, 0.6, 0.35, 6.8, 4.9, 'bianco', '', [])
    testo(sl, 0.8, 0.45, 6.4, 0.3, 'Formula di celebrazione — Matrimonio civile', 13, True,
          '8c0029')
    testo(sl, 0.8, 0.8, 6.4, 0.22, 'Sposi: MARIO ROSSI · ANNA BIANCHI (dati di fantasia)',
          8.5, False, MUTED, corsivo=True)
    righe = ["E' Lei: MARIO ROSSI?   E' Lei: ANNA BIANCHI?",
             "Sono comparsi dinanzi a me Ufficiale dello Stato Civile per essere uniti in "
             "matrimonio?",
             "Prego ascoltare la lettura degli articoli del Codice Civile che regolano i "
             "rapporti dei coniugi fra loro:",
             "ART. 143 - DIRITTI E DOVERI DEI CONIUGI …   ART. 144 …   ART. 147 …",
             "LEI MARIO ROSSI, vuole prendere in moglie ANNA BIANCHI?",
             "E lei ANNA BIANCHI, vuole prendere in marito MARIO ROSSI?",
             "I signori testimoni hanno udito la risposta affermativa degli sposi?",
             "In nome della legge Vi dichiaro uniti in matrimonio."]
    y = 1.15
    for r in righe:
        alto = 0.5 if len(r) > 70 else 0.3
        testo(sl, 0.8, y, 6.4, alto, r, 11.5, False, '1f2937')
        y += alto + 0.08
    b(sl, 4.55, 4.6, 1.3, 0.42, 'bianco', 'STAMPA', [])
    b(sl, 5.95, 4.6, 1.3, 0.42, 'blu', 'CHIUDI', [])
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    prs.save(percorso)
    return percorso


if __name__ == '__main__':
    print(due_modalita(os.path.join(DEST, 'due_modalita.pptx')))
    print(finestra(os.path.join(DEST, 'finestra.pptx')))
