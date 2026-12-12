# -*- coding: utf-8 -*-
"""Genera «Roma Capitale_Modello Dati_Stato Civile_Integrazione SIPO-ANSC_v0.1.docx».

Traccia: il modello dati del Modulo Apparentamenti (Area Elettorale), di cui si riusano
frontespizio, stili e tabelle-prototipo. Contenuto: gli script degli sviluppatori in
«Sorgenti Documentali/Database/» (letti da schema_matr_ansc) e gli ALTER delle tabelle esistenti.
Le figure sono le esportazioni dei diagrammi PowerPoint di diagrammi_modello_dati_pptx.py.

    /Library/Developer/CommandLineTools/usr/bin/python3 modello_dati_sipo.py
"""
import copy
import os
import re
import sys
from collections import Counter, OrderedDict

import docx
from docx.oxml.ns import qn
from docx.shared import Inches
from docx.text.paragraph import Paragraph
from lxml import etree

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from schema_matr_ansc import leggi, righe_dml  # noqa: E402
from diagrammi_modello_dati_pptx import SCHEMI, SENZA_DDL  # noqa: E402

RADICE = os.path.abspath(os.path.join(QUI, '..', '..'))
TEMPLATE = os.path.join(RADICE, 'Sorgenti Documentali', 'Immagini sipo',
                        'Roma Capitale_Modello Dati_Area Elettorale_Modulo Apparentamenti_v1.0.docx')
NOME = 'Roma Capitale_Modello Dati_Stato Civile_Integrazione SIPO-ANSC_v0.1.docx'
USCITA = os.path.join(RADICE, 'Documenti finali', NOME)
IMG = os.path.join(QUI, 'img', 'modello_dati')
DATA = '12/12/2026'
DV = '[DA VERIFICARE]'
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'

# --------------------------------------------------------------------------------------------
# Contenuti curati
# --------------------------------------------------------------------------------------------
TECNICHE = {
    'TS_INS': 'Data e ora di inserimento della riga.',
    'TS_UPD': 'Data e ora dell’ultimo aggiornamento della riga.',
    'UTENTE_INS': 'Utente che ha inserito la riga.',
    'UTENTE_UPD': 'Utente che ha aggiornato per ultimo la riga.',
    'DATA_INS': 'Data di inserimento della riga.',
    'DATA_UPD': 'Data dell’ultimo aggiornamento della riga.',
    'CD_OPE_INS_DT': 'Utente che ha inserito la riga (convenzione di Side).',
    'TS_INS_DT': 'Data e ora di inserimento della riga (convenzione di Side).',
    'CD_OPE_ULT_AGG_DT': 'Utente che ha aggiornato per ultimo la riga (convenzione di Side).',
    'TS_ULT_AGG_DT': 'Data e ora dell’ultimo aggiornamento (convenzione di Side).',
    'DS_NOTE_DT': 'Descrizione del contesto dell’ultimo aggiornamento (convenzione di Side).',
    'FG_OPERANTE': 'Riga in vigore: 1 sì, 0 no.',
    'TX_NOTE': 'Note libere.',
}

