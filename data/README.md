# Dados — Fase 3 Cap1

## Arquivos

| Arquivo | Uso | Registros |
|---------|-----|-----------|
| [`telemetria_exemplo.csv`](telemetria_exemplo.csv) | Telemetria Fase 2 (Wokwi/ESP32), importada no Oracle `TELEMETRIA_FARM` | 23 leituras |
| [`produtos_agricolas.csv`](produtos_agricolas.csv) | Dataset FIAP para ML (Ir Além 2) | 2200 (22 culturas × 100) |

## Equivalência conceitual (não renomear colunas)

Os arquivos **não** usam o mesmo formato de nutrientes. A telemetria marca adequação (0/1); o dataset agrícola traz níveis numéricos de N, P e K.

| Conceito | Telemetria | Produtos agrícolas |
|----------|------------|-------------------|
| Umidade | `umidade` (%) | `humidity` |
| pH | `ph_sim` | `ph` |
| Nitrogênio | `N` (0 ou 1) | `N` (contínuo) |
| Fósforo | `P` (0 ou 1) | `P` (contínuo) |
| Potássio | `K` (0 ou 1) | `K` (contínuo) |
| Temperatura | — | `temperature` |
| Chuva | — | `rainfall` |
| Irrigação (bomba) | `bomba_esp` | — |
| Cultura | café (Fase 2) | `label` |

A padronização aparece apenas na **interface** do dashboard (rótulos em português) e nas análises do notebook, sem alterar os CSV originais.
