# -*- coding: utf-8 -*-
"""Schemi del modello dati dell'integrazione SIPO-ANSC in MATR_USR, in PowerPoint (12/12/2026).

Sei schemi, uno per file, con forme e connettori nativi (modificabili dall'utente: se li ritocca
diventano la fonte e non si rigenerano). Le colonne delle tabelle nuove si leggono dagli script
(schema_matr_ansc.leggi), non si ricopiano: rigenerando dopo una nuova consegna degli script, i
riquadri si aggiornano da sé. Le tabelle preesistenti di SIPO (grigie) mostrano solo le colonne
che servono a leggere i legami.

Linea piena = chiave esterna dichiarata negli script; tratteggio = riferimento per valore
(la colonna porta l'identificativo, ma nessun vincolo lo garantisce).

    /Library/Developer/CommandLineTools/usr/bin/python3 diagrammi_modello_dati_pptx.py
    (poi qlmanage -t -s 2400 per ciascun .pptx, fatto dallo script)
"""
import os
import subprocess
import sys

from pptx import Presentation
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diagramma_workflow_pptx import INK, MUTED, PAL, _punta, rgb, testo  # noqa: E402
from schema_matr_ansc import leggi  # noqa: E402

QUI = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(QUI, 'img', 'modello_dati')
BW = 3.3                   # larghezza dei riquadri
RIGA = 0.13

COLORE = {'op': 'blu', 'cfg': 'verde', 'diz': 'giallo', 'num': 'rosso', 'ext': 'blu',
          'vista': 'viola', 'sipo': 'grigio'}

# Tabelle preesistenti di SIPO: solo le colonne che servono a leggere i legami
ESISTENTI = {
    'ATTO': [('PK', 'ID_ATTO'), ('', 'NUMERO_ATTO · ANNO · PARTE · SERIE'),
             ('', 'ID_TIPO_ATTO · AREA · ID_STATO_PRATICA'), ('+', 'NUM_COMUNALE_ANSC')],
    'ATTO_BREVE': [('PK', 'ID_ATTO'), ('', 'NUMERO_ATTO · ANNO · AREA')],
    'SOGGETTO': [('PK', 'ID_SOGGETTO'), ('', 'CODICE_INDIVIDUALE'),
                 ('', 'COGNOME · NOME · CODICE_FISCALE')],
    'CONF_TIPO_ATTI': [('PK', 'ID_CONF_TIPO_ATTO'), ('', 'DESCRIZIONE · ID_MODELLO_ATTO'),
                       ('', 'SERIE  (NN = escluso dalle maschere)')],
    'ANSC_STATO_ATTO_BREVE': [('PK', 'ID_ATTO_SIPO'), ('', 'ID_ANSC · ID_STATO · STATO'),
                              ('', 'NUMERO_ATTO')],
    'ANSC_CFG_VERSIONE_BREVE': [('PK', 'ID_VERSIONE'), ('', 'ID_VERSIONE_ANSC · COD_STATO')],
    'COMUNE': [('PK', 'ID_COMUNE'), ('+', 'ID_ANPR')],
    'PROVINCIA': [('PK', 'ID_PROVINCIA'), ('+', 'ID_ANPR')],
    'CONF_STATO_ESTERO': [('PK', 'ID_STATO_ESTERO'), ('+', 'ID_ANPR')],
}
# Colonne delle due tabelle delle logiche, presenti nei DML ma senza DDL
SENZA_DDL = {
    'TIPO_LOGICHE_DI_SCELTA': ['ID_DOMINIO', 'DESCRIZIONE_DOMINIO', 'DATA_INS', 'DATA_UPD',
                               'UTENTE_INS', 'UTENTE_UPD'],
    'LOGICHE_DI_SCELTA': ['ID_DOMINIO', 'COD_LOGICA_DI_SCELTA', 'DESC_LOGICA_DI_SCELTA',
                          'DATA_INS', 'DATA_UPD', 'UTENTE_INS', 'UTENTE_UPD'],
}