# descrizioni delle colonne che negli script non hanno COMMENT
COLONNE = {
    'ANSC_STATO_ATTO': {
        'ID_ATTO_SIPO': 'Atto di SIPO (MATR_USR.ATTO.ID_ATTO). Chiave della tabella: una riga per atto.',
        'ID_TIPO_EVENTO': 'Tipo di evento del modello evento (decodifica ANSC_01): la prima cifra del codice del caso d’uso.',
        'ID_TIPO_CONTENUTO': 'Tipo di contenuto del modello evento (decodifica ANSC_02).',
        'COD_TIPO_OPERAZIONE': 'Operazione richiesta ad ANSC. ' + DV + ' valori ammessi oltre a CREAZIONE.',
        'ID_UC_ANSC': 'Caso d’uso ANSC determinato per l’atto (decodifica ANSC_03).',
        'ID_ANSC': 'Identificativo nazionale dell’atto, restituito da ANSC alla validazione (servizio R009).',
        'COD_LOGICA': 'Codice della logica di scelta che ha determinato il caso d’uso.',
        'COD_ORIGINE_UC': 'Come è stato determinato il caso d’uso: AUTOMATICA dalla configurazione, oppure scelto dall’operatore.',
        'COD_FASE': 'Fase del percorso di SIPO in cui si trova l’atto.',
        'NUMERO_ATTO': 'Numero comunale dell’atto (sei cifre), staccato dal servizio di numerazione comunale.',
        'FLG_EMERGENZA': 'Atto lavorato in modalità di emergenza: S sì, N no.',
        'ID_ATTO_CARTACEO': 'Identificativo dell’atto nel registro temporaneo (campo idAttoCartaceo del modello evento).',
        'ID_MOTIVO_RECUPERO': 'Motivo del recupero di un atto formato fuori percorso (decodifica ANSC_96).',
        'COD_MOTIVO_RECUPERO': 'Descrizione del motivo del recupero (campo descrizioneMotivoRecupero).',
        'TS_DECORRENZA': 'Data e ora di decorrenza dell’evento.',
        'ID_VERSIONE_ANSC': 'Versione del modello evento dichiarata ad ANSC (decodifica ANSC_100).',
        'ID_STATO': 'Codice dello stato dell’atto in ANSC (decodifica ANSC_11); 0 = bozza applicativa di SIPO.',
        'STATO': 'Descrizione dello stato dell’atto in ANSC.',
        'FLG_SECRETATO': 'Atto secretato: 1 sì, 0 no.',
        'COD_RUOLO_OPERATORE': 'Ruolo dell’operatore verso ANSC. ' + DV + ' significato del valore predefinito 2.',
        'FLG_CASA_COMUNALE': 'Atto redatto nella casa comunale: 1 sì, 0 no.',
        'DATA_VALIDITA_EVENTO': 'Data di validità dell’evento, usata per la comunicazione anagrafica.',
        'TS_VALIDAZIONE': 'Data e ora dell’ultima validazione riuscita in ANSC.',
        'COD_PAGINA_RIPRESA': 'Pagina di SIPO da cui riprendere il lavoro sull’atto.',
        'NUM_REVISIONE': 'Numero di revisioni dell’atto dopo un ritorno ai dati.',
        'COD_MUNICIPIO': 'Municipio che lavora l’atto.',
        'ULTIMO_ERRORE': 'Ultimo errore restituito nel percorso verso ANSC.',
    },
    'ANSC_PAYLOAD': {
        'ID_ATTO_SIPO': 'Atto di SIPO. Chiave della tabella: una riga per atto.',
        'TXT_PAYLOAD': 'Modello evento (JSON) inviato ad ANSC alla validazione.',
        'TS_GENERAZIONE': 'Data e ora di generazione del modello evento.',
        'TS_VALIDAZIONE': 'Data e ora della validazione in ANSC del modello evento conservato.',
    },
    'ANSC_LOG_AUDIT': {
        'ID_AUDIT': 'Identificativo della registrazione (identity).',
        'ID_STATO_ATTO': 'Atto cui la chiamata si riferisce. Gli sviluppatori hanno annunciato il passaggio a ID_ATTO_SIPO: ANSC_STATO_ATTO non ha una colonna ID_STATO_ATTO.',
        'FASE': 'Fase del percorso in cui è avvenuta la chiamata (vedi il dizionario «Fase dell’audit»).',
        'RICHIESTA': 'Richiesta inviata, in JSON.',
        'RISPOSTA': 'Risposta ricevuta, in JSON.',
        'ESITO': 'Esito della chiamata.',
        'DURATA_MS': 'Durata della chiamata in millisecondi.',
        'OPERATORE': 'Operatore che ha avviato l’azione.',
        'TS_REGISTRAZIONE': 'Data e ora della registrazione.',
    },
    'ANSC_FORZATURA_VALIDAZIONE': {
        'ID_FORZATURA_VALIDAZ': 'Identificativo della forzatura (identity).',
        'ID_ATTO_SIPO': 'Atto di SIPO validato con forzatura.',
        'CD_FORZATURA': 'Codice di forzatura (forcingCode) restituito da ANSC e usato nella seconda validazione.',
        'TX_ANOMALIE': 'Anomalie superate con la forzatura, in JSON.',
    },
    'ANSC_NOTIFICA': {
        'ID_NOTIFICA': 'Identificativo locale della notifica (identity).',
        'ID_NOTIFICA_ANSC': 'Identificativo della notifica in ANSC. Unico.',
        'ID_ANSC': 'Identificativo nazionale dell’atto cui la notifica si riferisce.',
        'COD_GENERE': 'Genere della notifica (decodifica ANSC_101).',
        'COD_STATO': 'Stato della notifica (decodifica ANSC_102).',
        'COD_CANALE': 'Canale della notifica (decodifica ANSC_105).',
        'FLG_EVENTO_CARTACEO': 'L’atto primario è cartaceo: S sì, N no.',
        'ID_COMUNE_FORMAZIONE': 'Comune che ha formato l’atto.',
        'ID_COMUNE_COMPETENTE': 'Comune competente per la notifica.',
        'ID_USECASE': 'Caso d’uso ANSC dell’atto notificato.',
        'DESC_INTESTATARIO': 'Intestatario dell’atto, come descritto da ANSC.',
        'TXT_COMPOSIZIONE': 'Testo della composizione trasmesso con la notifica.',
        'COD_MUNICIPIO': 'Municipio cui è assegnata la notifica.',
        'ID_UFFICIALE': 'Ufficiale dello stato civile cui è assegnata la notifica.',
        'TS_NOTIFICA': 'Data e ora della notifica.',
        'TS_ESITO': 'Data e ora della conferma o del rifiuto.',
        'UTENTE_ESITO': 'Utente che ha confermato o rifiutato.',
        'TS_SOLLECITO': 'Data e ora dell’ultimo sollecito.',
        'COD_STATO_SOLLECITO': 'Stato del sollecito (decodifica ANSC_124).',
    },
    'ANSC_SOGGETTO_IDENTIFICATIVI': {
        'ID_SOGGETTO_IDENTIFICATIVI': 'Identificativo della riga (identity).',
        'ID_ATTO_SIPO': 'Atto di SIPO in cui il soggetto compare.',
        'ID_SOGGETTO_SIPO': 'Soggetto di SIPO (MATR_USR.SOGGETTO.ID_SOGGETTO).',
        'ID_ANSC_SOGGETTO': 'Identificativo del soggetto in ANSC, dalla consultazione R005.',
        'ID_SCHEDA_ANPR': 'Identificativo della scheda anagrafica ANPR.',
        'ID_UNICO_NAZIONALE': 'Identificativo unico nazionale ANPR.',
        'NOME': 'Nome del soggetto.',
        'COGNOME': 'Cognome del soggetto.',
        'DATA_NASCITA': 'Data di nascita del soggetto.',
        'SESSO': 'Sesso del soggetto.',
        'CODICE_FISCALE': 'Codice fiscale del soggetto.',
        'CD_SOGGETTO': 'Codice del soggetto nel caso d’uso (come in SOGGETTI_USECASE).',
        'TY_SOGGETTO': 'Blocco del modello evento in cui il soggetto compare.',
        'NM_SOGGETTO': 'Nome del ruolo del soggetto.',
        'TY_PRESENZA': 'Presenza del soggetto nel caso d’uso (vedi il dizionario «Presenza dei soggetti»).',
        'FG_DICHIARANTE': 'Il soggetto è dichiarante: 1 sì, 0 no.',
        'FG_COMPARENTE': 'Il soggetto è comparente: 1 sì, 0 no.',
        'FG_FIRMATARIO': 'Il soggetto firma l’atto: 1 sì, 0 no.',
        'NR_ORDINAMENTO': 'Ordine di presentazione.',
        'COD_ESITO_RICERCA_ANSC': 'Esito della ricerca del soggetto in ANSC (vedi il dizionario «Esito della ricerca del soggetto»).',
        'COD_ESITO_ANSC': 'Esito della scrittura dei codici ANPR. ' + DV + ' valori ammessi.',
        'TS_RICERCA': 'Data e ora della ricerca in ANSC.',
        'UTENTE_RICERCA': 'Utente che ha eseguito la ricerca.',
        'ID_AUDIT': 'Registrazione di ANSC_LOG_AUDIT della ricerca, per valore.',
    },
    'SOGGETTI_EVENTO': {
        'ID_ATTO': 'Atto di SIPO.',
        'CD_SOGGETTO': 'Codice del soggetto nel caso d’uso.',
        'TY_SOGGETTO': 'Blocco del modello evento in cui il soggetto compare.',
        'NM_SOGGETTO': 'Nome del ruolo del soggetto.',
        'TY_PRESENZA': 'Presenza del soggetto nel caso d’uso.',
        'FG_DICHIARANTE': 'Il soggetto è dichiarante: 1 sì, 0 no.',
        'FG_COMPARENTE': 'Il soggetto è comparente: 1 sì, 0 no.',
        'FG_FIRMATARIO': 'Il soggetto firma l’atto: 1 sì, 0 no.',
        'ID_SOGGETTO_ANSC': 'Identificativo del soggetto in ANSC.',
        'ID_SOGGETTO_ANPR': 'Identificativo ANPR del soggetto. ' + DV + ' se scheda o identificativo unico nazionale.',
        'ID_ANPR': 'Identificativo ANPR. ' + DV + ' differenza rispetto a ID_SOGGETTO_ANPR.',
        'NR_ORDINAMENTO': 'Ordine di presentazione.',
    },
    'ALLEGATO': {
        'ID_ALLEGATO': 'Identificativo del documento.',
        'ID_ATTO_SIPO': 'Atto di SIPO cui il documento appartiene.',
        'ID_ANSC_ALLEGATO': 'Identificativo del documento in ANSC, restituito dal caricamento (R001).',
        'TY_ALLEGATO': 'Tipo di documento (decodifica ANSC_09).',
        'DS_TIPO_ALLEGATO': 'Descrizione del documento (libera per il tipo 998 «Allegato generico»).',
        'FG_TESTO_LIBERO': 'Documento di un atto a testo libero: 1 sì, 0 no.',
        'TY_FILE': 'Formato del file (decodifica ANSC_10: PDF, JPG, TIF, P7M).',
        'NM_FILE': 'Nome del file.',
        'OJ_ALLEGATO': 'Contenuto del file.',
        'CD_HASH': 'Impronta del file.',
        'CD_STATO': 'Stato del documento (decodifica ANSC_08 più lo stato locale 0).',
        'FG_ATTESTAZIONE': 'Documento oggetto di attestazione: 1 sì, 0 no.',
        'FG_INCLUSO_ATT_CONFORMITA': 'Documento incluso nell’attestazione di conformità: 1 sì, 0 no.',
    },
    'ANSC_CFG_VERSIONE': {
        'ID_VERSIONE': 'Identificativo della baseline (identity).',
        'COD_STATO': 'Stato della baseline (vedi il dizionario «Stato della baseline»).',
        'DESCRIZIONE': 'Descrizione della baseline.',
        'NUM_UC_TOCCATI': 'Numero di casi d’uso toccati dalla revisione.',
        'TS_ATTIVAZIONE': 'Data e ora di attivazione.',
        'UTENTE_ATTIVAZIONE': 'Utente che ha attivato la baseline.',
    },
    'ANSC_CFG_TEMPLATE': {
        'COD_QUERY_UC': 'Codice dell’interrogazione.',
        'QUERY_UC': 'Testo SQL dell’interrogazione che legge da SIPO i dati del caso d’uso.',
    },
    'ANSC_CFG_UC': {
        'ID': 'Identificativo della riga.',
        'ID_USECASE': 'Codice del caso d’uso ANSC (decodifica ANSC_03).',
        'COD_MOTORE': 'Codice del caso d’uso nel mapping ANSC (es. Dic_Nasc_001).',
        'DESC_UC_ANSC': 'Descrizione del caso d’uso.',
        'COD_FAMIGLIA': 'Famiglia del mapping ANSC (nascita, morte, matrimoni…).',
        'ID_TIPO_CONTENUTO': 'Tipo di contenuto (decodifica ANSC_02).',
        'ID_CONF_TIPO_ATTO': 'Tipo atto di SIPO (CONF_TIPO_ATTI), per valore.',
        'ID_TIPO_ATTO': 'Tipo atto di SIPO. ' + DV + ' differenza rispetto a ID_CONF_TIPO_ATTO.',
        'COD_QUERY_UC': 'Interrogazione da usare per il caso d’uso (ANSC_CFG_TEMPLATE).',
        'STATO': 'Stato della riga. ' + DV + ' valori ammessi: nel popolamento è sempre vuoto.',
        'NUM_PRIORITA': 'Priorità fra più casi d’uso dello stesso tipo atto.',
        'ID_VERSIONE': 'Baseline della configurazione, per valore.',
        'LOGICA_DI_SCELTA': 'Codice della logica che decide se il caso d’uso si applica; la valuta il codice applicativo.',
        'DATA_INIZIO_VALIDITA': 'Inizio della validità.',
        'DATA_FINE_VALIDITA': 'Fine della validità.',
        'ID_TIPO_EVENTO': 'Tipo di evento (decodifica ANSC_01).',
    },
    'ANSC_CFG_CAMPO': {
        'ID_CAMPO': 'Identificativo del campo.',
        'COD_UC_ANSC': 'Caso d’uso ANSC cui il campo appartiene, per valore.',
        'CAMPO_ANSC': 'Binding Field del mapping ufficiale: il campo del modello evento.',
        'FLG_OBBLIGATORIO': 'Obbligatorietà del campo (vedi il dizionario «Obbligatorietà del campo»).',
        'OBBLIGATORIETA_EVENTO': 'Obbligatorietà dichiarata dal mapping ANSC. ' + DV + ' uso.',
        'ORDINAMENTO': 'Ordine del campo.',
        'VALORE_DEFAULT': 'Valore predefinito del campo.',
    },
    'ALLEGATI_USECASE': {
        'CD_USECASE': 'Caso d’uso ANSC (decodifica ANSC_03).',
        'ID_VERSIONE': 'Baseline della configurazione.',
        'DS_ALLEGATO': 'Descrizione del documento come la nomina il mapping ANSC.',
        'TY_CONFIGURAZIONE': 'Forma di configurazione di Side: BASE o D.LIB.M.01.',
        'CD_LOGICA': 'Codice della condizione di presenza del documento.',
        'NR_ORDINAMENTO': 'Ordine di presentazione.',
    },
    'SOGGETTI_USECASE': {
        'CD_USECASE': 'Caso d’uso ANSC (decodifica ANSC_03).',
        'ID_VERSIONE': 'Baseline della configurazione.',
        'TY_SOGGETTO': 'Blocco del modello evento in cui il soggetto compare.',
        'NM_SOGGETTO': 'Nome del ruolo del soggetto.',
        'TY_PRESENZA': 'Presenza del soggetto (vedi il dizionario «Presenza dei soggetti»).',
        'FG_DICHIARANTE': 'Il soggetto è dichiarante: 1 sì, 0 no.',
        'FG_COMPARENTE': 'Il soggetto è comparente: 1 sì, 0 no.',
        'NR_ORDINAMENTO': 'Ordine di presentazione.',
        'ALIAS_1': 'Nome alternativo del soggetto. ' + DV + ' uso.',
        'ALIAS_2': 'Nome alternativo del soggetto. ' + DV + ' uso.',
        'ALIAS_3': 'Nome alternativo del soggetto. ' + DV + ' uso.',
        'ALIAS_4': 'Nome alternativo del soggetto. ' + DV + ' uso.',
        'ALIAS_5': 'Nome alternativo del soggetto. ' + DV + ' uso.',
    },
    'DOMINIO_DECODIFICA': {
        'ID_DOMINIO': 'Numero della decodifica ANSC (ANSC_nn).',
        'NM_DOMINIO': 'Nome della decodifica (es. dec_tipo_evento).',
        'ID_VERSIONE': 'Versione della decodifica. ' + DV + ' se baseline locale o versione ANSC.',
    },
    'VALORE_DOMINIO': {
        'ID_DOMINIO': 'Decodifica cui il valore appartiene.',
        'ID_VALORE': 'Codice del valore in ANSC.',
        'DS_VALORE': 'Descrizione del valore.',
        'DT_INIZIO_VALIDITA': 'Inizio della validità.',
        'DT_FINE_VALIDITA': 'Fine della validità (9999-12-31 se aperta).',
        'NR_ORDINAMENTO': 'Ordine del valore.',
        'CD_VALORE': 'Codice del valore. ' + DV + ' differenza rispetto a ID_VALORE.',
    },
    'ANSC_CFG_DOMINIO_SIPO': {
        'ID_DOMINIO_SIPO': 'Identificativo della corrispondenza (identity).',
        'ID_DOMINIO': 'Decodifica ANSC.',
        'NM_DOMINIO': 'Nome della decodifica ANSC.',
        'TABELLA_SIPO': 'Tabella di SIPO che contiene il dominio corrispondente.',
    },
    'RICONCILIAZ_DIZIONARI': {
        'ID_RICONCILIAZIONE': 'Identificativo della riga.',
        'ID_VERSIONE': 'Baseline della configurazione.',
        'DECODIFICA': 'Decodifica cui la traduzione si applica.',
        'VALORE_SIPO': 'Valore in SIPO.',
        'DESCRIZIONE_SIPO': 'Descrizione del valore in SIPO.',
        'VALORE_ANSC': 'Valore corrispondente in ANSC.',
        'DESCRIZIONE_ANSC': 'Descrizione del valore in ANSC.',
        'CONDIZIONE': 'Contesto in cui la traduzione vale.',
        'DATA_INIZIO_VALIDITA': 'Inizio della validità.',
        'DATA_FINE_VALIDITA': 'Fine della validità.',
        'ID_DOMINIO_SIPO': 'Corrispondenza di ANSC_CFG_DOMINIO_SIPO, per valore.',
        'SCHEMA_SIPO': 'Schema di SIPO della colonna.',
        'TABELLA_SIPO': 'Tabella di SIPO della colonna.',
        'CAMPO_SIPO': 'Colonna di SIPO.',
    },
    'TIPO_LOGICHE_DI_SCELTA': {
        'ID_DOMINIO': 'Tipo di logica.',
        'DESCRIZIONE_DOMINIO': 'Descrizione del tipo di logica.',
    },
    'LOGICHE_DI_SCELTA': {
        'ID_DOMINIO': 'Tipo di logica.',
        'COD_LOGICA_DI_SCELTA': 'Codice della logica.',
        'DESC_LOGICA_DI_SCELTA': 'Descrizione della logica.',
    },
    'NUMERATORE_COMUNALE': {
        'ID_ANNO_DOCUMENTO': 'Anno della serie. Una riga per anno.',
        'PG_ATTO': 'Ultimo numero comunale staccato nell’anno.',
        'DT_INSERIMENTO': 'Data e ora di creazione della riga.',
        'DT_AGGIORNAMENTO': 'Data e ora dell’ultimo stacco.',
    },
    'PRENOTAZIONE_ATTI': {
        'ID_PRENOTAZIONE_ATTI': 'Identificativo della richiesta.',
        'NR_ANNO_ATTO': 'Anno della serie.',
        'NR_ID_ANSC_DA_PRENOTARE': 'Quantità di numeri richiesti.',
        'CD_OPERATORE_PRENOTAZIONE': 'Operatore che ha fatto la richiesta.',
        'TS_PRENOTAZIONE': 'Data e ora della richiesta.',
    },
    'DATI_ATTO_ESTERNO': {
        'ID_PRENOTAZIONE_ATTI': 'Richiesta da cui il numero proviene.',
        'NR_ATTO_COMUNALE': 'Numero comunale.',
        'NR_ANNO_ATTO': 'Anno della serie.',
        'CD_STATO_NUMERO_PRENOTATO': 'Stato del numero (vedi il dizionario «Stato del numero prenotato»).',
        'ID_ANSC_COLLEGATO': 'Identificativo nazionale dell’atto che ha usato il numero.',
        'ID_ATTO_SIPO': 'Atto di SIPO che ha usato il numero, per valore.',
        'TS_ALLINEAMENTO_ANSC_SIDE': 'Data e ora dell’allineamento con ANSC.',
        'CD_OPERATORE_ALLINEAMENTO': 'Operatore che ha eseguito l’allineamento.',
    },
    'ATTO_CITTADINANZA_EXTEND2': {
        'RIASSUNTO_DICHIARAZIONE': 'Riassunto della dichiarazione.',
        'NUMERO_NOTA_TESTO': 'Numero della nota.',
        'NUMERO_ATTO_CONSOLATO': 'Numero dell’atto presso il consolato.',
        'ANNO_ATTO_CONSOLATO': 'Anno dell’atto presso il consolato.',
        'ID_STATO_AUTORITA_MITTENTE': 'Stato estero dell’autorità mittente.',
    },
    'ATTO_DECESSO_EXTEND2': {
        'ID_ATTO': 'Atto (PK e FK verso ATTO).',
        'DATA_COM_TRASCR_MORTE': 'Data della comunicazione per la trascrizione dell’atto di morte.',
        'TESTO_TRASCR_MORTE': 'Testo della trascrizione dell’atto di morte. Il tipo DATE non è coerente con il nome ' + DV + '.',
        'NOME_ENTE': 'Ente che ha trasmesso l’atto.',
        'NOME_NAZIONE_ENTE': 'Stato dell’ente che ha trasmesso l’atto.',
    },
    'ATTO_DELEGA': {
        'DATA_RICHIESTA': 'Data della richiesta di delega.',
        'RICH_ID_COMUNE': 'Comune richiedente.',
        'TESTO_DELEGA': 'Testo della delega.',
    },
    'ATTO_DIVORZIO_EXTEND2': {
        'ESTREMI_DOC_DA_TRASCRIVERE': 'Estremi del documento da trascrivere.',
        'DATA_RICEZIONE_ATTO': 'Data di ricezione dell’atto.',
        'COGNOME_RICHIEDENTE': 'Cognome del richiedente.',
        'ID_STATO_NAS_RICHIEDENTE': 'Stato di nascita del richiedente.',
        'ID_NAZIONALITA_RICHIEDENTE': 'Nazionalità del richiedente.',
    },
    'ATTO_NASCITA_EXTEND2': {
        'PADRE_ID_STATO_NASCITA': 'Stato di nascita del padre.',
        'NUM_PROTOCOLLO_DAOSPEDALE': 'Protocollo della dichiarazione trasmessa dall’ospedale.',
        'ID_SOGGETTO_CONIUGE': 'Coniuge (SOGGETTO), per valore.',
        'CONIUGE_DATA_ATTO_NASCITA': 'Data dell’atto di nascita del coniuge.',
        'NUMERO_DECRETO': 'Numero del decreto.',
        'ID_CONSOLATO_RICHIEDENTE': 'Consolato richiedente.',
        'ID_STATO_AUTORITA_RICHIEDENTE': 'Stato dell’autorità richiedente.',
        'DESCR_AUTORITA_RICHIEDENTE': 'Autorità richiedente.',
        'DATA_ATTO_NASCITA': 'Data dell’atto di nascita.',
        'ENTE_PROVVEDIMENTO': 'Ente che ha emesso il provvedimento.',
        'DATA_CONSENSO': 'Data del consenso.',
        'ID_PROV_ENTE_CONSENSO': 'Provincia dell’ente del consenso.',
        'ID_COMUNE_ENTE_CONSENSO': 'Comune dell’ente del consenso.',
        'RIASSUNTO_TRASCRIZIONE': 'Riassunto della trascrizione.',
        'DATA_CERTIFICAZIONE_CONSOLATO': 'Data della certificazione consolare.',
        'ESTREMI_CERTIF_CONSOLATO': 'Estremi della certificazione consolare.',
        'ENTE_CONSENSO': 'Ente del consenso.',
    },
    'ATTO_TESTO_FORMULATO': {
        'ID_ATTO_TESTO_FORMULATO': 'Identificativo del testo.',
        'ID_ATTO': 'Atto (FK verso ATTO); unico: un testo per atto.',
        'TITOLO': 'Titolo dell’atto.',
        'INTESTAZIONE': 'Intestazione dell’atto.',
        'TESTO_CORPO_PRINCIPALE': 'Corpo del testo.',
        'TESTO_CORPO_A4': 'Corpo del testo nel formato A4.',
        'TESTO_SPALLA': 'Testo della spalla.',
        'ANNOTAZIONI_A4': 'Annotazioni nel formato A4.',
        'FIRMA': 'Firma.',
        'FLG_ANTEPRIMA': 'Testo di anteprima. ' + DV + ' valori ammessi.',
    },
    'ATTO_UNIONE_EXTEND2': {
        'ID_ATTO': 'Atto (PK).',
        'NUMERO_CIVICO_CELEBRAZIONE': 'Numero civico del luogo di costituzione.',
        'DATA_TRASCR_ESTINZ_OPP': 'Data di trascrizione dell’estinzione dell’opposizione.',
        'ESTREMI_DOC_ESTINZ_OPP': 'Estremi del documento di estinzione dell’opposizione.',
        'ENTE_ESTINZ_OPP': 'Ente che ha disposto l’estinzione dell’opposizione.',
        'ID_PROV_ENTE_ESTINZ_OPP': 'Provincia dell’ente dell’estinzione.',
        'ID_COMUNE_ENTE_ESTINZ_OPP': 'Comune dell’ente dell’estinzione.',
        'DATA_TRASCR_RIGETTO_OPP': 'Data di trascrizione del rigetto dell’opposizione.',
        'ESTREMI_DOC_RIGETTO_OPP': 'Estremi del documento di rigetto dell’opposizione.',
        'ENTE_RIGETTO_OPP': 'Ente che ha disposto il rigetto.',
        'ID_PROV_ENTE_RIGETTO_OPP': 'Provincia dell’ente del rigetto.',
        'ID_COMUNE_ENTE_RIGETTO_OPP': 'Comune dell’ente del rigetto.',
    },
    'ATTO': {'NUM_COMUNALE_ANSC': 'Numero comunale dell’atto attribuito per ANSC.'},
    'CONF_STATO_ESTERO': {'ID_ANPR': 'Codice ANPR dello stato estero.'},
}

