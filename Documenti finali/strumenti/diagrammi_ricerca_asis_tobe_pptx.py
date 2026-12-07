# -*- coding: utf-8 -*-
"""Modalità 1 (pratiche in lavorazione): il flusso della ricerca AS-IS e TO-BE, in PowerPoint con
forme e connettori nativi, modificabile dall'utente (documento «ANALISI_Ricerca-Atti-ANSC» v0.4,
07/12/2026). Esempio: il registro delle nascite, gli altri registri hanno la stessa struttura.

  img/ricerche_ansc/flusso_asis.pptx   → AS-IS  (nascita-web → nascita-be /cercaAttiNascita)
  img/ricerche_ansc/flusso_tobe.pptx   → TO-BE  (risolutore ANSC + stato ANSC sull'elenco)

Fonti: GestioneNascitaController.callRicerca (nascita-web), GestioneAttoNascitaContoller
.cercaAttiNascita / perform / getCombinedAttoNascitaByCodInd (nascita-be), AttoNascitaRepository
(matrim-entities), DDL_ANSC_STATO_ATTO_V.2, DDL_ANSC_SOGGETTO_IDENTIFICATIVI_V.1 [R25].

PNG: `qlmanage -t -s 2400 -o <cartella> <file.pptx>`.

    /Library/Developer/CommandLineTools/usr/bin/python3 strumenti/diagrammi_ricerca_asis_tobe_pptx.py
"""
import os
import sys

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diagramma_workflow_pptx import MUTED, freccia, gomito, testo  # noqa: E402
from diagrammi_versionamento_pptx import BLU, GIALLO, ROSSO, TITOLO, VERDE, cornice, nuova  # noqa: E402
from diagramma_ricerche_ansc_pptx import DEST, b  # noqa: E402


def asis(percorso):
    prs, sl = nuova(10.0, 9.0)
    testo(sl, 0.3, 0.12, 9.4, 0.32, 'Modalità 1 — la ricerca delle pratiche oggi (AS-IS)',
          15, True, TITOLO, PP_ALIGN.CENTER)
    testo(sl, 0.3, 0.44, 9.4, 0.22, 'Esempio del registro delle nascite: gli altri registri '
          'seguono lo stesso schema, con le proprie tabelle', 8.5, False, MUTED,
          PP_ALIGN.CENTER, corsivo=True)

    # ── front-end
    cornice(sl, 0.25, 0.78, 9.5, 1.5, 'grigio', 'FRONT-END · nascita-web (Thymeleaf)', '4b5563')
    f1 = b(sl, 0.45, 1.1, 4.4, 1.0, 'giallo', 'Pagina «Gestione Nascite»',
           ['quattro linguette: Estremi Anagrafici · Codice Fiscale',
            'Codice Individuale · Estremi Pratica'])
    f2 = b(sl, 5.15, 1.1, 4.4, 1.0, 'bianco', 'callRicerca',
           ['POST /cercaAttiNascita', 'tabRicerca + criteri della linguetta,',
            'paginaCorrente, idUser, idOrganizzazione'])
    freccia(sl, f1, 3, f2, 1)

    # ── back-end
    cornice(sl, 0.25, 2.42, 9.5, 3.4, 'blu', 'BACK-END · nascita-be, cercaAttiNascita',
            BLU)
    sw = b(sl, 3.95, 2.72, 2.1, 0.8, 'bianco', 'switch', ['(tabRicerca)'],
           forma=MSO_SHAPE.DIAMOND)
    gomito(sl, [(7.35, 2.1), (7.35, 2.6), (5.0, 2.6), (5.0, 2.72)])
    q1 = b(sl, 0.45, 3.75, 2.2, 1.85, 'blu', 'Estremi Pratica',
           ['ATTO: numero, parte, serie,', 'anno, esponente', '(+ tipo rito e stato pratica)',
            'oppure tipo + stato', '+ organizzazione'])
    q2 = b(sl, 2.75, 3.75, 2.2, 1.85, 'blu', 'Estremi Anagrafici',
           ['GESTIONE_ATTO_NASCITA:', 'nome, cognome, sesso,', 'data di nascita del neonato',
            'ripiego: ATTO_NASCITA_', 'SOGGETTO'])
    q3 = b(sl, 5.05, 3.75, 2.2, 1.85, 'blu', 'Codice Fiscale',
           ['SOGGETTO.CODICE_FISCALE', '→ ATTO_NASCITA.', 'ID_SOGGETTO_DEFINITO',
            'se vuoto: ATTO_NASCITA_', 'SOGGETTO.ID_SOGG._INTERESSATO'])
    q4 = b(sl, 7.35, 3.75, 2.2, 1.85, 'blu', 'Codice Individuale',
           ['SOGGETTO.CODICE_INDIVIDUALE', '→ le stesse due vie,', 'unite in memoria',
            'senza doppioni', '(getCombined…ByCodInd)'])
    for q, c in ((q1, 1), (q2, 2), (q3, 2), (q4, 3)):
        freccia(sl, sw, c, q, 0)

    # ── elenco
    cornice(sl, 0.25, 5.97, 9.5, 1.5, 'verde', 'ELENCO DEI RISULTATI · perform()', VERDE)
    el = b(sl, 0.45, 6.28, 5.6, 1.02, 'verde', 'Pagina di 10 righe, DATA_PRATICA decrescente',
           ['stato = CONF_STATO_PRATICA, maschera = CONF_TIPO_ATTI.MASCHERA_UI',
            'numero esteso, dichiarante o genitori (una lettura di SOGGETTO per riga)'])
    ri = b(sl, 6.3, 6.28, 3.25, 1.02, 'bianco', 'Azioni della riga',
           ['secondo ID_STATO_PRATICA', 'apertura della maschera con l’ID_ATTO'])
    for q in (q1, q2, q3, q4):
        freccia(sl, q, 2, el, 0)
    freccia(sl, el, 3, ri, 1)

    # ── che cosa manca
    cornice(sl, 0.25, 7.62, 9.5, 1.2, 'rosso', 'CHE COSA NON C’È', ROSSO)
    b(sl, 0.45, 7.92, 9.1, 0.74, 'bianco', '',
      ['nessun criterio con gli identificativi ANSC o ANPR · lo stato ANSC dell’atto non compare',
       'nessuna differenza fra una pratica in lavorazione e un atto già firmato in ANSC'])
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    prs.save(percorso)
    return percorso


