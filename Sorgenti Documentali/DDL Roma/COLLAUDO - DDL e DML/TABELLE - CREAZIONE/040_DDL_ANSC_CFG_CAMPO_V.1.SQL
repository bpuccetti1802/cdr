CREATE TABLE ANSC_CFG_CAMPO
   (
      ID_CAMPO              NUMBER                                            ,
      COD_UC_ANSC           VARCHAR2(20   CHAR) NOT NULL ENABLE               ,
      OGGETTO_ANSC          VARCHAR2(1000 CHAR) NOT NULL ENABLE               ,
      CAMPO_ANSC            VARCHAR2(1000 CHAR)                               ,
      ALIAS_CAMPO_SIPO      VARCHAR2(200)                                     ,
      FLG_OBBLIGATORIO      CHAR(1 CHAR) NOT NULL ENABLE                      ,
      ID_DECODIFICA_ANSC    NUMBER                                            ,
      OBBLIGATORIETA_EVENTO VARCHAR2(30 CHAR)                                 ,
      ORDINAMENTO           NUMBER NOT NULL ENABLE                            ,
      OPERATIVO             CHAR(1)                                           ,
      VALORE_DEFAULT        VARCHAR2(200)                                     ,
      TS_INS                TIMESTAMP (6) DEFAULT SYSTIMESTAMP NOT NULL ENABLE,
      TS_UPD                TIMESTAMP (6) DEFAULT SYSTIMESTAMP NOT NULL ENABLE,
      UTENTE_INS            VARCHAR2(40 CHAR)                                 ,
      UTENTE_UPD            VARCHAR2(40 CHAR)                                 ,
      CONSTRAINT PK_ANSC_CFG_CAMPO PRIMARY KEY ( ID_CAMPO )); 

COMMENT ON COLUMN  ANSC_CFG_CAMPO.OGGETTO_ANSC IS 'Binding Object del mapping ufficiale: lo oggetto del modello evento che contiene il campo.';
COMMENT ON COLUMN  ANSC_CFG_CAMPO.ALIAS_CAMPO_SIPO IS 'Nome con cui il dato e noto in SIPO: compilato a mano da chi configura.';
COMMENT ON COLUMN  ANSC_CFG_CAMPO.ID_DECODIFICA_ANSC IS 'Dizionario ANSC del campo codificato: per valore, senza chiave esterna.';
COMMENT ON COLUMN  ANSC_CFG_CAMPO.OPERATIVO IS '0/1: se il campo va inviato ad ANSC.';