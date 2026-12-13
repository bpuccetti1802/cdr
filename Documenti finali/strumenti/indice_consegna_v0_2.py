# -*- coding: utf-8 -*-
"""Indice della consegna v0.2 (13/12/2026), dal FILE REALE della v0.1 ritoccata dall'utente.

Riscrive il solo capitolo «La forma di distribuzione delle parti tecniche»: per ogni parte
tecnica dice CHE COSA si consegna e IN QUALE FORMA documentale, senza le istruzioni operative
(comandi git, convenzioni di nome dei file SQL, controlli) che stavano nella v0.1.
Non rieseguire genera_indice_consegna.py: perderebbe i ritocchi dell'utente.
"""
import os
import sys

import docx
from docx.oxml.ns import qn

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import docx_comune as D   # noqa: E402
from genera_testo_libero import h, par, voce, tabella  # noqa: E402

FINALI = os.path.join(os.path.dirname(QUI))
SRC = os.path.join(FINALI, 'INDICE_Consegna-Finale_SIPO-ANSC_v0.1.docx')
NOME = 'INDICE_Consegna-Finale_SIPO-ANSC_v0.2'
OUT = os.path.join(FINALI, NOME + '.docx')
DATA = '13/12/2026'
TITOLO = 'La forma di distribuzione delle parti tecniche'

PARTI = [
    ['Parte', 'Che cosa si consegna', 'In quale forma', 'Documento che la accompagna'],
    ['Codice sorgente',
     'I sorgenti dei componenti nuovi e dei moduli di SIPO modificati, alla versione di '
     'consegna.',
     'Un archivio .zip per componente, con nel nome il componente e la versione. Contiene '
     'solo sorgenti e file di build: niente prodotti della compilazione, niente credenziali. '
     'Per i moduli di SIPO modificati, accanto all’archivio, l’elenco dei file cambiati.',
     'LEGGIMI (una scheda per componente) ed elenco degli archivi con la loro impronta.'],
    ['Script della base dati',
     'Gli script che creano e popolano gli oggetti della base dati (tabelle, viste, '
     'trigger, dati di configurazione) e quelli che li rimuovono.',
     'File .sql in una cartella, numerati nell’ordine di esecuzione, con uno script '
     'principale che li esegue tutti.',
     'Il modello dati (deliverable 02), che descrive gli oggetti creati.'],
    ['Contratti delle interfacce',
     'I contratti OpenAPI dei servizi nuovi.',
     'I file .yaml così come sono, nella sottocartella «Contratti OpenAPI» del deliverable 03.',
     'La specifica delle API (deliverable 03), generata dai contratti.'],
    ['Configurazione e rilascio',
     'I manifest di rilascio dei componenti e l’elenco delle proprietà di configurazione.',
     'File di testo nella cartella del codice sorgente; per i segreti, solo il nome della '
     'proprietà, mai il valore.',
     'Il manuale di gestione applicativo (deliverable 08).'],
    ['Lista oggetti software',
     'Tutti gli oggetti software della fornitura, nuovi e modificati.',
     'Un foglio .xlsx, un oggetto per riga.',
     'Nessuno: è essa stessa l’indice del codice consegnato.'],
]

LEGGIMI = [
    ('Che cosa fa.', 'Il componente e il suo ruolo nell’integrazione.'),
    ('Quale versione.', 'Versione di consegna e, per i moduli di SIPO, la versione di '
                        'partenza rispetto a cui si leggono le modifiche.'),
    ('Con che cosa è fatto.', 'Linguaggio, framework e relative versioni.'),
    ('Come si compila e si avvia.', 'I passi, a partire dall’archivio estratto.'),
    ('Come si configura.', 'Le proprietà da valorizzare, con il loro significato.'),
]

LISTA = [
    ['Colonna', 'Contenuto'],
    ['Componente', 'Il componente o il modulo, come nell’elenco degli archivi.'],
    ['Tipo oggetto', 'Per esempio classe, servizio, pagina, tabella, vista, trigger.'],
    ['Nome', 'Il nome dell’oggetto.'],
    ['Stato', 'Nuovo, modificato o eliminato.'],
    ['Descrizione', 'Una riga.'],
    ['Riferimento', 'Il requisito o il capitolo dei documenti di specifica o di disegno che lo '
                    'giustifica.'],
]


def nuovo_capitolo(d):
    h(d, 1, TITOLO)
    par(d, 'Per le parti tecniche questo indice dice che cosa si consegna e in quale forma, '
           'non come si produce: le modalità di produzione sono di chi ne risponde. La regola '
           'comune è una sola: codice, script, contratti e lista oggetti software si '
           'riferiscono alla stessa versione di consegna, così che ciascuno si ritrovi negli '
           'altri.')
    tabella(d, PARTI, [1.2, 1.9, 2.2, 1.6])
    h(d, 2, 'Il LEGGIMI')
    par(d, 'È un documento in PDF nella cartella del codice sorgente, con una scheda per '
           'componente. Ogni scheda dice:')
    for t, c in LEGGIMI:
        voce(d, t, c)
    h(d, 2, 'La lista oggetti software')
    par(d, 'Il foglio riporta almeno le colonne seguenti.')
    tabella(d, LISTA, [1.6, 5.3])
    h(d, 2, 'Ciò che non si carica in Box')
    par(d, 'Password, chiavi private e certificati non entrano in nessun archivio né in '
           'nessun documento: si consegnano a parte, sul canale concordato con il committente '
           '(punto CF-3). Nei file di configurazione al loro posto compare il nome della '
           'proprietà.')


def heading1(el):
    ppr = el.find(qn('w:pPr'))
    if ppr is None or ppr.find(qn('w:pStyle')) is None:
        return False
    return ppr.find(qn('w:pStyle')).get(qn('w:val')) == 'Heading1'


def testo_el(el):
    return ''.join(x.text or '' for x in el.iter(qn('w:t'))).strip()


def main():
    d = docx.Document(SRC)
    body = d.element.body
    figli = list(body.iterchildren())
    inizio = next(i for i, el in enumerate(figli)
                  if el.tag == qn('w:p') and heading1(el) and testo_el(el) == TITOLO)
    fine = next(i for i in range(inizio + 1, len(figli))
                if figli[i].tag == qn('w:p') and heading1(figli[i]))
    vecchi = figli[inizio:fine]
    for el in vecchi:
        assert not el.findall('.//' + qn('w:commentRangeStart')), 'commento nel capitolo'
    successivo = figli[fine]
    # scrive il capitolo in coda e lo sposta al posto del vecchio
    n_prima = len(list(body.iterchildren()))
    nuovo_capitolo(d)
    tutti = list(body.iterchildren())
    nuovi = tutti[n_prima - 1:-1]          # aggiunti prima di w:sectPr, che resta ultimo
    assert tutti[-1].tag == qn('w:sectPr')
    for el in nuovi:
        successivo.addprevious(el)
    for el in vecchi:
        body.remove(el)
    print('capitolo sostituito: %d elementi tolti, %d inseriti' % (len(vecchi), len(nuovi)))

    for fatto in D.frontespizio(d, '0.2', NOME):
        print('  ' + fatto)
    D.storia(d, DATA, '0.2', '«%s»' % TITOLO,
             'Capitolo riscritto in forma semplificata: per ogni parte tecnica che cosa si '
             'consegna, in quale forma e quale documento la accompagna; contenuto del LEGGIMI e '
             'colonne minime della lista oggetti software; segreti fuori da Box. Tolte le '
             'istruzioni operative di produzione e i controlli.')
    d.save(OUT)
    print('scritto:', os.path.basename(OUT))


if __name__ == '__main__':
    main()
