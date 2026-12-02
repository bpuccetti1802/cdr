CREATE TABLE ALLEGATI_USECASE
   (
      CD_USECASE        VARCHAR2(20 CHAR) NOT NULL       ,
      TY_ALLEGATO       VARCHAR2(10 CHAR) NOT NULL       ,
      ID_VERSIONE       NUMBER 			                 ,
      DS_ALLEGATO       VARCHAR2(400 CHAR)               ,
      TY_PRESENZA       VARCHAR2(10  CHAR) NOT NULL      ,
      TY_CONFIGURAZIONE VARCHAR2(10  CHAR)               ,
      CD_LOGICA         VARCHAR2(30  CHAR)               ,
      NR_ORDINAMENTO    NUMBER DEFAULT 1 NOT NULL        ,
      FG_OPERANTE       CHAR(1 CHAR) DEFAULT '1' NOT NULL,
      TX_NOTE           CLOB                             ,
      CD_OPE_INS_DT     CHAR(6 CHAR) NOT NULL            ,
      TS_INS_DT         TIMESTAMP NOT NULL               ,
      CD_OPE_ULT_AGG_DT CHAR(6 CHAR)                     ,
      TS_ULT_AGG_DT     TIMESTAMP                        ,
      DS_NOTE_DT        VARCHAR2(50 CHAR)                ,
      CONSTRAINT ALLEGATI_USECASE_PK PRIMARY KEY ( CD_USECASE, TY_ALLEGATO,
      ID_VERSIONE ),
      CONSTRAINT ALLEGATI_USECASE_VERSIONE_FK FOREIGN KEY (ID_VERSIONE)
      REFERENCES ANSC_CFG_VERSIONE(ID_VERSIONE),
      CONSTRAINT ALLEGATI_USECASE_OPERANTE_CK CHECK ( FG_OPERANTE IN ( '0', '1'
      ) )
   )
;

CREATE INDEX IX_ALLEGATI_USECASE_UC ON ALLEGATI_USECASE (
	ID_VERSIONE,
	CD_USECASE
	);

COMMENT ON TABLE ALLEGATI_USECASE IS 'Documenti richiesti da ciascun UC. Struttura ereditata dal sistema Side con i nomi di
   origine; aggiunte id_versione (baseline), ds_allegato (chiave di importazione) e il
   codice della condizione (cd_logica), senza catalogo.';

COMMENT ON COLUMN ALLEGATI_USECASE.ty_allegato IS 'Decodifica ANSC_09. E in chiave: le descrizioni senza codice vanno raccordate prima del carico (OP-50).';

COMMENT ON COLUMN ALLEGATI_USECASE.ty_presenza IS 'O obbligatorio | F facoltativo | C001-C004 condizionato: la condizione e in cd_logica.';



--
-- L'ID_VERSIONE non serve 
-- DS_ALLEGATO va tolta da qui (se utilizzano il sw di Milano funziona - Dominio 09)
-- CD_LOGICA non serve perchè viene fatta la scelta a livello di querona
-- 
