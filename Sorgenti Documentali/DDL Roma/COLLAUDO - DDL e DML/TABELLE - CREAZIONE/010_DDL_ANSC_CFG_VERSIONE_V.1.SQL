-- Potrebbe non essere più necessaria. Lasciare l'ID_VERSIONE_ANSC come chiave (è il codice che viene comunicato ad ANSC - stringa).
--------------------------------------

CREATE TABLE ANSC_CFG_VERSIONE
   (
      ID_VERSIONE NUMBER GENERATED ALWAYS AS IDENTITY MINVALUE 1 MAXVALUE 9999999999999999999999999999 INCREMENT BY 1 START WITH 1 CACHE 20 NOORDER NOCYCLE NOT NULL ENABLE                                         ,
      COD_VERSIONE_ANSC  VARCHAR2(20  CHAR)                                ,
      ID_VERSIONE_ANSC   VARCHAR2(20  CHAR)                                ,
      COD_STATO          VARCHAR2(20  CHAR) DEFAULT 'BOZZA' NOT NULL ENABLE,
      DESCRIZIONE        VARCHAR2(400 CHAR)                                ,
      NUM_UC_TOCCATI     NUMBER DEFAULT 0 NOT NULL ENABLE                  ,
      TS_ATTIVAZIONE     TIMESTAMP (6)                                     ,
      UTENTE_ATTIVAZIONE VARCHAR2(40 CHAR)                                 ,
      TS_INS             TIMESTAMP (6) DEFAULT SYSTIMESTAMP NOT NULL ENABLE,
      TS_UPD             TIMESTAMP (6) DEFAULT SYSTIMESTAMP NOT NULL ENABLE,
      UTENTE_INS         VARCHAR2(40 CHAR)                                 ,
      UTENTE_UPD         VARCHAR2(40 CHAR)                                 ,
      CONSTRAINT CK_ANSC_CFG_VERSIONE_STATO CHECK ( COD_STATO IN ( 'BOZZA', 'ATTIVA', 'STORICA' ) ) ENABLE,
      CONSTRAINT PK_ANSC_CFG_VERSIONE PRIMARY KEY (ID_VERSIONE)
   )
;
CREATE UNIQUE INDEX UK_ANSC_CFG_VERSIONE_ATTIVA
ON ANSC_CFG_VERSIONE
   (
      CASE COD_STATO
      WHEN 'ATTIVA'
      THEN 1
      END
   )
;
COMMENT ON TABLE  ANSC_CFG_VERSIONE IS 'Baseline della configurazione: insieme messo in esercizio in una volta sola.';
COMMENT ON COLUMN  ANSC_CFG_VERSIONE.COD_VERSIONE_ANSC IS 'Rilascio ANSC recepito (es. 1.53.0), dal changelog del mapping dei casi d''uso.';
COMMENT ON COLUMN  ANSC_CFG_VERSIONE.ID_VERSIONE_ANSC IS 'Versione del modello evento (decodifica ANSC_100) dichiarata in idVersion.';