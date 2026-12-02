CREATE TABLE ANSC_CFG_UC
   (
      ID                   NUMBER                                            ,
      ID_USECASE           VARCHAR2(20  CHAR) NOT NULL ENABLE                ,
      COD_MOTORE           VARCHAR2(40  CHAR) NOT NULL ENABLE                ,
      DESC_UC_ANSC         VARCHAR2(400 CHAR)                                ,
      COD_FAMIGLIA         VARCHAR2(30  CHAR) NOT NULL ENABLE                ,
      ID_TIPO_CONTENUTO    VARCHAR2(10  CHAR)                                ,
      ID_CONF_TIPO_ATTO    NUMBER                                            ,
      ID_TIPO_ATTO         NUMBER                                            ,
      COD_QUERY_UC         VARCHAR2(50 CHAR)                                 ,
      STATO                VARCHAR2(1  CHAR)                                 ,
      NUM_PRIORITA         NUMBER DEFAULT 100 NOT NULL ENABLE                ,
      ID_VERSIONE          NUMBER DEFAULT 1                                  ,
      LOGICA_DI_SCELTA     VARCHAR2(30 CHAR)                                 ,
      DATA_INIZIO_VALIDITA DATE DEFAULT SYSDATE NOT NULL ENABLE              ,
      DATA_FINE_VALIDITA   DATE DEFAULT DATE '9999-12-31' NOT NULL ENABLE    ,
      TS_INS               TIMESTAMP (6) DEFAULT SYSTIMESTAMP NOT NULL ENABLE,
      TS_UPD               TIMESTAMP (6) DEFAULT SYSTIMESTAMP NOT NULL ENABLE,
      UTENTE_INS           VARCHAR2(40 CHAR)                                 ,
      UTENTE_UPD           VARCHAR2(40 CHAR)                                 ,
      ID_TIPO_EVENTO       VARCHAR2(10)                                      ,
      CONSTRAINT PK_ANSC_CFG_UC PRIMARY KEY (ID);
	  
ALTER TABLE ANSC_CFG_UC
    ADD CONSTRAINT ANSC_CFG_TEMPLATE_FK
        FOREIGN KEY (COD_QUERY_UC) REFERENCES ANSC_CFG_TEMPLATE
;

