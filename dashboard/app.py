"""
FarmTech Solutions — Ir Além 1: dashboard de telemetria e irrigacao.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

BASE = Path(__file__).resolve().parent.parent
TELEMETRIA_PATH = BASE / "data" / "telemetria_exemplo.csv"
PRODUTOS_PATH = BASE / "data" / "produtos_agricolas.csv"

UMIDADE_LIGA = 45.0
UMIDADE_DESLIGA = 55.0
CHUVA_ADIAR_MM = 80.0


def ph_faixa(n: int, p: int, k: int) -> tuple[float, float]:
    if n == 1 and p == 1 and k == 1:
        return 5.0, 7.0
    return 5.5, 6.5


def ph_ok(ph: float, n: int, p: int, k: int) -> bool:
    ph_min, ph_max = ph_faixa(n, p, k)
    return ph_min <= ph <= ph_max


def sugerir_irrigacao(
    umidade: float,
    ph: float,
    n: int,
    p: int,
    k: int,
    bomba_atual: int,
    chuva_mm: float,
    temp_c: float,
) -> tuple[str, str]:
    """Retorna (decisao, motivo) alinhado ao firmware Fase 2 + clima didatico."""
    if chuva_mm >= CHUVA_ADIAR_MM:
        return (
            "Adiar irrigacao",
            f"Chuva prevista ({chuva_mm:.0f} mm) >= {CHUVA_ADIAR_MM:.0f} mm — economia de agua.",
        )
    if temp_c < 5:
        return ("Adiar irrigacao", f"Temperatura muito baixa ({temp_c:.1f} C) — risco de geada/stress.")

    if not ph_ok(ph, n, p, k):
        ph_min, ph_max = ph_faixa(n, p, k)
        return (
            "Nao irrigar",
            f"pH {ph:.2f} fora da faixa [{ph_min:.1f}, {ph_max:.1f}] para o estado NPK atual.",
        )

    if umidade < UMIDADE_LIGA:
        return ("Irrigar", f"Umidade {umidade:.1f}% abaixo de {UMIDADE_LIGA:.0f}% e pH adequado.")
    if bomba_atual == 1 and umidade < UMIDADE_DESLIGA:
        return (
            "Manter irrigacao",
            f"Bomba ligada; umidade {umidade:.1f}% ainda abaixo de {UMIDADE_DESLIGA:.0f}% (histerese).",
        )
    return ("Nao irrigar", f"Umidade {umidade:.1f}% acima do limiar de ligar ({UMIDADE_LIGA:.0f}%).")


@st.cache_data
def carregar_telemetria() -> pd.DataFrame:
    df = pd.read_csv(TELEMETRIA_PATH)
    df["indice"] = range(1, len(df) + 1)
    df["bomba_label"] = df["bomba_esp"].map({1: "Ligada", 0: "Desligada"})
    return df


@st.cache_data
def perfil_cafe() -> pd.Series:
    agro = pd.read_csv(PRODUTOS_PATH)
    cafe = agro[agro["label"] == "coffee"]
    return cafe[["humidity", "ph", "N", "P", "K", "temperature", "rainfall"]].median()


def tab_telemetria(df: pd.DataFrame) -> None:
    st.subheader("Telemetria — Fase 2 / Oracle")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Media umidade (%)", f"{df['umidade'].mean():.1f}")
    c2.metric("Media pH sim.", f"{df['ph_sim'].mean():.2f}")
    c3.metric("Bomba ligada", f"{(df['bomba_esp'] == 1).sum()} / {len(df)}")
    c4.metric("NPK todos OK", f"{((df['N'] == 1) & (df['P'] == 1) & (df['K'] == 1)).sum()} leituras")

    fig_u = px.line(df, x="indice", y="umidade", markers=True, title="Umidade (%)")
    fig_u.add_hline(y=UMIDADE_LIGA, line_dash="dash", annotation_text="Liga 45%")
    fig_u.add_hline(y=UMIDADE_DESLIGA, line_dash="dot", annotation_text="Desliga 55%")
    st.plotly_chart(fig_u, use_container_width=True)

    fig_ph = px.line(df, x="indice", y="ph_sim", markers=True, title="pH simulado")
    st.plotly_chart(fig_ph, use_container_width=True)

    fig_bomba = px.bar(
        df,
        x="indice",
        y="bomba_esp",
        color="bomba_label",
        title="Status da bomba (irrigacao)",
        labels={"bomba_esp": "Bomba", "indice": "Leitura"},
    )
    st.plotly_chart(fig_bomba, use_container_width=True)

    npk = df[["indice", "N", "P", "K"]].melt(id_vars="indice", var_name="Nutriente", value_name="Adequado")
    npk["Adequado"] = npk["Adequado"].map({1: "Sim", 0: "Nao"})
    fig_npk = px.bar(
        npk,
        x="indice",
        y="Nutriente",
        color="Adequado",
        title="N, P e K por leitura",
        category_orders={"Adequado": ["Sim", "Nao"]},
    )
    st.plotly_chart(fig_npk, use_container_width=True)

    st.dataframe(df, use_container_width=True, hide_index=True)


def tab_sugestao(df: pd.DataFrame) -> None:
    st.subheader("Sugestao de irrigacao")
    st.caption("Regras alinhadas ao firmware ESP32 ([fase2/cap1/wokwi/sketch.ino](../../fase2/cap1/wokwi/sketch.ino)).")

    idx = st.selectbox(
        "Leitura para analise",
        options=df["indice"].tolist(),
        index=len(df) - 1,
        format_func=lambda i: f"Leitura {i}",
    )
    row = df[df["indice"] == idx].iloc[0]

    st.sidebar.header("Clima (simulacao)")
    chuva = st.sidebar.slider("Chuva prevista (mm)", 0.0, 300.0, 20.0, 5.0)
    temp = st.sidebar.slider("Temperatura (C)", -5.0, 45.0, 24.0, 0.5)

    decisao, motivo = sugerir_irrigacao(
        float(row["umidade"]),
        float(row["ph_sim"]),
        int(row["N"]),
        int(row["P"]),
        int(row["K"]),
        int(row["bomba_esp"]),
        chuva,
        temp,
    )

    m1, m2, m3 = st.columns(3)
    m1.metric("Umidade", f"{row['umidade']:.1f}%")
    m2.metric("pH", f"{row['ph_sim']:.2f}")
    m3.metric("Bomba ESP32", "Ligada" if row["bomba_esp"] == 1 else "Desligada")

    if decisao.startswith("Irrigar") or decisao == "Manter irrigacao":
        st.success(f"**{decisao}** — {motivo}")
    elif decisao == "Adiar irrigacao":
        st.warning(f"**{decisao}** — {motivo}")
    else:
        st.info(f"**{decisao}** — {motivo}")

    ph_min, ph_max = ph_faixa(int(row["N"]), int(row["P"]), int(row["K"]))
    st.write(
        f"Faixa de pH aceita para esta leitura: **{ph_min:.1f} a {ph_max:.1f}**. "
        f"N={row['N']}, P={row['P']}, K={row['K']}."
    )

    sugestoes = []
    for _, r in df.iterrows():
        d, m = sugerir_irrigacao(
            float(r["umidade"]),
            float(r["ph_sim"]),
            int(r["N"]),
            int(r["P"]),
            int(r["K"]),
            int(r["bomba_esp"]),
            chuva,
            temp,
        )
        sugestoes.append({"indice": r["indice"], "decisao": d, "motivo": m, "bomba_esp": r["bomba_esp"]})
    st.dataframe(pd.DataFrame(sugestoes), use_container_width=True, hide_index=True)


def tab_perfil_cafe(df: pd.DataFrame) -> None:
    st.subheader("Referencia — perfil tipico de cafe (dataset agricola)")
    med = perfil_cafe()
    ult = df.iloc[-1]

    comparacao = pd.DataFrame(
        {
            "Variavel": ["Umidade (%)", "pH", "N", "P", "K"],
            "Telemetria (ultima)": [ult["umidade"], ult["ph_sim"], ult["N"], ult["P"], ult["K"]],
            "Cafe — mediana dataset": [
                med["humidity"],
                med["ph"],
                med["N"],
                med["P"],
                med["K"],
            ],
        }
    )
    st.dataframe(comparacao, use_container_width=True, hide_index=True)
    st.caption(
        "Telemetria usa N/P/K binarios (0/1); o dataset agricola usa niveis numericos. "
        "Comparacao didatica — ver [data/README.md](../data/README.md)."
    )

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Ultima telemetria",
            x=["Umidade", "pH", "N", "P", "K"],
            y=[ult["umidade"], ult["ph_sim"], ult["N"], ult["P"], ult["K"]],
        )
    )
    fig.add_trace(
        go.Bar(
            name="Cafe (mediana)",
            x=["Umidade", "pH", "N", "P", "K"],
            y=[med["humidity"], med["ph"], med["N"] / 50, med["P"] / 50, med["K"] / 50],
        )
    )
    fig.update_layout(
        title="Comparacao (N,P,K do dataset escalados /50 para visualizacao)",
        barmode="group",
    )
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    c1.metric("Temp. mediana cafe (dataset)", f"{med['temperature']:.1f} C")
    c2.metric("Chuva mediana cafe (dataset)", f"{med['rainfall']:.1f} mm")


def main() -> None:
    st.set_page_config(page_title="FarmTech Dashboard", page_icon="🌱", layout="wide")
    st.title("FarmTech Solutions — Dashboard de irrigacao")
    st.markdown("Ir Além 1 — telemetria Fase 2 + sugestoes e referencia de cafe.")

    df = carregar_telemetria()
    tab1, tab2, tab3 = st.tabs(["Telemetria", "Sugestao de irrigacao", "Perfil cafe"])

    with tab1:
        tab_telemetria(df)
    with tab2:
        tab_sugestao(df)
    with tab3:
        tab_perfil_cafe(df)


if __name__ == "__main__":
    main()