DESCR_TAB = {
    'ANSC_STATO_ATTO': 'Lo stato dell’atto verso ANSC: una riga per atto di SIPO, con il caso d’uso determinato, l’identificativo nazionale, il numero comunale, lo stato in ANSC, la fase del percorso e la testata del modello evento.',
    'ANSC_PAYLOAD': 'Il modello evento inviato ad ANSC, conservato sull’atto: dice che cosa è stato depositato anche dopo che la configurazione è cambiata.',
    'ANSC_LOG_AUDIT': 'La traccia di ogni chiamata verso ANSC, con richiesta, risposta, esito e durata.',
    'ANSC_FORZATURA_VALIDAZIONE': 'Le validazioni eseguite con il codice di forzatura e le anomalie superate. Struttura ereditata da Side.',
    'ANSC_NOTIFICA': 'Notifiche ricevute da ANSC: richieste di provvedimento all’ufficiale dello stato civile.',
    'ANSC_SOGGETTO_IDENTIFICATIVI': 'Gli identificativi dei soggetti di un atto: identificativo ANSC, scheda ANPR e identificativo unico nazionale, con i dati anagrafici, il ruolo nel caso d’uso e l’esito della ricerca.',
    'FIRMATARI': 'Firmatari di un atto e stato della firma. Struttura ereditata da Side.',
    'SOGGETTI_EVENTO': 'I soggetti di un atto con il loro ruolo nel caso d’uso. Struttura ereditata da Side.',
    'ALLEGATO': 'I documenti dell’atto: file, tipo, stato in ANSC, attestazione di conformità. Struttura ereditata da Side.',
    'ANSC_CFG_VERSIONE': 'Le baseline della configurazione.',
    'ANSC_CFG_TEMPLATE': 'Le interrogazioni con cui si leggono da SIPO i dati di un caso d’uso.',
    'ANSC_CFG_UC': 'I casi d’uso ANSC adottati, legati ai tipi atto di SIPO, con la logica di scelta e l’interrogazione da usare.',
    'ANSC_CFG_CAMPO': 'I campi del modello evento per caso d’uso, con il nome del dato in SIPO, l’obbligatorietà e la decodifica.',
    'ALLEGATI_USECASE': 'I documenti richiesti da ciascun caso d’uso. Struttura ereditata da Side.',
    'SOGGETTI_USECASE': 'I soggetti previsti da ciascun caso d’uso e il loro ruolo. Struttura ereditata da Side.',
    'COMUNICAZ_ANAGRAFICA_USECASE': 'Per ciascun caso d’uso, il tipo di comunicazione anagrafica alla firma. Struttura ereditata da Side.',
    'DOMINIO_DECODIFICA': 'Il catalogo delle decodifiche ANSC replicate in SIPO. Struttura ereditata da Side.',
    'VALORE_DOMINIO': 'I valori delle decodifiche ANSC. Struttura ereditata da Side.',
    'ANSC_CFG_DOMINIO_SIPO': 'Dove vive in SIPO un dominio di decodifica di ANSC.',
    'RICONCILIAZ_DIZIONARI': 'La traduzione dei valori di SIPO nei valori ANSC, per decodifica e contesto.',
    'TIPO_LOGICHE_DI_SCELTA': 'I tipi di logica di scelta. Negli script c’è il popolamento, non la creazione.',
    'LOGICHE_DI_SCELTA': 'Il catalogo delle logiche di scelta. Negli script c’è il popolamento, non la creazione.',
    'NUMERATORE_COMUNALE': 'La serie dei numeri comunali: una riga per anno con l’ultimo numero staccato.',
    'PRENOTAZIONE_ATTI': 'Le richieste di numeri comunali. Struttura ereditata da Side.',
    'DATI_ATTO_ESTERNO': 'I numeri comunali richiesti e il loro stato. Struttura ereditata da Side.',
    'ATTO_NASCITA_EXTEND2': 'Dati del registro delle nascite chiesti da ANSC, in relazione 1:1 con ATTO.',
    'ATTO_DECESSO_EXTEND2': 'Dati del registro dei decessi chiesti da ANSC, in relazione 1:1 con ATTO.',
    'ATTO_MATRIMONIO_EXTEND2': 'Dati del registro dei matrimoni chiesti da ANSC, in relazione 1:1 con ATTO.',
    'ATTO_UNIONE_EXTEND2': 'Dati del registro delle unioni civili chiesti da ANSC, in relazione 1:1 con ATTO.',
    'ATTO_CITTADINANZA_EXTEND2': 'Dati del registro di cittadinanza chiesti da ANSC, in relazione 1:1 con ATTO.',
    'ATTO_DIVORZIO_EXTEND2': 'Dati dei divorzi chiesti da ANSC, in relazione 1:1 con ATTO.',
    'ATTO_DELEGA': 'Le deleghe ricevute dall’esterno.',
    'ATTO_TESTO_FORMULATO': 'Il testo formulato dell’atto, conservato per parti.',
}

