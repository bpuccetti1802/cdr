CREATE TABLE ANSC_CFG_TEMPLATE
   (
      COD_QUERY_UC VARCHAR2(50 CHAR) NOT NULL ENABLE                 ,
      QUERY_UC     CLOB NOT NULL ENABLE                              ,
      TS_INS       TIMESTAMP (6) DEFAULT SYSTIMESTAMP NOT NULL ENABLE,
      TS_UPD       TIMESTAMP (6) DEFAULT SYSTIMESTAMP NOT NULL ENABLE,
      UTENTE_INS   VARCHAR2(40 CHAR)                                 ,
      UTENTE_UPD   VARCHAR2(40 CHAR)
   )
;

alter table ANSC_CFG_TEMPLATE
    add constraint ANSC_CFG_TEMPLATE_pk
        primary key (COD_QUERY_UC)
;


