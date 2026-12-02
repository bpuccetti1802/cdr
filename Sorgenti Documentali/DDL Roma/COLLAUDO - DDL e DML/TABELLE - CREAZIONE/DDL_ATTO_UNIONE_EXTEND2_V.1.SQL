CREATE TABLE ATTO_UNIONE_EXTEND2
   (
      ID_ATTO                    NUMBER NOT NULL ENABLE,
      NUMERO_CIVICO_CELEBRAZIONE VARCHAR2(20)          ,
      DATA_TRASCR_ESTINZ_OPP     DATE                  ,
      ESTREMI_DOC_ESTINZ_OPP     VARCHAR2(255)         ,
      ENTE_ESTINZ_OPP            VARCHAR2(255)         ,
      ID_PROV_ENTE_ESTINZ_OPP    NUMBER                ,
      ID_COMUNE_ENTE_ESTINZ_OPP  NUMBER                ,
      DATA_TRASCR_RIGETTO_OPP    DATE                  ,
      ESTREMI_DOC_RIGETTO_OPP    VARCHAR2(255)         ,
      ENTE_RIGETTO_OPP           VARCHAR2(255)         ,
      ID_PROV_ENTE_RIGETTO_OPP   NUMBER                ,
      ID_COMUNE_ENTE_RIGETTO_OPP NUMBER                ,
      CONSTRAINT PK_ATTO_UNIONE_EXTEND2 PRIMARY KEY (ID_ATTO)
   )
;
COMMENT ON TABLE ATTO_UNIONE_EXTEND2 IS
'Tabella dei dati nuovi specifici del registro Unioni Civili per integrazione ANSC (relazione 1:1 con ATTO)'
;