TIPO_TAB = {}
for _n in ('ANSC_STATO_ATTO', 'ANSC_PAYLOAD', 'ANSC_LOG_AUDIT', 'ANSC_FORZATURA_VALIDAZIONE',
           'ANSC_NOTIFICA', 'ANSC_SOGGETTO_IDENTIFICATIVI', 'FIRMATARI', 'SOGGETTI_EVENTO',
           'ALLEGATO', 'NUMERATORE_COMUNALE', 'PRENOTAZIONE_ATTI', 'DATI_ATTO_ESTERNO',
           'ATTO_DELEGA', 'ATTO_TESTO_FORMULATO'):
    TIPO_TAB[_n] = 'Primaria'
for _n in ('ANSC_CFG_VERSIONE', 'ANSC_CFG_TEMPLATE', 'ANSC_CFG_UC', 'ANSC_CFG_CAMPO',
           'ALLEGATI_USECASE', 'SOGGETTI_USECASE', 'COMUNICAZ_ANAGRAFICA_USECASE',
           'ANSC_CFG_DOMINIO_SIPO', 'RICONCILIAZ_DIZIONARI'):
    TIPO_TAB[_n] = 'Configurazione'
for _n in ('DOMINIO_DECODIFICA', 'VALORE_DOMINIO', 'TIPO_LOGICHE_DI_SCELTA', 'LOGICHE_DI_SCELTA'):
    TIPO_TAB[_n] = 'Dizionario'
for _n in ('ATTO_NASCITA_EXTEND2', 'ATTO_DECESSO_EXTEND2', 'ATTO_MATRIMONIO_EXTEND2',
           'ATTO_UNIONE_EXTEND2', 'ATTO_CITTADINANZA_EXTEND2', 'ATTO_DIVORZIO_EXTEND2'):
    TIPO_TAB[_n] = 'Primaria (estensione)'

GRUPPI = OrderedDict([
    ('001', ['ANSC_STATO_ATTO', 'ANSC_PAYLOAD', 'ANSC_LOG_AUDIT', 'ANSC_FORZATURA_VALIDAZIONE',
             'ANSC_NOTIFICA']),
    ('002', ['ANSC_SOGGETTO_IDENTIFICATIVI', 'FIRMATARI', 'SOGGETTI_EVENTO', 'ALLEGATO']),
    ('003', ['ANSC_CFG_VERSIONE', 'ANSC_CFG_UC', 'ANSC_CFG_TEMPLATE', 'ANSC_CFG_CAMPO',
             'ALLEGATI_USECASE', 'SOGGETTI_USECASE', 'COMUNICAZ_ANAGRAFICA_USECASE']),
    ('004', ['DOMINIO_DECODIFICA', 'VALORE_DOMINIO', 'ANSC_CFG_DOMINIO_SIPO',
             'RICONCILIAZ_DIZIONARI', 'TIPO_LOGICHE_DI_SCELTA', 'LOGICHE_DI_SCELTA']),
    ('005', ['NUMERATORE_COMUNALE', 'PRENOTAZIONE_ATTI', 'DATI_ATTO_ESTERNO']),
    ('006', ['ATTO_NASCITA_EXTEND2', 'ATTO_DECESSO_EXTEND2', 'ATTO_MATRIMONIO_EXTEND2',
             'ATTO_UNIONE_EXTEND2', 'ATTO_CITTADINANZA_EXTEND2', 'ATTO_DIVORZIO_EXTEND2',
             'ATTO_DELEGA', 'ATTO_TESTO_FORMULATO']),
])

# rilievi sugli script che il lettore tollerante non ricava da sé, per tabella
RILIEVI = {
    'ANSC_STATO_ATTO': ['La chiave primaria si chiama PK_MATR_USR_ATTO e i CHECK portano il prefisso CK_MATR_USR_ATTO: nomi che richiamano la tabella ATTO, non ANSC_STATO_ATTO.'],
    'ANSC_LOG_AUDIT': ['La colonna ID_STATO_ATTO non ha una chiave esterna e la tabella ANSC_STATO_ATTO non ha una colonna con quel nome: gli sviluppatori ne hanno annunciato la ridenominazione in ID_ATTO_SIPO.'],
    'ANSC_FORZATURA_VALIDAZIONE': ['Gli sviluppatori annunciano il passaggio da ID_EVENTO a ID_ATTO_SIPO: nello script la colonna si chiama già ID_ATTO_SIPO.'],
    'ANSC_CFG_CAMPO': ['La tabella non ha chiave primaria né vincoli di unicità.',
                       'Il valore predefinito di ID_CAMPO usa la sequenza SEQ_ANSC_CFG_CAMPO, che nessuno script crea.',
                       'Nel popolamento FLG_OBBLIGATORIO vale anche X e, in 54 righe, uno spazio non separabile.'],
    'SOGGETTI_EVENTO': ['La tabella non ha chiave primaria né chiavi esterne.'],
    'FIRMATARI': ['La chiave primaria è sulla sola ID_SOGGETTO_IDENTIFICATIVI: un soggetto non può firmare due atti con la stessa riga di identificativi. ' + DV + ' se la chiave debba comprendere ID_ATTO_SIPO.',
                  'Le colonne TY_FIRMA e CD_STATO_FIRMA richiamano i domini 18 e 19 delle tabelle tipo_dominio e valori_dominio di Side, che in SIPO non esistono. ' + DV],
    'ALLEGATO': ['Il valore predefinito di ID_ALLEGATO usa la sequenza di sistema ISEQ$$_516453, generata dal database di sviluppo: in un altro ambiente il nome sarà diverso.'],
    'RICONCILIAZ_DIZIONARI': ['Il valore predefinito di ID_RICONCILIAZIONE usa la sequenza di sistema ISEQ$$_516166, generata dal database di sviluppo.',
                              'Gli sviluppatori hanno predisposto anche l’indice IX_RICONCILIAZ_DIZ_SIPO_COV (DECODIFICA, VALORE_SIPO, DATA_INIZIO_VALIDITA, DATA_FINE_VALIDITA, VALORE_ANSC, DESCRIZIONE_ANSC, CONDIZIONE), fuori dagli zip.'],
    'PRENOTAZIONE_ATTI': ['Lo script crea esplicitamente la sequenza ISEQ$$_518738, cioè un nome riservato alle colonne identity di Oracle.'],
    'NUMERATORE_COMUNALE': ['Lo script di creazione contiene anche l’inserimento della riga dell’anno 2026; la chiave primaria non ha un nome esplicito.'],
    'ALLEGATI_USECASE': ['Gli sviluppatori annunciano che ID_VERSIONE, DS_ALLEGATO e CD_LOGICA non servono più: la scelta si fa nell’interrogazione del caso d’uso.',
                         'Nel popolamento TY_PRESENZA assume anche valori non documentati (C01…C04, C999, C01OPP, C02OPP, CM01).'],
    'SOGGETTI_USECASE': ['Gli sviluppatori annunciano che ID_VERSIONE non serve più.',
                         'Nel popolamento TY_PRESENZA assume anche i valori CSTCIV e FO, non documentati.'],
    'ANSC_CFG_VERSIONE': ['Gli sviluppatori annunciano che la tabella potrebbe non servire più; nel caso resta ID_VERSIONE_ANSC come chiave.'],
    'ANSC_CFG_UC': ['ID_USECASE, COD_UC_ANSC (ANSC_CFG_CAMPO) e CD_USECASE (tabelle di Side) indicano lo stesso dato: gli sviluppatori ne annunciano l’uniformazione.'],
    'ATTO_NASCITA_EXTEND2': ['Lo script dichiara due volte il commento della tabella.',
                             'ID_ATTO è chiave primaria ma non ha la chiave esterna verso ATTO dichiarata dalle altre estensioni.'],
    'ATTO_UNIONE_EXTEND2': ['ID_ATTO è chiave primaria ma non ha la chiave esterna verso ATTO.'],
    'ATTO_DELEGA': ['ID_ATTO è chiave primaria ma non ha la chiave esterna verso ATTO.'],
    'ATTO_DECESSO_EXTEND2': ['TESTO_TRASCR_MORTE è di tipo DATE. ' + DV],
    'ATTO_MATRIMONIO_EXTEND2': ['Il commento di RITO_RICONOSCIUTO_ANSC richiama la decodifica ANSC_10, che è quella dei formati di file. ' + DV],
    'ATTO_TESTO_FORMULATO': ['Il valore predefinito di ID_ATTO_TESTO_FORMULATO usa la sequenza SEQ_ID_ATTO_TESTO_FORMULATO, che nessuno script crea. ' + DV],
    'TIPO_LOGICHE_DI_SCELTA': ['Negli zip c’è il popolamento ma non la creazione: tipi delle colonne e chiavi non sono noti. ' + DV],
    'LOGICHE_DI_SCELTA': ['Negli zip c’è il popolamento ma non la creazione: tipi delle colonne e chiavi non sono noti. ' + DV],
}

