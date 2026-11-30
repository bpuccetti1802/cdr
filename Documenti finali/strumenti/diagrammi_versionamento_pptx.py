# -*- coding: utf-8 -*-
"""Le due figure del capitolo «Il versionamento della configurazione» dell'analisi ANSC, in
PowerPoint con forme e connettori NATIVI, modificabili dall'utente (richiesta del 27/11/2026).

  img/versionamento/baseline.pptx     → § «La tracciabilità dell'atto» (13.3.3)
  img/versionamento/recepimento.pptx  → § «I canali di intercetto» (13.2)

Sostituiscono le due figure PIL della v3.2 (ver_baseline.png, ver_ciclo.png), ferme al modello
dati di allora: ANSC_ANA_UC, ANSC_DIZ_*, ANSC_CFG_OPERAZIONE, ANSC_CFG_REGOLA(+_CONDIZIONE),
ANSC_STATO_ATTO.ID_VERSIONE, CAMPO_SIPO, regole di copertura e mutua esclusione.

Fonte della struttura: gli script della base dati di collaudo [R25]
(Sorgenti Documentali/COLLAUDO - DDL e DML.zip), letti da verifica_ddl.leggi_cartella:
  · ANSC_CFG_VERSIONE: COD_STATO BOZZA/ATTIVA/STORICA, indice unico «una sola ATTIVA»,
    COD_VERSIONE_ANSC, ID_VERSIONE_ANSC, TS_ATTIVAZIONE, UTENTE_ATTIVAZIONE;
  · ID_VERSIONE su ANSC_CFG_UC (senza FK), ALLEGATI_USECASE (in PK, FK),
    SOGGETTI_USECASE (in PK, senza FK), RICONCILIAZ_DIZIONARI (FK);
  · senza ID_VERSIONE: ANSC_CFG_CAMPO, ANSC_CFG_TEMPLATE, ANSC_CFG_DOMINIO_SIPO,
    COMUNICAZ_ANAGRAFICA_USECASE;
  · DOMINIO_DECODIFICA.ID_VERSIONE = versione della tabella ANSC (R901), non la baseline;
  · ANSC_STATO_ATTO: ID_VERSIONE_ANSC, TS_VALIDAZIONE, nessuna colonna di baseline;
    ANSC_PAYLOAD: TXT_PAYLOAD.

Il PNG per il .docx si ottiene con `qlmanage -t -s 2400 -o <cartella> <file.pptx>`.

    /Library/Developer/CommandLineTools/usr/bin/python3 strumenti/diagrammi_versionamento_pptx.py
"""
import os
import sys

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diagramma_workflow_pptx import (  # noqa: E402
    PAL, INK, MUTED, rgb, riquadro, testo, freccia, gomito)

QUI = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(QUI, 'img', 'versionamento')
TITOLO = '1f3a5f'
ROSSO, BLU, VERDE, GIALLO, VIOLA = '9b2c3a', '1f4e8c', '2e6b45', '8a6414', '5b3f85'


def nuova(larg, alt):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(larg), Inches(alt)
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    bg = sl.background.fill
    bg.solid()
    bg.fore_color.rgb = rgb('ffffff')
    return prs, sl


def cornice(sl, x, y, w, h, colore, titolo, col_titolo):
    """Banda: bordo colorato su fondo bianco, titolo in alto a sinistra."""
    s = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = 0.03
    s.fill.solid()
    s.fill.fore_color.rgb = rgb('ffffff')
    s.line.color.rgb = rgb(PAL[colore][0])
    s.line.width = Pt(1.4)
    s.shadow.inherit = False
    testo(sl, x + 0.15, y + 0.07, w - 0.3, 0.22, titolo, 9.5, True, col_titolo)
    return s


def tabella(sl, x, y, w, h, colore, nome, righe, nota=None, tratteggio=False):
    """Scheda di tabella: nome in grassetto, righe di colonne, nota in corsivo."""
    r = [(nome, 8.5, True, None)] + [(t, 7, False, INK) for t in righe]
    if nota:
        r.append((nota, 6.5, False, MUTED))
    return riquadro(sl, x, y, w, h, colore, r, tratteggio=tratteggio)


