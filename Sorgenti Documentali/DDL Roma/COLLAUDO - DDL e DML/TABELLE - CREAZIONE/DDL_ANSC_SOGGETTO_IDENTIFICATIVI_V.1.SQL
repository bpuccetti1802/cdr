CREATE TABLE ANSC_SOGGETTO_IDENTIFICATIVI
   (
      ID_SOGGETTO_IDENTIFICATIVI NUMBER GENERATED ALWAYS AS IDENTITY MINVALUE 1
      MAXVALUE 9999999999999999999999999999 INCREMENT BY 1 START WITH 1 CACHE 20
      NOORDER NOCYCLE NOT    NULL ENABLE                       ,
      ID_ATTO_SIPO           NUMBER NOT NULL ENABLE            ,
      ID_SOGGETTO_SIPO       NUMBER                            ,
      ID_ANSC_SOGGETTO       VARCHAR2(50 CHAR)                 ,
      ID_SCHEDA_ANPR         VARCHAR2(50 CHAR)                 ,
      ID_UNICO_NAZIONALE     VARCHAR2(50 CHAR)                 ,
      NOME                   VARCHAR2(250)                     ,
      COGNOME                VARCHAR2(250)                     ,
      DATA_NASCITA           DATE                              ,
	  SESSO                  CHAR(1       CHAR)                ,
	  CODICE_FISCALE	     VARCHAR2(16)                      ,
      CD_SOGGETTO            VARCHAR2(50  CHAR) NOT NULL ENABLE,
      TY_SOGGETTO            VARCHAR2(250 CHAR) NOT NULL ENABLE,
      NM_SOGGETTO            VARCHAR2(250 CHAR) NOT NULL ENABLE,
      TY_PRESENZA            VARCHAR2(20  CHAR) NOT NULL ENABLE,
      FG_DICHIARANTE         CHAR(1       CHAR)                ,
      FG_COMPARENTE          CHAR(1       CHAR)                ,
      FG_FIRMATARIO          CHAR(1       CHAR)                ,
      NR_ORDINAMENTO         NUMBER(5, 0)                      ,
      COD_ESITO_RICERCA_ANSC VARCHAR2(20 CHAR)                 ,
      COD_ESITO_ANSC         VARCHAR2(20 CHAR)                 ,
      TS_RICERCA             TIMESTAMP (6) NOT NULL ENABLE     ,
      UTENTE_RICERCA         VARCHAR2(40 CHAR)                 ,
      ID_AUDIT               NUMBER                            ,
      TS_INS                 TIMESTAMP (6)                     ,
      TS_UPD                 TIMESTAMP (6)                     ,
      UTENTE_INS             VARCHAR2(40 CHAR)                 ,
      UTENTE_UPD             VARCHAR2(40 CHAR)                 ,
      CONSTRAINT CK_ANSC_SOGG_IDENTIF_RIC CHECK (COD_ESITO_RICERCA_ANSC IN
      ('TROVATO', 'SCELTO', 'NON_TROVATO')) ENABLE,
      CONSTRAINT PK_ANSC_SOGG_IDENTIF PRIMARY KEY ( ID_SOGGETTO_IDENTIFICATIVI )
   )
;

CREATE INDEX IX_ANSC_SOGG_IDENTIF_ANSC
ON ANSC_SOGGETTO_IDENTIFICATIVI
   (
      ID_ANSC_SOGGETTO
   )
;

COMMENT ON TABLE ANSC_SOGGETTO_IDENTIFICATIVI IS 'Identificativo ANSC del soggetto di SIPO, da R005. I codici ANPR stanno su ANAG_USR.SOGGETTO.';