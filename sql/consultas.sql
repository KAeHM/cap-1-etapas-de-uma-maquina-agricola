-- FarmTech Solutions — Fase 3 Cap1
-- Consultas sobre telemetria importada da Fase 2 (irrigacao inteligente)
-- Tabela: TELEMETRIA_FARM
-- Execute cada bloco no SQL Developer (Ctrl+Enter).

-- ---------------------------------------------------------------------------
-- 1) Visualizar todos os registros importados
-- ---------------------------------------------------------------------------
SELECT *
FROM TELEMETRIA_FARM;

-- ---------------------------------------------------------------------------
-- 2) Contagem total de leituras de sensores
-- ---------------------------------------------------------------------------
SELECT COUNT(*) AS total_registros
FROM TELEMETRIA_FARM;

-- ---------------------------------------------------------------------------
-- 3) Registros em que a bomba estava ligada (ESP32 decidiu irrigar)
-- ---------------------------------------------------------------------------
SELECT UMIDADE, PH_SIM, N, P, K, BOMBA_ESP
FROM TELEMETRIA_FARM
WHERE BOMBA_ESP = 1
ORDER BY UMIDADE;

-- ---------------------------------------------------------------------------
-- 4) Estatisticas de umidade e pH simulado
-- ---------------------------------------------------------------------------
SELECT
    ROUND(AVG(UMIDADE), 2) AS media_umidade,
    MIN(UMIDADE)          AS min_umidade,
    MAX(UMIDADE)          AS max_umidade,
    ROUND(AVG(PH_SIM), 2) AS media_ph,
    MIN(PH_SIM)           AS min_ph,
    MAX(PH_SIM)           AS max_ph
FROM TELEMETRIA_FARM;

-- ---------------------------------------------------------------------------
-- 5) Leituras com umidade abaixo de 45% (limiar do firmware Fase 2)
-- ---------------------------------------------------------------------------
SELECT UMIDADE, PH_SIM, N, P, K, BOMBA_ESP
FROM TELEMETRIA_FARM
WHERE UMIDADE < 45
ORDER BY UMIDADE;

-- ---------------------------------------------------------------------------
-- 6) Casos com algum nutriente inadequado (N, P ou K = 0)
-- ---------------------------------------------------------------------------
SELECT UMIDADE, PH_SIM, N, P, K, BOMBA_ESP
FROM TELEMETRIA_FARM
WHERE N = 0 OR P = 0 OR K = 0
ORDER BY UMIDADE;

-- ---------------------------------------------------------------------------
-- 7) Distribuicao: quantas leituras com bomba ligada vs desligada
-- ---------------------------------------------------------------------------
SELECT
    BOMBA_ESP,
    COUNT(*) AS quantidade
FROM TELEMETRIA_FARM
GROUP BY BOMBA_ESP
ORDER BY BOMBA_ESP;

-- ---------------------------------------------------------------------------
-- 8) Classificacao da umidade (regra didatica alinhada ao firmware)
-- ---------------------------------------------------------------------------
SELECT
    UMIDADE,
    PH_SIM,
    N,
    P,
    K,
    BOMBA_ESP,
    CASE
        WHEN UMIDADE < 45 THEN 'SECO'
        WHEN UMIDADE > 55 THEN 'UMIDO'
        ELSE 'OK'
    END AS faixa_umidade
FROM TELEMETRIA_FARM
ORDER BY UMIDADE;
