# -*- coding: utf-8 -*-
"""Indice della consegna finale SIPO-ANSC (v0.1, 13/12/2026).

Dal template DAD, come gli altri documenti. Elenca, per ciascuno degli otto deliverable
chiesti dal committente, referente, cartella di Box e documenti, e prescrive la FORMA con
cui si distribuiscono le parti tecniche (codice sorgente, script della base dati,
contratti, configurazione, lista oggetti software).

Versione e data di ogni documento si leggono dal file (Storia del Documento), non si
scrivono a mano: se un documento cambia versione, si aggiorna l'elenco DOCUMENTI e si
riesegue.
"""
import os
import re
import sys

import docx

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import docx_comune as D   # noqa: E402
from genera_testo_libero import (BASE, TAGLIA_DA, TEMPLATE, h, par, voce,  # noqa: E402,F401
                                 tabella, testo)
import shutil  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402

FINALI = os.path.join(BASE, 'Documenti finali')
NOME = 'INDICE_Consegna-Finale_SIPO-ANSC_v0.1'
OUT = os.path.join(FINALI, NOME + '.docx')
DATA = '13/12/2026'
BOX = 'ANSC/100- Consegna Finale'


# ------------------------------------------------------------------ lettura dei file
def versione_data(nome):
    """(versione, data) dall'ultima riga della Storia; per i non .docx la versione dal nome."""
    m = re.search(r'_v(\d+\.\d+)', nome)
    ver = m.group(1) if m else '—'
    percorso = os.path.join(FINALI, nome)
    if not os.path.exists(percorso):
        return ver, 'file assente'
    if nome.endswith('.yaml'):
        m = re.search(r'^info:.*?^\s+version:\s*["\']?([^"\'\n]+)', open(percorso).read(),
                      re.S | re.M)
        return (m.group(1).strip() if m else ver), '—'
    if not nome.endswith('.docx'):
        import time
        return ver, time.strftime('%d/%m/%Y', time.localtime(os.path.getmtime(percorso)))
    try:
        d = docx.Document(percorso)
        t = D.trova_tabella(d, 'versione', 'sintesi dei cambiamenti')
        righe = [r for r in t.rows[1:] if r.cells[0].text.strip()]
        return ver, righe[-1].cells[0].text.strip()
    except Exception:
        return ver, '—'


def righe_documenti(elenco):
    out = [['Documento', 'Versione', 'Data', 'Contenuto']]
    for nome, contenuto in elenco:
        ver, data = versione_data(nome)
        out.append(['`%s`' % nome, ver, data, contenuto])
    return out


# ------------------------------------------------------------------ contenuti
DELIVERABLE = [
    ['#', 'Deliverable', 'Referente', 'Cartella in Box', 'Stato'],
    ['01', 'Specifiche funzionali', 'Bernardo', '01 Specifiche funzionali', 'Documenti pronti'],
    ['02', 'Documentazione dati', 'Bernardo', '02 Documentazione dati',
     'Modello dati da portare alla versione di consegna'],
    ['03', 'Disegno di dettaglio', 'Bernardo', '03 Disegno di dettaglio',
     'Specifica delle API da riallineare al servizio di numerazione'],
    ['04', 'Piano di test', 'Claudia', '04 Piano di test', 'Da fornire'],
    ['05', 'Codice sorgente', 'Fabio', '05 Codice sorgente',
     'Da fornire nella forma del capitolo «La forma di distribuzione delle parti tecniche»'],
    ['06', 'Lista oggetti software', 'Fabio', '06 Lista oggetti software',
     'Da fornire, dallo stesso tag del codice sorgente'],
    ['07', 'Documentazione utente', 'Claudio', '07 Documentazione utente', 'Da fornire'],
    ['08', 'Manuale di gestione applicativo', 'Fabio', '08 Manuale di gestione applicativo',
     'Da fornire'],
]

