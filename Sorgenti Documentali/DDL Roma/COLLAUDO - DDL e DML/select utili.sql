

-- Aggiornamento alias
----------------------
UPDATE MATR_USR.SOGGETTI_USECASE
SET ALIAS_1 = 'intestatario_nome'
  , ALIAS_2 = 'intestatario_cognome'
  , ALIAS_3 = 'intestatario_dataNascita'
  , ALIAS_4 = 'intestatario_sesso'
  , ALIAS_5 = 'intestatario_codiceFiscale'
WHERE CD_USECASE LIKE '5%'
AND TY_SOGGETTO = 'intestatari';
 
 
UPDATE MATR_USR.SOGGETTI_USECASE
SET ALIAS_1 = 'ufficiale_nome'
  , ALIAS_2 = 'ufficiale_cognome'
  , ALIAS_3 = 'ufficiale_dataNascita'
  , ALIAS_4 = 'ufficiale_sesso'
  , ALIAS_5 = 'ufficiale_codiceFiscale'
WHERE CD_USECASE LIKE '5%'
AND TY_SOGGETTO = 'citt.officianteEvento';
 
-- Query che indica quali alias della tabella soggetti non vengono agganciati 
-----------------------------------------------------------------------------
SELECT * FROM (
WITH coppie AS (
SELECT /*+ MATERIALIZE */ DISTINCT c.COD_QUERY_UC, s.CD_USECASE, s.CD_SOGGETTO, s.alias_name, s.alias_value
FROM (SELECT CD_USECASE, CD_SOGGETTO, alias_name, alias_value
    FROM SOGGETTI_USECASE
    UNPIVOT (alias_value FOR alias_name IN (ALIAS_1, ALIAS_2, ALIAS_3, ALIAS_4, ALIAS_5))
    WHERE FG_OPERANTE = '1') s
JOIN ANSC_CFG_UC c ON c.ID_USECASE = s.CD_USECASE
--WHERE c.COD_QUERY_UC IN ('CITTADINANZA_51107')
)
SELECT p.COD_QUERY_UC, p.CD_USECASE, p.CD_SOGGETTO, p.alias_name, p.alias_value,
CASE WHEN INSTR(LOWER(t.QUERY_UC), LOWER(p.alias_value)) > 0 THEN 'OK' ELSE 'MANCANTE' END AS esito
FROM coppie p
JOIN ANSC_CFG_TEMPLATE t ON t.COD_QUERY_UC = p.COD_QUERY_UC
--WHERE p.alias_value < 0
)
WHERE esito ='MANCANTE'
--ORDER BY esito DESC, p.CD_SOGGETTO, p.alias_name;
ORDER BY 1,2;


-- Numerosità per tipo atto SIPO
--------------------------------
SELECT DISTINCT a.ID_TIPO_ATTO, count(*) contatore
FROM atto a
WHERE a.ANNO_PRATICA > 2024
GROUP BY a.ID_TIPO_ATTO
ORDER BY contatore desc;