CREATE TABLE ANSC_CFG_DOMINIO_SIPO
   (
      ID_DOMINIO_SIPO NUMBER GENERATED ALWAYS AS IDENTITY MINVALUE 1 MAXVALUE
      9999999999999999999999999999 INCREMENT BY 1 START WITH 1 CACHE 20 NOORDER
      NOCYCLE NOT  NULL ENABLE                       ,
      ID_DOMINIO   NUMBER NOT NULL ENABLE            ,
      NM_DOMINIO   VARCHAR2(50  CHAR) NOT NULL ENABLE,
      SCHEMA_SIPO  VARCHAR2(30  CHAR)                ,
      TABELLA_SIPO VARCHAR2(30  CHAR) NOT NULL ENABLE,
      DECODIFICA   VARCHAR2(110 CHAR) GENERATED ALWAYS AS (
      CASE
      WHEN ( SCHEMA_SIPO IS NOT NULL)
      THEN SCHEMA_SIPO || '.'
      END || TABELLA_SIPO || '.ANSC_' ||
      CASE
      WHEN ( ID_DOMINIO <10)
      THEN '0'
      END || TO_CHAR( ID_DOMINIO )) VIRTUAL                        ,
      TS_INS     TIMESTAMP (6) DEFAULT SYSTIMESTAMP NOT NULL ENABLE,
      TS_UPD     TIMESTAMP (6) DEFAULT SYSTIMESTAMP NOT NULL ENABLE,
      UTENTE_INS VARCHAR2(40 CHAR)                                 ,
      UTENTE_UPD VARCHAR2(40 CHAR)                                 ,
      CONSTRAINT PK_CFG_DOMINIO_SIPO PRIMARY KEY ( ID_DOMINIO_SIPO ); 
	  
COMMENT ON TABLE ANSC_CFG_DOMINIO_SIPO IS 'Dove vive in SIPO un dominio di decodifica di ANSC: una riga per ciascuna corrispondenza in uso. Normalizza le due forme con cui la sorgente scrive la decodifica.';
COMMENT ON COLUMN ANSC_CFG_DOMINIO_SIPO.SCHEMA_SIPO IS 'Facoltativo. Se valorizzato entra nella decodifica generata, altrimenti la stringa parte dalla tabella.';
COMMENT ON COLUMN ANSC_CFG_DOMINIO_SIPO.DECODIFICA IS 'Colonna virtuale: non si scrive, si calcola. ATTENZIONE: non usare LPAD per l allineamento del numero di dominio, perché sui domini a tre cifre tronca.';