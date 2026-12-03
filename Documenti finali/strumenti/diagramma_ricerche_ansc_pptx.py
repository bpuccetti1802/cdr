# -*- coding: utf-8 -*-
"""La logica della ricerca degli atti con gli identificativi ANSC, in PowerPoint con forme e
connettori nativi, modificabile dall'utente (documento «ANALISI_Ricerca-Atti-ANSC», 28/11/2026).

  img/ricerche_ansc/logica_ricerca.pptx  → capitolo «Le logiche applicative»

Il principio: l'identificativo nuovo non apre una ricerca parallela, si RISOLVE nella chiave che
il ramo di oggi già usa (ID_ATTO o CODICE_INDIVIDUALE) e l'elenco si costruisce come oggi, con in
più lo stato ANSC letto da ANSC_STATO_ATTO.

Il PNG per il .docx: `qlmanage -t -s 2400 -o <cartella> <file.pptx>`.

    /Library/Developer/CommandLineTools/usr/bin/python3 strumenti/diagramma_ricerche_ansc_pptx.py
"""
import os
import sys

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diagramma_workflow_pptx import INK, MUTED, freccia, gomito, riquadro, testo  # noqa: E402
from diagrammi_versionamento_pptx import (BLU, ROSSO, TITOLO, VERDE, GIALLO,  # noqa: E402
                                          cornice, nuova)

DEST = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img', 'ricerche_ansc')


def b(sl, x, y, w, h, col, titolo, righe=(), nota=None, tratteggio=False, forma=None):
    r = [(titolo, 8.5, True, None)] + [(t, 7, False, INK) for t in righe]
    if nota:
        r.append((nota, 6.5, False, MUTED))
    kw = {'forma': forma} if forma else {}
    return riquadro(sl, x, y, w, h, col, r, tratteggio=tratteggio, **kw)


