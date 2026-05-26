import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# ==================================================
# CONFIGURAÇÃO DA PÁGINA
# ==================================================

st.set_page_config(
    page_title="Relatório Inteligente de Pranchas",
    layout="wide"
)

st.title("🚛 RELATÓRIO INTELIGENTE DE PRANCHAS")

st.markdown("Faça upload da planilha Excel")

# ==================================================
# FUNÇÃO FORMATAR TEMPO
# ==================================================

def formatar_tempo(horas):

    if pd.isna(horas):
        return "-"

    total_segundos = int(horas * 3600)

    horas_formatadas = total_segundos // 3600

    minutos = (total_segundos % 3600) // 60

    segundos = total_segundos % 60

    return f"{horas_formatadas:02}:{minutos:02}:{segundos:02}"

# ==================================================
# UPLOAD
# ==================================================

arquivo = st.file_uploader(
    "Selecione a planilha",
    type=["xlsx"]
)

# ==================================================
# PROCESSAMENTO
# ==================================================

if arquivo is not None:

    # ==================================================
    # LEITURA DA PLANILHA
    # ==================================================

    df = pd.read_excel(arquivo)

    # ==================================================
    # LIMPAR COLUNAS
    # ==================================================

    df.columns = (
        df.columns
        .str.strip()
        .str.upper()
    )

    st.success("✅ Planilha carregada com sucesso!")

    # ==================================================
    # MOSTRAR COLUNAS
    # ==================================================

    with st.expander("📋 Ver colunas da planilha"):
        st.write(df.columns.tolist())

    # ==================================================
    # DEFINIÇÃO DAS COLUNAS
    # ==================================================

    COLUNA_PRANCHA = "CÓDIGO PRANCHA"

    COLUNA_KM = "TOTAL KM"

    COLUNA_SAIDA_BASE = "HORA SAÍDA BASE"

    COLUNA_CHEGADA = "HORA CHEGADA FAZENDA"

    COLUNA_INICIO_TRANSPORTE = "HORA INICIAL TRANSPORTE"

    COLUNA_FIM_TRANSPORTE = "HORA FIM TRANSPORTE"

    COLUNA_FINAL = "HORA ENCERRAMENTO NA BASE"

    # ==================================================
    # CONVERTER DATAS
    # ==================================================

    df[COLUNA_SAIDA_BASE] = pd.to_datetime(
        df[COLUNA_SAIDA_BASE],
        errors="coerce"
    )

    df[COLUNA_CHEGADA] = pd.to_datetime(
        df[COLUNA_CHEGADA],
        errors="coerce"
    )

    df[COLUNA_INICIO_TRANSPORTE] = pd.to_datetime(
        df[COLUNA_INICIO_TRANSPORTE],
        errors="coerce"
    )

    df[COLUNA_FIM_TRANSPORTE] = pd.to_datetime(
        df[COLUNA_FIM_TRANSPORTE],
        errors="coerce"
    )

    df[COLUNA_FINAL] = pd.to_datetime(
        df[COLUNA_FINAL],
        errors="coerce"
    )

    # ==================================================
    # TEMPO TOTAL OPERAÇÃO
    # SAÍDA BASE -> RETORNO BASE
    # ==================================================

    df["TEMPO_TOTAL"] = (
        df[COLUNA_FINAL] - df[COLUNA_SAIDA_BASE]
    ).dt.total_seconds() / 3600

    # ==================================================
    # TEMPO ESPERA
    # CHEGADA FAZENDA -> INÍCIO TRANSPORTE
    # ==================================================

    df["TEMPO_ESPERA"] = (
        df[COLUNA_INICIO_TRANSPORTE] - df[COLUNA_CHEGADA]
    ).dt.total_seconds() / 3600

    # ==================================================
    # TEMPO TRANSPORTE
    # ==================================================

    df["TEMPO_TRANSPORTE"] = (
        df[COLUNA_FIM_TRANSPORTE] - df[COLUNA_INICIO_TRANSPORTE]
    ).dt.total_seconds() / 3600

    # ==================================================
    # TEMPO RETORNO
    # ==================================================

    df["TEMPO_RETORNO"] = (
        df[COLUNA_FINAL] - df[COLUNA_FIM_TRANSPORTE]
    ).dt.total_seconds() / 3600

    # ==================================================
    # FILTRO PRANCHA
    # ==================================================

    st.sidebar.title("🔎 FILTROS")

    lista_pranchas = sorted(
        df[COLUNA_PRANCHA]
        .dropna()
        .unique()
    )

    prancha_selecionada = st.sidebar.multiselect(
        "Selecione a prancha",
        lista_pranchas,
        default=lista_pranchas
    )

    # ==================================================
    # FILTRAR DADOS
    # ==================================================

    df_filtrado = df[
        df[COLUNA_PRANCHA]
        .isin(prancha_selecionada)
    ]

    # ==================================================
    # AGRUPAMENTOS
    # ==================================================

    km_por_prancha = (
        df_filtrado.groupby(COLUNA_PRANCHA)[COLUNA_KM]
        .sum()
        .sort_values(ascending=False)
    )

    viagens_por_prancha = (
        df_filtrado.groupby(COLUNA_PRANCHA)
        .size()
        .sort_values(ascending=False)
    )

    media_tempo_total = (
        df_filtrado.groupby(COLUNA_PRANCHA)["TEMPO_TOTAL"]
        .mean()
        .sort_values(ascending=False)
    )

    media_espera = (
        df_filtrado.groupby(COLUNA_PRANCHA)["TEMPO_ESPERA"]
        .mean()
        .sort_values(ascending=False)
    )

    media_transporte = (
        df_filtrado.groupby(COLUNA_PRANCHA)["TEMPO_TRANSPORTE"]
        .mean()
        .sort_values(ascending=False)
    )

    media_retorno = (
        df_filtrado.groupby(COLUNA_PRANCHA)["TEMPO_RETORNO"]
        .mean()
        .sort_values(ascending=False)
    )

    # ==================================================
    # INDICADORES
    # ==================================================

    prancha_top = km_por_prancha.idxmax()

    km_top = km_por_prancha.max()

    total_km = df_filtrado[COLUNA_KM].sum()

    total_viagens = len(df_filtrado)

    media_espera_geral = df_filtrado["TEMPO_ESPERA"].mean()

    media_total_geral = df_filtrado["TEMPO_TOTAL"].mean()

    # ==================================================
    # CARDS
    # ==================================================

    st.subheader("📊 Indicadores")

    c1, c2, c3, c4, c5, c6 = st.columns(6)

    with c1:
        st.metric(
            "🏆 Prancha Top",
            prancha_top
        )

    with c2:
        st.metric(
            "🚛 Maior KM",
            f"{km_top:,.0f} KM"
        )

    with c3:
        st.metric(
            "📍 KM Total",
            f"{total_km:,.0f} KM"
        )

    with c4:
        st.metric(
            "📦 Total Viagens",
            total_viagens
        )

    with c5:
        st.metric(
            "⏳ Média Espera",
            formatar_tempo(media_espera_geral)
        )

    with c6:
        st.metric(
            "🕒 Média Operação",
            formatar_tempo(media_total_geral)
        )

    # ==================================================
    # TABELA KM
    # ==================================================

    st.subheader("🚛 KM Rodado por Prancha")

    tabela_km = (
        km_por_prancha
        .reset_index()
        .rename(columns={
            COLUNA_PRANCHA: "PRANCHA",
            COLUNA_KM: "KM TOTAL"
        })
    )

    st.dataframe(
        tabela_km,
        use_container_width=True
    )

    # ==================================================
    # TABELA VIAGENS
    # ==================================================

    st.subheader("📦 Quantidade de Viagens")

    tabela_viagens = (
        viagens_por_prancha
        .reset_index()
        .rename(columns={
            COLUNA_PRANCHA: "PRANCHA",
            0: "TOTAL VIAGENS"
        })
    )

    st.dataframe(
        tabela_viagens,
        use_container_width=True
    )

    # ==================================================
    # TABELA TEMPO TOTAL
    # ==================================================

    st.subheader("🕒 Média Tempo Operação")

    tabela_tempo = (
        media_tempo_total
        .reset_index()
        .rename(columns={
            COLUNA_PRANCHA: "PRANCHA",
            "TEMPO_TOTAL": "MÉDIA"
        })
    )

    tabela_tempo["MÉDIA"] = tabela_tempo["MÉDIA"].apply(
        formatar_tempo
    )

    st.dataframe(
        tabela_tempo,
        use_container_width=True
    )

    # ==================================================
    # TABELA TEMPO ESPERA
    # ==================================================

    st.subheader("⏳ Média Tempo Espera")

    tabela_espera = (
        media_espera
        .reset_index()
        .rename(columns={
            COLUNA_PRANCHA: "PRANCHA",
            "TEMPO_ESPERA": "MÉDIA ESPERA"
        })
    )

    tabela_espera["MÉDIA ESPERA"] = tabela_espera[
        "MÉDIA ESPERA"
    ].apply(formatar_tempo)

    st.dataframe(
        tabela_espera,
        use_container_width=True
    )

    # ==================================================
    # TABELA TEMPO TRANSPORTE
    # ==================================================

    st.subheader("🚚 Média Tempo Transporte")

    tabela_transporte = (
        media_transporte
        .reset_index()
        .rename(columns={
            COLUNA_PRANCHA: "PRANCHA",
            "TEMPO_TRANSPORTE": "MÉDIA TRANSPORTE"
        })
    )

    tabela_transporte["MÉDIA TRANSPORTE"] = tabela_transporte[
        "MÉDIA TRANSPORTE"
    ].apply(formatar_tempo)

    st.dataframe(
        tabela_transporte,
        use_container_width=True
    )

    # ==================================================
    # TABELA TEMPO RETORNO
    # ==================================================

    st.subheader("↩️ Média Tempo Retorno")

    tabela_retorno = (
        media_retorno
        .reset_index()
        .rename(columns={
            COLUNA_PRANCHA: "PRANCHA",
            "TEMPO_RETORNO": "MÉDIA RETORNO"
        })
    )

    tabela_retorno["MÉDIA RETORNO"] = tabela_retorno[
        "MÉDIA RETORNO"
    ].apply(formatar_tempo)

    st.dataframe(
        tabela_retorno,
        use_container_width=True
    )

    # ==================================================
    # GRÁFICO KM
    # ==================================================

    st.subheader("📈 KM por Prancha")

    fig, ax = plt.subplots(figsize=(14, 6))

    km_por_prancha.plot(
        kind="bar",
        ax=ax
    )

    ax.set_ylabel("KM")

    plt.xticks(rotation=45)

    st.pyplot(fig)

    # ==================================================
    # GRÁFICO VIAGENS
    # ==================================================

    st.subheader("📈 Quantidade de Viagens")

    fig2, ax2 = plt.subplots(figsize=(14, 6))

    viagens_por_prancha.plot(
        kind="bar",
        ax=ax2
    )

    ax2.set_ylabel("Viagens")

    plt.xticks(rotation=45)

    st.pyplot(fig2)

    # ==================================================
    # GRÁFICO TEMPO ESPERA
    # ==================================================

    st.subheader("📈 Tempo Médio Espera")

    fig3, ax3 = plt.subplots(figsize=(14, 6))

    media_espera.plot(
        kind="bar",
        ax=ax3
    )

    ax3.set_ylabel("Horas")

    plt.xticks(rotation=45)

    st.pyplot(fig3)

    # ==================================================
    # DADOS COMPLETOS
    # ==================================================

    st.subheader("📄 Dados completos")

    st.dataframe(
        df_filtrado,
        use_container_width=True,
        height=500
    )