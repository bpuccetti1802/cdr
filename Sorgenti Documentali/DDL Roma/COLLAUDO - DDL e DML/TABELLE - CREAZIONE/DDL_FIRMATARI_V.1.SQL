CREATE TABLE FIRMATARI (
  ID_ATTO_SIPO             NUMBER             NOT NULL,
  ID_SOGGETTO_IDENTIFICATIVI  NUMBER             NOT NULL,
  TY_SOGGETTO              VARCHAR2(100 CHAR)  NOT NULL,
  TY_FIRMA                 VARCHAR2(30 CHAR),
  CD_STATO_FIRMA           VARCHAR2(30 CHAR),
  DS_EMAIL_NOTIFICA_FIRMA  VARCHAR2(100 CHAR),
  ID_PRESA_VISIONE         NUMBER(10),
  CD_OPE_INS_DT            VARCHAR2(40 CHAR)  NOT NULL,
  TS_INS_DT                TIMESTAMP          NOT NULL,
  CD_OPE_ULT_AGG_DT        VARCHAR2(40 CHAR),
  TS_ULT_AGG_DT            TIMESTAMP,
  DS_NOTE_DT               VARCHAR2(50 CHAR),
  CONSTRAINT FIRMATARI_PK PRIMARY KEY (ID_SOGGETTO_IDENTIFICATIVI)
);

COMMENT ON TABLE firmatari IS 'Firmatari di un atto di stato civile e stato della relativa firma. Struttura ereditata dal sistema Side; atto e soggetto sono riferimenti per valore a SIPO, perche nessuna chiave esterna attraversa gli schemi.';
COMMENT ON COLUMN firmatari.id_atto_sipo IS 'Atto di SIPO a cui la firma appartiene (in Side id_evento, verso la tabella evento)';
COMMENT ON COLUMN firmatari.ID_SOGGETTO_IDENTIFICATIVI IS 'Referenzia la tabella ANSC_SOGGETTO_IDENTIFICATIVI';
COMMENT ON COLUMN firmatari.ty_soggetto IS 'Tipo di soggetto (intestatario, dichiarante...)';
COMMENT ON COLUMN firmatari.ty_firma IS 'Codice SIDE per identificare il tipo di firma scelta per il firmatario (dominio 18 di tipo_dominio e valori_dominio) dovrebbe assumere i valori R006 / R012';
COMMENT ON COLUMN firmatari.cd_stato_firma IS 'Codice SIDE per identificare lo stato della firma (dominio 19 di tipo_dominio e valori_dominio)';
COMMENT ON COLUMN firmatari.ds_email_notifica_firma IS 'Email per inviare la notifica di firma digitale';
COMMENT ON COLUMN firmatari.id_presa_visione IS 'Identificativo univoco della presa visione del firmatario tramite notifica via email del link all''esecuzione della firma digitale sull''atto di stato civile';
COMMENT ON COLUMN firmatari.cd_ope_ins_dt IS 'Utente che ha inserito la riga';
COMMENT ON COLUMN firmatari.ts_ins_dt IS 'Timestamp inserimento';
COMMENT ON COLUMN firmatari.cd_ope_ult_agg_dt IS 'Utente che per ultimo ha aggiornato la riga';
COMMENT ON COLUMN firmatari.ts_ult_agg_dt IS 'Timestamp ultimo aggiornamento';
COMMENT ON COLUMN firmatari.ds_note_dt IS 'Descrizione contesto ultimo aggiornamento';

CREATE INDEX IX_FIRMATARI_ATTO ON firmatari (ID_ATTO_SIPO);
