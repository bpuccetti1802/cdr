CREATE TABLE SOGGETTI_USECASE
   (
      CD_USECASE        VARCHAR2(20 CHAR) NOT NULL ENABLE ,
      CD_SOGGETTO       VARCHAR2(50 CHAR) NOT NULL ENABLE ,
      ID_VERSIONE       NUMBER NOT NULL ENABLE            ,
      TY_SOGGETTO       VARCHAR2(100 CHAR) NOT NULL ENABLE,
      NM_SOGGETTO       VARCHAR2(250 CHAR) NOT NULL ENABLE,
      TY_PRESENZA       VARCHAR2(10  CHAR) NOT NULL ENABLE,
      FG_DICHIARANTE    CHAR(1       CHAR) NOT NULL ENABLE,
      FG_COMPARENTE     CHAR(1       CHAR) NOT NULL ENABLE,
      FG_FIRMATARIO     CHAR(1       CHAR) NOT NULL ENABLE,
      NR_ORDINAMENTO    NUMBER(5, 0) NOT NULL ENABLE      ,
      FG_OPERANTE       CHAR(1 CHAR) NOT NULL ENABLE      ,
      TX_NOTE           CLOB                              ,
      CD_OPE_INS_DT     CHAR(6 CHAR) NOT NULL ENABLE      ,
      TS_INS_DT         TIMESTAMP (6)                     ,
      CD_OPE_ULT_AGG_DT CHAR(6 CHAR)                      ,
      TS_ULT_AGG_DT     TIMESTAMP (6)                     ,
      DS_NOTE_DT        VARCHAR2(50 CHAR)                 ,
      ALIAS_1           VARCHAR2(100)                     ,
      ALIAS_2           VARCHAR2(100)                     ,
      ALIAS_3           VARCHAR2(100)                     ,
      ALIAS_4           VARCHAR2(100)                     ,
      ALIAS_5           VARCHAR2(100)                     ,
      CONSTRAINT SOGGETTI_UC_DICHIARANTE_CK CHECK ( fg_dichiarante IN ( '0', '1' )) ENABLE,
      CONSTRAINT SOGGETTI_UC_COMPARENTE_CK CHECK ( fg_comparente IN ( '0', '1' )) ENABLE,
      CONSTRAINT SOGGETTI_UC_FIRMATARIO_CK CHECK ( fg_firmatario IN ( '0', '1' )) ENABLE,
      CONSTRAINT SOGGETTI_UC_OPERANTE_CK CHECK ( fg_operante IN ( '0', '1' )) ENABLE,
      CONSTRAINT SOGGETTI_USECASE_PK PRIMARY KEY ( CD_USECASE, CD_SOGGETTO, ID_VERSIONE )
   );

CREATE INDEX IX_SOGGETTI_USECASE_UC ON SOGGETTI_USECASE(ID_VERSIONE, CD_USECASE);

COMMENT ON TABLE SOGGETTI_USECASE IS 'Soggetti previsti da ciascun UC e loro ruolo. Struttura ereditata dal sistema Side con i nomi di origine; aggiunta id_versione (baseline). I tre trigger di origine non sono riportati: il corpo delle funzioni non e fra le sorgenti (OP-69).';
COMMENT ON COLUMN SOGGETTI_USECASE.CD_SOGGETTO IS 'DA VERIFICARE: valori in uso in Side (OP-69).';
COMMENT ON COLUMN SOGGETTI_USECASE.FG_FIRMATARIO IS '0/1: il soggetto sottoscrive l''atto. Il mapping ANSC non lo dichiara: si compila.';