# rilievi su oggetti diversi dalle tabelle (l'oggetto, il rilievo)
RILIEVI_ALTRI = [
    ('TRG_MATR_USR_ATTO_BU', 'Il trigger è definito sulla tabella MATR_USR_ATTO, che non esiste: lo script fallisce. Dal corpo (:NEW.TS_UPD := SYSTIMESTAMP) la tabella prevista è probabilmente ANSC_STATO_ATTO. ' + DV),
    ('V_ANSC_DIZ_VALIDO', 'La vista unisce le due tabelle su VALORE_DOMINIO.NM_DOMINIO, colonna che non esiste: la vista risulterà non valida.'),
    ('ALTER su ATTO, COMUNE, PROVINCIA, CONF_STATO_ESTERO', 'Gli ALTER delle tabelle esistenti non sono negli zip: stanno solo nella cartella degli script di collaudo.'),
    ('ANAG_USR.PROVINCIA.ID_ANPR', 'Il commento della colonna dice «ID ANSC Provincia» mentre la colonna si chiama ID_ANPR.'),
    ('Indici per le interrogazioni del modello evento', 'ATTO_TESTO_LIBERO_IX1 (MATR_USR.ATTO_TESTO_LIBERO), IDX_SOGGETTO_CF_ANPR_AIRE (ANAG_USR.SOGGETTO), ATTO_NUMESTESO_STATO_IX (MATR_USR.ATTO) e IX_RICONCILIAZ_DIZ_SIPO_COV stanno fuori dagli zip, nella cartella degli script di collaudo.'),
]

DIZ_VALORI = {
    'Stato della baseline': ('ANSC_CFG_VERSIONE.COD_STATO', 'CHECK CK_ANSC_CFG_VERSIONE_STATO', [
        ('BOZZA', 'Bozza', 'Baseline in preparazione: copia della precedente con le modifiche della revisione.'),
        ('ATTIVA', 'Attiva', 'Baseline in esercizio. Una sola alla volta (indice unico UK_ANSC_CFG_VERSIONE_ATTIVA).'),
        ('STORICA', 'Storica', 'Baseline superata, conservata.')]),
    'Fase dell’audit': ('ANSC_LOG_AUDIT.FASE', 'CHECK CK_ANSC_LOG_AUDIT_FASE', [
        ('DETERMINAZIONE', 'Determinazione', 'Determinazione del caso d’uso.'),
        ('PREVERIFICA', 'Preverifica', 'Controlli locali prima della validazione.'),
        ('ALLEGATI', 'Allegati', 'Caricamento dei documenti (R001).'),
        ('SOGGETTO', 'Soggetto', 'Ricerca dei soggetti in ANSC (R005).'),
        ('PAYLOAD', 'Payload', 'Costruzione del modello evento.'),
        ('ANTEPRIMA', 'Anteprima', 'Anteprima dell’atto (R010).'),
        ('DEPOSITO', 'Deposito', 'Validazione e deposito in ANSC (R009).'),
        ('FIRMA_DICH', 'Firma dichiaranti', 'Firma dei dichiaranti (R006).'),
        ('FIRMA_CONFORMITA', 'Firma per conformità', 'Attestazione di conformità (R007).'),
        ('FIRMA_USC', 'Firma USC', 'Firma dell’ufficiale dello stato civile (R007).'),
        ('ANNULLAMENTO', 'Annullamento', 'Cancellazione dell’atto (R011).'),
        ('RICONCILIAZIONE', 'Riconciliazione', 'Rilettura dello stato in ANSC (R005).')]),
    'Esito della ricerca del soggetto': ('ANSC_SOGGETTO_IDENTIFICATIVI.COD_ESITO_RICERCA_ANSC', 'CHECK CK_ANSC_SOGG_IDENTIF_RIC', [
        ('TROVATO', 'Trovato', 'ANSC ha restituito un solo soggetto.'),
        ('SCELTO', 'Scelto', 'ANSC ha restituito più soggetti e l’operatore ne ha scelto uno.'),
        ('NON_TROVATO', 'Non trovato', 'ANSC non ha restituito alcun soggetto.')]),
    'Stato del numero prenotato': ('DATI_ATTO_ESTERNO.CD_STATO_NUMERO_PRENOTATO', 'CHECK DATI_ATTO_ESTERNO_STATO_CK', [
        ('1', 'Disponibile', 'Numero staccato e non ancora usato.'),
        ('2', 'Utilizzato', 'Numero usato da un atto.'),
        ('3', 'Scartato', 'Numero non più utilizzabile.'),
        ('4', 'Evento acquisito', 'Atto acquisito da ANSC.')]),
}


# --------------------------------------------------------------------------------------------
# Primitive sul documento
# --------------------------------------------------------------------------------------------
def w(tag):
    return qn('w:' + tag)


def via_segnalibri(el):
    for b in el.iter(w('bookmarkStart'), w('bookmarkEnd')):
        b.getparent().remove(b)


class Doc:
    def __init__(self, d, ancora):
        self.d = d
        self.ancora = ancora          # elemento prima del quale si inserisce (sectPr)
        self.fig = 0

    def metti(self, el):
        self.ancora.addprevious(el)
        return el

    def par(self, proto, testo, grassetto=False):
        p = copy.deepcopy(proto)
        via_segnalibri(p)
        rpr = None
        for r in p.findall(w('r')):
            if rpr is None and r.find(w('rPr')) is not None:
                rpr = copy.deepcopy(r.find(w('rPr')))
            p.remove(r)
        for x in list(p):
            if x.tag != w('pPr'):
                p.remove(x)
        if testo:
            r = etree.SubElement(p, w('r'))
            if rpr is not None:
                r.append(rpr)
            if grassetto:
                rp = r.find(w('rPr'))
                if rp is None:
                    rp = etree.SubElement(r, w('rPr'))
                rp.append(etree.Element(w('b')))
            t = etree.SubElement(r, w('t'))
            t.text = testo
            t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        return self.metti(p)


def imposta_cella(tc, testo):
    ps = tc.findall(w('p'))
    p = ps[0]
    for x in ps[1:]:
        tc.remove(x)
    rpr = None
    for r in p.iter(w('r')):
        if r.find(w('rPr')) is not None:
            rpr = copy.deepcopy(r.find(w('rPr')))
            break
    for x in list(p):
        if x.tag != w('pPr'):
            p.remove(x)
    righe = str(testo).split('\n') if testo is not None else ['']
    for i, riga in enumerate(righe):
        q = p if i == 0 else copy.deepcopy(p)
        if i:
            for x in list(q):
                if x.tag != w('pPr'):
                    q.remove(x)
            tc.append(q)
        if riga:
            r = etree.SubElement(q, w('r'))
            if rpr is not None:
                r.append(copy.deepcopy(rpr))
            t = etree.SubElement(r, w('t'))
            t.text = riga
            t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')


def tabella(D, proto, righe, testata=1, intestazioni=None, modello=None):
    """Copia della tabella-prototipo: tiene le prime `testata` righe, ricalca le righe di dato
    sulla riga `modello` (la prima dopo la testata)."""
    t = copy.deepcopy(proto)
    via_segnalibri(t)
    trs = t.findall(w('tr'))
    mod = trs[testata if modello is None else modello]
    for tr in trs[testata:]:
        t.remove(tr)
    if intestazioni:
        for tr, valori in zip(trs[:testata], intestazioni):
            if valori is None:
                continue
            for tc, v in zip(tr.findall(w('tc')), valori):
                imposta_cella(tc, v)
    for valori in righe:
        tr = copy.deepcopy(mod)
        for tc, v in zip(tr.findall(w('tc')), valori):
            imposta_cella(tc, v)
        t.append(tr)
    D.metti(t)
    return t


def risultato_campo(tc, testo):
    """Riscrive il risultato in cache dei campi della cella (FILENAME, NUMPAGES): il campo resta
    e Word lo ricalcola; se la cella non ha campi, ne scrive il testo."""
    if not any(True for _ in tc.iter(w('instrText'))):
        if tc.find('.//' + w('fldSimple')) is None:
            imposta_cella(tc, testo)
        return
    for p in tc.findall(w('p')):
        dentro, primo = False, True
        for r in p.findall(w('r')):
            fc = r.find(w('fldChar'))
            if fc is not None:
                dentro = fc.get(w('fldCharType')) == 'separate' or \
                    (dentro and fc.get(w('fldCharType')) != 'end')
                continue
            if dentro and r.find(w('t')) is not None:
                if primo:
                    r.find(w('t')).text = testo
                    primo = False
                else:
                    p.remove(r)


def pulisci_toc(d):
    body = d.element.body
    # 1) sommario nello sdt
    sdt = body.find(w('sdt'))
    cont = sdt.find(w('sdtContent'))
    ps = cont.findall(w('p'))
    primo = next(p for p in ps if any('TOC \\o' in (x.text or '') for x in p.iter(w('instrText'))))
    _tronca(primo)
    for p in ps[ps.index(primo) + 1:]:
        cont.remove(p)
    # 2) indice delle figure
    for p in body.findall(w('p')):
        if any('TOC \\h \\z \\c' in (x.text or '') for x in p.iter(w('instrText'))):
            _tronca(p)
            seg = p.getnext()
            while seg is not None and seg.tag == w('p') and \
                    seg.find('.//' + w('pStyle')) is not None and \
                    seg.find('.//' + w('pStyle')).get(w('val')) == 'TableofFigures':
                nx = seg.getnext()
                body.remove(seg)
                seg = nx
            break
    imp = d.settings.element
    if imp.find(w('updateFields')) is None:
        u = etree.SubElement(imp, w('updateFields'))
        u.set(w('val'), 'true')


def _tronca(p):
    """Tiene nel paragrafo i run fino al fldChar separate del campo TOC, poi testo e end."""
    figli = list(p)
    sep = None
    for i, x in enumerate(figli):
        if x.tag == w('r') and x.find(w('fldChar')) is not None and \
                x.find(w('fldChar')).get(w('fldCharType')) == 'separate':
            # il separate del campo TOC è il primo dopo l'instrText TOC
            prima = figli[:i]
            if any('TOC' in (y.text or '') for z in prima for y in z.iter(w('instrText'))):
                sep = i
                break
    for x in figli[sep + 1:]:
        p.remove(x)
    r = etree.SubElement(p, w('r'))
    t = etree.SubElement(r, w('t'))
    t.text = 'Aggiornare l’indice (tasto F9).'
    r2 = etree.SubElement(p, w('r'))
    fc = etree.SubElement(r2, w('fldChar'))
    fc.set(w('fldCharType'), 'end')


# --------------------------------------------------------------------------------------------
# Dati
# --------------------------------------------------------------------------------------------
def descrizione_colonna(tab, nome, c):
    pezzi = []
    if c.get('commento'):
        pezzi.append(c['commento'].strip())
    elif nome in COLONNE.get(tab, {}):
        pezzi.append(COLONNE[tab][nome])
    elif nome in TECNICHE:
        pezzi.append(TECNICHE[nome])
    else:
        pezzi.append(DV + ' descrizione.')
    if c.get('identity'):
        pezzi.append('Generata dal database (identity).')
    d = (c.get('default') or '').strip()
    if d and 'as identity' not in d.lower():
        pezzi.append('Valore predefinito: ' + d + '.')
    if c.get('virtuale'):
        pezzi.append('Colonna virtuale.')
    if c.get('ck'):
        pezzi.append('Vincolo: ' + c['ck'] + '.')
    return ' '.join(pezzi)


