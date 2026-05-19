# FarmTech Solutions — Fase 3: telemetria no Oracle

Persistencia em banco relacional **Oracle** dos dados de sensores coletados na **Fase 2** ([`fase2/cap1`](../../fase2/cap1/README.md)): simulacao ESP32/Wokwi (umidade, pH simulado, N/P/K e status da bomba de irrigacao).

## Ambiente Python (venv)

No Ubuntu/WSL o `pip` do sistema costuma bloquear instalacoes globais (PEP 668). Use um ambiente virtual.

Se `python3 -m venv` falhar com *ensurepip is not available*, instale antes:

```bash
sudo apt install python3.12-venv
```

Depois:

```bash
cd fase3/cap1
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-ml.txt
```

Com o venv ativo, use `python` / `pip` / `streamlit` / `jupyter` normalmente. Para sair: `deactivate`.

## Estrutura do repositorio

| Caminho | Descricao |
|---------|-----------|
| [`data/telemetria_exemplo.csv`](data/telemetria_exemplo.csv) | Base importada no Oracle (mesma telemetria da Fase 2) |
| [`sql/consultas.sql`](sql/consultas.sql) | Consultas SQL para exploracao dos dados |
| [`scripts/validar_telemetria.py`](scripts/validar_telemetria.py) | Validacao local do CSV (Python, stdlib) |
| [`docs/oracle/`](docs/oracle/) | Prints do SQL Developer (conexao, importacao, consultas) |
| [`dashboard/app.py`](dashboard/app.py) | **Ir Além 1:** dashboard Streamlit (telemetria + irrigacao) |
| [`notebooks/SamuelLima_RM572084_fase3_cap1.ipynb`](notebooks/SamuelLima_RM572084_fase3_cap1.ipynb) | **Ir Além 2:** ML e perfil de culturas |
| [`data/produtos_agricolas.csv`](data/produtos_agricolas.csv) | Dataset agricola (2200 amostras, 22 culturas) |
| [`data/README.md`](data/README.md) | Equivalencia entre os dois CSVs |
| Fase 2 — [`wokwi/sketch.ino`](../../fase2/cap1/wokwi/sketch.ino) | Firmware que gera as linhas CSV no Monitor Serial |

## Fluxo de dados

```mermaid
flowchart LR
  ESP[ESP32_Wokwi_Fase2]
  CSV[data/telemetria_exemplo.csv]
  Import[SQL_Developer_Importa_Dados]
  Oracle[(TELEMETRIA_FARM)]
  SQL[sql/consultas.sql]
  ESP --> CSV
  CSV --> Import
  Import --> Oracle
  Oracle --> SQL
```

## Dados importados

Arquivo fonte: [`data/telemetria_exemplo.csv`](data/telemetria_exemplo.csv)

| Coluna (CSV) | Coluna (Oracle) | Descricao |
|--------------|-----------------|-----------|
| `umidade` | `UMIDADE` | Umidade relativa (%) — proxy de umidade do solo (DHT22) |
| `ph_sim` | `PH_SIM` | pH simulado (LDR no Wokwi) |
| `N`, `P`, `K` | `N`, `P`, `K` | Nutrientes adequados (1) ou nao (0) |
| `bomba_esp` | `BOMBA_ESP` | Bomba ligada (1) ou desligada (0) |

**Tabela no Oracle:** `TELEMETRIA_FARM`

## Passo a passo no Oracle SQL Developer

