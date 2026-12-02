CREATE TABLE COMUNICAZ_ANAGRAFICA_USECASE
   (
      CD_USECASE                  VARCHAR2(10 CHAR) NOT NULL          ,
      TY_COMUNICAZIONE_ANAGRAFICA VARCHAR2(30 CHAR) NOT NULL          ,
      TY_SORGENTE_DATA_DECORRENZA VARCHAR2(30 CHAR)                   ,
      FG_OPERANTE                 CHAR(1      CHAR) NOT NULL          ,
      TX_NOTE                     CLOB                                ,
      CD_OPE_INS_DT               CHAR(6 CHAR) NOT NULL               ,
      TS_INS_DT                   TIMESTAMP                           ,
      CD_OPE_ULT_AGG_DT           CHAR(6 CHAR)                        ,
      TS_ULT_AGG_DT               TIMESTAMP                           ,
      DS_NOTE_DT                  VARCHAR2(50 CHAR)                   ,
      CONSTRAINT COMUNICAZ_ANAGRAF_USECASE_PK PRIMARY KEY (CD_USECASE),
      CONSTRAINT COMUNICAZ_ANAGRAF_OPERANTE_CK CHECK (FG_OPERANTE IN ('0','1'))
   )
;

COMMENT ON TABLE comunicaz_anagrafica_usecase IS 'Per ciascun UC di stato civile, il tipo di comunicazione anagrafica alla firma da utilizzare. Struttura ereditata dal sistema Side con i nomi di origine.';
COMMENT ON COLUMN comunicaz_anagrafica_usecase.cd_usecase IS 'Codice del caso d''uso di stato civile (codifica ANSC_3)';
COMMENT ON COLUMN comunicaz_anagrafica_usecase.ty_comunicazione_anagrafica IS 'Tipo di comunicazione anagrafica di default (codifica SIDe 107)';
COMMENT ON COLUMN comunicaz_anagrafica_usecase.ty_sorgente_data_decorrenza IS 'Tipo di campo sorgente da utilizzare come valore da impostare per la data decorrenza (codifica SIDe 108). Facoltativa: in Oracle la stringa vuota del carico di Side e NULL.';
COMMENT ON COLUMN comunicaz_anagrafica_usecase.fg_operante IS 'Flag che indica se i tipi di impostazioni previsti per la comunicazione anagrafica dello usecase sono attivi e quindi da applicare (1=Vero; 0=Falso)';
COMMENT ON COLUMN comunicaz_anagrafica_usecase.tx_note IS 'Note eventuali';
COMMENT ON COLUMN comunicaz_anagrafica_usecase.cd_ope_ins_dt IS 'Utente che ha inserito il record';
COMMENT ON COLUMN comunicaz_anagrafica_usecase.ts_ins_dt IS 'Timestamp inserimento del record';
COMMENT ON COLUMN comunicaz_anagrafica_usecase.cd_ope_ult_agg_dt IS 'Utente che per ultimo ha aggiornato il record';
COMMENT ON COLUMN comunicaz_anagrafica_usecase.ts_ult_agg_dt IS 'Timestamp ultimo aggiornamento del record';
COMMENT ON COLUMN comunicaz_anagrafica_usecase.ds_note_dt IS 'Descrizione contesto ultimo aggiornamento del record';