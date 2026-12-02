CREATE TABLE ANSC_PAYLOAD
   (
      ID_ATTO_SIPO   NUMBER                                 ,
      TXT_PAYLOAD    CLOB                                   ,
      TS_GENERAZIONE TIMESTAMP                              ,
      TS_VALIDAZIONE TIMESTAMP                              ,
      TS_INS         TIMESTAMP                              ,
      TS_UPD         TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL,
      UTENTE_INS     VARCHAR2(40 CHAR)                      ,
      UTENTE_UPD     VARCHAR2(40 CHAR)                      ,
      CONSTRAINT PK_ANSC_PAYLOAD PRIMARY KEY (ID_ATTO_SIPO)
   )
;