def logica(percorso):
    prs, sl = nuova(10.0, 8.8)
    testo(sl, 0.3, 0.12, 9.4, 0.32, 'Modalità 1 — la ricerca con gli identificativi ANSC',
          15, True, TITOLO, PP_ALIGN.CENTER)
    testo(sl, 0.3, 0.44, 9.4, 0.22, 'L’identificativo si risolve nella chiave che la ricerca di '
          'oggi già usa; l’elenco si costruisce come oggi, con lo stato ANSC in più',
          8.5, False, MUTED, PP_ALIGN.CENTER, corsivo=True)

    # ── 1 · la pagina
    cornice(sl, 0.25, 0.78, 9.5, 1.32, 'grigio', 'PAGINA DI RICERCA (front-end del registro)',
            '4b5563')
    p1 = b(sl, 0.45, 1.1, 2.95, 0.85, 'giallo', 'Estremi pratica',
           ['Identificativo ANSC dell’atto', 'alternativo agli estremi tradizionali'])
    p2 = b(sl, 3.52, 1.1, 2.95, 0.85, 'giallo', 'Estremi anagrafici',
           ['tipo identificativo + valore', 'ruolo: intestatario · qualsiasi'])
    p3 = b(sl, 6.6, 1.1, 2.95, 0.85, 'bianco', 'Ricerche di oggi',
           ['anagrafici · codice fiscale', 'codice individuale · estremi pratica'],
           'invariate')

    # ── 2 · il risolutore
    cornice(sl, 0.25, 2.25, 9.5, 1.78, 'blu', 'RISOLUTORE ANSC (componente comune, nessuna '
            'chiamata ad ANSC)', BLU)
    testo(sl, 0.45, 2.5, 9.1, 0.18, 'Prima il controllo del formato: idAnsc in quattro parti (regole di '
          'AttoAnscBL.validaIdAttoAnsc, senza data di formazione) · scheda ANPR solo cifre', 7,
          False, MUTED, corsivo=True)
    r1 = b(sl, 0.45, 2.75, 2.95, 1.12, 'blu', 'idAnsc → ID_ATTO',
           ['MATR_USR.ANSC_STATO_ATTO.ID_ANSC', '→ ID_ATTO_SIPO', 'filtro sull’area del registro'])
    r3 = b(sl, 3.52, 2.75, 2.95, 1.12, 'blu', 'soggetto, qualsiasi ruolo → ID_ATTO',
           ['ANSC_SOGGETTO_IDENTIFICATIVI', '→ ID_ATTO_SIPO', 'solo atti del nuovo percorso'])
    r2 = b(sl, 6.6, 2.75, 2.95, 1.12, 'blu', 'soggetto, intestatario → CODICE_INDIVIDUALE',
           ['scheda ANPR, unico nazionale:', 'ANAG_USR.SOGGETTO', 'idSoggettoAnsc (e gli altri):',
            'ANSC_SOGGETTO_IDENTIFICATIVI → MATR_USR.SOGGETTO'])
    freccia(sl, p1, 2, r1, 0)
    freccia(sl, p2, 2, r3, 0)
    freccia(sl, p2, 2, r2, 0)

    # ── 3 · il ramo di oggi
    cornice(sl, 0.25, 4.18, 9.5, 1.42, 'verde', 'RAMO DI RICERCA DEL REGISTRO (back-end di oggi)',
            VERDE)
    e1 = b(sl, 0.45, 4.52, 6.02, 0.92, 'verde', 'Nuovo ramo «per ID_ATTO»',
           ['ATTO_<registro> join ATTO where ID_ATTO in (…)', 'stessa costruzione dell’elenco '
            'di oggi'])
    e2 = b(sl, 6.6, 4.52, 2.95, 0.92, 'verde', 'Ramo «Codice individuale» di oggi',
           ['MATR_USR.SOGGETTO.CODICE_INDIVIDUALE', 'riusato com’è: l’intestatario', 'lo sa già il registro'])
    freccia(sl, r1, 2, e1, 0)
    freccia(sl, r3, 2, e1, 0)
    freccia(sl, r2, 2, e2, 0)
    gomito(sl, [(9.55, 1.52), (9.7, 1.52), (9.7, 4.98), (9.55, 4.98)], tratteggio=True,
           spessore=1.0)
    testo(sl, 8.1, 2.05, 1.5, 0.16, 'invariate, ai rami di oggi', 6.5, False, MUTED)

    # ── 4 · l'elenco
    el = b(sl, 0.45, 5.95, 4.45, 0.82, 'giallo', 'Elenco dei risultati standard',
           ['LEFT JOIN ANSC_STATO_ATTO su ID_ATTO_SIPO', 'Numero Atto Esteso + idAnsc · Stato ANSC'])
    freccia(sl, e1, 2, el, 0)

    gomito(sl, [(8.07, 5.44), (8.07, 5.78), (2.67, 5.78), (2.67, 5.95)])
    rombo = b(sl, 5.2, 5.9, 2.1, 0.92, 'bianco', 'Nessun risultato',
              ['e ricerca per', 'identificativo?'], forma=MSO_SHAPE.DIAMOND)
    freccia(sl, el, 3, rombo, 1)
    testo(sl, 4.92, 6.15, 0.3, 0.16, 'vuoto', 6.5, False, MUTED)

    # ── 5 · ANSC
    cornice(sl, 0.25, 7.1, 9.5, 1.55, 'rosso', 'CONSULTAZIONE DI ANSC (su richiesta, con l’OTP '
            'della sessione)', ROSSO)
    a1 = b(sl, 0.45, 7.42, 4.45, 1.08, 'rosso', 'Concentratore: cercaEventiAnsc',
           ['R005 /consultazione/ansc/evento/sintetico (idAnsc)',
            'R005 /consultazione/ansc/soggetto/sintetico (soggetto)'])
    a2 = b(sl, 5.1, 7.42, 4.45, 1.08, 'rosso', 'Colonna «In SIPO»',
           ['in SIPO e in lavorazione → riprendi la lavorazione',
            'in SIPO e firmato → visualizzazione ANSC, sola lettura',
            'atto di Roma sconosciuto → pagina di recupero',
            'atto di altro comune → sola consultazione'])
    gomito(sl, [(7.3, 6.36), (7.8, 6.36), (7.8, 6.92), (4.6, 6.92), (4.6, 7.42)])
    testo(sl, 7.85, 6.45, 0.4, 0.16, 'sì', 6.5, False, MUTED)
    freccia(sl, a1, 3, a2, 1)
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    prs.save(percorso)
    return percorso