1. Baixar o [Oracle SQL Developer](https://www.oracle.com/database/sqldeveloper/technologies/download/) e extrair o pacote (nao abrir o `.zip` diretamente).
2. **Nova Conexao** (+ verde):
   - Nome: qualquer (ex.: FIAP)
   - Usuario: `RMxxxxx` (seu RM com prefixo RM)
   - Senha: data de nascimento `DDMMYY`
   - Host: `oracle.fiap.com.br`
   - Porta: `1521`
   - SID: `ORCL`
3. Testar conexao e conectar.
4. Em **Tabelas (Filtrado)** → botao direito → **Importa Dados**.
5. Selecionar [`data/telemetria_exemplo.csv`](data/telemetria_exemplo.csv).
6. Nome da tabela: `TELEMETRIA_FARM` (sem espacos, max. 30 caracteres).
7. Manter colunas e tipos sugeridos pelo assistente → **Finalizar**.
8. Consultar: `SELECT * FROM TELEMETRIA_FARM;` (Ctrl+Enter).

## Prints de tela (Oracle)

Adicione as imagens em [`docs/oracle/`](docs/oracle/) conforme o [checklist](docs/oracle/README.md). Abaixo, referencias que passam a funcionar quando os arquivos PNG estiverem na pasta:

### Conexao

![Conexao Oracle FIAP](docs/oracle/01-conexao.png)

### Importacao de dados

![Assistente Importa Dados](docs/oracle/02-importacao-wizard.png)

![Tabela TELEMETRIA_FARM criada](docs/oracle/03-tabela-criada.png)

### Consulta SELECT *

![SELECT * FROM TELEMETRIA_FARM](docs/oracle/04-select-all.png)

### Consultas adicionais

![Consultas SQL](docs/oracle/05-consultas-sql.png)

## Consultas SQL

Arquivo completo: [`sql/consultas.sql`](sql/consultas.sql)

Exemplos executados no SQL Developer:

```sql
-- Todos os registros
SELECT * FROM TELEMETRIA_FARM;

-- Bomba ligada
SELECT UMIDADE, PH_SIM, N, P, K, BOMBA_ESP
FROM TELEMETRIA_FARM
WHERE BOMBA_ESP = 1;

-- Estatisticas
SELECT
    ROUND(AVG(UMIDADE), 2) AS media_umidade,
    MIN(UMIDADE) AS min_umidade,
    MAX(UMIDADE) AS max_umidade
FROM TELEMETRIA_FARM;
```

## Codigo utilizado

### Python (validacao local)

Na pasta `fase3/cap1`:

```bash
python3 scripts/validar_telemetria.py
```

Compara totais e medias do CSV com o que voce obtem nas consultas Oracle.

### C++ / Arduino (origem dos dados — Fase 2)

O firmware em [`fase2/cap1/wokwi/sketch.ino`](../../fase2/cap1/wokwi/sketch.ino) imprime no Serial linhas no formato:

`CSV;umidade,ph_sim,N,P,K,bomba`

Esses valores foram consolidados em `data/telemetria_exemplo.csv` e importados para o Oracle.

## Relacao com a Fase 2

| Fase 2 | Fase 3 |
|--------|--------|
| Coleta/simulacao (Wokwi + ESP32) | Persistencia relacional |
| Export CSV / analise R (Ir além) | Importacao Oracle + consultas SQL |
| Decisao de irrigacao no firmware | Consultas sobre `BOMBA_ESP` e regras de umidade/pH |

## Barema (entrega obrigatoria)

| Criterio | Onde esta evidenciado |
|----------|----------------------|
| Organizacao do repositorio | Estrutura `data/`, `sql/`, `scripts/`, `docs/oracle/` |
| Documentacao (README + prints) | Este arquivo + imagens em `docs/oracle/` |
| Carga de dados no Oracle | Prints de importacao + `SELECT *` |
| Consultas SQL | [`sql/consultas.sql`](sql/consultas.sql) + print `05-consultas-sql.png` |

---

## Ir Além 1 — Dashboard (Streamlit)

Visualiza **umidade**, **pH**, **N/P/K**, **status da bomba** e **sugestoes de irrigacao** com base na telemetria da Fase 2. Inclui sliders de chuva/temperatura e comparacao com perfil de **cafe** do dataset agricola.

### Executar

```bash
cd fase3/cap1
source .venv/bin/activate   # se ainda nao criou: python3 -m venv .venv
pip install -r requirements.txt
streamlit run dashboard/app.py
```

Documentacao: [`dashboard/README.md`](dashboard/README.md)

### Prints

Coloque capturas em [`docs/dashboard/`](docs/dashboard/) (`01-telemetria.png`, `02-sugestao.png`, `03-perfil-cafe.png`).

![Dashboard telemetria](docs/dashboard/01-telemetria.png)

---

## Ir Além 2 — Machine Learning (Jupyter)

Notebook: [`notebooks/SamuelLima_RM572084_fase3_cap1.ipynb`](notebooks/SamuelLima_RM572084_fase3_cap1.ipynb)

- EDA com 6 graficos
- Perfil ideal: **coffee**, **rice**, **maize**
- 5 modelos: LogisticRegression, RandomForest, SVC, KNeighbors, GaussianNB
- Metricas: accuracy, F1 macro, matriz de confusao

### Executar

```bash
cd fase3/cap1
source .venv/bin/activate
pip install -r requirements-ml.txt   # ou ja instalou tudo com requirements.txt + requirements-ml.txt
cd notebooks
jupyter notebook SamuelLima_RM572084_fase3_cap1.ipynb
```

---

## Barema Ir Além (referencia)

| Ir Além | Criterio | Evidencia |
|---------|----------|-----------|
| 1 | ≥ 3 variaveis + graficos | `dashboard/app.py` aba Telemetria |
| 1 | Integracao Fase 2 | `data/telemetria_exemplo.csv` |
| 1 | README + prints | `dashboard/README.md`, `docs/dashboard/` |
| 2 | ≥ 5 graficos EDA | Notebook secoes 2 |
| 2 | 3 culturas | Notebook secao 3 (coffee, rice, maize) |
| 2 | 5 modelos + metricas | Notebook secoes 4–5 |

## Licenca de uso

Projeto academico FIAP / FarmTech Solutions — uso educacional.
