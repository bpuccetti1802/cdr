CREATE TABLE VALORE_DOMINIO
   (
      ID_DOMINIO         NUMBER(10, 0) NOT NULL ENABLE,
      ID_VALORE          VARCHAR2(10) NOT NULL ENABLE ,
      DS_VALORE          CLOB                         ,
      DT_INIZIO_VALIDITA DATE                         ,
      DT_FINE_VALIDITA   DATE                         ,
      NR_ORDINAMENTO     NUMBER(10, 0)                ,
      CD_VALORE          VARCHAR2(10)                 ,
      CONSTRAINT VALORE_DOMINIO_PK PRIMARY KEY ( ID_DOMINIO, ID_VALORE )
   )
;