def modalita(percorso):
    """Le due modalità di ricerca (v0.2 del documento, 03/12/2026)."""
    prs, sl = nuova(10.0, 6.9)
    testo(sl, 0.3, 0.12, 9.4, 0.32, 'Le due modalità di ricerca degli atti', 15, True, TITOLO,
          PP_ALIGN.CENTER)
    testo(sl, 0.3, 0.44, 9.4, 0.22, 'Le pratiche in lavorazione si riprendono dal punto in cui '
          'il lavoro si è fermato; gli atti firmati si vedono solo con le funzioni di ANSC',
          8.5, False, MUTED, PP_ALIGN.CENTER, corsivo=True)

    # ── modalità 1
    cornice(sl, 0.25, 0.8, 4.65, 5.9, 'verde', 'MODALITÀ 1 · PRATICHE IN LAVORAZIONE', VERDE)
    testo(sl, 0.45, 1.06, 4.3, 0.18, 'pagine di ricerca dei registri di oggi (Thymeleaf)', 7,
          False, MUTED, corsivo=True)
    m1 = b(sl, 0.45, 1.3, 4.25, 0.72, 'bianco', 'Ricerca nella pagina del registro',
           ['estremi tradizionali, identificativo ANSC dell’atto,',
            'identificativo del soggetto'])
    m2 = b(sl, 1.35, 2.2, 2.45, 0.95, 'bianco', 'Che cosa è l’atto?',
           ['ANSC_STATO_ATTO', 'e R005 con l’idAnsc'], forma=MSO_SHAPE.DIAMOND)
    freccia(sl, m1, 2, m2, 0)
    e1 = b(sl, 0.45, 3.45, 1.4, 1.7, 'verde', 'In lavorazione',
           ['senza idAnsc, 1 · 2 · 4 · 11,', 'attesa web app'],
           'qualunque fase')
    e2 = b(sl, 1.98, 3.45, 1.4, 1.7, 'rosso', 'Firmato o chiuso',
           ['5 · 3 · 9 · 10', '6 · 7 · 8'])
    e3 = b(sl, 3.51, 3.45, 1.2, 1.7, 'bianco', 'Atto tradizionale', ['cartaceo, senza', 'idAnsc'])
    freccia(sl, m2, 1, e1, 0)
    freccia(sl, m2, 2, e2, 0)
    freccia(sl, m2, 3, e3, 0)
    r1 = b(sl, 0.45, 5.4, 1.4, 1.1, 'verde', 'RIPRENDI',
           ['dalla pagina in cui', 'il lavoro si è fermato', '(COD_PAGINA_RIPRESA)'])
    r2 = b(sl, 1.98, 5.4, 1.4, 1.1, 'rosso', 'VISUALIZZA IN ANSC',
           ['ogni azione di', 'modifica inibita'])
    r3 = b(sl, 3.51, 5.4, 1.2, 1.1, 'bianco', 'Come oggi', [])
    freccia(sl, e1, 2, r1, 0)
    freccia(sl, e2, 2, r2, 0)
    freccia(sl, e3, 2, r3, 0)

    # ── modalità 2
    cornice(sl, 5.1, 0.8, 4.65, 5.9, 'blu', 'MODALITÀ 2 · ATTI FIRMATI IN ANSC', BLU)
    testo(sl, 5.3, 1.06, 4.3, 0.18, 'pagina nuova dal menu iniziale di SIPO (Angular)', 7,
          False, MUTED, corsivo=True)
    n1 = b(sl, 5.3, 1.3, 4.25, 0.72, 'bianco', 'Voce del menu iniziale di SIPO',
           ['nessuna pagina Thymeleaf, nessun dato letto', 'dalle tabelle delle pratiche'])
    n2 = b(sl, 5.3, 2.3, 4.25, 0.85, 'blu', 'Ricerca per atto o per soggetto',
           ['cercaEventiAnsc → R005 evento/sintetico, soggetto/sintetico',
            'con l’OTP della sessione; filtro sullo stato in SIPO'])
    n3 = b(sl, 5.3, 3.45, 4.25, 1.7, 'blu', 'Visualizzazione dell’atto — sola lettura',
           ['leggiEventoAnsc → R005 evento: il modello evento',
            'dati, intestatari, annotazioni, documento',
            'nessun pulsante di modifica'],
           'apribile anche dalla modalità 1, con l’idAnsc')
    n4 = b(sl, 5.3, 5.4, 4.25, 1.1, 'bianco', 'Gli usi',
           ['certificazione (rilascio da ANSC)', 'consultazione di atti chiusi'])
    freccia(sl, n1, 2, n2, 0)
    freccia(sl, n2, 2, n3, 0)
    freccia(sl, n3, 2, n4, 0)
    gomito(sl, [(2.68, 6.5), (2.68, 6.6), (5.0, 6.6), (5.0, 4.3), (5.3, 4.3)],
           tratteggio=True)
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    prs.save(percorso)
    return percorso


if __name__ == '__main__':
    print(logica(os.path.join(DEST, 'logica_ricerca.pptx')))
    print(modalita(os.path.join(DEST, 'due_modalita.pptx')))