SPECIFICHE = [
    ('ANALISI_Integrazione-ANSC_v3.68.docx',
     'Documento principale: requisiti RF/RNF, vincoli del contratto ANSC, architettura, '
     'modello dei dati, flusso operativo nelle quattro fasi, gestione dei documenti, '
     'numerazione comunale, notifiche, sicurezza, registro dei punti aperti. Rinvia ai '
     'documenti di dettaglio con le sigle [R14]…[R26].'),
    ('ANALISI_Nascite-Gemellari_SIPO-ANSC_v1.3.docx',
     'Parti plurimi: divisione della pratica, Riepilogo Atto con un pannello per nato, '
     'pagina «Parto plurimo» nei due casi (stato omogeneo e stato eterogeneo), '
     'aggiornamento delle card.'),
    ('ANALISI_Atti-Testo-Libero_SIPO-ANSC_v0.7.docx',
     'Atti a testo libero e atti senza caso d’uso determinabile: la strategia adottata '
     '(compilazione in SIPO, formazione sulla WebApp, ritorno con DEFINISCI).'),
    ('ANALISI_Annullamento-Cancellazione-Rettifiche_SIPO-ANSC_v0.4.docx',
     'Cancellazione della pratica, annullamento dell’atto, rettifiche tecniche e '
     'annotazioni rettificative (art. 98 e art. 95), nei due percorsi.'),
    ('ANALISI_Certificazioni-Stato-Civile_SIPO-ANSC_v0.8.docx',
     'Certificazioni di stato civile per gli atti formati in ANSC (R002), ufficio '
     'certificati, voce «Certificati ANSC».'),
    ('ANALISI_Recupero-Atti-WebApp_SIPO-ANSC_v0.3.docx',
     'Atti formati sulla WebApp con numero comunale staccato in SIPO: livelli di '
     'presenza in SIPO, pagina di recupero del back-office.'),
    ('ANALISI_Ricerca-Atti-ANSC_SIPO-ANSC_v0.4.docx',
     'Adeguamento delle pagine di ricerca agli identificativi ANSC; le due modalità di '
     'ricerca; flussi AS-IS e TO-BE con le interrogazioni.'),
]

DATI = [
    ('Roma Capitale_Modello Dati_Stato Civile_Integrazione SIPO-ANSC_v0.1.docx',
     'Modello dei dati di MATR_USR per l’integrazione, sul modello di documento ricevuto '
     'dal committente: tabelle, colonne, chiavi, viste, trigger, schemi ER. Va portato '
     'alla versione di consegna senza il capitolo sulla valutazione d’impatto (parte '
     'del DPO, da omettere).'),
    ('MAPPATURA_Campi_ANSC-SIPO_v0.2.xlsx',
     'Allegato. Inventario del dominio: per ogni caso d’uso ANSC i percorsi del modello '
     'evento, gli allegati, le formule e i campi SIPO collegati.'),
    ('MAPPATURA_Nascite-Morte_SIPO-ANSC_v0.1.xlsx',
     'Allegato. Corrispondenza campo per campo, fino alla colonna Oracle, per le '
     'famiglie nascita e morte.'),
    ('ELENCO_UC-Codici-Motore_ANSC_v0.1.xlsx',
     'Allegato. Catalogo dei casi d’uso ANSC con il codice motore.'),
]

DISEGNO = [
    ('SPEC_API_Integrazione-ANSC_v0.4.docx',
     'Specifica delle API dei servizi nuovi, generata dai contratti OpenAPI. Da '
     'rigenerare dopo il riallineamento del contratto della numerazione alle sette '
     'operazioni del servizio be-ansc-numerazione-comunale.'),
    ('ansc-v1.yaml', 'Contratto OpenAPI del concentratore.'),
    ('ansc-dizionari-v1.yaml', 'Contratto OpenAPI della gestione dei dizionari.'),
    ('ansc-automazione-v1.yaml', 'Contratto OpenAPI del processo di automazione.'),
    ('ansc-numerazione-v1.yaml', 'Contratto OpenAPI della numerazione comunale.'),
    ('DISEGNO_Back-Office_ANSC_v0.11.docx',
     'Il back-office pagina per pagina: wireframe, tabelle sottese, campi e azioni.'),
    ('ANALISI_Front-End-Angular_v0.6.docx',
     'Impostazione del front-end Angular sulla libreria condivisa: micro-frontend, '
     'componenti, mappa delle schermate.'),
    ('WORKFLOW_Interfacce-SIPO-ANSC_v0.6.docx',
     'Le interfacce del percorso SIPO-ANSC schermata per schermata, con servizi, '
     'tabelle e transizioni di stato.'),
    ('PROCESSO_Numerazione-Comunale_SIPO-ANSC_v0.6.docx',
     'Processo della numerazione comunale: servizi, scenari, pagine, casi di prova.'),
    ('PROCESSO_Attestato-Conformita_SIPO-ANSC_v0.1.docx',
     'Processo dell’attestazione di conformità dei documenti.'),
]

DA_DECIDERE = [
    ['Documento', 'Perché è in sospeso', 'Proposta'],
    ['`STUDIO_Identificativi-ANSC-verso-ANPR_v0.5.docx`',
     'È citato dall’analisi principale come [R24]. Il revisore del fornitore segnala '
     'che il servizio da cui il documento fa partire i dati è dismesso.',
     'Consegnare dopo il chiarimento, oppure citare senza consegnare.'],
    ['`PROPOSTA_Osservabilita-OpenTelemetry_v0.4.docx`',
     'È una proposta, citata dall’analisi principale come [R22] senza strutture adottate.',
     'Non consegnare; se richiesto, come allegato al manuale di gestione.'],
    ['`ANALISI_Identita-Profilazione-IAM_v0.13.docx`',
     'Riguarda identità e profilazione su tutta SIPO, non la sola integrazione ANSC.',
     'Consegnare solo se il committente lo considera parte della fornitura.'],
    ['`PROCEDURA_Formazione-Atto_SIPO-ANSC_v0.1.docx`',
     'Descrive il percorso dell’operatore in otto passi, poi sostituiti dalle quattro '
     'fasi dell’analisi principale.',
     'Non consegnare; il contenuto valido è nell’analisi principale e nel WORKFLOW.'],
]

