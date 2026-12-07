# -*- coding: utf-8 -*-
"""ANALISI_Integrazione-ANSC v3.68, dal FILE REALE della v3.67 (rivista a mano dall'utente il
07/12/2026: il cap. «La formula di celebrazione» è diventato capitolo 9 con il § 9.1 «Integrazione
nella nuova versione di SIPO», vuoto).

Richiesta: spiegare le due modalità di integrazione della formula di celebrazione — la stampa,
com'è oggi (vedi la procedura attuale), oppure un pulsante nel flusso delle finestre che apre una
finestra con il testo da leggere.

Fonti (codice SIPO):
  matrim-web gestioneAttiMatrimonio.html:510 «Stampe e comunicazioni», GestioneAttiMatrimonioController
  :1153 redirect:stampeComunicazioni; GestioneAttiMatrimonioValidator:336 e GestioneAttiUnioniValidator
  :378 (solo DEFINITO, SOSPESO, DEFINITO TEMPORANEO); matrim-be GestioneAttoContoller
  .findStatoPraticaForDefinitoTemporaneo (FLG_TEMPORANEO, stato 1, CAN_FINALIZZA); statocivile-web
  StampeComunicazioniController.stampa / callStampa, UtilityStampeComunicazioni.loadTipologieStampa
  (FLG_UI_ATTO_DEFINITO_TEMP), ScConstants:244-266 (15, 16, 105, 288), UtilityStampeComunicazioni
  Matrimonio.popolaMappaFormulaCelebrazione*; statocivile-be StampaDocumentoController /generaDocumento;
  PdfGenerator.generaDocumentoByTemplateForStampaDocumentoModel e generaDocumentoHtmlByTemplate (usata
  da ImplFlow.generaAttoHtmlAndPdfDaFormulario); finalizzazioneAtto1/2.html di matrim-web e unioni-web.
Figure: strumenti/diagramma_formula_celebrazione_pptx.py → img/formula_celebrazione/*.pptx.

    /Library/Developer/CommandLineTools/usr/bin/python3 strumenti/v3_68_formula_integrazione.py
"""
import os
import sys

import docx

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import docx_comune as D               # noqa: E402

BASE = os.path.dirname(QUI)
SRC = os.path.join(BASE, 'ANALISI_Integrazione-ANSC_v3.67.docx')
OUT = os.path.join(BASE, 'ANALISI_Integrazione-ANSC_v3.68.docx')
IMG = os.path.join(QUI, 'img', 'formula_celebrazione')
DATA = '07/12/2026'
SEZIONE = 'Integrazione nella nuova versione di SIPO'

CONFRONTO = [
    ('Aspetto', 'Modalità 1 — la stampa', 'Modalità 2 — il pulsante e la finestra'),
    ('Da dove si lancia', 'Gestione atti, pulsante «Stampe e comunicazioni», poi la scelta '
     'della formula nell’elenco delle stampe.',
     'Le pagine del percorso «Finalizza atto», con il pulsante «FORMULA DI CELEBRAZIONE».'),
    ('Quando', 'Prima del rito, fuori dal percorso dell’atto: si esce dalla pratica e ci si '
     'rientra con «Finalizza atto».',
     'Durante il rito, nella pagina che l’ufficiale ha già aperta e in cui registra testimoni, '
     'data e ora.'),
    ('Supporto in sala', 'Il foglio stampato.', 'Lo schermo della postazione in sala; il '
     'foglio resta possibile con STAMPA.'),
    ('Fonte del testo', 'Il modello Jasper della tabella TEMPLATE.', 'Lo stesso modello, '
     'esportato in HTML invece che in PDF: il testo resta in un posto solo.'),
    ('Sviluppo', 'Nessuno.', 'Un servizio nel back-end di stato civile, un frammento di pagina '
     'comune e il pulsante nelle pagine di matrimoni e unioni civili.'),
    ('Rapporto con ANSC', 'Nessuno: la stampa precede la validazione R009.', 'Nessuno: la '
     'finestra non chiama ANSC e non chiede l’OTP, quindi funziona anche con ANSC non '
     'disponibile.'),
    ('Dove non basta', 'Il foglio si stampa con i nomi del momento: se cambiano dopo, va '
     'ristampato.', 'Una sala senza schermo (rito fuori dalla casa comunale, in imminente '
     'pericolo di vita): lì serve la stampa.'),
]