# schema: titolo, sottotitolo, dimensioni, riquadri [(chiave, nome mostrato, tipo, x, y)],
# legami [(figlio, colonna, padre, dichiarata)]
SCHEMI = [
    ('001', 'Atto e stato ANSC',
     "Lo stato dell’atto in ANSC, il modello evento inviato, la traccia delle chiamate, le "
     "forzature e le notifiche ricevute", 16.0, 7.0,
     [('ATTO', 'ATTO', 'sipo', 0.4, 1.0),
      ('ANSC_STATO_ATTO', 'ANSC_STATO_ATTO', 'op', 4.4, 1.0),
      ('ANSC_PAYLOAD', 'ANSC_PAYLOAD', 'op', 0.4, 2.7),
      ('ANSC_FORZATURA_VALIDAZIONE', 'ANSC_FORZATURA_VALIDAZIONE', 'op', 0.4, 4.7),
      ('ANSC_LOG_AUDIT', 'ANSC_LOG_AUDIT', 'op', 8.4, 1.0),
      ('ANSC_NOTIFICA', 'ANSC_NOTIFICA', 'op', 12.3, 1.0)],
     [('ANSC_STATO_ATTO', 'ID_ATTO_SIPO', 'ATTO', False),
      ('ANSC_PAYLOAD', 'ID_ATTO_SIPO', 'ANSC_STATO_ATTO', False),
      ('ANSC_FORZATURA_VALIDAZIONE', 'ID_ATTO_SIPO', 'ANSC_STATO_ATTO', False),
      ('ANSC_LOG_AUDIT', 'ID_STATO_ATTO', 'ANSC_STATO_ATTO', False),
      ('ANSC_NOTIFICA', 'ID_ATTO_SIPO', 'ANSC_STATO_ATTO', False)]),
    ('002', 'Soggetti, firmatari e allegati',
     "Gli identificativi dei soggetti dell’atto, i firmatari e lo stato della firma, i "
     "documenti allegati", 16.0, 6.6,
     [('SOGGETTO', 'SOGGETTO', 'sipo', 0.4, 1.0),
      ('ATTO_BREVE', 'ATTO', 'sipo', 0.4, 2.3),
      ('SOGGETTI_EVENTO', 'SOGGETTI_EVENTO', 'op', 0.4, 3.6),
      ('ANSC_SOGGETTO_IDENTIFICATIVI', 'ANSC_SOGGETTO_IDENTIFICATIVI', 'op', 4.4, 1.0),
      ('FIRMATARI', 'FIRMATARI', 'op', 8.4, 1.0),
      ('ANSC_STATO_ATTO_BREVE', 'ANSC_STATO_ATTO', 'op', 8.4, 3.6),
      ('ALLEGATO', 'ALLEGATO', 'op', 12.3, 1.0)],
     [('ANSC_SOGGETTO_IDENTIFICATIVI', 'ID_SOGGETTO_SIPO', 'SOGGETTO', False),
      ('ANSC_SOGGETTO_IDENTIFICATIVI', 'ID_ATTO_SIPO', 'ATTO_BREVE', False),
      ('FIRMATARI', 'ID_SOGGETTO_IDENTIFICATIVI', 'ANSC_SOGGETTO_IDENTIFICATIVI', False),
      ('FIRMATARI', 'ID_ATTO_SIPO', 'ANSC_STATO_ATTO_BREVE', False),
      ('SOGGETTI_EVENTO', 'ID_ATTO', 'ATTO_BREVE', False),
      ('ALLEGATO', 'ID_ATTO_SIPO', 'ANSC_STATO_ATTO_BREVE', False)]),
    ('003', 'Configurazione dei casi d’uso',
     "La baseline, i casi d’uso adottati con la loro interrogazione, i campi, i documenti, i "
     "soggetti e la comunicazione anagrafica per caso d’uso", 12.2, 9.0,
     [('ANSC_CFG_TEMPLATE', 'ANSC_CFG_TEMPLATE', 'cfg', 0.4, 1.0),
      ('CONF_TIPO_ATTI', 'CONF_TIPO_ATTI', 'sipo', 0.4, 2.5),
      ('COMUNICAZ_ANAGRAFICA_USECASE', 'COMUNICAZ_ANAGRAFICA_USECASE', 'cfg', 0.4, 3.7),
      ('ANSC_CFG_UC', 'ANSC_CFG_UC', 'cfg', 4.4, 1.0),
      ('SOGGETTI_USECASE', 'SOGGETTI_USECASE', 'cfg', 4.4, 4.6),
      ('ANSC_CFG_CAMPO', 'ANSC_CFG_CAMPO', 'cfg', 8.4, 1.0),
      ('ALLEGATI_USECASE', 'ALLEGATI_USECASE', 'cfg', 8.4, 3.7),
      ('ANSC_CFG_VERSIONE', 'ANSC_CFG_VERSIONE', 'cfg', 8.4, 6.4)],
     [('ANSC_CFG_UC', 'COD_QUERY_UC', 'ANSC_CFG_TEMPLATE', True),
      ('ANSC_CFG_UC', 'ID_VERSIONE', 'ANSC_CFG_VERSIONE', False),
      ('ANSC_CFG_UC', 'ID_CONF_TIPO_ATTO', 'CONF_TIPO_ATTI', False),
      ('ANSC_CFG_CAMPO', 'COD_UC_ANSC', 'ANSC_CFG_UC', False),
      ('SOGGETTI_USECASE', 'CD_USECASE', 'ANSC_CFG_UC', False),
      ('ALLEGATI_USECASE', 'CD_USECASE', 'ANSC_CFG_UC', False),
      ('ALLEGATI_USECASE', 'ID_VERSIONE', 'ANSC_CFG_VERSIONE', True),
      ('COMUNICAZ_ANAGRAFICA_USECASE', 'CD_USECASE', 'ANSC_CFG_UC', False)]),
    ('004', 'Dizionari e riconciliazione',
     "Le decodifiche ANSC replicate, dove vivono in SIPO, la traduzione dei valori e le "
     "logiche di scelta", 16.0, 6.4,
     [('DOMINIO_DECODIFICA', 'DOMINIO_DECODIFICA', 'diz', 0.4, 1.0),
      ('VALORE_DOMINIO', 'VALORE_DOMINIO', 'diz', 0.4, 2.4),
      ('V_ANSC_DIZ_VALIDO', 'V_ANSC_DIZ_VALIDO  (vista)', 'vista', 0.4, 4.3),
      ('ANSC_CFG_DOMINIO_SIPO', 'ANSC_CFG_DOMINIO_SIPO', 'diz', 4.4, 1.0),
      ('RICONCILIAZ_DIZIONARI', 'RICONCILIAZ_DIZIONARI', 'diz', 8.4, 1.0),
      ('ANSC_CFG_VERSIONE_BREVE', 'ANSC_CFG_VERSIONE', 'cfg', 12.3, 1.0),
      ('TIPO_LOGICHE_DI_SCELTA', 'TIPO_LOGICHE_DI_SCELTA  (senza DDL)', 'diz', 12.3, 2.4),
      ('LOGICHE_DI_SCELTA', 'LOGICHE_DI_SCELTA  (senza DDL)', 'diz', 12.3, 4.1)],
     [('VALORE_DOMINIO', 'ID_DOMINIO', 'DOMINIO_DECODIFICA', False),
      ('ANSC_CFG_DOMINIO_SIPO', 'ID_DOMINIO', 'DOMINIO_DECODIFICA', False),
      ('RICONCILIAZ_DIZIONARI', 'ID_DOMINIO_SIPO', 'ANSC_CFG_DOMINIO_SIPO', False),
      ('RICONCILIAZ_DIZIONARI', 'ID_VERSIONE', 'ANSC_CFG_VERSIONE_BREVE', True),
      ('LOGICHE_DI_SCELTA', 'ID_DOMINIO', 'TIPO_LOGICHE_DI_SCELTA', False),
      ('V_ANSC_DIZ_VALIDO', 'ID_DOMINIO', 'VALORE_DOMINIO', None)]),
    ('005', 'Numerazione comunale',
     "Il numeratore per anno, le richieste di numeri e i numeri staccati con il loro stato",
     16.0, 3.9,
     [('NUMERATORE_COMUNALE', 'NUMERATORE_COMUNALE', 'num', 0.4, 1.0),
      ('PRENOTAZIONE_ATTI', 'PRENOTAZIONE_ATTI', 'num', 4.4, 1.0),
      ('DATI_ATTO_ESTERNO', 'DATI_ATTO_ESTERNO', 'num', 8.4, 1.0),
      ('ATTO_BREVE', 'ATTO', 'sipo', 12.3, 1.0),
      ('ANSC_STATO_ATTO_BREVE', 'ANSC_STATO_ATTO', 'op', 12.3, 2.4)],
     [('DATI_ATTO_ESTERNO', 'ID_PRENOTAZIONE_ATTI', 'PRENOTAZIONE_ATTI', True),
      ('DATI_ATTO_ESTERNO', 'ID_ATTO_SIPO', 'ATTO_BREVE', False),
      ('ANSC_STATO_ATTO_BREVE', 'NUMERO_ATTO', 'DATI_ATTO_ESTERNO', None),
      ('PRENOTAZIONE_ATTI', 'NR_ANNO_ATTO', 'NUMERATORE_COMUNALE', None)]),
    ('006', 'Estensioni delle tabelle di SIPO',
     "Le tabelle 1:1 con ATTO che portano i dati chiesti da ANSC per registro, e le colonne "
     "aggiunte a tabelle esistenti", 18.2, 9.4,
     [('ATTO_CITTADINANZA_EXTEND2', 'ATTO_CITTADINANZA_EXTEND2', 'ext', 0.3, 1.0),
      ('SOGGETTO', 'SOGGETTO', 'sipo', 0.3, 4.95),
      ('ATTO_NASCITA_EXTEND2', 'ATTO_NASCITA_EXTEND2', 'ext', 3.85, 1.0),
      ('ATTO_MATRIMONIO_EXTEND2', 'ATTO_MATRIMONIO_EXTEND2', 'ext', 7.4, 1.0),
      ('ATTO_UNIONE_EXTEND2', 'ATTO_UNIONE_EXTEND2', 'ext', 10.95, 1.0),
      ('ATTO_DIVORZIO_EXTEND2', 'ATTO_DIVORZIO_EXTEND2', 'ext', 14.5, 1.0),
      ('ATTO', 'ATTO', 'sipo', 3.85, 4.95, 13.95),
      ('ATTO_DECESSO_EXTEND2', 'ATTO_DECESSO_EXTEND2', 'ext', 3.85, 6.5),
      ('ATTO_TESTO_FORMULATO', 'ATTO_TESTO_FORMULATO', 'ext', 7.4, 6.5),
      ('ATTO_DELEGA', 'ATTO_DELEGA', 'ext', 10.95, 6.5),
      ('COMUNE', 'ANAG_USR.COMUNE', 'sipo', 14.5, 6.5),
      ('PROVINCIA', 'ANAG_USR.PROVINCIA', 'sipo', 14.5, 7.3),
      ('CONF_STATO_ESTERO', 'ANAG_USR.CONF_STATO_ESTERO', 'sipo', 14.5, 8.1)],
     [('ATTO_NASCITA_EXTEND2', 'ID_ATTO', 'ATTO', False, 'v'),
      ('ATTO_CITTADINANZA_EXTEND2', 'ID_ATTO', 'ATTO', True),
      ('ATTO_CITTADINANZA_EXTEND2', 'ID_SOGGETTO_TUTORE', 'SOGGETTO', True),
      ('ATTO_MATRIMONIO_EXTEND2', 'ID_ATTO', 'ATTO', True, 'v'),
      ('ATTO_UNIONE_EXTEND2', 'ID_ATTO', 'ATTO', False, 'v'),
      ('ATTO_DIVORZIO_EXTEND2', 'ID_ATTO', 'ATTO', True, 'v'),
      ('ATTO_DECESSO_EXTEND2', 'ID_ATTO', 'ATTO', True, 'v'),
      ('ATTO_TESTO_FORMULATO', 'ID_ATTO', 'ATTO', True, 'v'),
      ('ATTO_DELEGA', 'ID_ATTO', 'ATTO', False, 'v')]),
]