ESCLUSI = [
    ['Documenti', 'Perché non si consegnano'],
    ['Versioni precedenti di ogni documento',
     'Si consegna solo la versione indicata in questo indice. La storia delle versioni '
     'resta nella tabella «Storia del Documento» di ciascuno.'],
    ['STUDIO_Decodifiche, GAP_Decessi, MAPPA_<area>_Schermate-Servizi-Tabelle, '
     'DAD_Area-Stato-Civile e il relativo tracciamento, ASIS_Autenticazione-Profilazione',
     'Ricognizioni dello stato di fatto, servite a redigere le specifiche. Il loro '
     'contenuto utile è confluito nei documenti consegnati.'],
    ['REVISIONE_, DIFF_, REVIEW_, CONFRONTO_, VERIFICA_DDL-Collaudo, ISSUE-LOG_',
     'Strumenti di revisione interna.'],
    ['PROPOSTA_Pagina-Gemelli (pptx), DIMOSTRATORE_Pagina-Gemelli (html), '
     'DIAGRAMMI_Atti-Non-Gestiti (pptx)',
     'Materiale di lavoro con il committente: le decisioni prese sono nei documenti '
     'consegnati.'],
    ['Naming_convention_X_API, Naming_convention_X_DB',
     'Standard aziendali applicati, non prodotti della fornitura.'],
    ['Script in Documenti finali/strumenti/',
     'Generatori dei documenti e delle figure: strumenti di redazione, non software '
     'della fornitura.'],
]

AZIONI = [
    ['#', 'Azione', 'Deliverable', 'Referente'],
    ['A1', 'Portare il modello dati alla versione di consegna: togliere il capitolo '
           'sulla valutazione d’impatto; aggiungere, dove utile, le schermate dello '
           'strumento di interrogazione della base dati accanto agli schemi ER.',
     '02', 'Bernardo'],
    ['A2', 'Riallineare `ansc-numerazione-v1.yaml` alle sette operazioni di '
           'be-ansc-numerazione-comunale e rigenerare la specifica delle API.',
     '03', 'Bernardo'],
    ['A3', 'Nell’analisi delle nascite gemellari, aggiornare la voce [P1] dei '
           'riferimenti: cita ancora il dimostratore v0.1.', '01', 'Bernardo'],
    ['A4', 'Per ogni documento consegnato: congelare la versione (riga nella Storia), '
           'aggiornare sommario e indici in Word, eseguire il controllo dei conteggi, '
           'produrre il PDF.', '01-03', 'Bernardo'],
    ['A5', 'Fissare il tag di consegna su ogni repository e fornire codice, lista '
           'oggetti software e LEGGIMI nella forma del capitolo seguente.', '05-06', 'Fabio'],
    ['A6', 'Ricondurre gli script della base dati a un’unica sequenza di esecuzione '
           'numerata (oggi sono raccolti per tipo di oggetto in archivi separati).',
     '05', 'Fabio'],
    ['A7', 'Aggiornare questo indice con versioni e date dei deliverable 04, 05, 06, '
           '07 e 08.', '—', 'Bernardo'],
]

STRUTTURA_BOX = (
    '100- Consegna Finale/\n'
    '  00 Indice della consegna/            questo documento (.docx e .pdf)\n'
    '  01 Specifiche funzionali/\n'
    '  02 Documentazione dati/\n'
    '       Allegati/                       le mappature in .xlsx\n'
    '  03 Disegno di dettaglio/\n'
    '       Contratti OpenAPI/              i quattro .yaml\n'
    '  04 Piano di test/\n'
    '  05 Codice sorgente/\n'
    '       LEGGIMI.pdf\n'
    '       ELENCO_ARCHIVI.xlsx\n'
    '       SHA256SUMS.txt\n'
    '       1 Componenti nuovi/\n'
    '       2 Moduli SIPO modificati/\n'
    '       3 Base dati/\n'
    '       4 Configurazione e rilascio/\n'
    '  06 Lista oggetti software/\n'
    '  07 Documentazione utente/\n'
    '  08 Manuale di gestione applicativo/'
)

