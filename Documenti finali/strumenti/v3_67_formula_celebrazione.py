# -*- coding: utf-8 -*-
"""v3.67 dell'analisi, dal FILE REALE della v3.66 (03/12/2026).

Richiesta dell'utente: riportare nell'analisi le stampe della formula di celebrazione di
matrimoni e unioni civili (modelli Jasper 848, 849, 827 di common/pdf-gen-sc), in un paragrafo
nuovo del capitolo «Costruzione del payload e validazione dei campi obbligatori», prima di
«Gli allegati richiesti dall’UC».

    /Library/Developer/CommandLineTools/usr/bin/python3 strumenti/v3_67_formula_celebrazione.py
"""
import os
import sys

import docx

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import docx_comune as D               # noqa: E402

BASE = os.path.dirname(QUI)
SRC = os.path.join(BASE, 'ANALISI_Integrazione-ANSC_v3.66.docx')
OUT = os.path.join(BASE, 'ANALISI_Integrazione-ANSC_v3.67.docx')
DATA = '03/12/2026'
TITOLO = 'La formula di celebrazione: matrimoni e unioni civili'

RIGHE = [
    ('Modello', 'Area', 'Dati variabili', 'Contenuto'),
    ('848 FormulaCelebrazioneMatrimonio_CIVILE', 'Matrimoni',
     'nome e cognome dello sposo e della sposa',
     'identificazione degli sposi; lettura degli artt. 143, 144 e 147 del Codice Civile; le due '
     'domande di consenso; la domanda ai testimoni; la proclamazione «In nome della legge Vi '
     'dichiaro uniti in matrimonio»'),
    ('849 FormulaCelebrazioneMatrimonio_EXTREMIS', 'Matrimoni',
     'come il modello 848',
     'il testo del modello 848 con in più il giuramento sull’assenza degli impedimenti non '
     'suscettibili di dispensa (artt. 84, 86, 87 numeri 1, 2 e 4, e 88 del Codice Civile): è la '
     'formula del matrimonio in imminente pericolo di vita'),
    ('827 FormulaPerLaCelebrazioneDellUnioneCivile', 'Unioni civili',
     'nome, cognome e sesso delle due parti; il modello dichiara anche nome e cognome dei due '
     'testimoni, che il testo non stampa',
     'identificazione delle parti; conferma dell’assenza di cause impeditive; lettura dei commi '
     '11 e 12 dell’art. 1 della legge 20 maggio 2016, n. 76; le due dichiarazioni; la domanda ai '
     'testimoni; la proclamazione. Le concordanze di genere seguono il sesso delle parti'),
]


def main():
    doc = docx.Document(SRC)
    if any(p.style.name.startswith('Heading') and p.text.strip() == TITOLO
           for p in doc.paragraphs):
        raise SystemExit('paragrafo già presente')
    ancora = D.h(doc, 2, 'Gli allegati richiesti dall’UC')._p
    modello = D.trova_tabella(doc, 'versione', 'sintesi dei cambiamenti')

    D.para(doc, ancora, TITOLO, stile='Heading 2')
    D.para(doc, ancora,
           'Per la cerimonia di matrimonio e di unione civile SIPO produce una stampa con il testo '
           'che l’ufficiale dello stato civile legge agli sposi o alle parti: la formula di '
           'celebrazione. È una stampa di supporto al rito. Non è l’atto, non entra nel modello '
           'evento e non si deposita in ANSC; la si riporta qui perché accompagna proprio il '
           'momento in cui l’atto digitale si forma, e perché i dati che usa dicono quando può '
           'essere prodotta.')
    D.para(doc, ancora,
           'I modelli sono tre, tutti modelli Jasper del componente di stampa comune '
           '(common/pdf-gen-sc, cartella jasper_templates, sottocartelle Matrimoni e Unioni):')
    D.tabella(doc, ancora, RIGHE, modello, larghezze=[1.7, 0.9, 1.6, 2.6])
    D.para(doc, ancora,
           'Il testo è scritto dentro il modello: non passa dal formulario (PKG_FORMULARI) che '
           'compone il testo degli atti, e l’unica parte variabile sono i nomi. Come per le altre '
           'stampe di SIPO, in esercizio il modello si legge dalla tabella TEMPLATE e la copia nel '
           'repository è di riferimento: la versione in uso può differire. Nel codice delle '
           'maschere di matrimoni e unioni civili non compare un richiamo esplicito ai tre '
           'modelli, perché la stampa si sceglie per identificativo dalla base dati. [DA '
           'VERIFICARE: da quale pagina e con quale pulsante si lancia la stampa, e se i modelli '
           'in esercizio coincidono con quelli del repository.]')
    D.para(doc, ancora,
           'Due conseguenze per l’integrazione con ANSC.')
    D.voce(doc, ancora, 'Non va confusa con le formule ministeriali. ',
           'Le formule che il mapping ANSC associa agli UC di matrimonio e di unione civile sono '
           'diciture dell’atto, scelte in configurazione e trasmesse nel modello evento; la '
           'formula di celebrazione è il testo letto in sala e resta una stampa locale di SIPO, '
           'senza corrispondente in ANSC.')
    D.voce(doc, ancora, 'Si può stampare prima di conoscere i testimoni. ',
           'Il testo usa solo i nomi degli sposi o delle parti; i testimoni sono chiamati in causa '
           'ma non nominati (nel modello 827 i loro campi sono dichiarati e non stampati). La '
           'stampa è quindi compatibile con il vincolo per cui i testimoni non si acquisiscono in '
           'anticipo e si registrano dopo la cerimonia, mentre ANSC li pretende al deposito: la '
           'formula si prepara prima del rito, la validazione R009 avviene dopo.')
    D.para(doc, ancora, '')

    for f in D.frontespizio(doc, '3.67', 'ANALISI_Integrazione-ANSC_v3.67', DATA) or []:
        print('  ', f)
    for s in doc.sections:
        for parte in (s.header, s.footer):
            for t in parte.tables:
                for r in t.rows:
                    for c in r.cells:
                        if c.text.strip() == 'Versione 3.66':
                            D.riscrivi_cella(c, 'Versione 3.67')
    D.storia(doc, DATA, '3.67',
             'Costruzione del payload e validazione dei campi obbligatori',
             'Nuovo paragrafo «La formula di celebrazione: matrimoni e unioni civili»: le tre '
             'stampe di SIPO con il testo letto durante il rito (modelli 848 civile, 849 in '
             'imminente pericolo di vita, 827 unione civile), i dati che usano, la distinzione '
             'dalle formule ministeriali ANSC e la compatibilità con l’acquisizione dei testimoni '
             'dopo la cerimonia.')
    doc.save(OUT)
    print('salvato', OUT, D.riepilogo(OUT))


if __name__ == '__main__':
    main()
