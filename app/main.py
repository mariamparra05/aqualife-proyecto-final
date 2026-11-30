
import streamlit as st

st.set_page_config(
    page_title="AquaLife - Panel de control",
    page_icon="🐠",
    layout="wide"
)

from db import run_query, get_mongo_db, get_neo4j_driver
from estilo import aplicar, tarjeta

aplicar()

# --------------------------------------------------
# CABECERA PRINCIPAL
# --------------------------------------------------

st.markdown("""
<div style="
    background: linear-gradient(120deg, #302333 0%, #493044 55%, #A95D7D 100%);
    padding: 35px 38px;
    border-radius: 18px;
    margin-bottom: 25px;
    color: white;
">
    <div style="font-size: 15px; letter-spacing: 2px; color: #BCE8E8;">
        AQUASOLUTIONS · PROYECTO FINAL
    </div>
    <h1 style="
        color: white;
        border: none;
        padding: 8px 0 3px 0;
        margin: 0;
        font-size: 38px;
    ">
        🐠 AquaLife
    </h1>
    <p style="
        color: #F3DCE5;
        font-size: 17px;
        margin-bottom: 0;
    ">
        Centro de analítica y gestión de la comunidad acuática
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown(
    "Bienvenido al panel de control. Selecciona uno de los módulos "
    "para consultar, analizar y gestionar la información de AquaLife."
)

# --------------------------------------------------
# MÓDULOS DEL SISTEMA
# --------------------------------------------------

st.subheader("Explora los módulos")
st.caption("Selecciona una sección para comenzar.")

fila1 = st.columns(3)

with fila1[0]:
    tarjeta(
        "🔎 Selector de consultas",
        "Consultas analíticas de las tareas 3.a a 3.i y visualización de resultados.",
        "pages/1_Selector_de_consultas.py",
        "🔎"
    )

with fila1[1]:
    tarjeta(
        "👤 Análisis de usuario",
        "Estudia la actividad de un acuarista durante un período determinado.",
        "pages/2_Analisis_de_usuario.py",
        "👤"
    )

with fila1[2]:
    tarjeta(
        "💬 Gestión de conversaciones",
        "Consulta hilos, navega por sus respuestas y participa en conversaciones.",
        "pages/3_Gestion_de_conversaciones.py",
        "💬"
    )

st.write("")

fila2 = st.columns([1, 2, 2, 1])

with fila2[1]:
    tarjeta(
        "📚 Explorador de documentos",
        "Consulta fichas de especies y sus documentos relacionados en MongoDB.",
        "pages/4_Explorador_de_documentos.py",
        "📚"
    )

with fila2[2]:
    tarjeta(
        "💲 Gestor de precios",
        "Actualiza precios de productos y consulta el historial de auditoría.",
        "pages/5_Gestor_de_precios.py",
        "💲"
    )

# --------------------------------------------------
# ESTADO DE LAS CONEXIONES
# --------------------------------------------------

st.divider()
st.subheader("Estado de las conexiones")
st.caption("Comprueba que las tres bases de datos estén disponibles.")

if st.button("🔄 Comprobar conexiones", type="primary"):
    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.markdown("### 🐬 MySQL")
            try:
                run_query("SELECT 1 AS ok")
                st.success("Conexión correcta")
            except Exception as e:
                st.error("No se pudo conectar")
                st.caption(str(e))

    with col2:
        with st.container(border=True):
            st.markdown("### 🍃 MongoDB")
            try:
                get_mongo_db().command("ping")
                st.success("Conexión correcta")
            except Exception as e:
                st.error("No se pudo conectar")
                st.caption(str(e))

    with col3:
        with st.container(border=True):
            st.markdown("### 🔵 Neo4j")
            try:
                get_neo4j_driver().verify_connectivity()
                st.success("Conexión correcta")
            except Exception as e:
                st.error("No se pudo conectar")
                st.caption(str(e))

# --------------------------------------------------
# RESUMEN DE LA BASE DE DATOS
# --------------------------------------------------

st.divider()
st.subheader("La base de datos de un vistazo")
st.caption("Consulta una estimación del volumen de registros de las tablas principales.")

if st.button("📊 Consultar volumen de datos"):
    try:
        filas = run_query(
            """
            SELECT
                TABLE_NAME AS tabla,
                TABLE_ROWS AS filas
            FROM information_schema.TABLES
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_TYPE = 'BASE TABLE'
            ORDER BY TABLE_ROWS DESC
            LIMIT 6
            """
        )

        if filas:
            columnas = st.columns(3)

            for i, fila in enumerate(filas):
                with columnas[i % 3]:
                    with st.container(border=True):
                        st.metric(
                            str(fila["tabla"]),
                            f'{int(fila["filas"]):,}'.replace(",", ".")
                        )
        else:
            st.info("No se encontraron tablas en la base de datos.")

        st.caption(
            "Nota: los valores son estimaciones del motor MySQL "
            "y pueden no coincidir exactamente con el número real de registros."
        )

    except Exception as e:
        st.error(f"No se pudo consultar el tamaño de las tablas: {e}")

# --------------------------------------------------
# PIE DE PÁGINA
# --------------------------------------------------

st.divider()

st.markdown("""
<div style="text-align: center; color: #FFF0F5;; padding: 10px;">
    <b>AquaLife</b> · Sistema de gestión y análisis de datos<br>
    <small>Proyecto final · Bases de Datos · 2026-2027</small>
</div>
""", unsafe_allow_html=True)