ARCHIVIO_CONTENUTO = [
    ['Nell’archivio', 'Fuori dall’archivio'],
    ['Sorgenti, file di build (`pom.xml`, `package.json`, `package-lock.json`, '
     '`angular.json`), test automatici, risorse (template, immagini, file di '
     'configurazione con i segnaposto), `Dockerfile`, `LEGGIMI` del repository.',
     'Prodotti della compilazione (`target/`, `dist/`, `node_modules/`, `.jar`, '
     '`.war`), file dell’IDE (`.idea/`, `.vscode/`, `.settings/`), file locali e '
     'temporanei, cartella `.git`, credenziali e chiavi, dati personali reali.'],
]

LEGGIMI = [
    ['Voce', 'Che cosa riportare'],
    ['Componente', 'Nome e ruolo nell’architettura (per esempio be-ansc-numerazione-'
                   'comunale: numerazione comunale degli atti).'],
    ['Repository, tag, commit', 'Indirizzo del repository, tag di consegna e '
                                'identificativo completo del commit.'],
    ['Tipo', 'Nuovo oppure modificato. Per i moduli modificati, la versione di partenza '
             '(tag o commit) rispetto a cui si leggono le modifiche.'],
    ['Tecnologia', 'Linguaggio e versione, framework e versione (Java, Spring Boot, '
                   'Angular, Node), versione minima degli strumenti di build.'],
    ['Compilazione', 'Comandi per compilare ed eseguire i test, a partire dall’archivio '
                     'estratto, senza passaggi impliciti.'],
    ['Dipendenze', 'Repository di librerie necessari (anche interni del Comune), '
                   'librerie condivise di SIPO richieste e loro versione.'],
    ['Configurazione', 'Elenco delle proprietà e delle variabili d’ambiente, con il '
                       'segnaposto usato e il significato; nessun valore reale.'],
    ['Esecuzione', 'Immagine di container prodotta (nome e tag), porta, contesto, '
                   'servizi e schemi della base dati raggiunti.'],
    ['Documentazione', 'Rimando ai documenti di specifica e di disegno di questa '
                       'consegna e al contratto OpenAPI del componente.'],
]

ELENCO_ARCHIVI = [
    ['Colonna', 'Contenuto'],
    ['Archivio', 'Nome del file, per esempio `be-ansc-numerazione-comunale_consegna-'
                 'finale-1.0_3f2a9c1.zip`.'],
    ['Gruppo', '1 Componenti nuovi · 2 Moduli SIPO modificati · 3 Base dati · '
               '4 Configurazione e rilascio.'],
    ['Repository', 'Indirizzo del repository di provenienza.'],
    ['Tag e commit', 'Tag di consegna e identificativo completo del commit.'],
    ['Componente', 'Nome del componente o del modulo.'],
    ['Dimensione', 'In byte.'],
    ['SHA-256', 'Impronta dell’archivio, la stessa riportata in `SHA256SUMS.txt`.'],
]

LISTA_OGGETTI = [
    ['Colonna', 'Contenuto'],
    ['ID', 'Progressivo stabile (OS-0001…).'],
    ['Componente', 'Repository o modulo che contiene l’oggetto, come in ELENCO_ARCHIVI.'],
    ['Tipo oggetto', 'Vocabolario chiuso: modulo, classe, interfaccia, endpoint REST, '
                     'pagina o componente di front-end, template di stampa, tabella, '
                     'vista, trigger, sequenza, procedura o package, job pianificato, '
                     'proprietà di configurazione, manifest di rilascio.'],
    ['Nome', 'Nome dell’oggetto (per un endpoint: metodo e percorso).'],
    ['Percorso', 'Percorso del file nel repository, oppure schema e nome per gli '
                 'oggetti della base dati.'],
    ['Stato', 'N nuovo · M modificato · E eliminato.'],
    ['Descrizione', 'Una riga.'],
    ['Riferimento', 'Requisito (RF-n, RNF-n) o capitolo del documento di specifica o '
                    'di disegno che lo giustifica.'],
    ['Archivio', 'Archivio di consegna che lo contiene.'],
]

BASE_DATI = [
    ['Elemento', 'Forma'],
    ['Cartelle', 'Una per schema (per ora `MATR_USR`), e dentro `installazione/` e '
                 '`ripristino/`.'],
    ['Nome dei file', '`NNN_<tipo>_<oggetto>.sql`, con NNN che dà l’ordine di '
                      'esecuzione: prima tabelle e sequenze, poi vincoli e indici, viste, '
                      'trigger, dati di configurazione (DML), modifiche alle tabelle '
                      'esistenti.'],
    ['Script di ripristino', 'Per ogni script di installazione, lo script che lo annulla '
                             '(stesso numero, cartella `ripristino/`).'],
    ['Script principale', '`000_installa.sql` che richiama gli altri nell’ordine, con '
                          'registrazione dell’esito (`SPOOL`).'],
    ['Intestazione di ogni script', 'Schema, utenza che lo esegue, versione di Oracle '
                                    'di riferimento (12), oggetti creati o modificati, '
                                    'rimando alla lista oggetti software.'],
    ['Dati', 'Solo dati di configurazione e di decodifica. Nessun dato personale, '
             'nessun dato di esercizio.'],
]

