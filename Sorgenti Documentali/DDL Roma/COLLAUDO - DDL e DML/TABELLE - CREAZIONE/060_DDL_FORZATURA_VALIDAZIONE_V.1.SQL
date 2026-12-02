CREATE TABLE FORZATURA_VALIDAZIONE
   (
      ID_FORZATURA_VALIDAZ NUMBER DEFAULT "MATR_USR"."ISEQ$$_644644".nextval,
      ID_EVENTO            NUMBER                                           ,
      CD_FORZATURA         VARCHAR2(30)                                     ,
      TX_ANOMALIE          CLOB                                             ,
      CD_OPE_INS_DT        VARCHAR2(40)                                     ,
      TS_INS_DT            TIMESTAMP                                        ,
      CD_OPE_ULT_AGG_DT    VARCHAR2(40)                                     ,
      TS_ULT_AGG_DT        TIMESTAMP                                        ,
      DS_NOTE_DT           VARCHAR2(50)                                     ,
      CONSTRAINT FORZATURA_VALIDAZIONE_PK PRIMARY KEY (ID_FORZATURA_VALIDAZ),
      CONSTRAINT FORZATURA_VALIDAZ_ANOMALIE_CK CHECK (tx_anomalie IS JSON)  ,
      CONSTRAINT SYS_C0047929 CHECK ("ID_FORZATURA_VALIDAZ" IS NOT NULL)    ,
      CONSTRAINT SYS_C0047930 CHECK ("ID_EVENTO" IS NOT NULL)               ,
      CONSTRAINT SYS_C0047931 CHECK ("CD_FORZATURA" IS NOT NULL)            ,
      CONSTRAINT SYS_C0047932 CHECK ("CD_OPE_INS_DT" IS NOT NULL)           ,
      CONSTRAINT SYS_C0047933 CHECK ("TS_INS_DT" IS NOT NULL)
   )
;

CREATE UNIQUE INDEX FORZATURA_VALIDAZIONE_PK ON FORZATURA_VALIDAZIONE (ID_FORZATURA_VALIDAZ);

-- FORZATURA_VALIDAZIONE foreign keys
ALTER TABLE FORZATURA_VALIDAZIONE ADD CONSTRAINT FORZATURA_VALIDAZ_EVENTO_FK FOREIGN KEY (ID_EVENTO) REFERENCES MATR_USR_ATTO (ID_STATO_ATTO);
