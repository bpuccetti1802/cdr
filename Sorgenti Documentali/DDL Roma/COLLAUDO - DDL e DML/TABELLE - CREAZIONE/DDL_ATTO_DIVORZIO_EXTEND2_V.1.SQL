CREATE TABLE ATTO_DIVORZIO_EXTEND2
   (
      ID_ATTO                 NUMBER NOT NULL                  ,
      ESTREMI_DOC_ATTO_ESTERO VARCHAR2(300)                    ,
	  ESTREMI_DOC_DA_TRASCRIVERE VARCHAR2(300) NULL            ,
      DATA_DEPOSITO_PROVV     DATE                             ,
      RICEZIONE_ATTO          CHAR(1)                          ,
	  DATA_RICEZIONE_ATTO DATE NULL                            ,
	  COGNOME_RICHIEDENTE VARCHAR2(100) NULL                   ,
	  ID_STATO_NAS_RICHIEDENTE NUMBER NULL                     ,
	  ID_NAZIONALITA_RICHIEDENTE NUMBER NULL                   ,
      TESTO_TRASCRIZIONE      VARCHAR2(4000)                   ,
      FORO_AVVOCATO_CONIUGE1  VARCHAR2(200)                    ,
      CONSTRAINT PK_ATTO_DIVORZIO_EXTEND2 PRIMARY KEY (ID_ATTO),
      CONSTRAINT FK_ATTO_DIVORZIO_EXT2_ATTO FOREIGN KEY (ID_ATTO) REFERENCES
      ATTO (ID_ATTO)
   )
;

COMMENT ON TABLE ATTO_DIVORZIO_EXTEND2 IS 'Tabella dei dati nuovi specifici del registro Divorzi per integrazione ANSC (relazione 1:1 con ATTO)';
COMMENT ON COLUMN ATTO_DIVORZIO_EXTEND2.ID_ATTO IS 'Identificativo univoco dell''atto (PK/FK verso ATTO)';
COMMENT ON COLUMN ATTO_DIVORZIO_EXTEND2.ESTREMI_DOC_ATTO_ESTERO IS 'Estremi documento atto estero';
COMMENT ON COLUMN ATTO_DIVORZIO_EXTEND2.DATA_DEPOSITO_PROVV IS 'Data deposito provvedimento';
COMMENT ON COLUMN ATTO_DIVORZIO_EXTEND2.RICEZIONE_ATTO IS 'Modalità/flag ricezione atto';
COMMENT ON COLUMN ATTO_DIVORZIO_EXTEND2.TESTO_TRASCRIZIONE IS 'Testo della trascrizione';
COMMENT ON COLUMN ATTO_DIVORZIO_EXTEND2.FORO_AVVOCATO_CONIUGE1 IS 'Foro di appartenenza/competenza dell''avvocato del coniuge 1';