CONFIG = [
    ['Elemento', 'Forma'],
    ['Contratti OpenAPI', 'I file `.yaml` dei servizi, con la versione in `info.version` '
                          'uguale a quella dichiarata nella specifica delle API.'],
    ['Manifest di rilascio', 'Manifest Kubernetes (o chart Helm) per componente: '
                             'Deployment, Service, ConfigMap, sonde, risorse.'],
    ['Segreti', 'Solo i modelli dei Secret, con le chiavi e senza i valori. I valori '
                '(password, chiavi private, certificati PKCS#12) si consegnano a parte, '
                'per il canale concordato con il committente, mai in Box.'],
    ['Immagini di container', 'Nome, tag e digest di ogni immagine, in ELENCO_ARCHIVI '
                              'o in un foglio a parte. Le immagini non si caricano in Box: '
                              'si ricostruiscono dai sorgenti o si consegnano sul '
                              'registro indicato dal committente.'],
]

CONTROLLI = [
    ['#', 'Controllo', 'Chi lo fa', 'Esito atteso'],
    ['C1', 'Ricalcolo delle impronte con `shasum -a 256 -c SHA256SUMS.txt`.',
     'Chi riceve', 'Tutti gli archivi OK.'],
    ['C2', 'Compilazione di ogni archivio estratto seguendo il suo LEGGIMI, in un '
           'ambiente pulito.', 'Fabio, prima del caricamento', 'Build e test superati.'],
    ['C3', 'Ricerca di segreti negli archivi (per esempio con gitleaks).',
     'Fabio, prima del caricamento', 'Nessun segreto; rapporto allegato in 05.'],
    ['C4', 'Confronto fra lista oggetti software e archivi: ogni oggetto N o M si trova '
           'nell’archivio indicato, ogni file modificato rispetto alla versione di '
           'partenza compare nella lista.', 'Fabio', 'Nessuna differenza.'],
    ['C5', 'Esecuzione di `000_installa.sql` su uno schema vuoto e poi degli script di '
           'ripristino.', 'Fabio', 'Installazione e ripristino senza errori.'],
    ['C6', 'Corrispondenza fra i contratti `.yaml` consegnati e gli endpoint del codice.',
     'Fabio e Bernardo', 'Nessun endpoint fuori contratto.'],
]

APERTI = [
    ['#', 'Questione', 'Con chi'],
    ['CF-1', 'Elenco dei repository della fornitura e della versione di partenza dei '
             'moduli SIPO modificati.', 'Fabio'],
    ['CF-2', 'Se il committente chiede anche la storia dei commit. In questo caso, '
             'accanto all’archivio, un `git bundle` del solo ramo di consegna.',
     'Committente'],
    ['CF-3', 'Canale di consegna dei valori dei segreti e dei certificati.',
     'Committente e Fabio'],
    ['CF-4', 'Limiti di dimensione dei file in Box per gli archivi più grandi.', 'Fabio'],
    ['CF-5', 'Formato atteso per piano di test e documentazione utente (template DAD o '
             'modello del committente).', 'Claudia, Claudio'],
    ['CF-6', 'Se i documenti in sospeso (tabella del capitolo «Specifiche funzionali») '
             'entrano nella consegna.', 'Committente'],
]


# ------------------------------------------------------------------ scrittura
def costruisci():
    shutil.copyfile(TEMPLATE, OUT)
    d = docx.Document(OUT)
    body = d.element.body
    for ch in list(body.iterchildren())[TAGLIA_DA:]:
        if ch.tag != qn('w:sectPr'):
            body.remove(ch)
    for p in d.paragraphs:
        if '“Lorem Ipsum”' in p.text:
            testo(p, '“Integrazione SIPO – ANSC”')
        elif p.style.name == 'Subtitle':
            testo(p, 'Indice della consegna finale: deliverable, documenti e forma di '
                     'distribuzione delle parti tecniche')
    return d


def blocco(d, codice):
    for riga in codice.split('\n'):
        p = d.add_paragraph()
        p.paragraph_format.space_after = docx.shared.Pt(0)
        r = p.add_run(riga)
        r.font.name = 'Courier New'
        r.font.size = docx.shared.Pt(8.5)
    d.add_paragraph()