def conteggio(file_dml, colonna):
    return Counter((r.get(colonna) if r.get(colonna) is not None else '(vuoto)')
                   for r in righe_dml(file_dml))


def main():
    m = leggi()
    T = m['tabelle']
    d = docx.Document(TEMPLATE)
    body = d.element.body
    el = list(body)
    proto = {
        'h1': el[30], 'h2': el[32], 'h3': el[45], 'normale': el[31], 'testo': el[42],
        'img': el[47], 'didascalia': el[48], 'glossario': el[34], 'riferimenti': el[38],
        'dizionario': el[54], 'entita': el[60], 'colonne': el[62], 'dpia': el[91],
        'elenco': el[94], 'stile_mod': el[156], 'modifiche': el[157],
    }
    proto = {k: copy.deepcopy(v) for k, v in proto.items()}
    sect = el[-1]
    for x in el[30:-1]:
        body.remove(x)

    # ---------------- frontespizio
    for p in d.paragraphs[:10]:
        if p.text.strip() == '“Modulo Apparentamenti”':
            for r in p.runs[1:]:
                r._r.getparent().remove(r._r)
            p.runs[0].text = '“Integrazione SIPO-ANSC”'
    scheda = d.tables[0]
    valori = {
        'Area Organizzativa': 'Dipartimento Trasformazione Digitale – Area Stato Civile ' + DV,
        'RTI': DV, 'Società': DV, 'Contratto Esecutivo': DV, 'AQ': DV,
        'Progetto': 'SIPO – Integrazione con l’Archivio Nazionale dello Stato Civile (ANSC)',
        'Data consegna': DATA, 'Versione': '0.1',
        'Redatto': DV, 'Validato': DV, 'Approvato': DV, 'Stato Documento': 'Bozza',
    }
    for r in scheda.rows:
        k = r.cells[0].text.strip()
        if k in valori:
            tc = r.cells[1]._tc
            if any(x.get(w('fldCharType')) for x in tc.iter(w('fldChar'))) or \
                    tc.find('.//' + w('fldSimple')) is not None:
                continue
            imposta_cella(tc, valori[k])
        elif k in ('Documento', 'N. Pagine'):
            risultato_campo(r.cells[1]._tc, NOME if k == 'Documento' else '')
    storia = d.tables[1]
    sr = storia.rows
    for tc, v in zip(sr[1]._tr.findall(w('tc')),
                     [DATA, '0.1', 'Tutti', 'Prima emissione del documento']):
        imposta_cella(tc, v)
    for row in list(sr)[2:]:
        row._tr.getparent().remove(row._tr)
    pulisci_toc(d)

    D = Doc(d, sect)
    H1 = lambda s: D.par(proto['h1'], s)
    H2 = lambda s: D.par(proto['h2'], s)
    H3 = lambda s: D.par(proto['h3'], s)
    P = lambda s: D.par(proto['normale'], s)
    PT = lambda s: D.par(proto['testo'], s)

    def V(s, livello=0):
        p = D.par(proto['elenco'], s)
        il = p.find('.//' + w('ilvl'))
        if il is not None:
            il.set(w('val'), str(livello))
        return p

    def figura(png, didascalia):
        D.fig += 1
        p = D.par(proto['img'], '')
        jc = p.find('.//' + w('jc'))
        if jc is not None:
            jc.set(w('val'), 'center')
        Paragraph(p, d).add_run().add_picture(png, width=Inches(6.45))
        c = copy.deepcopy(proto['didascalia'])
        via_segnalibri(c)
        rs = c.findall(w('r'))
        fine = next(i for i, r in enumerate(rs) if r.find(w('fldChar')) is not None and
                    r.find(w('fldChar')).get(w('fldCharType')) == 'end')
        for r in rs:
            if r.find(w('t')) is not None and r.find(w('t')).text == '1':
                r.find(w('t')).text = str(D.fig)
        for r in rs[fine + 1:]:
            c.remove(r)
        r = etree.SubElement(c, w('r'))
        t = etree.SubElement(r, w('t'))
        t.text = ' - “' + didascalia + '”'
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        D.metti(c)

    # ---------------- 1. Scopo
    n_tab = sum(1 for t in T.values() if not t.get('esistente'))
    nuove_v = [v for v, x in m['viste'].items() if x['nuova']]
    mod_v = [v for v, x in m['viste'].items() if not x['nuova']]
    H1('Scopo del documento')
    P('Il presente documento descrive il modello dati con cui SIPO gestisce l’integrazione con '
      'l’Archivio Nazionale dello Stato Civile (ANSC): le tabelle e le viste aggiunte allo schema '
      'MATR_USR e le colonne aggiunte a tabelle esistenti di MATR_USR e ANAG_USR.')
    P('Il contenuto è ricavato dagli script consegnati dagli sviluppatori (creazione delle tabelle, '
      'delle viste e del trigger, popolamento iniziale e aggiornamenti dei dati). Sono descritte '
      f'{n_tab} tabelle create dagli script, le 2 tabelle delle logiche di scelta di cui gli script '
      f'contengono solo il popolamento, {len(nuove_v)} viste nuove, {len(mod_v)} viste modificate, '
      'un trigger e 4 colonne aggiunte a tabelle esistenti.')
    P('Dove gli script non dicono abbastanza, il documento lo segnala con la dicitura ' + DV +
      '. Le incongruenze trovate negli script sono riportate tabella per tabella e riepilogate '
      'nel paragrafo «Rilievi sugli script».')

    H2('Glossario')
    P('Nella tabella sottostante sono riportati gli acronimi, il loro significato accompagnato da '
      'una breve descrizione, utilizzati all’interno del documento.')
    gl = [
        ('ANSC', 'Archivio Nazionale dello Stato Civile', 'Archivio nazionale in cui si formano gli atti di stato civile digitali.'),
        ('ANPR', 'Anagrafe Nazionale della Popolazione Residente', 'Anagrafe nazionale; fornisce i codici dei soggetti, dei comuni e degli stati esteri.'),
        ('SIPO', 'Sistema Informativo della Popolazione', 'Il gestionale anagrafico e di stato civile di Roma Capitale.'),
        ('UC', 'Caso d’uso', 'Il caso d’uso ANSC (es. 11111000), con il quale ANSC distingue le specie di atto.'),
        ('USC', 'Ufficiale dello stato civile', 'Il pubblico ufficiale che forma e firma l’atto.'),
        ('OTP', 'One Time Password', 'Codice temporaneo con cui l’ufficiale si autentica verso ANSC e firma.'),
        ('Modello evento', 'ModelEvento', 'La struttura JSON con cui un atto viene inviato ad ANSC.'),
        ('Side', 'Sistema di stato civile del Comune di Milano', 'Sistema da cui sono riprese alcune strutture, con i nomi di origine.'),
        ('Baseline', 'Versione della configurazione', 'Insieme della configurazione messo in esercizio in una volta sola.'),
        ('DDL', 'Data Definition Language', 'Istruzioni SQL che creano o modificano le strutture.'),
        ('DML', 'Data Manipulation Language', 'Istruzioni SQL che inseriscono o aggiornano i dati.'),
        ('PK / FK', 'Primary Key / Foreign Key', 'Chiave primaria / chiave esterna.'),
        ('DPIA', 'Data Protection Impact Assessment', 'Valutazione d’impatto sulla protezione dei dati (art. 35 GDPR).'),
        ('DPO', 'Data Protection Officer', 'Responsabile della protezione dei dati.'),
    ]
    tabella(D, proto['glossario'], gl)

    H2('Riferimenti')
    P('Nella tabella che segue sono elencati i documenti ed eventuali riferimenti normativi (leggi, '
      'decreti e iter procedurali/amministrativi), utili ad una migliore comprensione del contesto.')
    rif = [
        ('1', DATA, '–', 'Sorgenti Documentali/Database (TABELLE - CREAZIONE.zip, VISTE - CREAZIONE.zip, VISTE - AGGIORNAMENTI.zip, TRIGGER.zip, DML - INSERT.zip, DML - UPDATE.zip)', 'Script di creazione e popolamento consegnati dagli sviluppatori'),
        ('2', '24/11/2026', '–', 'Sorgenti Documentali/DDL Roma/COLLAUDO - DDL e DML (TABELLE - ALTER, INDICI PER QUERY PAYLOAD, Elenco variazioni da apportare alle tabelle.txt)', 'Modifiche alle tabelle esistenti, indici e variazioni annunciate'),
        ('3', '07/12/2026', '3.68', 'ANALISI_Integrazione-ANSC_v3.68.docx', 'Analisi tecnico-funzionale dell’integrazione SIPO-ANSC'),
        ('4', '–', '1.01', 'Naming_convention_X_DB_v1.01.docx', 'Standard di nomenclatura dei modelli dati'),
        ('5', '–', '1.53.0', 'Repository ANSC (github.com/italia/ansc): decodifiche, modello evento, mapping dei casi d’uso', 'Fonte delle decodifiche e del modello evento'),
        ('6', '19/10/2026', '1.0', 'Roma Capitale_Modello Dati_Area Elettorale_Modulo Apparentamenti_v1.0.docx', 'Documento di riferimento per la struttura'),
    ]
    tabella(D, proto['riferimenti'], rif)

    # ---------------- 2. Modello di dati
    H1('Modello di dati')
    PT('Il modello dati identifica le entità principali che rappresentano il dominio di interesse, '
       'le relazioni che governano le connessioni tra entità e gli elementi che identificano '
       'univocamente i concetti. I concetti sono classificati in dizionario dati, concetti primari, '
       'configurazione e derivati.')
    PT('Tutte le tabelle stanno nello schema MATR_USR. Gli unici oggetti di ANAG_USR toccati sono '
       'le tabelle COMUNE, PROVINCIA e CONF_STATO_ESTERO, a cui si aggiunge la colonna ID_ANPR.')
    PT('Fra le tabelle nuove e quelle di SIPO le chiavi esterne dichiarate sono poche: molti legami '
       'sono riferimenti per valore, cioè colonne che contengono la chiave di un’altra tabella senza '
       'un vincolo che la garantisca. Negli schemi e nelle tabelle delle colonne i due casi sono '
       'distinti: «Is FK» vale Yes solo per le chiavi esterne dichiarate negli script.')
    H2('Schemi del modello dati')
    PT('Nell’ambito di un modello logico/fisico, uno schema rappresenta una vista logica di un '
       'sottoinsieme di entità che definiscono il dominio di riferimento. Gli schemi sono '
       'disponibili anche in formato PowerPoint, modificabile.')
    for cod, titolo, sotto, *_ in SCHEMI:
        H3('Schema ' + cod + '-' + titolo)
        PT(sotto + '.')
        figura(os.path.join(IMG, 'schema_%s.pptx.png' % cod), 'Schema ' + cod + '-' + titolo)

    # ---------------- Dizionario dati
    H2('Dizionario Dati')
    P('Le tabelle che seguono riportano i domini dei valori usati nel modello: quelli imposti dai '
      'vincoli CHECK degli script, quelli che risultano dal popolamento iniziale e il catalogo delle '
      'decodifiche ANSC replicate in SIPO. Dove il significato di un valore non è documentato è '
      'indicato ' + DV + '.')
    intest_diz = ['N.', 'codice', 'descrizione', 'attivo', 'ordine', 'Significato / note',
                  'Requisiti del valore']
    for nome, (colonna, fonte, valori) in DIZ_VALORI.items():
        H3('Dizionario “' + nome + '”')
        P('Colonna ' + colonna + '.')
        tabella(D, proto['dizionario'],
                [(str(i), c, ds, 'Sì', str(i), sig, fonte) for i, (c, ds, sig) in
                 enumerate(valori, 1)], intestazioni=[intest_diz])

    # dizionari dal popolamento
    pres_all = conteggio('DML_ALLEGATO_USECASE_V.2.sql', 'TY_PRESENZA')
    sig_all = {'O': 'Obbligatorio.', 'F': 'Facoltativo.',
               'C001': 'Condizionato: la condizione è in CD_LOGICA.',
               'C002': 'Condizionato: la condizione è in CD_LOGICA.'}
    H3('Dizionario “Presenza dei documenti”')
    P('Colonna ALLEGATI_USECASE.TY_PRESENZA. Valori presenti nel popolamento, con il numero di righe.')
    tabella(D, proto['dizionario'],
            [(str(i), c, c, 'Sì', str(i), sig_all.get(c, DV + ' significato non documentato.'),
              f'{n} righe nel popolamento') for i, (c, n) in enumerate(sorted(pres_all.items()), 1)],
            intestazioni=[intest_diz])
    pres_sog = conteggio('DML_SOGGETTO_USECASE_V.2.sql', 'TY_PRESENZA')
    sig_sog = {'O': 'Obbligatorio.', 'F': 'Facoltativo.', 'C': 'Condizionato.'}
    H3('Dizionario “Presenza dei soggetti”')
    P('Colonna SOGGETTI_USECASE.TY_PRESENZA. Valori presenti nel popolamento, con il numero di righe.')
    tabella(D, proto['dizionario'],
            [(str(i), c, c, 'Sì', str(i), sig_sog.get(c, DV + ' significato non documentato.'),
              f'{n} righe nel popolamento') for i, (c, n) in enumerate(sorted(pres_sog.items()), 1)],
            intestazioni=[intest_diz])
    com = conteggio('DML_COMUNICAZ_ANAGRAFICA_USECASE_V.1.sql', 'TY_COMUNICAZIONE_ANAGRAFICA')
    H3('Dizionario “Tipo di comunicazione anagrafica”')
    P('Colonna COMUNICAZ_ANAGRAFICA_USECASE.TY_COMUNICAZIONE_ANAGRAFICA (codifica 107 di Side). '
      'Il significato dei codici non è negli script.')
    tabella(D, proto['dizionario'],
            [(str(i), c, c, 'Sì', str(i), DV + ' significato.', f'{n} righe nel popolamento')
             for i, (c, n) in enumerate(sorted(com.items()), 1)], intestazioni=[intest_diz])
    obb = conteggio('DML_ANSC_CFG_CAMPO_V.4.sql', 'FLG_OBBLIGATORIO')
    sig_obb = {'S': 'Campo obbligatorio.', 'N': 'Campo facoltativo.'}
    H3('Dizionario “Obbligatorietà del campo”')
    P('Colonna ANSC_CFG_CAMPO.FLG_OBBLIGATORIO. Nessun vincolo CHECK: valori presenti nel popolamento.')
    tabella(D, proto['dizionario'],
            [(str(i), ('spazio non separabile' if c == '\xa0' else c), '', 'Sì', str(i),
              sig_obb.get(c, DV + ' significato.'), f'{n} righe nel popolamento')
             for i, (c, n) in enumerate(sorted(obb.items(), key=lambda x: -x[1]), 1)],
            intestazioni=[intest_diz])
    tl = righe_dml('DML_TIPO_LOGICHE_DI_SCELTA_V.1.sql')
    lg = Counter(r['ID_DOMINIO'] for r in righe_dml('DML_LOGICHE_DI_SCELTA_V.1.sql'))
    H3('Dizionario “Tipo di logica di scelta”')
    P('Tabella TIPO_LOGICHE_DI_SCELTA, dal popolamento.')
    tabella(D, proto['dizionario'],
            [(str(i), r['ID_DOMINIO'], r['DESCRIZIONE_DOMINIO'], 'Sì', str(i),
              f'{lg.get(r["ID_DOMINIO"], 0)} logiche in LOGICHE_DI_SCELTA', 'DML')
             for i, r in enumerate(tl, 1)], intestazioni=[intest_diz])

    dom = righe_dml('DML_DOMINIO_DECODIFICA_V.1.sql')
    val = Counter(str(r['ID_DOMINIO']) for r in righe_dml('DML_VALORE_DOMINIO_V.2.sql'))
    H3('Dizionario “Catalogo delle decodifiche ANSC”')
    P(f'Tabelle DOMINIO_DECODIFICA e VALORE_DOMINIO: {len(dom)} decodifiche e '
      f'{sum(val.values())} valori nel popolamento. La colonna «ordine» riporta il numero dei '
      'valori della decodifica.')
    tabella(D, proto['dizionario'],
            [(str(i), r['ID_DOMINIO'], r['NM_DOMINIO'], 'Sì', str(val.get(str(r['ID_DOMINIO']), 0)),
              f'ANSC_{r["ID_DOMINIO"]}', 'DML')
             for i, r in enumerate(sorted(dom, key=lambda r: int(r['ID_DOMINIO'])), 1)],
            intestazioni=[['N.', 'ID', 'nome', 'attivo', 'n. valori', 'Decodifica ANSC',
                           'Fonte']])

    # ---------------- Entità
    H2('Entità del modello dati')
    PT('La seguente tabella riporta l’elenco delle entità utilizzate nel modello con la relativa '
       'descrizione.')
    ent = []
    for cod, nomi in GRUPPI.items():
        for n in nomi:
            ent.append((n, DESCR_TAB.get(n, ''), TIPO_TAB.get(n, '')))
    tabella(D, proto['entita'], ent, testata=2)

    intest_col = ['Name', 'Datatype', 'Null Option', 'Comment', 'Is PK', 'Is FK']
    for cod, nomi in GRUPPI.items():
        for n in nomi:
            H3('Tabella “' + n + '”')
            P(DESCR_TAB.get(n, ''))
            if n in T:
                t = T[n]
                fk = {c for f in t['fk'] for c in f['col']}
                righe = []
                for cn in t['ordine']:
                    c = t['col'][cn]
                    righe.append((cn, c['tipo'], 'NOT NULL' if c['nn'] or cn in t['pk'] else 'NULL',
                                  descrizione_colonna(n, cn, c),
                                  'Yes' if cn in t['pk'] else 'No', 'Yes' if cn in fk else 'No'))
            else:
                righe = [(cn, DV, DV, COLONNE.get(n, {}).get(cn, TECNICHE.get(cn, '')), DV, 'No')
                         for cn in SENZA_DDL[n]]
            tabella(D, proto['colonne'], righe)
            vinc = []
            if n in T:
                t = T[n]
                if t['pk']:
                    vinc.append('Chiave primaria ' + (t['pk_nome'] or '') + ' su ' + ', '.join(t['pk']) + '.')
                for f in t['fk']:
                    vinc.append('Chiave esterna ' + (f['nome'] or '') + ': ' + ', '.join(f['col']) +
                                ' → ' + f['rif'] + (' (' + ', '.join(f['rcol']) + ')' if f.get('rcol') else '') + '.')
                for u in t['uk']:
                    vinc.append('Unicità ' + u['nome'] + ' su ' + ', '.join(u['col']) + '.')
                for c in t['ck']:
                    vinc.append('Vincolo ' + c['nome'] + ': ' + c['testo'] + '.')
                for i in t['ix']:
                    vinc.append(('Indice unico ' if i['unico'] else 'Indice ') + i['nome'] + ' su ' + i['col'] + '.')
            ril = [a[1] for a in m['anomalie'] if a[0] == n] + RILIEVI.get(n, [])
            if vinc:
                P('Vincoli e indici:')
                for v in vinc:
                    V(v)
            if ril:
                P('Rilievi sugli script ' + DV + ':')
                for r in ril:
                    V(r)

    # colonne aggiunte a tabelle esistenti
    H3('Colonne aggiunte a tabelle esistenti')
    P('Gli ALTER aggiungono una colonna a quattro tabelle esistenti, una di MATR_USR e tre di '
      'ANAG_USR. Le tabelle ANAG_USR sono lette da MATR_USR attraverso viste omonime, aggiornate '
      'per esporre la nuova colonna.')
    righe = []
    for n in ('ATTO', 'COMUNE', 'PROVINCIA', 'CONF_STATO_ESTERO'):
        t = T[n]
        for cn, c in t['col'].items():
            sch = 'MATR_USR' if n == 'ATTO' else 'ANAG_USR'
            righe.append((sch + '.' + n + '.' + cn, c['tipo'], 'NULL',
                          descrizione_colonna(n, cn, c), 'No', 'No'))
    tabella(D, proto['colonne'], righe)
    upd = m['update']
    P('Le nuove colonne ID_ANPR sono popolate dagli script di aggiornamento: '
      + '; '.join(f'{v[0]} {v[1]} istruzioni' for k, v in sorted(upd.items())
                  if v[2] == 'ID_ANPR') + '.')

    # ---------------- Viste e trigger
    H2('Viste e trigger')
    P(f'Gli script creano {len(nuove_v)} viste nuove e ne modificano {len(mod_v)} esistenti. '
      'Le viste modificate sono riportate con l’annotazione che gli sviluppatori hanno lasciato '
      'nello script; dove l’annotazione manca, la vista è indicata come modificata senza dettaglio.')
    for v in nuove_v:
        x = m['viste'][v]
        H3('Vista “' + v + '”')
        P((x['commento'] or DV + ' descrizione.') + ' Annotazione: ' + '; '.join(x['log']) + '.')
        P('Colonne: ' + ', '.join(x['col']) + '.')
    H3('Viste modificate')
    tabella(D, proto['entita'],
            [(v, '; '.join(m['viste'][v]['log']) if m['viste'][v]['log'] else
              'Modificata, senza annotazione nello script.', ', '.join(m['viste'][v]['file']))
             for v in mod_v], testata=2,
            intestazioni=[['Viste', 'Viste', 'Viste'], ['Name', 'Modifica', 'Script']])
    for tr in m['trigger']:
        H3('Trigger “' + tr['nome'] + '”')
        P(f'{tr["evento"]} sulla tabella {tr["tabella"]}: {tr["corpo"]}')
        V(RILIEVI_ALTRI[0][1])

    # ---------------- Popolamento
    H2('Popolamento iniziale')
    P('Gli script di popolamento caricano la configurazione e i dizionari. La tabella riporta le '
      'righe inserite per tabella e gli aggiornamenti su tabelle esistenti.')
    pop = [(v[0], f'{v[1]} righe inserite', k) for k, v in sorted(m['dml'].items())]
    pop += [(('ANAG_USR.' if v[3] == 'ANAG_USR' else '') + v[0],
             f'{v[1]} aggiornamenti della colonna {v[2]}', k) for k, v in sorted(upd.items())]
    tabella(D, proto['entita'], pop, testata=2,
            intestazioni=[['Popolamento', 'Popolamento', 'Popolamento'],
                          ['Tabella', 'Contenuto', 'Script']])

    # ---------------- Rilievi
    H2('Rilievi sugli script')
    P('Riepilogo delle incongruenze trovate negli script, da sottoporre agli sviluppatori. I '
      'rilievi per tabella sono ripetuti nei paragrafi delle singole tabelle.')
    ril = []
    for cod, nomi in GRUPPI.items():
        for n in nomi:
            for r in [a[1] for a in m['anomalie'] if a[0] == n] + RILIEVI.get(n, []):
                ril.append((n, r.replace(' ' + DV, ''), 'Da verificare'))
    for ogg, r in RILIEVI_ALTRI:
        ril.append((ogg, r.replace(' ' + DV, ''), 'Da verificare'))
    tabella(D, proto['entita'], ril, testata=2,
            intestazioni=[['Rilievi', 'Rilievi', 'Rilievi'], ['Oggetto', 'Rilievo', 'Stato']])
    H3('Variazioni annunciate dagli sviluppatori')
    P('Il file «Elenco variazioni da apportare alle tabelle.txt» annuncia modifiche non ancora '
      'presenti negli script:')
    for s in ('COD_UC_ANSC, ID_USECASE e CD_USECASE rappresentano lo stesso dato: i nomi vanno uniformati.',
              'ALLEGATI_USECASE: ID_VERSIONE, DS_ALLEGATO e CD_LOGICA non servono più.',
              'SOGGETTI_USECASE: ID_VERSIONE non serve più.',
              'ANSC_CFG_VERSIONE: potrebbe non servire più; ID_VERSIONE_ANSC resta come chiave.',
              'ANSC_FORZATURA_VALIDAZIONE: ID_EVENTO diventa ID_ATTO_SIPO.',
              'ANSC_LOG_AUDIT: ID_STATO_ATTO diventa ID_ATTO_SIPO.'):
        V(s)

    # ---------------- DPIA
    H1('Protezione dei dati personali – elementi a supporto della DPIA')
    P('La sezione fornisce supporto operativo al DPO per la redazione della DPIA. Le parti tra '
      'parentesi quadre sono da decidere con il DPO.')
    H2('Finalità e base giuridica')
    P('Le tabelle servono a formare gli atti di stato civile nell’Archivio Nazionale dello Stato '
      'Civile a partire da SIPO: preparare il modello evento, validarlo, raccogliere le firme, '
      'conservare lo stato dell’atto in ANSC e trattare le notifiche che ANSC invia al Comune.')
    P('Il trattamento è necessario per adempiere un obbligo di legge e per eseguire un compito di '
      'interesse pubblico (art. 6, par. 1, lett. c ed e, GDPR) nella tenuta dei registri dello stato '
      'civile (D.P.R. 396/2000; art. 10 del D.L. 78/2015, che istituisce l’ANSC; D.M. 18/10/2022) '
      '[riferimenti da confermare con il DPO].')
    H2('Interessati e dati trattati')
    P('Il modello tratta i dati degli interessati degli atti di stato civile e degli operatori che '
      'li formano.')
    tabella(D, proto['dpia'], [
        ('Intestatari degli atti (nati, defunti, sposi, uniti civilmente, cittadini)',
         'Identificativi ANSC e ANPR, nome, cognome, data di nascita, sesso, codice fiscale; dati dell’evento',
         'ANSC_SOGGETTO_IDENTIFICATIVI; SOGGETTI_EVENTO; ANSC_PAYLOAD.TXT_PAYLOAD; ANSC_LOG_AUDIT.RICHIESTA e RISPOSTA; estensioni *_EXTEND2',
         'Atto di SIPO; consultazione di ANSC (R005)'),
        ('Genitori, coniugi, dichiaranti, testimoni, tutori, richiedenti',
         'Identificativi, dati anagrafici, ruolo nell’atto, firma',
         'ANSC_SOGGETTO_IDENTIFICATIVI; FIRMATARI (anche DS_EMAIL_NOTIFICA_FIRMA); ATTO_NASCITA_EXTEND2.ID_SOGGETTO_CONIUGE; ATTO_CITTADINANZA_EXTEND2.ID_SOGGETTO_TUTORE; ATTO_DIVORZIO_EXTEND2.COGNOME_RICHIEDENTE',
         'Atto di SIPO; dichiarazioni all’ufficiale'),
        ('Ufficiali dello stato civile e operatori',
         'Identificativo utente, azioni svolte, data e ora',
         'ANSC_LOG_AUDIT.OPERATORE; ANSC_NOTIFICA.ID_UFFICIALE e UTENTE_ESITO; campi tecnici UTENTE_*, CD_OPE_*; DATI_ATTO_ESTERNO.CD_OPERATORE_ALLINEAMENTO',
         'Autenticazione a SIPO'),
        ('Interessati dei documenti allegati',
         'Contenuto dei file (certificati, provvedimenti, verbali)',
         'ALLEGATO.OJ_ALLEGATO',
         'Documenti consegnati all’ufficiale'),
    ])
    P('Possono contenere dati personali anche i campi di testo:')
    for s in ('testo dell’atto (ATTO_TESTO_FORMULATO, ANSC_NOTIFICA.TXT_COMPOSIZIONE, riassunti delle estensioni);',
              'modello evento e traccia delle chiamate in JSON (ANSC_PAYLOAD, ANSC_LOG_AUDIT, ANSC_FORZATURA_VALIDAZIONE.TX_ANOMALIE);',
              'note e messaggi di errore (TX_NOTE, ULTIMO_ERRORE, TXT_MOTIVO_RIFIUTO).'):
        V(s)
    H2('Categorie particolari di dati')
    P('Il modello tratta dati che rientrano nelle categorie particolari o che richiedono particolare '
      'cautela:')
    for s in ('dati relativi alla salute: la nascita di un nato morto o deceduto, i certificati medici fra i documenti allegati;',
              'dati di minori: tutti gli atti di nascita, i riconoscimenti, le adozioni;',
              'dati sulla filiazione e sull’adozione;',
              'dati che possono rivelare convinzioni religiose: il rito del matrimonio (ATTO_MATRIMONIO_EXTEND2.RITO_RICONOSCIUTO_ANSC);',
              'atti secretati (ANSC_STATO_ATTO.FLG_SECRETATO).'):
        V(s)
    P('Il trattamento si fonda sull’art. 9, par. 2, lett. g), GDPR e sull’art. 2-sexies del Codice '
      'privacy, che comprende la tenuta degli atti e dei registri dello stato civile '
      '[da confermare con il DPO].')
    H2('Misure di minimizzazione e di sicurezza nel modello dati')
    V('Minimizzazione:')
    V('il codice OTP con cui l’ufficiale accede ad ANSC e firma non è memorizzato nel database;', 1)
    V('i codici ANPR del soggetto stanno in ANAG_USR e sono ripetuti in ANSC_SOGGETTO_IDENTIFICATIVI insieme ai dati anagrafici [valutare con il DPO se la ripetizione sia necessaria];', 1)
    V('il modello evento è conservato una volta per atto (ANSC_PAYLOAD), oltre che nella traccia delle chiamate.', 1)
    V('Tracciabilità: ogni chiamata verso ANSC è registrata con operatore, fase, esito e durata (ANSC_LOG_AUDIT); le forzature sono registrate con le anomalie superate.')
    V('Integrità: ALLEGATO conserva l’impronta del file (CD_HASH); la richiesta e la risposta di ANSC sono vincolate a JSON valido.')
    V('Atti secretati: il contrassegno FLG_SECRETATO deve limitare la consultazione [misure applicative da definire].')
    V('Misure da garantire a livello infrastrutturale [da confermare]:')
    for s in ('cifratura dei dati a riposo, in particolare dei documenti in ALLEGATO.OJ_ALLEGATO e dei JSON;',
              'cifratura delle comunicazioni con ANSC e ANPR;',
              'utenze del database con privilegi minimi;',
              'divieto di usare dati di produzione non anonimizzati negli ambienti di sviluppo e collaudo.'):
        V(s, 1)
    H2('Conservazione')
    P('I tempi non sono ancora definiti e vanno stabiliti con il DPO e con il responsabile della '
      'conservazione. Criteri proposti:')
    V('Stato dell’atto, numero comunale, identificativi dei soggetti, firmatari: conservazione illimitata, come gli atti di stato civile cui si riferiscono [da confermare].')
    V('Modello evento conservato (ANSC_PAYLOAD): per la durata dell’atto, perché documenta che cosa è stato depositato [da confermare].')
    V('Traccia delle chiamate (ANSC_LOG_AUDIT) e forzature: periodo limitato, dopo il quale richiesta e risposta si cancellano o si riducono [durata da definire].')
    V('Documenti allegati: fino alla formazione dell’atto in ANSC, che li conserva, o oltre [da definire].')
    V('Notifiche: fino alla chiusura del provvedimento più un periodo [da definire].')
    P('Il modello non prevede oggi una procedura di cancellazione o riduzione dei dati della traccia.')
    H2('Comunicazioni dei dati')
    P('I dati sono scambiati con:')
    for s in ('ANSC (Ministero dell’Interno, servizi gestiti da Sogei): deposito, firma e consultazione degli atti, notifiche;',
              'ANPR: identificativi dei soggetti e codici di comuni, province e stati esteri;',
              'gli altri sistemi di SIPO che leggono gli atti.'):
        V(s)
    P('Non sono previsti trasferimenti fuori dall’Unione Europea. [Ruolo del fornitore come '
      'responsabile del trattamento da confermare.]')
    H2('Elementi per la valutazione del DPO')
    V('Necessità della DPIA: trattamento su larga scala di dati di minori e di categorie particolari, da parte di un ente pubblico [valutare con il DPO i criteri del WP248 e dell’elenco del Garante].')
    V('Rischi principali:')
    for s in ('accesso non autorizzato ai dati degli atti, in particolare a quelli secretati;',
              'dati personali conservati oltre il necessario nella traccia delle chiamate e nei JSON;',
              'duplicazione dei dati anagrafici fra ANAG_USR, MATR_USR e le tabelle nuove;',
              'uso di dati reali negli ambienti non di produzione;',
              'disallineamento fra lo stato dell’atto in SIPO e in ANSC.'):
        V(s, 1)
    V('Punti aperti:')
    for s in ('tempi di conservazione;', 'procedura di cancellazione o riduzione della traccia;',
              'riferimenti normativi della base giuridica;', 'misure infrastrutturali;',
              'misure applicative per gli atti secretati.'):
        V(s, 1)

    # ---------------- Modifiche in corso d'opera
    H1('Modifiche in Corso d’opera')
    D.par(proto['stile_mod'], 'Il capitolo descrive eventuali modifiche concordate in corso '
          'd’opera intervenute durante la fase realizzativa dell’attività.')
    D.metti(copy.deepcopy(proto['modifiche']))

    d.save(USCITA)
    print('scritto', USCITA, 'figure', D.fig)


if __name__ == '__main__':
    main()
