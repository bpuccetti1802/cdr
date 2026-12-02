CREATE TABLE ATTO_MATRIMONIO_EXTEND2
   (
      ID_ATTO                NUMBER NOT NULL                     ,
      STATO_ANSC             VARCHAR2(30)                        ,
      OFFICIANTE_ID_ANPR     VARCHAR2(16)                        ,
      RITO_RICONOSCIUTO_ANSC VARCHAR2(10)                        ,
      ID_ANSC_MATRIMONIO     VARCHAR2(36)                        ,
      CONSTRAINT PK_ATTO_MATRIMONIO_EXTEND2 PRIMARY KEY (ID_ATTO),
      CONSTRAINT FK_ATTO_MATRIMONIO_EXT2_ATTO FOREIGN KEY (ID_ATTO) REFERENCES
      ATTO (ID_ATTO)
   )
;

COMMENT ON TABLE  ATTO_MATRIMONIO_EXTEND2 IS 'Tabella dei dati nuovi specifici del registro Matrimonio per integrazione ANSC (relazione 1:1 con ATTO)';
COMMENT ON COLUMN ATTO_MATRIMONIO_EXTEND2.ID_ATTO IS 'Identificativo univoco dell''atto (PK/FK verso ATTO)';
COMMENT ON COLUMN ATTO_MATRIMONIO_EXTEND2.STATO_ANSC IS 'Stato atto ANSC';
COMMENT ON COLUMN ATTO_MATRIMONIO_EXTEND2.OFFICIANTE_ID_ANPR IS 'Identificativo ANPR dell''officiante celebrante';
COMMENT ON COLUMN ATTO_MATRIMONIO_EXTEND2.RITO_RICONOSCIUTO_ANSC IS 'Codice decodifica rito acattolico ANSC_10';
COMMENT ON COLUMN ATTO_MATRIMONIO_EXTEND2.ID_ANSC_MATRIMONIO IS 'ID ANSC dell''atto di matrimonio pregresso a cui il divorzio si riferisce';
