# -*- coding: utf-8 -*-
"""ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC v0.4, dal FILE REALE della v0.3 (07/12/2026).

Richiesta dell'utente: per la ricerca degli atti non ancora chiusi (modalità 1) un diagramma di
flusso dell'AS-IS e del TO-BE, spiegando bene come effettuare le ricerche sulle tabelle nuove.

Fonti: nascita-web GestioneNascitaController.callRicerca; nascita-be GestioneAttoNascitaContoller
.cercaAttiNascita / perform / getCombinedAttoNascitaByCodInd; matrim-entities AttoNascitaRepository;
anagrafe-entities Soggetto (CODICE_INDIVIDUALE, ID_SCHEDA_ANPR precision 15, ID_UNICO_NAZIONALE);
DDL_ANSC_STATO_ATTO_V.2 e DDL_ANSC_SOGGETTO_IDENTIFICATIVI_V.1 [R6].
Figure: strumenti/diagrammi_ricerca_asis_tobe_pptx.py → img/ricerche_ansc/flusso_{asis,tobe}.pptx.

    /Library/Developer/CommandLineTools/usr/bin/python3 strumenti/ricerca_atti_v0_4.py
"""
import os
import sys

import docx

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import docx_comune as D               # noqa: E402

BASE = os.path.dirname(QUI)
SRC = os.path.join(BASE, 'ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC_v0.3.docx')
OUT = os.path.join(BASE, 'ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC_v0.4.docx')
IMG = os.path.join(QUI, 'img', 'ricerche_ansc')
DATA = '07/12/2026'
TITOLO = 'Il flusso della ricerca: oggi e domani'

TABELLE = [
    ('Tabella', 'Colonne che servono alla ricerca', 'Chiavi e indici negli script [R6]',
     'Interrogazioni'),
    ('MATR_USR.ANSC_STATO_ATTO',
     'ID_ATTO_SIPO, ID_ANSC, ID_STATO, STATO, COD_FASE, COD_PAGINA_RIPRESA, NUMERO_ATTO',
     'PK su ID_ATTO_SIPO. Nessun indice su ID_ANSC.',
     'Q1 (dall’idAnsc all’atto), Q5 (stato delle righe dell’elenco)'),
    ('ANSC_SOGGETTO_IDENTIFICATIVI',
     'ID_ATTO_SIPO, ID_SOGGETTO_SIPO, ID_ANSC_SOGGETTO, ID_SCHEDA_ANPR e ID_UNICO_NAZIONALE '
     '(VARCHAR2(50)), TY_SOGGETTO, CD_SOGGETTO',
     'PK su ID_SOGGETTO_IDENTIFICATIVI; indice solo su ID_ANSC_SOGGETTO. Lo script non '
     'dichiara lo schema.',
     'Q2 (dal soggetto agli atti), Q4 (dall’idSoggettoAnsc al codice individuale)'),
    ('ANAG_USR.SOGGETTO (esistente)',
     'ID_SCHEDA_ANPR NUMBER(15), ID_UNICO_NAZIONALE, CODICE_INDIVIDUALE',
     'Esistente. [DA VERIFICARE: indici sulle due colonne ANPR.]',
     'Q3 (dai codici ANPR al codice individuale)'),
    ('MATR_USR.SOGGETTO (esistente)', 'ID_SOGGETTO, CODICE_INDIVIDUALE', 'Esistente.',
     'Q4 e ramo «Codice Individuale» di oggi'),
    ('MATR_USR.ATTO e ATTO_<registro> (esistenti)', 'ID_ATTO, ID_TIPO_ATTO, DATA_PRATICA',
     'Esistenti.', 'Ramo «per ID_ATTO»'),
]

ESITI = [
    ('Caso', 'Che cosa mostra la pagina'),
    ('Identificativo di forma non valida',
     'Messaggio sul campo; nessuna interrogazione.'),
    ('Q1 senza righe', 'Elenco vuoto con il pulsante CERCA IN ANSC (§ «La consultazione di '
     'ANSC»).'),
    ('Q1 trova l’atto, ma l’atto è di un altro registro',
     'Elenco vuoto e messaggio con il registro dell’atto (area di CONF_TIPO_ATTI), così '
     'l’operatore sa dove cercarlo.'),
    ('Q3 senza righe', 'Si prova Q2 (la persona può non essere in anagrafe, per esempio un '
     'non residente); se anche Q2 è vuota, elenco vuoto con CERCA IN ANSC.'),
    ('Q4 senza codice individuale', 'Si usa l’elenco degli atti di Q2 per lo stesso '
     'identificativo, filtrato sul ruolo di intestatario.'),
    ('Più codici individuali per lo stesso identificativo',
     'Non dovrebbe accadere. [DA VERIFICARE: unicità dei codici ANPR in ANAG_USR.SOGGETTO.] '
     'Proposta: si cercano gli atti di tutti e l’intestazione dell’elenco lo segnala.'),
]


