
import streamlit as st

AZUL = "#12355B"
VERDE_AGUA = "#1B7F8C"
BORDE = "#D5E3EA"

CSS = f"""
<style>
.block-container {{ padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1200px; }}
h1 {{ color: {AZUL}; font-weight: 700; letter-spacing: -0.4px; border-bottom: 3px solid {VERDE_AGUA};
      padding-bottom: .35rem; margin-bottom: 1.1rem; }}
h2, h3 {{ color: {AZUL}; font-weight: 650; }}
[data-testid="stMetric"] {{ background: #FFFFFF; border: 1px solid {BORDE}; border-left: 5px solid {VERDE_AGUA};
      border-radius: 10px; padding: .8rem 1rem; box-shadow: 0 1px 3px rgba(18,53,91,.08); }}
[data-testid="stMetricLabel"] {{ color: #52667A; }}
[data-testid="stSidebar"] {{ border-right: 1px solid {BORDE}; }}
.stButton > button, .stDownloadButton > button {{ border-radius: 8px; font-weight: 600; padding: .45rem 1.2rem; }}
[data-testid="stDataFrame"] {{ border: 1px solid {BORDE}; border-radius: 8px; }}
[data-testid="stExpander"] {{ border: 1px solid {BORDE}; border-radius: 8px; }}
div[data-testid="stTabs"] button {{ font-weight: 600; }}
footer {{ visibility: hidden; }}
</style>
"""


def aplicar():
    st.markdown(CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown("### AquaLife")
        st.caption("Panel de control · Bases de Datos 2026-2027")


def tarjeta(titulo, texto, pagina=None, icono=None):
    with st.container(border=True):
        st.markdown(f"**{titulo}**")
        st.caption(texto)
        if pagina and hasattr(st, "page_link"):
            st.page_link(pagina, label="Abrir", icon=icono)
