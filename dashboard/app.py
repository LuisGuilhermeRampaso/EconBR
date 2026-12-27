import os
import duckdb
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="BR ECON · TERMINAL",
    page_icon="▪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@300;400;500;600&display=swap');

*, *::before, *::after { box-sizing: border-box; }

/* Conteúdo principal — fundo claro */
html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif !important;
    background-color: #f5f4f0 !important;
    color: #1a1a1a !important;
}
[data-testid] { background-color: transparent !important; }

#MainMenu, footer, header, [data-testid="stToolbar"],
[data-testid="stDecoration"], .stDeployButton { display: none !important; }

[data-testid="stSidebarCollapsedControl"],
[data-testid="stSidebarCollapseButton"],
button[data-testid="collapsedControl"] { display: none !important; }

.block-container { padding: 0 !important; max-width: 100% !important; }

/* ── Sidebar escura ── */
section[data-testid="stSidebar"] {
    background-color: #111118 !important;
    border-right: none !important;
    padding-top: 0 !important;
    min-width: 200px !important;
}
section[data-testid="stSidebar"] > div { padding-top: 0 !important; background: #111118 !important; }
section[data-testid="stSidebar"] * { background: transparent !important; }

.stRadio > div { gap: 0 !important; }
.stRadio label {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 10px !important;
    font-weight: 500 !important;
    letter-spacing: 0.14em !important;
    text-transform: uppercase !important;
    color: #aaa !important;
    padding: 10px 22px !important;
    border-left: 2px solid transparent !important;
    margin: 0 !important;
    transition: color 0.12s, border-color 0.12s !important;
    cursor: pointer !important;
    display: block !important;
    background: transparent !important;
}
.stRadio label:hover { color: #e8590c !important; border-left-color: #e8590c !important; background: rgba(232,89,12,0.04) !important; }
.stRadio label[data-checked="true"] {
    color: #e8590c !important;
    border-left-color: #e8590c !important;
    background: rgba(232,89,12,0.07) !important;
}
.stRadio label span:first-child { display: none !important; }
/* Remove padding extra do container do radio */
.stRadio { padding: 0 !important; }
[data-testid="stWidgetLabel"] { display: none !important; }

.stSlider { padding: 0 !important; }
.stSlider span { font-size: 10px !important; color: #aaa !important; }

/* ── Header bar ── */
.term-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 13px 24px;
    border-bottom: 1px solid #e0ddd6;
    background: #fff;
}
.term-title {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: #e8590c;
}
.term-meta {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 9px;
    letter-spacing: 0.12em;
    color: #aaa;
    text-transform: uppercase;
}
.term-dot {
    display: inline-block;
    width: 5px; height: 5px;
    border-radius: 50%;
    background: #22c55e;
    margin-right: 7px;
    vertical-align: middle;
    animation: blink 2s infinite;
}
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.2} }