def scrivi(d):
    L4 = [0.45, 1.75, 0.8, 1.75, 2.15]
    LD = [2.6, 0.6, 0.85, 2.85]

    h(d, 1, 'Scopo e destinatari')
    par(d, 'Questo documento è l’indice della consegna finale dell’integrazione fra SIPO '
           'e l’Anagrafe Nazionale dello Stato Civile (ANSC). Dice quali deliverable '
           'compongono la consegna, chi ne risponde, in quale cartella di Box si trovano '
           'e quali documenti contengono, con versione e data.')
    par(d, 'Prescrive inoltre la forma con cui si distribuiscono le parti tecniche — '
           'codice sorgente, script della base dati, contratti, configurazione, lista '
           'degli oggetti software — perché chi riceve possa verificarle, compilarle e '
           'installarle senza chiedere a chi le ha prodotte.')
    par(d, 'Si rivolge al committente, che lo usa per orientarsi nella consegna, e ai '
           'referenti dei singoli deliverable, che lo usano come lista di controllo prima '
           'di caricare il proprio materiale.')

    h(d, 1, 'La consegna in sintesi')
    par(d, 'La consegna si compone di otto deliverable. Tutto il materiale si carica nella '
           'cartella Box **%s**, una sottocartella per deliverable, numerata come nella '
           'tabella.' % BOX)
    tabella(d, DELIVERABLE, L4)
    h(d, 2, 'La struttura della cartella')
    blocco(d, STRUTTURA_BOX)
    h(d, 2, 'Le regole comuni a tutti i documenti')
    voce(d, 'Una sola versione.', 'Per ogni documento si consegna solo la versione '
         'indicata in questo indice; le versioni precedenti restano fuori.')
    voce(d, 'Due formati.', 'Ogni documento di testo si consegna in `.docx`, '
         'modificabile, e in `.pdf`, per la lettura e la conservazione. Il PDF si produce '
         'dopo aver aggiornato sommario e indici in Word. Fogli di calcolo e contratti '
         'restano nel loro formato (`.xlsx`, `.yaml`).')
    voce(d, 'Nome del file.', 'Il nome contiene il tipo di documento, l’oggetto e la '
         'versione (`ANALISI_Integrazione-ANSC_v3.68`). Non si rinominano i file per la '
         'consegna: i documenti si citano fra loro per nome.')
    voce(d, 'Niente dati personali.', 'Nelle figure e negli esempi i nomi e i codici '
         'fiscali sono coperti o di fantasia.')

    h(d, 1, 'Specifiche funzionali')
    par(d, 'Referente: Bernardo. Cartella: 01 Specifiche funzionali. Il documento '
           'principale è l’analisi di integrazione; gli altri sono i documenti di '
           'dettaglio a cui l’analisi rinvia.')
    tabella(d, righe_documenti(SPECIFICHE), LD)
    h(d, 2, 'Documenti in sospeso')
    par(d, 'Quattro documenti sono prodotti dalla fornitura ma non è ancora deciso se '
           'entrino nella consegna.')
    tabella(d, DA_DECIDERE, [2.3, 2.7, 1.9])

    h(d, 1, 'Documentazione dati')
    par(d, 'Referente: Bernardo. Cartella: 02 Documentazione dati. Il modello dati segue '
           'l’esempio fornito dal committente. Gli schemi ER sono disegnati in '
           'PowerPoint, modificabili; dove serve si affiancano le schermate dello '
           'strumento di interrogazione della base dati. La parte di competenza del DPO '
           'si omette.')
    tabella(d, righe_documenti(DATI), LD)
    par(d, 'Gli script della base dati (creazione delle tabelle, viste, trigger, dati di '
           'configurazione) sono codice: si consegnano nel deliverable 05, nella forma '
           'descritta più avanti. Il modello dati li descrive e vi rinvia.')

    h(d, 1, 'Disegno di dettaglio')
    par(d, 'Referente: Bernardo. Cartella: 03 Disegno di dettaglio. I contratti OpenAPI '
           'sono la fonte della specifica delle API, che da essi si genera: vanno '
           'consegnati insieme, nella sottocartella Contratti OpenAPI.')
    tabella(d, righe_documenti(DISEGNO), LD)

    h(d, 1, 'Gli altri deliverable')
    par(d, 'Per i deliverable degli altri referenti questo indice indica il contenuto '
           'atteso e il materiale della fornitura da cui partire. Versioni e date si '
           'aggiungono alla consegna.')
    tabella(d, [
        ['Deliverable', 'Referente', 'Contenuto atteso', 'Materiale da cui partire'],
        ['04 Piano di test', 'Claudia',
         'Casi di prova con requisito di riferimento, dati di prova, esito atteso; '
         'matrice requisiti-casi di prova.',
         'Requisiti RF/RNF dell’analisi principale; transizioni di stato del WORKFLOW; '
         'casi di prova del processo di numerazione; pulsanti e transizioni delle '
         'analisi di dettaglio.'],
        ['05 Codice sorgente', 'Fabio',
         'Archivi dei repository al tag di consegna, LEGGIMI, elenco degli archivi, '
         'impronte.',
         'Capitolo «La forma di distribuzione delle parti tecniche».'],
        ['06 Lista oggetti software', 'Fabio',
         'Un foglio `.xlsx` con un oggetto per riga, dallo stesso tag del codice.',
         'Inventario delle operazioni (App. B dell’analisi), elenco delle tabelle del '
         'modello dati, pagine del back-office.'],
        ['07 Documentazione utente', 'Claudio',
         'Manuale dell’operatore e dell’ufficiale di stato civile per le funzioni '
         'nuove e modificate.',
         '`FORMAZIONE_USC_Nuove-funzionalita-SIPO-ANSC_v0.3.pptx`; schermate del '
         'WORKFLOW e delle analisi di dettaglio; manuale utente dello Stato Civile di '
         'SIPO.'],
        ['08 Manuale di gestione applicativo', 'Fabio',
         'Installazione, configurazione, avvio e arresto, monitoraggio, gestione degli '
         'errori, procedure ricorrenti (per esempio la riga dell’anno della '
         'numerazione), salvataggi.',
         'Capitoli di architettura e sicurezza dell’analisi; documentazione del servizio '
         'di numerazione; LEGGIMI dei componenti.'],
    ], [1.4, 0.8, 2.3, 2.4])

    h(d, 1, 'La forma di distribuzione delle parti tecniche')
    par(d, 'Le parti tecniche — codice sorgente, script della base dati, contratti, '
           'configurazione e lista oggetti software — si consegnano in una forma che '
           'risponda a quattro requisiti.')
    voce(d, 'Identificabile.', 'Ogni archivio corrisponde a un punto preciso di un '
         'repository: un tag e un commit, scritti nel nome del file e nell’elenco degli '
         'archivi.')
    voce(d, 'Integra.', 'Ogni archivio ha la sua impronta SHA-256: chi riceve verifica '
         'che il file sia quello prodotto.')
    voce(d, 'Riproducibile.', 'Dall’archivio estratto e dal suo LEGGIMI si compila e si '
         'installa il componente, senza passaggi impliciti e senza accesso al '
         'repository di origine.')
    voce(d, 'Pulita e coerente.', 'Niente segreti, niente prodotti della compilazione; '
         'il codice consegnato e la lista oggetti software escono dallo stesso tag e si '
         'corrispondono riga per riga.')

    h(d, 2, 'Il codice sorgente')
    h(d, 3, 'Il tag di consegna')
    par(d, 'Su ogni repository della fornitura si crea un tag annotato, con lo stesso '
           'nome per tutti, per esempio `consegna-finale-1.0`. Si consegna quel tag, non '
           'la copia di lavoro di uno sviluppatore. Una correzione successiva produce un '
           'tag nuovo (`consegna-finale-1.1`) e un nuovo caricamento, mai la sostituzione '
           'silenziosa di un archivio.')
    h(d, 3, 'Gli archivi')
    par(d, 'Si produce un archivio `.zip` per repository, direttamente dal tag:')
    blocco(d, 'git archive --format=zip \\\n'
              '    --prefix=<repository>/ \\\n'
              '    -o <repository>_<tag>_<commit7>.zip <tag>')
    par(d, '`git archive` prende solo i file versionati: esclude per costruzione la '
           'cartella `.git`, i prodotti della compilazione e i file locali, purché non '
           'siano stati versionati per errore. Il nome riporta repository, tag e le prime '
           'sette cifre del commit.')
    tabella(d, ARCHIVIO_CONTENUTO, [3.45, 3.45])
    h(d, 3, 'I quattro gruppi')
    voce(d, '1 Componenti nuovi.', 'I servizi nati con l’integrazione (concentratore '
         'verso ANSC, servizio della numerazione comunale, servizi di costruzione del '
         'modello evento e dei soggetti, gestione dei dizionari) e i front-end nuovi '
         '(micro-frontend Angular, back-office). Un archivio per repository.')
    voce(d, '2 Moduli SIPO modificati.', 'I moduli esistenti toccati dalla fornitura '
         '(back-end e front-end di stato civile, nascite, decessi, matrimoni, unioni, '
         'librerie comuni). Per ciascuno: l’archivio del modulo intero al tag, perché '
         'chi riceve possa compilarlo, e accanto il file '
         '`MODIFICHE_<modulo>.txt` con l’elenco dei file aggiunti, modificati ed '
         'eliminati rispetto alla versione di partenza, più la patch completa.')
    blocco(d, 'git diff --name-status <partenza> <tag> -- <modulo> > MODIFICHE_<modulo>.txt\n'
              'git diff <partenza> <tag> -- <modulo> > MODIFICHE_<modulo>.patch')
    voce(d, '3 Base dati.', 'Gli script SQL, nella forma della sezione «Gli script della '
         'base dati».')
    voce(d, '4 Configurazione e rilascio.', 'Contratti OpenAPI, manifest di rilascio, '
         'modelli dei segreti, elenco delle immagini di container, nella forma della '
         'sezione «Configurazione e rilascio».')
    h(d, 3, 'Il LEGGIMI')
    par(d, 'Ogni repository contiene un `LEGGIMI.md` con le voci della tabella. Nella '
           'cartella 05 si carica anche un `LEGGIMI.pdf` d’insieme, che riporta le stesse '
           'voci per tutti i componenti, una scheda per componente.')
    tabella(d, LEGGIMI, [1.6, 5.3])
    h(d, 3, 'L’elenco degli archivi e le impronte')
    par(d, '`ELENCO_ARCHIVI.xlsx` elenca tutti gli archivi della cartella 05, uno per '
           'riga. `SHA256SUMS.txt` contiene le impronte nella forma prodotta da '
           '`shasum -a 256 *.zip`, così che chi riceve le verifichi con un solo comando.')
    tabella(d, ELENCO_ARCHIVI, [1.6, 5.3])
    h(d, 3, 'I segreti')
    par(d, 'Nei file di configurazione versionati di SIPO compaiono oggi credenziali in '
           'chiaro (utenze della base dati, credenziali dei moduli verso ANPR). Prima di '
           'produrre gli archivi, ogni valore segreto si sostituisce con un segnaposto '
           '(`${DB_PASSWORD}`) e si documenta nel LEGGIMI. Gli archivi si sottopongono a '
           'una ricerca automatica di segreti e il rapporto si carica nella cartella 05. '
           'I valori reali si consegnano a parte (punto CF-3).')
    par(d, 'Se un segreto è già nella storia del repository, toglierlo dal tag non basta '
           'a renderlo innocuo: va cambiato.')

    h(d, 2, 'Gli script della base dati')
    par(d, 'Gli script si consegnano come una sequenza di installazione eseguibile, non '
           'come raccolte per tipo di oggetto. Oggi sono raccolti in archivi separati per '
           'tipo (creazione delle tabelle, viste, trigger, inserimenti, aggiornamenti) e '
           'alcune modifiche alle tabelle esistenti stanno in una cartella a parte: '
           'l’ordine di esecuzione va reso esplicito (azione A6).')
    tabella(d, BASE_DATI, [1.8, 5.1])

    h(d, 2, 'Configurazione e rilascio')
    tabella(d, CONFIG, [1.8, 5.1])

    h(d, 2, 'La lista oggetti software')
    par(d, 'La lista oggetti software è un foglio `.xlsx`, un oggetto per riga, con le '
           'colonne della tabella. Si ricava dal tag di consegna, non si compila a '
           'memoria: per i moduli modificati la base è il file `MODIFICHE_<modulo>.txt`, '
           'per i componenti nuovi l’intero contenuto del repository, per la base dati '
           'gli script della sequenza di installazione.')
    tabella(d, LISTA_OGGETTI, [1.6, 5.3])

    h(d, 2, 'I controlli prima e dopo il caricamento')
    tabella(d, CONTROLLI, [0.45, 3.4, 1.5, 1.55])

    h(d, 1, 'Che cosa non si consegna')
    tabella(d, ESCLUSI, [2.9, 4.0])

    h(d, 1, 'Azioni prima della consegna')
    tabella(d, AZIONI, [0.45, 4.6, 0.85, 1.0])

    h(d, 1, 'Punti da chiarire')
    tabella(d, APERTI, [0.6, 4.9, 1.4])


