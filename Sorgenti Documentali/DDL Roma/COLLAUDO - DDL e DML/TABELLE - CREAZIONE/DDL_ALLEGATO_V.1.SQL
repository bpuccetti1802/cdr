CREATE TABLE ALLEGATO
   (
      ID_ALLEGATO               NUMBER DEFAULT MATR_USR.ISEQ$$_516453.nextval,
      ID_ATTO_SIPO              NUMBER                                       ,
      ID_ANSC_ALLEGATO          VARCHAR2(15)                                 ,
      TY_ALLEGATO               VARCHAR2(10)                                 ,
      DS_TIPO_ALLEGATO          VARCHAR2(250)                                ,
      FG_TESTO_LIBERO           CHAR(1) DEFAULT '0'                          ,
      TY_FILE                   VARCHAR2(10)                                 ,
      NM_FILE                   VARCHAR2(250)                                ,
      OJ_ALLEGATO               BLOB                                         ,
      CD_HASH                   VARCHAR2(250)                                ,
      CD_STATO                  VARCHAR2(10)                                 ,
      CD_OPE_INS_DT             CHAR(6)                                      ,
      TS_INS_DT                 TIMESTAMP (6)                                ,
      CD_OPE_ULT_AGG_DT         CHAR(6)                                      ,
      TS_ULT_AGG_DT             TIMESTAMP (6)                                ,
      DS_NOTE_DT                VARCHAR2(50)                                 ,
      FG_ATTESTAZIONE           CHAR(1)                                      ,
      FG_INCLUSO_ATT_CONFORMITA CHAR(1)                                      ,
      CONSTRAINT ALLEGATO_FG_ATTESTAZIONE_CK CHECK ( fg_attestazione IN ( '0',
      '1' ) ) ENABLE,
      CONSTRAINT ALLEGATO_FG_INCL_ATT_CONF_CK CHECK ( fg_incluso_att_conformita
      IN ( '0', '1' ) ) ENABLE,
      CONSTRAINT ALLEGATO_FG_TESTO_LIBERO_CK CHECK ( fg_testo_libero IN ( '0',
      '1' ) ) ENABLE                                                    ,
      CONSTRAINT SYS_C0044061 CHECK (ID_ALLEGATO IS NOT NULL) ENABLE    ,
      CONSTRAINT SYS_C0044062 CHECK (ID_ATTO_SIPO IS NOT NULL) ENABLE   ,
      CONSTRAINT SYS_C0044063 CHECK (FG_TESTO_LIBERO IS NOT NULL) ENABLE,
      CONSTRAINT SYS_C0044064 CHECK (CD_OPE_INS_DT IS NOT NULL) ENABLE  ,
      CONSTRAINT SYS_C0044065 CHECK (TS_INS_DT IS NOT NULL) ENABLE      ,
      CONSTRAINT ALLEGATO_PK PRIMARY KEY (ID_ALLEGATO) ENABLE
   )
;