/* ── KPI grid ── */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0;
    background: #fff;
    border-bottom: 1px solid #e0ddd6;
}
.kpi-card {
    padding: 22px 26px;
    border-right: 1px solid #e0ddd6;
}
.kpi-card:last-child { border-right: none; }
.kpi-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 9px;
    font-weight: 500;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #aaa;
    margin-bottom: 10px;
}
.kpi-value {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 34px;
    font-weight: 500;
    letter-spacing: -0.02em;
    color: #111;
    line-height: 1;
    font-variant-numeric: tabular-nums;
}
.kpi-value .unit { font-size: 16px; color: #bbb; font-weight: 400; }
.kpi-value.up   { color: #16a34a; }
.kpi-value.down { color: #dc2626; }
.kpi-value.warn { color: #e8590c; }
.kpi-sub {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 9px;
    color: #bbb;
    margin-top: 9px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}

/* ── Section label ── */
.section-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 9px;
    font-weight: 500;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: #aaa;
    padding: 11px 24px;
    background: #fff;
    border-bottom: 1px solid #e0ddd6;
    border-top: 1px solid #e0ddd6;
}

/* ── Content pages ── */
.page-wrap {
    padding: 32px 44px;
    max-width: 820px;
    background: #f5f4f0;
}
.page-wrap h3 {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 10px !important;
    letter-spacing: 0.2em !important;
    text-transform: uppercase !important;
    color: #e8590c !important;
    font-weight: 500 !important;
    margin: 2.5rem 0 1rem !important;
    padding-bottom: 10px !important;
    border-bottom: 1px solid #e0ddd6 !important;
}
.page-wrap p, .page-wrap li {
    font-size: 15px !important;
    line-height: 1.8 !important;
    color: #444 !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
    font-weight: 400 !important;
    margin-bottom: 0.8rem !important;
}
.page-wrap strong { color: #111 !important; font-weight: 600 !important; }
.page-wrap table { width: 100%; border-collapse: collapse; margin: 1.25rem 0; }
.page-wrap th {
    text-align: left;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 9px;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #aaa;
    padding: 9px 14px;
    border-bottom: 1px solid #ddd;
    font-weight: 500;
    background: #f5f4f0;
}
.page-wrap td {
    padding: 11px 14px;
    border-bottom: 1px solid #ece9e3;
    color: #555;
    font-size: 13px;
    font-family: 'IBM Plex Sans', sans-serif !important;
}
.page-wrap td:first-child { color: #111; font-weight: 500; }
.page-wrap code {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 11px !important;
    color: #e8590c !important;
    background: #fff !important;
    padding: 2px 6px !important;
    border: 1px solid #e0ddd6 !important;
}

/* Sidebar labels */
.sidebar-section {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 8px;
    letter-spacing: 0.3em;
    text-transform: uppercase;
    color: #333;
    padding: 22px 22px 10px;
}

/* hr dentro da sidebar não deve aparecer */
section[data-testid="stSidebar"] hr { display: none !important; }
/* hr no conteúdo principal */
.block-container hr { border: none !important; border-top: 1px solid #e0ddd6 !important; margin: 0 !important; }

.js-plotly-plot .plotly, .js-plotly-plot .plotly .main-svg { background: transparent !important; }
[data-testid="element-container"] { padding: 0 !important; }

/* Number inputs na sidebar */
section[data-testid="stSidebar"] [data-testid="stNumberInput"] input {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    color: #e8590c !important;
    background: #1a1a24 !important;
    border: 1px solid #2a2a38 !important;
    border-radius: 0 !important;
    padding: 6px 10px !important;
    text-align: center !important;
}
section[data-testid="stSidebar"] [data-testid="stNumberInput"] input:focus {
    border-color: #e8590c !important;
    box-shadow: none !important;
    outline: none !important;
}
section[data-testid="stSidebar"] label[data-testid="stWidgetLabel"] {
    display: block !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 8px !important;
    letter-spacing: 0.16em !important;
    text-transform: uppercase !important;
    color: #444 !important;
    margin-bottom: 4px !important;
}
/* Esconde setas +/- do number input */
section[data-testid="stSidebar"] button[data-testid="stNumberInputStepDown"],
section[data-testid="stSidebar"] button[data-testid="stNumberInputStepUp"] {
    display: none !important;
}
section[data-testid="stSidebar"] [data-testid="stNumberInput"] {
    padding: 0 22px !important;
    margin-bottom: 16px !important;
}
</style>
""", unsafe_allow_html=True)

# ── DATA ──────────────────────────────────────────────────────────────────────

@st.cache_resource
def get_connection():
    token = None
    try:
        token = st.secrets["MOTHERDUCK_TOKEN"]
    except Exception:
        token = os.getenv("MOTHERDUCK_TOKEN")
    if not token:
        st.error("MOTHERDUCK_TOKEN não encontrado.")
        st.stop()
    return duckdb.connect(f"md:economia_brasil?motherduck_token={token}")


@st.cache_data(ttl=3600)
def load_data() -> pd.DataFrame:
    con = get_connection()
    df = con.execute("SELECT * FROM marts.mart_economia_brasil ORDER BY mes").df()
    df["mes"] = pd.to_datetime(df["mes"])
    return df


@st.cache_data(ttl=3600)
def load_kpis() -> dict:
    con = get_connection()
    meta_selic = con.execute(
        "SELECT valor FROM raw.bcb_meta_selic ORDER BY data DESC LIMIT 1"
    ).df().iloc[0]["valor"]
    cambio = con.execute(
        "SELECT valor FROM raw.bcb_cambio_usd ORDER BY data DESC LIMIT 1"
    ).df().iloc[0]["valor"]
    desemp = con.execute(
        "SELECT valor FROM raw.ibge_desemprego ORDER BY data DESC LIMIT 1"
    ).df().iloc[0]["valor"]
    return {"meta_selic": meta_selic, "cambio": cambio, "desemprego": desemp}


# ── PLOTLY THEME ──────────────────────────────────────────────────────────────

CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="IBM Plex Mono", size=9, color="#aaa"),
    margin=dict(l=12, r=12, t=36, b=8),
    height=220,
    hovermode="x unified",
    hoverlabel=dict(
        bgcolor="#fff",
        bordercolor="#e0ddd6",
        font=dict(family="IBM Plex Mono", size=10, color="#111"),
    ),
    xaxis=dict(
        showgrid=False,
        zeroline=False,
        tickfont=dict(size=8, color="#bbb"),
        tickcolor="#e0ddd6",
        linecolor="#e0ddd6",
        showline=True,
    ),
    yaxis=dict(
        showgrid=True,
        gridcolor="#ece9e3",
        gridwidth=1,
        zeroline=False,
        tickfont=dict(size=8, color="#bbb"),
        tickcolor="rgba(0,0,0,0)",
        linecolor="rgba(0,0,0,0)",
        side="right",
    ),
    legend=dict(
        font=dict(size=8, color="#aaa"),
        bgcolor="rgba(0,0,0,0)",
        bordercolor="rgba(0,0,0,0)",
    ),
    title=dict(
        font=dict(size=9, color="#aaa", family="IBM Plex Mono"),
        x=0.0,
        xanchor="left",
        pad=dict(l=0, t=0),
    ),
)

PALETTE = {
    "selic":      "#e8590c",
    "ipca":       "#dc2626",
    "cambio":     "#16a34a",
    "desemprego": "#7c3aed",
}


def make_line(df, x, y, color, name, title, suffix="%"):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df[x], y=df[y],
        mode="lines",
        name=name,
        line=dict(color=color, width=1.5, shape="spline", smoothing=0.3),
        hovertemplate=f"%{{y:.2f}}{suffix}<extra></extra>",
    ))
    layout = {**CHART_LAYOUT, "title": dict(**CHART_LAYOUT["title"], text=title)}
    fig.update_layout(**layout)
    fig.update_yaxes(ticksuffix=suffix)
    return fig


def make_bar(df, x, y, color, title, suffix="%"):
    colors = [color if v >= 0 else "#ff3344" for v in df[y]]
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df[x], y=df[y],
        marker_color=colors,
        marker_line_width=0,
        name="IPCA",
        hovertemplate=f"%{{y:.2f}}{suffix}<extra></extra>",
    ))
    layout = {**CHART_LAYOUT, "title": dict(**CHART_LAYOUT["title"], text=title)}
    fig.update_layout(**layout, bargap=0.15)
    fig.update_yaxes(ticksuffix=suffix)
    return fig


# ── SIDEBAR ───────────────────────────────────────────────────────────────────

st.sidebar.markdown("""
<div style="padding:28px 22px 16px;
            font-family:'IBM Plex Mono',monospace;
            font-size:9px; font-weight:600;
            letter-spacing:0.28em; text-transform:uppercase;
            color:#e8590c; border-bottom:1px solid #222230;
            margin-bottom:8px">
    BR ECON · TERMINAL
</div>
""", unsafe_allow_html=True)

pagina = st.sidebar.radio(
    "",
    ["DASHBOARD", "INDICADORES", "PROJETO"],
    label_visibility="collapsed",
)

# ── LOAD DATA ─────────────────────────────────────────────────────────────────

df_full = load_data()
kpis = load_kpis()
now = datetime.now().strftime("%Y-%m-%d  %H:%M")
ultima = df_full["mes"].max().strftime("%Y-%m")

# ══════════════════════════════════════════════════════════════════════════════
if pagina == "DASHBOARD":
# ══════════════════════════════════════════════════════════════════════════════

    # Period filter
    ano_min = int(df_full["mes"].dt.year.min())
    ano_max = int(df_full["mes"].dt.year.max())

    st.sidebar.markdown("""
<div style="padding:22px 22px 10px; border-top:1px solid #222230; margin-top:12px;">
    <div style="font-family:'IBM Plex Mono',monospace; font-size:8px;
                letter-spacing:0.22em; text-transform:uppercase;
                color:#555; margin-bottom:12px;">Período</div>
</div>
""", unsafe_allow_html=True)

    col_a, col_b = st.sidebar.columns(2)
    ano_inicio = col_a.number_input("De", min_value=ano_min, max_value=ano_max,
                                    value=max(ano_min, ano_max - 5), step=1,
                                    label_visibility="visible")
    ano_fim    = col_b.number_input("Até", min_value=ano_min, max_value=ano_max,
                                    value=ano_max, step=1,
                                    label_visibility="visible")
    ano_inicio = int(ano_inicio)
    ano_fim    = int(max(ano_fim, ano_inicio))

    df = df_full[
        (df_full["mes"].dt.year >= ano_inicio) &
        (df_full["mes"].dt.year <= ano_fim)
    ].copy()

    # ── Header bar ──
    st.markdown(f"""
    <div class="term-header">
        <div class="term-title"><span class="term-dot"></span>Painel Econômico · Brasil</div>
        <div class="term-meta">Ref. {ultima} &nbsp;·&nbsp; {now} BRT &nbsp;·&nbsp; BCB SGS / IBGE SIDRA</div>
    </div>
    """, unsafe_allow_html=True)

    # ── KPI grid ──
    ultimo_ipca = df.dropna(subset=["ipca_acumulado_12m_pct"]).iloc[-1]

    # SELIC color: high rates are neutral/negative context
    selic_class = "warn"
    cambio_class = "down" if kpis["cambio"] > 5.5 else "up"
    desemp_class = "down" if kpis["desemprego"] > 9 else "up"

    st.markdown(f"""
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">Meta SELIC · % a.a.</div>
            <div class="kpi-value {selic_class}">{kpis['meta_selic']:.2f}<span class="unit">%</span></div>
            <div class="kpi-sub">COPOM · Banco Central do Brasil</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">IPCA acum. 12m · %</div>
            <div class="kpi-value">{ultimo_ipca['ipca_acumulado_12m_pct']:.2f}<span class="unit">%</span></div>
            <div class="kpi-sub">IBGE · Inflação oficial</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">USD / BRL · Câmbio</div>
            <div class="kpi-value {cambio_class}"><span class="unit" style="font-size:18px">R$</span>{kpis['cambio']:.2f}</div>
            <div class="kpi-sub">BCB · PTAX venda</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Desemprego · %</div>
            <div class="kpi-value {desemp_class}">{kpis['desemprego']:.1f}<span class="unit">%</span></div>
            <div class="kpi-sub">IBGE · PNAD Contínua</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Charts — row 1 ──
    st.markdown('<div class="section-label">Séries Históricas</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2, gap="small")
    with c1:
        df_s = df.dropna(subset=["taxa_selic_pct"])
        st.plotly_chart(
            make_line(df_s, "mes", "taxa_selic_pct",
                      PALETTE["selic"], "SELIC", "SELIC · % AO DIA"),
            use_container_width=True, config={"displayModeBar": False},
        )
    with c2:
        df_i = df.dropna(subset=["ipca_mensal_pct"]).tail(36)
        st.plotly_chart(
            make_bar(df_i, "mes", "ipca_mensal_pct",
                     PALETTE["ipca"], "IPCA MENSAL · ÚLTIMOS 36 MESES"),
            use_container_width=True, config={"displayModeBar": False},
        )

    # ── Charts — row 2 ──
    c3, c4 = st.columns(2, gap="small")
    with c3:
        df_c = df.dropna(subset=["usd_brl"])
        st.plotly_chart(
            make_line(df_c, "mes", "usd_brl",
                      PALETTE["cambio"], "USD/BRL", "USD / BRL · PTAX MENSAL", suffix=" R$"),
            use_container_width=True, config={"displayModeBar": False},
        )
    with c4:
        df_d = df.dropna(subset=["taxa_desemprego_pct"])
        st.plotly_chart(
            make_line(df_d, "mes", "taxa_desemprego_pct",
                      PALETTE["desemprego"], "Desemprego", "DESEMPREGO · PNAD CONTÍNUA"),
            use_container_width=True, config={"displayModeBar": False},
        )

    # ── Chart — IPCA 12m full width ──
    st.markdown('<div class="section-label">Inflação Acumulada</div>', unsafe_allow_html=True)
    df_ia = df.dropna(subset=["ipca_acumulado_12m_pct"])
    fig_ia = make_line(df_ia, "mes", "ipca_acumulado_12m_pct",
                       PALETTE["ipca"], "IPCA 12m", "IPCA ACUMULADO 12 MESES · %")
    fig_ia.update_layout(height=180)
    st.plotly_chart(fig_ia, use_container_width=True, config={"displayModeBar": False})

    # ── Footer ──
    st.markdown(f"""
    <div style="padding:12px 24px; border-top:1px solid #111; margin-top:8px;">
        <span style="font-size:9px; color:#2a2a2a; letter-spacing:0.15em; text-transform:uppercase;">
            Fonte: Banco Central do Brasil · IBGE &nbsp;·&nbsp;
            Dados públicos, sem autenticação &nbsp;·&nbsp;
            Pipeline: Python → MotherDuck → dbt → Streamlit
        </span>
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
elif pagina == "INDICADORES":
# ══════════════════════════════════════════════════════════════════════════════

    st.markdown(f"""
    <div class="term-header">
        <div class="term-title">Indicadores · Referência</div>
        <div class="term-meta">{now} BRT</div>
    </div>""", unsafe_allow_html=True)

    def sec(title, body, fonte):
        st.markdown(f"""
        <div class="page-wrap">
            <h3>{title}</h3>
            {body}
            <p style="margin-top:12px"><span style="color:#333;font-size:10px;letter-spacing:.1em">FONTE &nbsp;·&nbsp;</span>
            <span style="color:#555;font-size:10px">{fonte}</span></p>
        </div>
        <div style="border-top:1px solid #111;margin:0 40px"></div>
        """, unsafe_allow_html=True)

    sec(
        "META SELIC — TAXA BÁSICA DE JUROS",
        """<p>A <strong>SELIC</strong> (Sistema Especial de Liquidação e de Custódia) é a taxa básica
        de juros definida pelo <strong>COPOM</strong> a cada 45 dias. Serve de piso de referência para
        todos os contratos de crédito, financiamentos e investimentos do país.</p>
        <p>Quando o BCB eleva a SELIC, o crédito encarece, o consumo cai e a inflação recua.
        O mercado monitora cada reunião do COPOM como evento de primeira ordem.</p>""",
        "BCB SGS · Série 432 · Periodicidade: decisões do COPOM"
    )
    sec(
        "IPCA — INFLAÇÃO OFICIAL",
        """<p>O <strong>IPCA</strong> (Índice de Preços ao Consumidor Amplo) mede a variação de preços
        de uma cesta de bens e serviços consumidos por famílias com renda de 1 a 40 salários mínimos
        em 13 regiões metropolitanas.</p>
        <p>O painel exibe dois recortes: a variação mensal pura e o acumulado 12 meses — métrica
        usada para avaliar se o BCB está cumprindo a <strong>meta de inflação</strong> definida pelo CMN.</p>""",
        "BCB SGS · Série 433 · Periodicidade: mensal"
    )
    sec(
        "USD / BRL — CÂMBIO",
        """<p>Quantos reais são necessários para comprar 1 dólar americano. A taxa exibida é a
        <strong>PTAX de venda</strong> — média das cotações negociadas no mercado interbancário,
        calculada e divulgada diariamente pelo Banco Central.</p>
        <p>O câmbio é função do diferencial de juros Brasil/EUA, fluxo de exportações, percepção
        de risco fiscal e liquidez global. Oscilações abruptas impactam inflação, dívida pública
        indexada ao dólar e competitividade das exportações.</p>""",
        "BCB SGS · Série 1 · Periodicidade: diária (PTAX)"
    )
    sec(
        "DESEMPREGO — PNAD CONTÍNUA",
        """<p>A <strong>taxa de desocupação</strong> é o percentual de pessoas na força de trabalho
        que não possuem emprego e buscaram ativamente nas últimas 4 semanas. Divulgada todo mês
        pelo IBGE, em trimestres móveis, a partir de ~211 mil domicílios em todo o território nacional.</p>
        <p>O indicador atingiu <strong>pico de 14,9%</strong> nos trimestres encerrados em setembro de 2020
        e março de 2021 (pandemia) e voltou a ficar abaixo de 7% em junho de 2024.</p>""",
        "IBGE SIDRA · Tabela 6381 · Variável 4099 · Periodicidade: mensal (trimestre móvel)"
    )

# ══════════════════════════════════════════════════════════════════════════════
elif pagina == "PROJETO":
# ══════════════════════════════════════════════════════════════════════════════

    st.markdown(f"""
    <div class="term-header">
        <div class="term-title">Arquitetura · Pipeline</div>
        <div class="term-meta">{now} BRT</div>
    </div>""", unsafe_allow_html=True)

    # ── Arquitetura ──
    st.markdown("""
    <div class="page-wrap">
        <h3>Arquitetura end-to-end</h3>
        <p>Pipeline de dados construído inteiramente com ferramentas gratuitas e open-source.
        Sem infraestrutura própria, sem custos fixos — dados reais do Banco Central
        atualizados e publicados em link público.</p>
    </div>""", unsafe_allow_html=True)

    st.code("""\
BCB API  ──┐
           ├──► Python (requests + pandas)
IBGE API ──┘         │
                      ▼
              MotherDuck Cloud      ← raw.bcb_selic
              (DuckDB na nuvem)        raw.bcb_ipca
                      │                raw.bcb_cambio_usd
                      ▼                raw.ibge_desemprego
                 dbt Core
              (SQL transforms)      ← staging.stg_*
                      │                marts.mart_economia_brasil
                      ▼
             Streamlit Cloud  ──►  link público""", language=None)

    # ── Stack ──
    st.markdown("""
    <div class="page-wrap">
        <h3>Stack de tecnologias</h3>
        <table>
            <tr><th>Camada</th><th>Ferramenta</th><th>Função</th></tr>
            <tr><td>Extração</td><td>Python · requests · pandas</td><td>Fetch das APIs públicas do BCB e IBGE</td></tr>
            <tr><td>Armazenamento</td><td>MotherDuck (DuckDB Cloud)</td><td>Data warehouse analítico — 10 GB grátis</td></tr>
            <tr><td>Transformação</td><td>dbt Core + dbt-duckdb</td><td>Staging views + mart analítico</td></tr>
            <tr><td>Visualização</td><td>Streamlit + Plotly</td><td>Dashboard deployado no Streamlit Cloud</td></tr>
            <tr><td>Versionamento</td><td>Git + GitHub</td><td>CI/CD e portfólio público</td></tr>
        </table>
    </div>""", unsafe_allow_html=True)

    # ── dbt model ──
    st.markdown("""
    <div class="page-wrap">
        <h3>Modelo dbt — Mart analítico</h3>
        <p>O mart central consolida todos os indicadores em uma tabela mensal única.
        SELIC e câmbio (diários) são agregados pelo <strong>último valor do mês</strong>.
        O IPCA acumulado 12 meses é calculado via <strong>window function</strong>
        com multiplicação logarítmica:</p>
    </div>""", unsafe_allow_html=True)

    st.code("""\
-- IPCA acumulado 12 meses via window function
round(
    (exp(sum(ln(1 + ipca_mensal_pct / 100))
        over (order by mes rows between 11 preceding and current row)
    ) - 1) * 100, 2
) as ipca_acumulado_12m_pct""", language="sql")

    # ── Fontes ──
    st.markdown("""
    <div class="page-wrap">
        <h3>Fontes de dados</h3>
        <table>
            <tr><th>Indicador</th><th>API</th><th>Série</th><th>Frequência</th></tr>
            <tr><td>Meta SELIC</td><td>BCB SGS</td><td>432</td><td>Por reunião do COPOM</td></tr>
            <tr><td>SELIC diária</td><td>BCB SGS</td><td>11</td><td>Diária</td></tr>
            <tr><td>IPCA</td><td>BCB SGS</td><td>433</td><td>Mensal</td></tr>
            <tr><td>USD / BRL</td><td>BCB SGS</td><td>1</td><td>Diária</td></tr>
            <tr><td>CDI</td><td>BCB SGS</td><td>12</td><td>Diária</td></tr>
            <tr><td>Desemprego</td><td>IBGE SIDRA</td><td>6381</td><td>Mensal</td></tr>
        </table>
        <p>Todos os dados são públicos e não requerem autenticação nas APIs de origem.</p>
    </div>""", unsafe_allow_html=True)
