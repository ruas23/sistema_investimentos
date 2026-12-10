import streamlit as st
import plotly.io as pio

# Paleta oficial PREVISC (Manual de Marca)
CORES_PREVISC = [
    "#475E60",  # Petróleo (Marca)
    "#007744",  # Verde Escuro
    "#61ADA8",  # Verde Água
    "#3A6EE2",  # Azul
    "#3CB97F",  # Verde Médio
    "#55D2A9",  # Menta
    "#F6DC33",  # Amarelo
    "#4D4C4E",  # Grafite
]

# Mapa fixo de cores por Segmento
CORES_SEGMENTO = {
    "Renda Fixa": "#475E60",
    "Renda Variável": "#3A6EE2",
    "Estruturados": "#61ADA8",
    "Exterior": "#007744",
    "Op. Participantes": "#F6DC33",
    "Imobiliário": "#3CB97F",
}


def aplicar_tema_previsc():
    """Configura CSS global e paleta padrão dos gráficos Plotly."""
    # Define paleta padrão para todos os gráficos Plotly
    pio.templates["previsc"] = pio.templates["plotly_white"]
    pio.templates["previsc"].layout.colorway = CORES_PREVISC
    pio.templates["previsc"].layout.font = dict(color="#475E60")
    pio.templates.default = "previsc"

    # CSS customizado (cards de métricas, abas e barra institucional)
    st.markdown(
        """
        <style>
        /* Barra institucional multicolorida no topo (identidade PREVISC) */
        .previsc-bar {
            display: flex;
            height: 6px;
            width: 100%;
            margin-bottom: 1rem;
            border-radius: 3px;
            overflow: hidden;
        }
        .previsc-bar div { flex: 1; }

        /* Destaque nos cards de KPI (st.metric) */
        div[data-testid="stMetric"] {
            background-color: #F7F9F9;
            border-left: 4px solid #61ADA8;
            padding: 12px 16px;
            border-radius: 6px;
            box-shadow: 0 1px 2px rgba(71, 94, 96, 0.08);
        }
        div[data-testid="stMetricLabel"] {
            color: #4D4C4E;
            font-weight: 600;
        }
        div[data-testid="stMetricValue"] {
            color: #475E60;
        }

        /* Estilo das abas */
        button[data-baseweb="tab"][aria-selected="true"] {
            color: #007744 !important;
            border-bottom-color: #007744 !important;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_cabecalho(titulo: str = "Sistema de Acompanhamento de Investimentos"):
    """Exibe cabeçalho padronizado com a barra cromática PREVISC."""
    st.markdown(
        """
        <div class="previsc-bar">
            <div style="background-color:#475E60;"></div>
            <div style="background-color:#61ADA8;"></div>
            <div style="background-color:#007744;"></div>
            <div style="background-color:#3A6EE2;"></div>
            <div style="background-color:#F6DC33;"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(f"<h1 style='color:#475E60; margin-top:-8px;'>{titulo}</h1>", unsafe_allow_html=True)