def sql(doc, a, righe):
    D.ddl(doc, a, righe)
    D.para(doc, a, '')


def main():
    doc = docx.Document(SRC)
    if any(p.text.strip() == TITOLO for p in doc.paragraphs):
        raise SystemExit('sezione già presente')

    # le figure successive alla 5 slittano di due
    for vecchio, nuovo in (('Figura 8 —', 'Figura 10 —'), ('Figura 7 —', 'Figura 9 —'),
                           ('Figura 6 —', 'Figura 8 —')):
        D.sostituisci(doc, vecchio, nuovo, attese=1)

    a = D.h(doc, 2, 'La consultazione di ANSC')._p
    modello = D.trova_tabella(doc, '#', 'intervento', 'dettaglio')

    D.para(doc, a, TITOLO, stile='Heading 2')
    D.para(doc, a,
           'Questa sezione descrive il percorso di una ricerca della modalità 1 dal pulsante '
           'CERCA all’elenco, prima com’è oggi e poi com’è proposto. L’esempio è il registro '
           'delle nascite. Gli altri registri hanno la stessa struttura: una pagina con le '
           'linguette, un back-end che sceglie l’interrogazione secondo la linguetta e un '
           'elenco costruito dalle tabelle del registro [S1].')

    # ── AS-IS
    D.para(doc, a, 'Oggi (AS-IS)', stile='Heading 3')
    D.immagine(doc, a, os.path.join(IMG, 'flusso_asis.pptx.png'), 6.3,
               'Figura 6 — La ricerca delle pratiche oggi, nel registro delle nascite (il '
               'diagramma è in PowerPoint, modificabile: img/ricerche_ansc/flusso_asis.pptx).')
    D.voce(doc, a, 'La pagina. ',
           'Il front-end (nascita-web, GestioneNascitaController.callRicerca) invia a '
           'POST /cercaAttiNascita il nome della linguetta attiva (tabRicerca), i criteri di '
           'quella linguetta, la pagina corrente e l’utente con la sua organizzazione.')
    D.voce(doc, a, 'La scelta dell’interrogazione. ',
           'Il back-end (nascita-be, cercaAttiNascita) sceglie il ramo con uno switch sulla '
           'linguetta. Estremi Pratica: ATTO per numero, parte, serie, anno ed esponente, '
           'tutti insieme, con tipo rito e stato pratica se indicati; in alternativa tipo e '
           'stato, limitati all’organizzazione dell’utente. Estremi Anagrafici: nome, cognome, '
           'sesso e data di nascita del neonato su GESTIONE_ATTO_NASCITA, con ripiego su '
           'ATTO_NASCITA_SOGGETTO. Codice Fiscale: MATR_USR.SOGGETTO.CODICE_FISCALE verso il '
           'soggetto definito di ATTO_NASCITA e, se non si trova nulla, verso il soggetto '
           'interessato di ATTO_NASCITA_SOGGETTO.')
    D.voce(doc, a, 'Il codice individuale. ',
           'Il ramo «Codice Individuale» esegue le stesse due interrogazioni (soggetto definito '
           'e soggetto interessato) con MATR_USR.SOGGETTO.CODICE_INDIVIDUALE, le unisce in '
           'memoria senza doppioni, le ordina e ne ritaglia la pagina '
           '(getCombinedAttoNascitaByCodInd). È questo il ramo che la proposta riusa per gli '
           'intestatari.')
    D.voce(doc, a, 'L’elenco. ',
           'perform() trasforma ogni atto in una riga: pagina di dieci righe ordinate per '
           'DATA_PRATICA decrescente, stato dalla descrizione di CONF_STATO_PRATICA, maschera '
           'da aprire da CONF_TIPO_ATTI.MASCHERA_UI, numero esteso, dichiarante o genitori con '
           'una lettura di SOGGETTO per riga. Le azioni della riga dipendono dallo stato della '
           'pratica e aprono la maschera con l’identificativo dell’atto.')
    D.voce(doc, a, 'Che cosa manca. ',
           'Nessun ramo usa gli identificativi ANSC o ANPR e l’elenco non legge lo stato ANSC: '
           'una pratica in lavorazione e un atto già firmato in ANSC si presentano allo stesso '
           'modo.')
    D.para(doc, a, '')

    # ── TO-BE
    D.para(doc, a, 'Domani (TO-BE)', stile='Heading 3')
    D.immagine(doc, a, os.path.join(IMG, 'flusso_tobe.pptx.png'), 6.3,
               'Figura 7 — La ricerca delle pratiche proposta, con il risolutore ANSC e lo '
               'stato ANSC sull’elenco (il diagramma è in PowerPoint, modificabile: '
               'img/ricerche_ansc/flusso_tobe.pptx).')
    D.para(doc, a, 'Il flusso proposto ha sei passi. Le parti nuove sono il campo e il blocco '
               'della pagina, il risolutore, il ramo «per ID_ATTO», la lettura dello stato ANSC '
               'e le azioni che ne dipendono; tutto il resto è il flusso di oggi.')
    D.voce(doc, a, '1. La pagina. ',
           'Nella linguetta Estremi Pratica il campo «Identificativo ANSC» (parametro idAnsc, '
           'S-5); nella linguetta Estremi Anagrafici il blocco tipoIdentificativo, '
           'identificativo e ruoloSoggetto (S-10). Il front-end controlla la forma prima di '
           'inviare: idAnsc in quattro parti, scheda ANPR di sole cifre. Le altre ricerche non '
           'cambiano.')
    D.voce(doc, a, '2. Il risolutore. ',
           'Se arrivano i parametri nuovi, il back-end del registro chiama il risolutore ANSC, '
           'un componente unico nella libreria common per tutti i registri. Il risolutore '
           'legge solo tabelle di SIPO, non chiama ANSC, e restituisce una di due cose: un '
           'elenco di identificativi di atto (Q1, Q2) oppure un codice individuale (Q3, Q4).')
    D.voce(doc, a, '3. Il ramo «per ID_ATTO». ',
           'Con un elenco di atti il back-end esegue un ramo nuovo che legge gli atti del '
           'registro per identificativo, con lo stesso ordinamento e la stessa pagina di oggi. '
           'Per le nascite l’interrogazione c’è già: AttoNascitaRepository.getAttoNascitaById '
           '(«select am from AttoNascita am join am.atto a where am.idAttoNascita in (:id) '
           'order by a.dataPratica desc»). [DA VERIFICARE: se gli altri registri ne hanno una '
           'analoga o va aggiunta.]')
    D.voce(doc, a, '4. Il ramo «Codice Individuale». ',
           'Con un codice individuale il back-end esegue il ramo di oggi, senza modifiche. Per '
           'questo una ricerca dell’intestatario per scheda ANPR trova anche gli atti cartacei '
           'della persona.')
    D.voce(doc, a, '5. Lo stato ANSC. ',
           'Dopo perform(), una sola interrogazione per pagina (Q5) legge lo stato ANSC dei '
           'dieci atti mostrati. Un atto senza riga in ANSC_STATO_ATTO non è nel nuovo '
           'percorso e si mostra come oggi.')
    D.voce(doc, a, '6. Le azioni. ',
           'Dipendono dallo stato ANSC (S-17, S-18): in lavorazione, RIPRENDI con la '
           'rilettura R005 se c’è l’idAnsc e poi la pagina di COD_PAGINA_RIPRESA; firmato o '
           'chiuso, VISUALIZZA IN ANSC con ogni azione di modifica inibita; elenco vuoto dopo '
           'una ricerca per identificativo, CERCA IN ANSC.')
    D.para(doc, a, '')

    # ── le interrogazioni
    D.para(doc, a, 'Come si interrogano le tabelle nuove', stile='Heading 3')
    D.para(doc, a,
           'Le tabelle coinvolte sono due nuove e tre esistenti. La tabella dice quali colonne '
           'servono, che cosa dichiarano gli script di collaudo [R6] e quali interrogazioni le '
           'usano.')
    D.tabella(doc, a, TABELLE, modello, larghezze=[1.5, 2.3, 1.6, 1.4])
    D.para(doc, a, '')
    D.para(doc, a,
           'Le interrogazioni sono scritte in SQL per chiarezza; nel codice diventano query dei '
           'repository, come le altre del registro. I valori passano sempre come parametri. Il '
           'tipo di identificativo sceglie la colonna nel codice Java; non si compone mai il '
           'testo dell’interrogazione con il valore immesso.')

    D.para(doc, a, pezzi=[('Q1 — Dall’identificativo ANSC dell’atto all’atto di SIPO.', True)])
    sql(doc, a, ['SELECT s.ID_ATTO_SIPO',
                 '  FROM MATR_USR.ANSC_STATO_ATTO s',
                 ' WHERE s.ID_ANSC = :idAnsc'])
    D.voce(doc, a, 'Risultato. ',
           'Al più una riga: lo store ha una riga per atto e l’idAnsc è dell’atto. L’idAnsc si '
           'normalizza prima (spazi tolti, maiuscole).')
    D.voce(doc, a, 'Indice. ',
           'Gli script non hanno un indice su ID_ANSC: senza, ogni ricerca legge l’intera '
           'tabella. Proposta: IX_ANSC_STATO_ATTO_ID_ANSC su (ID_ANSC). [DA VERIFICARE: con gli '
           'sviluppatori, se l’indice debba essere unico.]')
    D.voce(doc, a, 'Che cosa non si usa. ',
           'ANAG_USR.ATTO.ID_ATTO_ANSC porta lo stesso identificativo, ma sull’atto di '
           'anagrafe, non sulla pratica di stato civile: non serve a questa ricerca.')

    D.para(doc, a, pezzi=[('Q2 — Dal soggetto agli atti in cui compare, in qualsiasi ruolo.',
                           True)])
    sql(doc, a, ['SELECT DISTINCT i.ID_ATTO_SIPO',
                 '  FROM ANSC_SOGGETTO_IDENTIFICATIVI i',
                 ' WHERE i.ID_ANSC_SOGGETTO   = :identificativo   -- tipo SOGGETTO_ANSC',
                 '-- oppure i.ID_SCHEDA_ANPR     = :identificativo   -- tipo SCHEDA_ANPR',
                 '-- oppure i.ID_UNICO_NAZIONALE = :identificativo   -- tipo UNICO_NAZIONALE'])
    D.voce(doc, a, 'Risultato. ',
           'L’elenco degli atti del nuovo percorso in cui la persona compare come intestatario, '
           'genitore, dichiarante, testimone o in un altro ruolo. Gli atti tradizionali non ci '
           'sono: la riga nasce con la ricerca R005 della pratica.')
    D.voce(doc, a, 'Tipi. ',
           'Qui i codici ANPR sono VARCHAR2(50), in ANAG_USR.SOGGETTO la scheda è NUMBER(15): '
           'il valore si confronta come testo di sole cifre, senza zeri iniziali.')
    D.voce(doc, a, 'Indici. ',
           'Gli script indicizzano solo ID_ANSC_SOGGETTO. Proposta: indici anche su '
           'ID_SCHEDA_ANPR, ID_UNICO_NAZIONALE e ID_ATTO_SIPO (quest’ultimo serve anche al '
           'riepilogo dei soggetti dell’atto).')

    D.para(doc, a, pezzi=[('Q3 — Dai codici ANPR dell’intestatario al codice individuale.',
                           True)])
    sql(doc, a, ['SELECT s.CODICE_INDIVIDUALE',
                 '  FROM ANAG_USR.SOGGETTO s',
                 ' WHERE s.ID_SCHEDA_ANPR = :schedaAnpr          -- tipo SCHEDA_ANPR',
                 '-- oppure s.ID_UNICO_NAZIONALE = :unicoNazionale -- tipo UNICO_NAZIONALE'])
    D.voce(doc, a, 'Risultato. ',
           'Il codice individuale della persona in anagrafe, che passa al ramo «Codice '
           'Individuale» di oggi: si trovano tutti gli atti di cui è intestataria, digitali e '
           'cartacei.')
    D.voce(doc, a, 'Accesso. ',
           'MATR_USR raggiunge già tabelle di ANAG_USR per sinonimo (COMUNE, PROVINCIA, '
           'CONF_STATO_ESTERO). [DA VERIFICARE: sinonimo e permesso di lettura su '
           'ANAG_USR.SOGGETTO per l’utenza dei back-end di stato civile.]')

    D.para(doc, a, pezzi=[('Q4 — Dall’identificativo ANSC del soggetto al codice individuale.',
                           True)])
    sql(doc, a, ['SELECT DISTINCT ms.CODICE_INDIVIDUALE',
                 '  FROM ANSC_SOGGETTO_IDENTIFICATIVI i',
                 '  JOIN MATR_USR.SOGGETTO ms ON ms.ID_SOGGETTO = i.ID_SOGGETTO_SIPO',
                 ' WHERE i.ID_ANSC_SOGGETTO = :idSoggettoAnsc',
                 '   AND ms.CODICE_INDIVIDUALE IS NOT NULL'])
    D.voce(doc, a, 'Perché passa da MATR_USR.SOGGETTO. ',
           'L’idSoggettoAnsc esiste solo in ANSC_SOGGETTO_IDENTIFICATIVI, e questa tabella non '
           'ha il codice individuale: lo raggiunge con ID_SOGGETTO_SIPO. [DA VERIFICARE: il '
           'capitolo «Gli identificativi e dove stanno» dice che la tabella è in ANAG_USR e che '
           'riporta il codice individuale; lo script [R6] non dichiara lo schema e non ha quella '
           'colonna.]')
    D.voce(doc, a, 'Doppioni. ',
           'Se MATR_USR.SOGGETTO ha una riga per atto anziché per persona, la stessa persona '
           'compare più volte: il DISTINCT le riduce a un codice. ID_SOGGETTO_SIPO può essere '
           'vuoto; in quel caso, o senza codice individuale, vale Q2 filtrata sul ruolo.')

    D.para(doc, a, pezzi=[('Il ramo «per ID_ATTO» del registro.', True)])
    sql(doc, a, ['SELECT an.*',
                 '  FROM MATR_USR.ATTO_NASCITA an',
                 '  JOIN MATR_USR.ATTO a ON a.ID_ATTO = an.ID_ATTO_NASCITA',
                 ' WHERE an.ID_ATTO_NASCITA IN (:idAtti)',
                 ' ORDER BY a.DATA_PRATICA DESC'])
    D.voce(doc, a, 'Il registro. ',
           'Se gli identificativi trovati da Q1 o Q2 non appartengono al registro della pagina, '
           'il ramo non restituisce righe: in quel caso si legge l’area dell’atto '
           '(ATTO.ID_TIPO_ATTO → CONF_TIPO_ATTI.AREA) per dirlo all’operatore.')
    D.voce(doc, a, 'Quantità. ',
           'Il risolutore restituisce tutti gli identificativi, che per una persona o un atto '
           'sono pochi; la paginazione resta quella del ramo, come oggi.')

    D.para(doc, a, pezzi=[('Q5 — Lo stato ANSC delle righe dell’elenco.', True)])
    sql(doc, a, ['SELECT s.ID_ATTO_SIPO, s.ID_ANSC, s.ID_STATO, s.STATO,',
                 '       s.COD_FASE, s.COD_PAGINA_RIPRESA',
                 '  FROM MATR_USR.ANSC_STATO_ATTO s',
                 ' WHERE s.ID_ATTO_SIPO IN (:idAttiDellaPagina)'])
    D.voce(doc, a, 'Quando. ',
           'Una volta per pagina, dopo perform(), sugli identificativi delle dieci righe; usa '
           'la chiave primaria. Si fa dopo, e non come join nelle interrogazioni di oggi, per '
           'non toccare i rami esistenti: vale per qualunque linguetta.')
    D.voce(doc, a, 'Lettura. ',
           'Riga assente: atto fuori dal nuovo percorso, azioni di oggi. ID_STATO e STATO '
           '(ANSC_11) decidono le azioni; COD_PAGINA_RIPRESA dice dove riprendere. Lo stato '
           'dello store è una copia: alla ripresa la rilettura R005 prevale e lo store si '
           'riallinea.')
    D.para(doc, a, '')

    D.para(doc, a, 'Gli esiti della risoluzione', stile='Heading 3')
    D.tabella(doc, a, ESITI, modello, larghezze=[2.4, 4.4])
    D.para(doc, a, '')

    for f in D.frontespizio(doc, '0.4', 'ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC_v0.4', DATA) or []:
        print('  ', f)
    D.storia(doc, DATA, '0.4', 'Le logiche applicative',
             'Nuova sezione «Il flusso della ricerca: oggi e domani» per la modalità 1: '
             'diagrammi di flusso AS-IS e TO-BE (in PowerPoint, modificabili), il percorso '
             'della ricerca passo per passo, le interrogazioni sulle tabelle nuove (Q1…Q5) con '
             'colonne, indici proposti ed esiti. Figure successive rinumerate.')
    doc.save(OUT)
    print('salvato', OUT, D.riepilogo(OUT))


if __name__ == '__main__':
    main()