def intesta(d):
    for r in d.tables[0].rows:
        if len(r.cells) < 2:
            continue
        etichetta = r.cells[0].text.strip().lower()
        valore = {'progetto': 'SIPO — Integrazione con ANSC',
                  'data consegna': DATA}.get(etichetta)
        if valore:
            D.riscrivi_cella(r.cells[1], valore)
    for fatto in D.frontespizio(d, '0.1', NOME):
        print('  ' + fatto)
    storia = D.trova_tabella(d, 'versione', 'sintesi dei cambiamenti')
    for r in list(storia.rows[1:]):
        if not any(c.text.strip() for c in r.cells):
            r._tr.getparent().remove(r._tr)
    D.storia(d, DATA, '0.1', 'Tutti',
             'Prima stesura: gli otto deliverable con referente e cartella di Box, i '
             'documenti di specifiche funzionali, documentazione dati e disegno di '
             'dettaglio con versione e data, i documenti in sospeso e quelli esclusi, la '
             'forma di distribuzione delle parti tecniche, i controlli, le azioni prima '
             'della consegna e i punti da chiarire.')


if __name__ == '__main__':
    doc = costruisci()
    scrivi(doc)
    intesta(doc)
    doc.save(OUT)
    print('scritto:', os.path.relpath(OUT, BASE))
    cap, tab, fig = D.riepilogo(OUT)
    print('capitoli %d | tabelle %d | figure %d' % (cap, tab, fig))