def righe_di(chiave, m, legami):
    if chiave in ESISTENTI:
        return ESISTENTI[chiave]
    if chiave in SENZA_DDL:
        rif = {lg[1] for lg in legami if lg[0] == chiave}
        return [('→' if c in rif else '', c) for c in SENZA_DDL[chiave]]
    if chiave in m['viste']:
        return [('', c) for c in m['viste'][chiave]['col']]
    t = m['tabelle'][chiave]
    fk = {c for f in t['fk'] for c in f['col']}
    uk = {c for u in t['uk'] for c in u['col']}
    rif = {lg[1] for lg in legami if lg[0] == chiave and lg[3] is False}
    out = []
    for c in t['ordine']:
        k = 'PK' if c in t['pk'] else 'FK' if c in fk else 'UK' if c in uk else \
            '→' if c in rif else ''
        out.append((k, c))
    return out


def tabella(sl, x, y, titolo, righe, tipo, w=BW):
    h = 0.30 + RIGA * len(righe) + 0.06
    s = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    bordo, fondo = PAL[COLORE[tipo]]
    s.fill.solid()
    s.fill.fore_color.rgb = rgb('ffffff' if tipo == 'sipo' else fondo)
    s.line.color.rgb = rgb(bordo)
    s.line.width = Pt(1.25 if tipo == 'sipo' else 1.75)
    if tipo == 'vista':
        s.line.dash_style = 4
    s.shadow.inherit = False
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = Inches(0.08)
    tf.margin_top, tf.margin_bottom = Inches(0.04), Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = titolo
    r.font.size, r.font.bold, r.font.name = Pt(10), True, 'Arial'
    r.font.color.rgb = rgb(bordo)
    p.space_after = Pt(3)
    for k, c in righe:
        p = tf.add_paragraph()
        if k:
            rk = p.add_run()
            rk.text = (k if k != '+' else 'new') + "  "
            rk.font.size, rk.font.bold, rk.font.name = Pt(7), True, 'Arial'
            rk.font.color.rgb = rgb('b03a48' if k == '+' else bordo)
        rc = p.add_run()
        rc.text = c if k else "         " + c
        rc.font.size, rc.font.name = Pt(8), 'Arial'
        rc.font.color.rgb = rgb(INK)
    return s, h