def tobe(percorso):
    prs, sl = nuova(10.0, 10.95)
    testo(sl, 0.3, 0.12, 9.4, 0.32, 'Modalità 1 — la ricerca delle pratiche (TO-BE)',
          15, True, TITOLO, PP_ALIGN.CENTER)
    testo(sl, 0.3, 0.44, 9.4, 0.22, 'In giallo le parti nuove: gli identificativi si risolvono '
          'nelle chiavi di oggi (Q1…Q4), lo stato ANSC si legge una volta per pagina (Q5)',
          8.5, False, MUTED, PP_ALIGN.CENTER, corsivo=True)

    # ── front-end
    cornice(sl, 0.25, 0.78, 9.5, 1.5, 'grigio', 'FRONT-END · pagina del registro (Thymeleaf)',
            '4b5563')
    f1 = b(sl, 0.45, 1.1, 2.95, 1.0, 'giallo', 'Estremi Pratica',
           ['+ campo «Identificativo ANSC»', 'controllo del formato'])
    f2 = b(sl, 3.52, 1.1, 2.95, 1.0, 'giallo', 'Estremi Anagrafici',
           ['+ tipo identificativo, valore,', 'ruolo (intestatario · qualsiasi)'])
    f3 = b(sl, 6.6, 1.1, 2.95, 1.0, 'bianco', 'Le altre ricerche',
           ['codice fiscale, codice individuale,', 'estremi, anagrafici'], 'invariate')

    # ── risolutore
    cornice(sl, 0.25, 2.42, 9.5, 2.55, 'giallo', 'RISOLUTORE ANSC (common) · solo letture in '
            'SIPO, nessuna chiamata ad ANSC', GIALLO)
    r1 = b(sl, 0.45, 2.75, 2.2, 2.05, 'giallo', 'Q1 · idAnsc',
           ['MATR_USR.ANSC_STATO_ATTO', 'where ID_ANSC = :id', '→ ID_ATTO_SIPO',
            'serve IX su ID_ANSC'])
    r2 = b(sl, 2.75, 2.75, 2.2, 2.05, 'giallo', 'Q2 · soggetto, ruolo qualsiasi',
           ['ANSC_SOGGETTO_', 'IDENTIFICATIVI', 'where <colonna> = :id', '→ DISTINCT ID_ATTO_SIPO'])
    r3 = b(sl, 5.05, 2.75, 2.2, 2.05, 'giallo', 'Q3 · scheda ANPR o unico naz., intestatario',
           ['ANAG_USR.SOGGETTO', 'where ID_SCHEDA_ANPR o', 'ID_UNICO_NAZIONALE',
            '→ CODICE_INDIVIDUALE'])
    r4 = b(sl, 7.35, 2.75, 2.2, 2.05, 'giallo', 'Q4 · idSoggettoAnsc, intestatario',
           ['ANSC_SOGGETTO_IDENTIFICATIVI', '.ID_SOGGETTO_SIPO', '→ MATR_USR.SOGGETTO',
            '→ CODICE_INDIVIDUALE'])
    freccia(sl, f1, 2, r1, 0)
    freccia(sl, f2, 2, r2, 0)
    freccia(sl, f2, 2, r3, 0)
    freccia(sl, f2, 2, r4, 0)

    # ── back-end di oggi
    cornice(sl, 0.25, 5.12, 9.5, 1.55, 'blu', 'BACK-END DEL REGISTRO · ramo di ricerca',
            BLU)
    e1 = b(sl, 0.45, 5.42, 4.5, 1.08, 'blu', 'Ramo nuovo «per ID_ATTO»',
           ['ATTO_<registro> join ATTO where ID_ATTO in (:ids)',
            'stesso ordinamento e stessa pagina di oggi'],
           'atto di un altro registro: messaggio, nessuna riga')
    e2 = b(sl, 5.05, 5.42, 4.5, 1.08, 'blu', 'Ramo «Codice Individuale» di oggi',
           ['riusato com’è', 'le altre ricerche arrivano qui o ai rami di oggi'])
    freccia(sl, r1, 2, e1, 0)
    freccia(sl, r2, 2, e1, 0)
    freccia(sl, r3, 2, e2, 0)
    freccia(sl, r4, 2, e2, 0)
    gomito(sl, [(9.55, 1.6), (9.72, 1.6), (9.72, 5.96), (9.55, 5.96)], tratteggio=True,
           spessore=1.0)

    # ── elenco
    cornice(sl, 0.25, 6.82, 9.5, 1.45, 'giallo', 'ELENCO DEI RISULTATI · perform() + Q5',
            GIALLO)
    el = b(sl, 0.45, 7.12, 5.6, 1.0, 'giallo', 'Q5 · stato ANSC delle righe della pagina',
           ['una sola lettura: ANSC_STATO_ATTO where ID_ATTO_SIPO in (…10 id)',
            'ID_ANSC, ID_STATO, STATO, COD_FASE, COD_PAGINA_RIPRESA'])
    vu = b(sl, 6.6, 7.12, 2.95, 1.0, 'bianco', 'Nessun risultato',
           ['e ricerca per identificativo?'], forma=MSO_SHAPE.DIAMOND)
    freccia(sl, e1, 2, el, 0)
    gomito(sl, [(7.3, 6.5), (7.3, 6.95), (3.25, 6.95), (3.25, 7.12)])
    freccia(sl, el, 3, vu, 1)

    # ── azioni
    cornice(sl, 0.25, 8.42, 9.5, 2.35, 'verde', 'AZIONI DELLA RIGA · secondo lo stato ANSC',
            VERDE)
    a1 = b(sl, 0.45, 8.75, 2.2, 1.6, 'bianco', 'Nessuna riga ANSC',
           ['atto tradizionale', 'o non ancora avviato', 'nel nuovo percorso'], 'come oggi')
    a2 = b(sl, 2.75, 8.75, 2.2, 1.6, 'verde', 'In lavorazione',
           ['senza idAnsc, 0 · 1 · 2 · 4 · 11', 'attesa web app'],
           'RIPRENDI: R005 se c’è idAnsc, poi la pagina di COD_PAGINA_RIPRESA')
    a3 = b(sl, 5.05, 8.75, 2.2, 1.6, 'rosso', 'Firmato o chiuso',
           ['5 · 3 · 9 · 10 · 6 · 7 · 8'],
           'VISUALIZZA IN ANSC: modifica inibita anche nel back-end')
    a4 = b(sl, 7.35, 8.75, 2.2, 1.6, 'rosso', 'CERCA IN ANSC',
           ['cercaEventiAnsc → R005', 'sintetico, con l’OTP'], 'solo dopo una ricerca vuota '
           'per identificativo')
    for a in (a1, a2, a3):
        freccia(sl, el, 2, a, 0)
    freccia(sl, vu, 2, a4, 0)
    testo(sl, 0.45, 10.42, 9.1, 0.3, 'Lo stato letto in ANSC con R005 prevale su quello dello '
          'store: se differisce, lo store si riallinea prima di aprire la pagina.', 7, False,
          MUTED, corsivo=True)
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    prs.save(percorso)
    return percorso


if __name__ == '__main__':
    print(asis(os.path.join(DEST, 'flusso_asis.pptx')))
    print(tobe(os.path.join(DEST, 'flusso_tobe.pptx')))
