# Dashboard — Ir Além 1

Visualizacao da telemetria da Fase 2 e sugestoes de irrigacao (Streamlit + Plotly).

## Requisitos

```bash
cd fase3/cap1
python3 -m venv .venv          # uma vez
source .venv/bin/activate
pip install -r requirements.txt
```

## Executar

```bash
source .venv/bin/activate      # a partir de fase3/cap1
streamlit run dashboard/app.py
```

Abra o endereco exibido no terminal (geralmente `http://localhost:8501`).

## Abas

| Aba | Conteudo |
|-----|----------|
| **Telemetria** | Umidade, pH, N/P/K, status da bomba; graficos e tabela |
| **Sugestao de irrigacao** | Regras do firmware ESP32 + sliders de chuva/temperatura |
| **Perfil cafe** | Medianas de `produtos_agricolas.csv` (label=coffee) vs ultima leitura |

## Regra de clima (didatica)

- Chuva prevista >= 80 mm → adiar irrigacao
- Temperatura < 5 C → adiar irrigacao

## Prints para entrega

Coloque capturas em [`docs/dashboard/`](../docs/dashboard/) conforme o checklist.

## Dados

- [`../data/telemetria_exemplo.csv`](../data/telemetria_exemplo.csv)
- [`../data/produtos_agricolas.csv`](../data/produtos_agricolas.csv) (aba Perfil cafe)