def lega(sl, figlio, padre, geo, colore, tratteggio, modo=None):
    (fx, fy, fh, fw), (px, py, ph, pw) = geo[figlio], geo[padre]
    if modo == 'v':          # freccia verticale diritta al centro del figlio (padre largo)
        xc = fx + fw / 2
        y1, y2 = (fy + fh, py) if py > fy else (fy, py + ph)
        c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(xc), Inches(y1), Inches(xc),
                                    Inches(y2))
        c.line.color.rgb = rgb(colore)
        c.line.width = Pt(1.5)
        if tratteggio:
            c.line.dash_style = 4
        _punta(c)
        return
    dx = (px + pw / 2) - (fx + fw / 2)
    dy = (py + ph / 2) - (fy + fh / 2)
    if abs(dx) > 0.5:
        sf, sp = (3, 1) if dx > 0 else (1, 3)
    else:
        sf, sp = (2, 0) if dy > 0 else (0, 2)
    c = sl.shapes.add_connector(MSO_CONNECTOR.ELBOW, 0, 0, 0, 0)
    c.begin_connect(geo[figlio + '#s'], sf)
    c.end_connect(geo[padre + '#s'], sp)
    c.line.color.rgb = rgb(colore)
    c.line.width = Pt(1.5)
    if tratteggio:
        c.line.dash_style = 4
    _punta(c)


