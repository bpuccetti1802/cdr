CREATE TABLE ANSC_NOTIFICA
   (
      ID_NOTIFICA          NUMBER GENERATED ALWAYS AS IDENTITY    ,
      ID_NOTIFICA_ANSC     VARCHAR2(50 CHAR) NOT NULL             ,
      ID_ANSC              VARCHAR2(50 CHAR)                      ,
      ID_ATTO_SIPO         NUMBER                                 ,
      COD_GENERE           VARCHAR2(20 CHAR) NOT NULL             ,
      COD_STATO            VARCHAR2(20 CHAR) NOT NULL             ,
      COD_CANALE           VARCHAR2(20 CHAR)                      ,
      FLG_EVENTO_CARTACEO  CHAR(1) DEFAULT 'N' NOT NULL           ,
      ID_COMUNE_FORMAZIONE VARCHAR2(20   CHAR)                    ,
      ID_COMUNE_COMPETENTE VARCHAR2(20   CHAR)                    ,
      ID_USECASE           VARCHAR2(20   CHAR)                    ,
      DESC_INTESTATARIO    VARCHAR2(200  CHAR)                    ,
      TXT_COMPOSIZIONE     VARCHAR2(4000 CHAR)                    ,
      COD_MUNICIPIO        VARCHAR2(10   CHAR)                    ,
      ID_UFFICIALE         VARCHAR2(40   CHAR)                    ,
      TS_NOTIFICA          TIMESTAMP                              ,
      TS_ESITO             TIMESTAMP                              ,
      UTENTE_ESITO         VARCHAR2(40  CHAR)                     ,
      TXT_MOTIVO_RIFIUTO   VARCHAR2(400 CHAR)                     ,
      TS_SOLLECITO         TIMESTAMP                              ,
      COD_STATO_SOLLECITO  VARCHAR2(20 CHAR)                      ,
      TS_INS               TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL,
      TS_UPD               TIMESTAMP DEFAULT SYSTIMESTAMP NOT NULL,
      UTENTE_INS           VARCHAR2(40 CHAR)                      ,
      UTENTE_UPD           VARCHAR2(40 CHAR)                      ,
      CONSTRAINT PK_ANSC_NOTIFICA PRIMARY KEY (ID_NOTIFICA)       ,
      CONSTRAINT UK_ANSC_NOTIFICA UNIQUE (ID_NOTIFICA_ANSC)       ,
      CONSTRAINT CK_ANSC_NOTIFICA_FLG_CARTACEO CHECK (FLG_EVENTO_CARTACEO IN
      ('S','N'))
   )
;

CREATE INDEX IX_ANSC_NOTIFICA_WORKLIST
ON ANSC_NOTIFICA
   (
      COD_STATO    ,
      COD_MUNICIPIO,
      TS_NOTIFICA
   )
;

CREATE INDEX IX_ANSC_NOTIFICA_ATTO
ON ANSC_NOTIFICA
   (
      ID_ATTO_SIPO
   )
;

COMMENT ON TABLE ANSC_NOTIFICA IS 'Notifiche ricevute da ANSC: richieste di provvedimento all''USC, non avvisi.';
COMMENT ON COLUMN ANSC_NOTIFICA.ID_ATTO_SIPO IS 'Atto SIPO cui la notifica e'' ricondotta; nullo se riguarda un atto di altro comune.';
COMMENT ON COLUMN ANSC_NOTIFICA.TXT_MOTIVO_RIFIUTO IS 'Dato locale: il contratto ANSC non prevede la motivazione del rifiuto.';