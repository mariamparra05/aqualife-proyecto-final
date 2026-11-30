import streamlit as st

# PALETA AQUAlIFE · ELEGANTE Y ROSA
AZUL = "#493044"
AZUL_OSCURO = "#302333"
VERDE_AGUA = "#A95D7D"
TURQUESA = "#D99AAF"
BORDE = "#EBD6DF"
FONDO = "#FFF9FB"
BLANCO = "#FFFFFF"

CSS = f"""
<style>
.stApp {{
    background: {FONDO};
}}

.block-container {{
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}}

h1 {{
    color: {AZUL};
    font-weight: 800;
    letter-spacing: -0.8px;
    padding-bottom: 0.5rem;
    border-bottom: 3px solid {TURQUESA};
    margin-bottom: 1.5rem;
}}

h2, h3 {{
    color: {AZUL};
    font-weight: 700;
}}

[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, {AZUL_OSCURO} 0%, {AZUL} 100%);
    border-right: none;
}}

[data-testid="stSidebar"] * {{
    color: #FFFFFF;
}}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {{
    color: #F0DCE5;
}}

[data-testid="stSidebar"] hr {{
    border-color: rgba(255,255,255,0.2);
}}

[data-testid="stMetric"] {{
    background: {BLANCO};
    border: 1px solid {BORDE};
    border-left: 5px solid {TURQUESA};
    border-radius: 12px;
    padding: 1rem 1.2rem;
    box-shadow: 0 3px 10px rgba(73,48,68,0.06);
}}

[data-testid="stMetricLabel"] {{
    color: #806A78;
    font-weight: 600;
}}

[data-testid="stMetricValue"] {{
    color: {AZUL};
    font-weight: 800;
}}

.stButton > button,
.stDownloadButton > button {{
    border-radius: 9px;
    font-weight: 650;
    padding: 0.5rem 1.2rem;
    border: 1px solid {VERDE_AGUA};
    color: {AZUL};
    transition: all 0.2s ease;
}}

.stButton > button[kind="primary"] {{
    background: {VERDE_AGUA};
    color: white;
    border-color: {VERDE_AGUA};
}}

.stButton > button:hover,
.stDownloadButton > button:hover {{
    background: #F3DCE5;
    border-color: {TURQUESA};
    color: {AZUL};
    transform: translateY(-2px);
}}

[data-testid="stDataFrame"] {{
    border: 1px solid {BORDE};
    border-radius: 10px;
    overflow: hidden;
}}

[data-testid="stVerticalBlockBorderWrapper"] {{
    border: 1px solid {BORDE};
    border-radius: 13px;
    background: {BLANCO};
    box-shadow: 0 3px 10px rgba(73,48,68,0.04);
}}

div[data-testid="stTabs"] button {{
    font-weight: 650;
    color: {AZUL};
}}

div[data-testid="stTabs"] button[aria-selected="true"] {{
    color: {VERDE_AGUA};
    border-bottom-color: {TURQUESA};
}}

[data-testid="stExpander"] {{
    border: 1px solid {BORDE};
    border-radius: 10px;
    background: {BLANCO};
}}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stSelectbox div[data-baseweb="select"] {{
    border-radius: 8px;
}}

footer {{
    visibility: hidden;
}}

#MainMenu {{
    visibility: hidden;
}}
</style>
"""

def aplicar():
    st.markdown(CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown("## 🎀 AquaLife")
        st.caption("Centro de Analítica y Gestión")
        st.divider()
        st.caption("Bases de Datos · 2026-2027")

def tarjeta(titulo, texto, pagina=None, icono=None):
    with st.container(border=True):
        st.markdown(f"### {titulo}")
        st.caption(texto)
        if pagina and hasattr(st, "page_link"):
            st.page_link(pagina, label="Explorar módulo", icon=icono)