def legenda(sl, x, y, voci, passo=1.85):
    for k, (col, t) in enumerate(voci):
        riquadro(sl, x + k * passo, y, 0.22, 0.12, col, [('', 6, False, None)],
                 forma=MSO_SHAPE.RECTANGLE)
        testo(sl, x + k * passo + 0.28, y - 0.02, passo - 0.3, 0.16, t, 7)


# ───────────────────────────────────────────────────────────── 13.3.3 · la baseline
def baseline(percorso):
    prs, sl = nuova(10.0, 7.2)
    testo(sl, 0.3, 0.15, 9.4, 0.32, 'La baseline: che cosa si versiona e che cosa si replica',
          15, True, TITOLO, PP_ALIGN.CENTER)
    testo(sl, 0.3, 0.47, 9.4, 0.22, 'Struttura dagli script della base dati di collaudo [R25], '
          'schema MATR_USR', 8.5, False, MUTED, PP_ALIGN.CENTER, corsivo=True)

    # ── 1 · ciò che ANSC dichiara
    cornice(sl, 0.25, 0.8, 9.5, 1.3, 'rosso',
            'CIÒ CHE ANSC DICHIARA — replicato, fuori dalla baseline', ROSSO)
    tabella(sl, 0.45, 1.12, 2.95, 0.85, 'rosso', 'DOMINIO_DECODIFICA · VALORE_DOMINIO',
            ['i dizionari, caricati con R901', 'ID_VERSIONE = versione della tabella ANSC,',
             'non la baseline del Comune'])
    tabella(sl, 3.52, 1.12, 2.95, 0.85, 'rosso', 'Catalogo degli UC (ANSC_03)',
            ['un dizionario come gli altri: ANSC non', 'cancella un UC, ne chiude la validità'])
    tabella(sl, 6.6, 1.12, 2.95, 0.85, 'grigio', 'Mapping ufficiale dei campi',
            ['repository ANSC, changelog_mapping.md', 'non è una decodifica: nessun servizio',
             'cooperativo lo espone'])

    # ── 2 · ciò che il Comune decide
    cornice(sl, 0.25, 2.25, 9.5, 3.02, 'blu',
            'CIÒ CHE IL COMUNE DECIDE — la baseline e le tabelle che la richiamano', BLU)
    ver = tabella(sl, 0.45, 2.62, 2.75, 2.2, 'giallo', 'ANSC_CFG_VERSIONE',
                  ['COD_STATO: BOZZA · ATTIVA · STORICA', 'una sola ATTIVA (indice unico)',
                   'COD_VERSIONE_ANSC · ID_VERSIONE_ANSC:', 'la revisione ANSC recepita',
                   'TS_ATTIVAZIONE · UTENTE_ATTIVAZIONE', 'NUM_UC_TOCCATI · DESCRIZIONE'],
                  'la tabella di governo')
    testo(sl, 3.72, 2.55, 2.9, 0.18, 'Con ID_VERSIONE', 8, True, BLU)
    con = [
        ('ANSC_CFG_UC', 'gli UC adottati: tipo atto, priorità, logica', 'senza chiave esterna', True),
        ('ALLEGATI_USECASE', 'i documenti per UC', 'nella chiave primaria, con chiave esterna',
         False),
        ('SOGGETTI_USECASE', 'i soggetti per UC e i loro ruoli',
         'nella chiave primaria, senza chiave esterna', True),
        ('RICONCILIAZ_DIZIONARI', 'come un valore SIPO diventa ANSC', 'con chiave esterna', False),
    ]
    for k, (nome, cosa, legame, per_valore) in enumerate(con):
        b = tabella(sl, 3.72, 2.78 + k * 0.52, 2.9, 0.44, 'verde', nome, [cosa + ' · ' + legame])
        freccia(sl, b, 1, ver, 3, tratteggio=per_valore, spessore=1.0)
    testo(sl, 6.85, 2.55, 2.75, 0.18, 'Senza ID_VERSIONE negli script', 8, True, ROSSO)
    tabella(sl, 6.85, 2.78, 2.7, 1.98, 'grigio', 'Fuori dalla baseline',
            ['ANSC_CFG_CAMPO — i campi per UC,', 'la tabella che cambia di più',
             'ANSC_CFG_TEMPLATE — le interrogazioni', 'ANSC_CFG_DOMINIO_SIPO',
             'COMUNICAZ_ANAGRAFICA_USECASE'], 'OP-103', tratteggio=True)
    testo(sl, 0.45, 4.92, 9.1, 0.5,
          'La nuova baseline nasce copiando la precedente e applicando il solo differenziale '
          'pubblicato da ANSC. Negli script la copia può riguardare soltanto le tabelle con '
          'ID_VERSIONE; le note degli sviluppatori prevedono di toglierla anche da '
          'ALLEGATI_USECASE e SOGGETTI_USECASE e valutano di eliminare ANSC_CFG_VERSIONE (OP-103).',
          7.5, False, MUTED, corsivo=True)

    # ── 3 · tracciabilità
    cornice(sl, 0.25, 5.42, 9.5, 1.35, 'verde',
            'TRACCIABILITÀ — che cosa resta dell’atto formato', VERDE)
    a = tabella(sl, 0.45, 5.74, 2.95, 0.88, 'verde', 'ANSC_STATO_ATTO · ANSC_PAYLOAD',
                ['TXT_PAYLOAD: il modello evento depositato', 'ID_VERSIONE_ANSC · TS_VALIDAZIONE',
                 'nessuna colonna di baseline'])
    b = tabella(sl, 3.62, 5.74, 2.85, 0.88, 'giallo', 'ANSC_CFG_VERSIONE',
                ['la baseline è quella attivata per ultima', 'prima di TS_VALIDAZIONE',
                 '(confronto con TS_ATTIVAZIONE)'])
    c = tabella(sl, 6.7, 5.74, 2.85, 0.88, 'rosso', 'Il limite',
                ['TS_ATTIVAZIONE è una per riga: riattivare', 'una versione precedente la sovrascrive',
                 'e la ricostruzione per data si perde'], 'OP-103')
    freccia(sl, a, 3, b, 1)
    freccia(sl, b, 3, c, 1, tratteggio=True)

    legenda(sl, 0.3, 6.92, [('rosso', 'dichiarato da ANSC'), ('giallo', 'governo della baseline'),
                            ('verde', 'deciso dal Comune / atto'), ('grigio', 'fuori dalla baseline')],
            passo=2.1)
    testo(sl, 8.0, 6.89, 1.8, 0.2, 'freccia piena: chiave esterna · tratteggio: per valore',
          6.5, False, MUTED, corsivo=True)
    prs.save(percorso)
    return percorso


