CREATE TABLE  ATTO_DECESSO_EXTEND2
   (
      ID_ATTO                       NUMBER NOT NULL           ,
      DATA_COM_TRASCR_MORTE         DATE                      ,
      TESTO_TRASCR_MORTE            DATE                      ,
      NOME_ENTE                     VARCHAR2(255)             ,
      NOME_NAZIONE_ENTE             VARCHAR2(255)             ,
      CONSTRAINT PK_ATTO_DECESSO_EXTEND2 PRIMARY KEY (ID_ATTO),
      CONSTRAINT FK_ATTO_DECESSO_EXT2_ATTO FOREIGN KEY (ID_ATTO) REFERENCES
       ATTO (ID_ATTO)
   )
;