def main():
    doc = docx.Document(SRC)
    if any(p.text.strip() == 'La procedura attuale' for p in doc.paragraphs):
        raise SystemExit('sezione già presente')
    n_commenti = D.riepilogo(SRC)

    D.sostituisci(
        doc,
        '[DA VERIFICARE: da quale pagina e con quale pulsante si lancia la stampa, e se i '
        'modelli in esercizio coincidono con quelli del repository.]',
        'La stampa si lancia dal pulsante «Stampe e comunicazioni» della gestione degli atti '
        '(§ «Integrazione nella nuova versione di SIPO»). [DA VERIFICARE: se i modelli in '
        'esercizio coincidono con quelli del repository.]', attese=1)

    tit = D.h(doc, 2, SEZIONE)
    modello = D.trova_tabella(doc, 'Modello', 'Area', 'Dati variabili', 'Contenuto')

    # ancora: il primo Heading 1 dopo la sezione; i paragrafi vuoti lasciati dall'utente si tolgono
    el = tit._p.getnext()
    vuoti = []
    while el is not None:
        p = docx.text.paragraph.Paragraph(el, tit._parent) if el.tag.endswith('}p') else None
        if p is not None and p.style.name == 'Heading 1':
            break
        if p is not None and not p.text.strip() and not D.ha_commenti(el) and \
                not el.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}drawing'):
            vuoti.append(el)
        else:
            raise SystemExit('il paragrafo 9.1 non è vuoto: controllare il file')
        el = el.getnext()
    for v in vuoti:
        v.getparent().remove(v)
    a = el

    D.para(doc, a,
           'La formula può arrivare all’ufficiale in due modi: con la stampa, come oggi, oppure '
           'con un pulsante nelle pagine che l’ufficiale usa durante il rito, che apre una '
           'finestra con il testo da leggere. Le due modalità usano lo stesso modello e gli '
           'stessi dati (i nomi degli sposi o delle parti); cambia solo il modo in cui il testo '
           'arriva in sala. Nessuna delle due tocca il percorso verso ANSC: la formula si legge '
           'prima della validazione R009, che nel matrimonio e nell’unione civile si chiama '
           'dopo il rito, quando i testimoni sono registrati.')
    D.immagine(doc, a, os.path.join(IMG, 'due_modalita.pptx.png'), 6.3,
               'Figura — Le due modalità di integrazione della formula di celebrazione (il '
               'diagramma è in PowerPoint, modificabile: img/formula_celebrazione/'
               'due_modalita.pptx).')

    # ── la procedura attuale
    D.para(doc, a, 'La procedura attuale', stile='Heading 3')
    D.para(doc, a, 'Oggi la formula è una delle stampe della funzione «Stampe e comunicazioni», '
               'comune a tutti i registri. Il percorso, ricostruito dal codice, è questo.')
    D.voce(doc, a, '1. La pratica. ',
           'Nella gestione degli atti di matrimonio (o di unione civile) l’operatore cerca la '
           'pratica, seleziona la riga e preme «Stampe e comunicazioni». Il pulsante è ammesso '
           'solo per le pratiche DEFINITO, SOSPESO o DEFINITO TEMPORANEO '
           '(GestioneAttiMatrimonioValidator e GestioneAttiUnioniValidator).')
    D.voce(doc, a, '2. Lo stato DEFINITO TEMPORANEO. ',
           'Non è uno stato di CONF_STATO_PRATICA: lo calcola il back-end '
           '(findStatoPraticaForDefinitoTemporaneo, in matrim-be e unioni-be) quando il tipo '
           'atto è «temporaneo» (CONF_TIPO_ATTI_EXTEND.FLG_TEMPORANEO = S), la pratica è in '
           'stato 1 IN LAVORAZIONE e ATTO_MATRIMONIO_EXTEND porta CAN_FINALIZZA = S. È la '
           'pratica pronta che attende il rito: è da qui che oggi si stampa la formula prima '
           'della cerimonia.')
    D.voce(doc, a, '3. La scelta della stampa. ',
           'La pagina «Stampe e comunicazioni» (statocivile-web) elenca le stampe associate al '
           'modello dell’atto. Per una pratica DEFINITO TEMPORANEO mostra solo le stampe con '
           'CONF_TIPO_STAMPA.FLG_UI_ATTO_DEFINITO_TEMP a S o O; per le pratiche definite o '
           'sospese quelle con il contrassegno vuoto o a S. Le formule sono le stampe 15 '
           '(matrimonio civile), 16 (matrimonio in imminente pericolo di vita), 105 (unione '
           'civile) e 288 (unione civile, pratica definita temporaneamente). [DA VERIFICARE: '
           'il valore del contrassegno per le quattro stampe e il modello Jasper a cui ciascuna '
           'rinvia.]')
    D.voce(doc, a, '4. La generazione. ',
           'Il front-end prepara i dati (popolaMappaFormulaCelebrazione…: nome e cognome degli '
           'sposi o delle parti, letti dalla pratica) e chiama POST /generaDocumento di '
           'statocivile-be, che legge il modello dalla tabella TEMPLATE e produce il PDF '
           '(PdfGenerator.generaDocumentoByTemplateForStampaDocumentoModel). Il PDF si scarica '
           'e si stampa; nulla si scrive sulla pratica.')
    D.voce(doc, a, '5. Dopo il rito. ',
           'L’ufficiale torna alla gestione degli atti e preme «Finalizza atto»: '
           'finalizzazioneAtto1 (sala e ufficiale), finalizzazioneAtto2 (testimoni con i '
           'documenti, data e ora del matrimonio), poi «Conferma Atto».')
    D.para(doc, a, '')

    # ── modalità 1
    D.para(doc, a, 'Modalità 1 — La stampa, come oggi', stile='Heading 3')
    D.para(doc, a,
           'La procedura attuale resta com’è e nella nuova versione di SIPO non richiede '
           'sviluppi. Regge perché il nuovo percorso non cambia ciò su cui si appoggia: prima '
           'del rito la pratica è ancora in lavorazione in SIPO, senza identificativo ANSC, e '
           'lo stato DEFINITO TEMPORANEO si calcola come oggi. Una sola condizione: le pagine '
           'del nuovo percorso devono continuare a scrivere CAN_FINALIZZA come quelle di oggi, '
           'altrimenti la pratica non risulta pronta e la formula non compare nell’elenco. '
           '[DA VERIFICARE: con gli sviluppatori del nuovo percorso.]')
    D.para(doc, a,
           'Il limite è organizzativo: la stampa si fa da un’altra pagina, fuori dal percorso '
           'dell’atto, e il foglio va preparato prima di entrare in sala. Se un nome viene '
           'corretto dopo la stampa, il foglio va rifatto.')
    D.para(doc, a, '')

    # ── modalità 2
    D.para(doc, a, 'Modalità 2 — Il pulsante nel flusso delle finestre', stile='Heading 3')
    D.para(doc, a,
           'Nelle pagine del percorso «Finalizza atto» di matrimoni e unioni civili '
           '(finalizzazioneAtto1 e finalizzazioneAtto2), che sono quelle aperte in sala, si '
           'aggiunge il pulsante «FORMULA DI CELEBRAZIONE». Il pulsante apre una finestra sopra '
           'la pagina con il testo da leggere; chiusa la finestra, l’ufficiale è dove era e '
           'registra testimoni, data e ora come oggi.')
    D.immagine(doc, a, os.path.join(IMG, 'finestra.pptx.png'), 5.6,
               'Figura — La finestra con la formula di celebrazione (ipotesi, nomi di fantasia; '
               'il testo è quello del modello 848; in PowerPoint, modificabile: '
               'img/formula_celebrazione/finestra.pptx).')
    D.voce(doc, a, 'Quando compare il pulsante. ',
           'Solo se il tipo atto ha una formula fra le sue stampe (le stampe 15, 16, 105 o 288 '
           'associate al modello dell’atto). La formula da mostrare si sceglie da sola dal tipo '
           'atto, senza l’elenco delle stampe: matrimonio civile 15, in imminente pericolo di '
           'vita 16, unione civile 105 o 288 secondo lo stato della pratica, con la stessa '
           'regola del contrassegno FLG_UI_ATTO_DEFINITO_TEMP. [DA VERIFICARE: i tipi atto che '
           'hanno più di una formula.]')
    D.voce(doc, a, 'Che cosa mostra la finestra. ',
           'Il titolo con il tipo di rito, i nomi degli sposi o delle parti e il testo in '
           'carattere grande, da leggere dallo schermo. Due pulsanti: STAMPA, che scarica il PDF '
           'della modalità 1 (la riserva, per esempio per una sala senza schermo), e CHIUDI.')
    D.voce(doc, a, 'Da dove viene il testo. ',
           'Dallo stesso modello Jasper della tabella TEMPLATE, esportato in HTML invece che in '
           'PDF. Il componente di stampa lo sa già fare per il testo dell’atto '
           '(PdfGenerator.generaDocumentoHtmlByTemplate, usata da '
           'ImplFlow.generaAttoHtmlAndPdfDaFormulario): serve la variante per i dati delle '
           'stampe (StampaDocumentoModel) e un servizio in statocivile-be, proposto POST '
           '/generaDocumentoHtml, con lo stesso input di /generaDocumento (identificativo del '
           'modello, nome del file, dati). Scartata l’alternativa di copiare il testo in una '
           'tabella o nella pagina: sarebbero due testi da tenere allineati, e il modello in '
           'esercizio può già differire da quello del repository.')
    D.voce(doc, a, 'I dati. ',
           'Gli stessi della stampa, letti dalla pratica all’apertura della finestra con le '
           'funzioni popolaMappaFormulaCelebrazione… e popolaMappaFormulaUnioneCivile. Il '
           'pulsante non invia la pagina: i dati non ancora salvati restano nella pagina e la '
           'finestra mostra quelli già registrati. Se mancano i nomi, la finestra lo dice e non '
           'mostra il testo.')
    D.voce(doc, a, 'Che cosa non fa. ',
           'Non scrive nulla, non cambia lo stato della pratica, non chiama ANSC e non chiede '
           'l’OTP: si può usare anche quando ANSC non è disponibile.')
    D.voce(doc, a, 'Note per gli sviluppatori. ',
           'La finestra è un frammento di pagina comune (common, nella libreria delle pagine '
           'Thymeleaf), usato da matrim-web e unioni-web. L’HTML prodotto da Jasper ha '
           'posizioni fisse pensate per la pagina A4: va mostrato in un riquadro isolato '
           '(iframe) perché i suoi stili non interferiscano con quelli della pagina, e '
           'ingrandito per la lettura a distanza. [DA VERIFICARE: la resa dell’esportazione HTML '
           'dei modelli 848, 849 e 827 e le opzioni dell’esportatore che servono.]')
    D.para(doc, a, '')

    # ── confronto
    D.para(doc, a, 'Le due modalità a confronto', stile='Heading 3')
    D.tabella(doc, a, CONFRONTO, modello, larghezze=[1.3, 2.6, 2.6])
    D.para(doc, a, '')
    D.para(doc, a,
           'Le due modalità non si escludono. La proposta è aggiungere la finestra nel percorso '
           '«Finalizza atto», dove l’ufficiale si trova durante il rito, e lasciare la stampa '
           'disponibile sia dalla finestra sia da «Stampe e comunicazioni», com’è oggi, per i '
           'riti in cui in sala non c’è uno schermo.')
    D.para(doc, a, '')

    for f in D.frontespizio(doc, '3.68', 'ANALISI_Integrazione-ANSC_v3.68', DATA) or []:
        print('  ', f)
    D.storia(doc, DATA, '3.68', 'La formula di celebrazione: matrimoni e unioni civili',
             'Nel paragrafo «Integrazione nella nuova versione di SIPO»: la procedura attuale di '
             'stampa ricostruita dal codice (Stampe e comunicazioni, stato DEFINITO TEMPORANEO, '
             'stampe 15, 16, 105 e 288, servizio /generaDocumento) e le due modalità di '
             'integrazione, la stampa come oggi e il pulsante nel percorso «Finalizza atto» con '
             'la finestra del testo, con due figure e il confronto.')
    doc.save(OUT)
    print('prima', n_commenti, 'dopo', D.riepilogo(OUT))


if __name__ == '__main__':
    main()
