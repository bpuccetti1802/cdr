CREATE TABLE ATTO_CITTADINANZA_EXTEND2
   (
      ID_ATTO                      NUMBER NOT NULL                 ,
      ESTREMI_DECRETO              VARCHAR2(50)                    ,
      ID_SOGGETTO_TUTORE           NUMBER                          ,
      DATA_GIURAMENTO              DATE                            ,
      ESTREMI_VERBALE_GIURAMENTO   VARCHAR2(100)                   ,
      DATA_RICEZIONE_RICHIESTA     DATE                            ,
      ID_STATO_DECRETO             NUMBER                          ,
      ID_CONSOLATO_MITTENTE        NUMBER                          ,
      NUMERO_ACCERTAMENTO          VARCHAR2(50)                    ,
      ESTREMI_ATTESTAZIONE_SINDACO VARCHAR2(100)                   ,
      FLG_APOLIDE                  CHAR(1)                         ,
      ID_PRODUZIONE_DOCUMENTI      NUMBER                          ,
      DATA_VERBALE_ACCERT          DATE                            ,
      ESTREMI_VERBALE_ACCERT       VARCHAR2(50)                    ,
      RIASSUNTO_DICHIARAZIONE      VARCHAR2(4000)                  ,
      NUMERO_NOTA_TESTO            VARCHAR2(50)                    ,
      NUMERO_ATTO_CONSOLATO        VARCHAR2(50)                    ,
      ANNO_ATTO_CONSOLATO          NUMBER(38,0)                    ,
      ID_STATO_AUTORITA_MITTENTE   NUMBER(38,0)                    ,
      CONSTRAINT PK_ATTO_CITTADINANZA_EXTEND2 PRIMARY KEY (ID_ATTO),
      CONSTRAINT FK_ATTO_CITTADINANZA_EXT2_ATTO FOREIGN KEY (ID_ATTO) REFERENCES ATTO (ID_ATTO),
      CONSTRAINT FK_ATTO_CITT_EXT2_TUTORE FOREIGN KEY (ID_SOGGETTO_TUTORE)
      REFERENCES SOGGETTO (ID_SOGGETTO),
      CONSTRAINT CK_ATTO_CITT_EXT2_APOLIDE CHECK (FLG_APOLIDE IN ('S', 'N'))
   )
;
COMMENT ON TABLE ATTO_CITTADINANZA_EXTEND2 IS
'Tabella dei dati nuovi specifici del registro Cittadinanza per integrazione ANSC (relazione 1:1 con ATTO)'
;
COMMENT ON COLUMN ATTO_CITTADINANZA_EXTEND2.ID_ATTO IS
'Identificativo univoco dell''atto (PK/FK verso ATTO)';
COMMENT ON COLUMN ATTO_CITTADINANZA_EXTEND2.ESTREMI_DECRETO IS
'Numero e anno del decreto di concessione (es. 2671/22). Dato ANSC: evento.datiEventoCittadinanza | estremiDecretoConferimento'
;
COMMENT ON COLUMN ATTO_CITTADINANZA_EXTEND2.ID_SOGGETTO_TUTORE IS
'ID del tutore o familiare in SOGGETTO. Dato ANSC: evento.datiEventoCittadinanza.delegato'
;
COMMENT ON COLUMN ATTO_CITTADINANZA_EXTEND2.DATA_GIURAMENTO IS
'Data giuramento. Dato ANSC: evento.datiEventoCittadinanza | dataGiuramento';
COMMENT ON COLUMN ATTO_CITTADINANZA_EXTEND2.ESTREMI_VERBALE_GIURAMENTO IS
'Estremi verbale di giuramento. Dato ANSC: evento.datiEventoCittadinanza | estremiGiuramento'
;
COMMENT ON COLUMN ATTO_CITTADINANZA_EXTEND2.DATA_RICEZIONE_RICHIESTA IS
'Data ricezione richiesta. Dato ANSC: evento.trascrizioneCittadinanza | dataComunicazione'
;
COMMENT ON COLUMN ATTO_CITTADINANZA_EXTEND2.ID_STATO_DECRETO IS
'ID Stato del decreto. Dato ANSC: evento.trascrizioneCittadinanza.attoEstero.enteEstero'
;
COMMENT ON COLUMN ATTO_CITTADINANZA_EXTEND2.ID_CONSOLATO_MITTENTE IS
'ID di ANAG_USR.CONSOLATO (decodifica ANSC_97 dec_consolato). Dato ANSC: evento.trascrizioneCittadinanza.atto.enteEstero'
;
COMMENT ON COLUMN ATTO_CITTADINANZA_EXTEND2.NUMERO_ACCERTAMENTO IS
'Numero o protocollo dell''accertamento. Dato ANSC: evento.enteDichiarante | estremiDocumento'
;
COMMENT ON COLUMN ATTO_CITTADINANZA_EXTEND2.ESTREMI_ATTESTAZIONE_SINDACO IS
'Numero e data dell''attestazione del Sindaco. Dato ANSC: evento.trascrizioneCittadinanza.atto.enteEstero | estremiDocumento'
;
COMMENT ON COLUMN ATTO_CITTADINANZA_EXTEND2.FLG_APOLIDE IS
'Flag intestatario apolide (S/N). Dato ANSC: evento.datiEventoCittadinanza | intestatarioApolide'
;
COMMENT ON COLUMN ATTO_CITTADINANZA_EXTEND2.ID_PRODUZIONE_DOCUMENTI IS
'Codice ANSC_36 (dec_produzione_documenti). Dato ANSC: evento | datiProdotti';
COMMENT ON COLUMN ATTO_CITTADINANZA_EXTEND2.DATA_VERBALE_ACCERT IS
'Data verbale accertamento. Dato ANSC: evento.trascrizioneCittadinanza.atto.enteEstero | dataTrascrizione'
;
COMMENT ON COLUMN ATTO_CITTADINANZA_EXTEND2.ESTREMI_VERBALE_ACCERT IS
'Estremi verbale accertamento. Dato ANSC: evento.trascrizioneCittadinanza.atto.enteEstero | estremiDocumento'
;