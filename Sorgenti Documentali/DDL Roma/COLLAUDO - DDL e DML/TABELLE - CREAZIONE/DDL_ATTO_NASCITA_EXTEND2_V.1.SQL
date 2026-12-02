-- ATTO_NASCITA_EXTEND2 definition
CREATE TABLE ATTO_NASCITA_EXTEND2
   (
      ID_ATTO                       NUMBER NOT NULL ENABLE,
      DATA_PRERICO_MADRE            DATE                  ,
      DATA_PRERICO_PADRE            DATE                  ,
      ID_DATI_PRODOTTI              VARCHAR2(10)          ,
      ENTE_AUTORIZZ                 VARCHAR2(255)         ,
      MADRE_ID_STATO_NASCITA        NUMBER                ,
      PADRE_ID_STATO_NASCITA        NUMBER                ,
      NUM_PROTOCOLLO_DAOSPEDALE     VARCHAR2(50)          ,
      ID_SOGGETTO_CONIUGE           NUMBER                ,
      CONIUGE_DATA_ATTO_NASCITA     DATE                  ,
      NUMERO_DECRETO                VARCHAR2(40)          ,
      ID_CONSOLATO_RICHIEDENTE      NUMBER                ,
      ID_STATO_AUTORITA_RICHIEDENTE NUMBER                ,
      DESCR_AUTORITA_RICHIEDENTE    VARCHAR2(200)         ,
      CONIUGE_TIPO_ATTO_NASCITA     NUMBER                ,
      ID_TIPO_RICHIEDENTE           VARCHAR2(10)          ,
      DATA_ATTO_NASCITA             DATE                  ,
      ENTE_PROVVEDIMENTO            VARCHAR2(100)         ,
      DATA_CONSENSO                 DATE                  ,
      ID_PROV_ENTE_CONSENSO         NUMBER(38, 0)         ,
      ID_COMUNE_ENTE_CONSENSO       NUMBER(38, 0)         ,
      RIASSUNTO_TRASCRIZIONE        VARCHAR2(4000)        ,
      DATA_CERTIFICAZIONE_CONSOLATO DATE                  ,
      ESTREMI_CERTIF_CONSOLATO      VARCHAR2(100)         ,
      ENTE_CONSENSO                 VARCHAR2(100)         ,
      CONSTRAINT PK_ATTO_NASCITA_EXTEND2 PRIMARY KEY (ID_ATTO)
   )
;
COMMENT ON TABLE ATTO_NASCITA_EXTEND2 IS
'Tabella dei dati nuovi specifici del registro Nascite per integrazione ANSC (relazione 1:1 con ATTO)'
;
COMMENT ON TABLE ATTO_NASCITA_EXTEND2 IS
'Tabella dei dati nuovi specifici del registro Nascite per integrazione ANSC (relazione 1:1 con ATTO)'
;
COMMENT ON COLUMN ATTO_NASCITA_EXTEND2.ID_ATTO IS
'Identificativo univoco dell''atto (PK/FK verso  ATTO)';
COMMENT ON COLUMN ATTO_NASCITA_EXTEND2.DATA_PRERICO_MADRE IS
'Data riconoscimento prenatale madre';
COMMENT ON COLUMN ATTO_NASCITA_EXTEND2.DATA_PRERICO_PADRE IS
'Data riconoscimento prenatale padre';
COMMENT ON COLUMN ATTO_NASCITA_EXTEND2.ID_DATI_PRODOTTI IS
'Identificativo dati prodotti';
COMMENT ON COLUMN ATTO_NASCITA_EXTEND2.ENTE_AUTORIZZ IS 'Ente di autorizzazione'
;
COMMENT ON COLUMN ATTO_NASCITA_EXTEND2.MADRE_ID_STATO_NASCITA IS
'Codice dello Stato estero';
COMMENT ON COLUMN ATTO_NASCITA_EXTEND2.CONIUGE_TIPO_ATTO_NASCITA IS
'codice ANSC_127';
COMMENT ON COLUMN ATTO_NASCITA_EXTEND2.ID_TIPO_RICHIEDENTE IS
'Contiene il codice ANSC_64 da 1 a 4 (1 Padre, 2 Madre, 3 Soggetto, 4 Altro)';