def legenda(sl, W, H):
    y = H - 0.45
    testo(sl, 0.4, y, W - 0.8, 0.3,
          "Linea piena: chiave esterna dichiarata negli script.   Tratteggio: riferimento per "
          "valore, senza vincolo.   Grigio: tabella preesistente di SIPO (colonne essenziali; "
          "«new» = colonna aggiunta).   PK chiave primaria · FK chiave esterna · UK unicità · "
          "→ riferimento per valore.", 8, False, MUTED, PP_ALIGN.CENTER, corsivo=True)


def genera(m=None):
    m = m or leggi()
    os.makedirs(DIR, exist_ok=True)
    usciti = []
    for cod, titolo, sotto, W, H, riquadri, legami in SCHEMI:
        prs = Presentation()
        prs.slide_width, prs.slide_height = Inches(W), Inches(H)
        sl = prs.slides.add_slide(prs.slide_layouts[6])
        sl.background.fill.solid()
        sl.background.fill.fore_color.rgb = rgb('ffffff')
        testo(sl, 0.3, 0.15, W - 0.6, 0.35, "Schema %s – %s" % (cod, titolo), 15, True,
              '1b3a5c', PP_ALIGN.CENTER)
        testo(sl, 0.3, 0.5, W - 0.6, 0.25, sotto, 9.5, False, MUTED, PP_ALIGN.CENTER,
              corsivo=True)
        geo = {}
        for r in riquadri:
            chiave, nome, tipo, x, y = r[:5]
            w = r[5] if len(r) > 5 else BW
            righe = righe_di(chiave, m, legami)
            s, h = tabella(sl, x, y, nome, righe, tipo, w)
            geo[chiave] = (x, y, h, w)
            geo[chiave + '#s'] = s
            assert y + h < H - 0.45, (cod, chiave, y + h, H)
        for lg in legami:
            f, c, p, dich = lg[:4]
            if dich is None:
                colore = PAL['grigio'][0]
            else:
                colore = PAL['blu'][0] if dich else PAL['grigio'][0]
            lega(sl, f, p, geo, colore, not dich, lg[4] if len(lg) > 4 else None)
        legenda(sl, W, H)
        out = os.path.join(DIR, 'schema_%s.pptx' % cod)
        prs.save(out)
        subprocess.run(['qlmanage', '-t', '-s', '2400', '-o', DIR, out],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        usciti.append((cod, titolo, out + '.png'))
    return usciti


if __name__ == '__main__':
    for u in genera():
        print(u)