# ───────────────────────────────────────────────────────────── 13.2 · il ciclo di recepimento
def recepimento(percorso):
    prs, sl = nuova(10.0, 7.6)
    testo(sl, 0.3, 0.15, 9.4, 0.32, 'Il ciclo di recepimento di una nuova versione della '
          'configurazione', 15, True, TITOLO, PP_ALIGN.CENTER)

    cornice(sl, 0.25, 0.6, 9.5, 1.55, 'giallo',
            'INTERCETTO — accorgersi che ANSC ha cambiato qualcosa', GIALLO)
    canali = [
        ('blu', '1 · Sentinella sul catalogo', 'R901 /config/decodifica/elenco: la versione di '
         'ciascuna decodifica, quindi anche ANSC_03 e ANSC_100. Dentro il perimetro.'),
        ('rosso', '2 · Sentinella sul repository', 'changelog_mapping.md: il differenziale campo '
         'per campo già calcolato da ANSC. Fuori perimetro: richiede il vincolo di rete.'),
        ('grigio', '3 · Rete di sicurezza a runtime', 'R009 risponde 50002 / 50001 / 400001: la '
         'configurazione ha già divergito. Intercetto tardivo.'),
        ('viola', '4 · Avvisi di sistema', 'Web app ANSC: nessuna fra le operazioni cooperative '
         'li espone. Resta un presidio umano.'),
    ]
    box = []
    for k, (col, t, s) in enumerate(canali):
        box.append(riquadro(sl, 0.42 + k * 2.33, 0.93, 2.18, 1.08, col,
                            [(t, 8.5, True, None), (s, 7, False, MUTED)]))

    conf = riquadro(sl, 2.6, 2.45, 4.8, 0.62, 'blu',
                    [('Confronto con la baseline ATTIVA', 9, True, None),
                     ('versione per decodifica · UC toccati · campi aggiunti e rimossi', 7, False,
                      MUTED)])
    for k in range(3):
        freccia(sl, box[k], 2, conf, 0)

    rombo = riquadro(sl, 3.55, 3.3, 2.9, 0.72, 'giallo', [('Qualcosa è cambiato?', 9, True, None)],
                     forma=MSO_SHAPE.DIAMOND)
    freccia(sl, conf, 2, rombo, 0)
    nulla = riquadro(sl, 7.55, 3.36, 2.0, 0.6, 'grigio',
                     [('Nessuna azione', 9, True, None),
                      ('la baseline attiva resta quella', 7, False, MUTED)])
    freccia(sl, rombo, 3, nulla, 1, colore='b03a48')
    testo(sl, 6.55, 3.42, 0.5, 0.18, 'NO', 7.5, True, 'b03a48')
    testo(sl, 5.1, 4.03, 0.4, 0.18, 'SÌ', 7.5, True, VERDE)

    imp = riquadro(sl, 2.2, 4.3, 5.6, 0.68, 'giallo',
                   [('importaCampi in modalità «nuova versione»', 9, True, None),
                    ('crea una baseline in BOZZA in ANSC_CFG_VERSIONE: copia della versione attiva '
                     'e applicazione del solo differenziale; negli script la copia vale per le '
                     'tabelle con ID_VERSIONE (OP-103)', 7, False, MUTED)])
    freccia(sl, rombo, 2, imp, 0)

    rep = riquadro(sl, 2.2, 5.22, 5.6, 0.78, 'blu',
                   [('Report d’impatto', 9, True, None),
                    ('quali tipi atto del Comune sono coinvolti · quali campi nuovi di ANSC_CFG_CAMPO '
                     'non hanno ancora un ALIAS_CAMPO_SIPO · quali UC nuovi non hanno una riga in '
                     'ANSC_CFG_UC · quali UC ritirati sono ancora configurati', 7, False, MUTED)])
    freccia(sl, imp, 2, rep, 0)

    lav = riquadro(sl, 0.45, 6.3, 3.6, 0.78, 'giallo',
                   [('Il funzionario lavora solo i buchi', 9, True, None),
                    ('alias SIPO dei campi nuovi; riga di ANSC_CFG_UC con tipo atto, priorità e '
                     'logica per gli UC nuovi', 7, False, MUTED)])
    att = riquadro(sl, 4.45, 6.3, 3.0, 0.78, 'verde',
                   [('Attivazione', 9, True, None),
                    ('simulazione su atti reali, poi ATTIVA; la precedente diventa STORICA',
                     7, False, MUTED)])
    chi = riquadro(sl, 7.8, 6.3, 1.75, 0.78, 'viola',
                   [('Chi attiva', 9, True, None),
                    ('l’USC, secondo l’organizzazione del Comune (OP-37)', 7, False, MUTED)])
    freccia(sl, rep, 2, lav, 0)
    freccia(sl, lav, 3, att, 1)
    freccia(sl, chi, 1, att, 3, colore=PAL['viola'][0])
    gomito(sl, [(5.95, 7.08), (5.95, 7.22), (2.25, 7.22), (2.25, 7.08)], colore='b03a48',
           tratteggio=True)
    testo(sl, 2.6, 7.24, 3.2, 0.16, 'simulazione non superata: si torna a lavorare', 6.5, False,
          'b03a48', PP_ALIGN.CENTER, corsivo=True)

    legenda(sl, 6.0, 7.32, [('blu', 'concentratore'), ('giallo', 'configurazione'),
                            ('verde', 'esercizio')], passo=1.25)
    prs.save(percorso)
    return percorso


if __name__ == '__main__':
    os.makedirs(DEST, exist_ok=True)
    print('scritto:', baseline(os.path.join(DEST, 'baseline.pptx')))
    print('scritto:', recepimento(os.path.join(DEST, 'recepimento.pptx')))
