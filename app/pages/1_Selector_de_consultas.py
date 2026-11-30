
from pathlib import Path

import pandas as pd
import streamlit as st

from db import run_query, nativo
from estilo import aplicar

st.set_page_config(
    page_title="AquaLife | Selector de consultas",
    page_icon="🔎",
    layout="wide"
)

aplicar()

# --------------------------------------------------
# CONFIGURACIÓN
# --------------------------------------------------

CARPETA = Path(__file__).resolve().parents[2] / "sql" / "01_consultas"

ETIQUETAS = {
    "3a": "3.a Termómetro de la comunidad (reacciones por publicación)",
    "3b": "3.b Publicaciones mejor recibidas",
    "3c": "3.c Perfil demográfico (rangos de edad)",
    "3d": "3.d Tendencias de contribución según el tipo de agua",
    "3e": "3.e Vendedores mejor calificados",
    "3h": "3.h Influencers e impacto en ventas",
    "3h2": "3.h (parte 2) Especies de mayor interacción de cada influencer",
    "3h4": "3.h Influencers: ventas antes y después, y conversión",
    "3i": "3.i Vendedores con comportamiento anómalo",
}

# --------------------------------------------------
# CABECERA
# --------------------------------------------------

st.markdown("""
<div style="
    background: linear-gradient(120deg, #302333, #493044, #A95D7D);
    padding: 27px 32px;
    border-radius: 16px;
    margin-bottom: 24px;
">
    <div style="color:#F3DCE5; font-size:13px; letter-spacing:2px;">
        AQUAlIFE · ANÁLISIS DE DATOS
    </div>
    <h1 style="
        color:white;
        border:none;
        margin:8px 0;
        padding:0;
        font-size:32px;
    ">
        🔎 Selector de consultas
    </h1>
    <p style="color:#FFF0F5; margin:0; font-size:16px;">
        Explora la información de AquaLife mediante consultas SQL analíticas.
    </p>
</div>
""", unsafe_allow_html=True)

# --------------------------------------------------
# CARGA DE CONSULTAS
# --------------------------------------------------

archivos = {
    f.stem: f
    for f in sorted(CARPETA.glob("*.sql"))
}

if not archivos:
    st.warning(f"No hay consultas SQL disponibles en: {CARPETA}")
    st.stop()


def etiqueta(stem):
    return ETIQUETAS.get(stem.split("_")[0], stem)


# Indicadores superiores
col1, col2 = st.columns(2)

with col1:
    st.metric("Consultas disponibles", len(archivos))

with col2:
    st.metric("Motor de consultas", "MySQL")

st.divider()

# --------------------------------------------------
# SELECCIÓN DE CONSULTA
# --------------------------------------------------

st.subheader("Selecciona tu análisis")
st.caption(
    "Elige una de las consultas del proyecto para ejecutarla "
    "y consultar sus resultados."
)

stem = st.selectbox(
    "Consulta SQL",
    list(archivos),
    format_func=etiqueta
)

sql = archivos[stem].read_text(encoding="utf-8")

# Panel de consulta seleccionada
with st.container(border=True):
    st.markdown("#### 📌 Consulta seleccionada")
    st.markdown(f"**{etiqueta(stem)}**")
    st.caption(f"Archivo SQL: {archivos[stem].name}")

    ejecutar = st.button(
        "▶ Ejecutar consulta",
        type="primary",
        use_container_width=True
    )

with st.expander("📝 Consultar código SQL"):
    st.code(sql, language="sql")

# --------------------------------------------------
# EJECUCIÓN
# --------------------------------------------------

if ejecutar:
    try:
        with st.spinner("Consultando la base de datos..."):
            filas = run_query(sql)

        df = pd.DataFrame([
            {k: nativo(v) for k, v in f.items()}
            for f in filas
        ])

        st.session_state["sel_resultado"] = (stem, df)

    except Exception as e:
        st.session_state.pop("sel_resultado", None)
        st.error(f"No se pudo ejecutar la consulta: {e}")


# --------------------------------------------------
# RESULTADOS
# --------------------------------------------------

res = st.session_state.get("sel_resultado")

if res and res[0] == stem:

    df = res[1]

    st.divider()
    st.subheader("Resultados del análisis")

    # Indicadores
    col1, col2 = st.columns(2)

    with col1:
        st.metric("Registros obtenidos", len(df))

    with col2:
        st.metric("Columnas del resultado", len(df.columns))

    if df.empty:

        st.info(
            "La consulta no devolvió filas. "
            "Comprueba si se han cargado los scripts SQL del proyecto."
        )

    else:

        st.markdown("#### 📊 Tabla de resultados")
        st.caption(
            "Explora los registros obtenidos. "
            "Puedes desplazarte por la tabla para consultar toda la información."
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        # Descarga
        st.download_button(
            label="📥 Descargar resultados en CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name=f"{stem}.csv",
            mime="text/csv",
            use_container_width=True
        )

        # --------------------------------------------------
        # ANÁLISIS DE CORRELACIÓN
        # --------------------------------------------------

        if {
            "Puntaje",
            "IncrementoVentasPct"
        } <= set(df.columns):

            puntajes = pd.to_numeric(
                df["Puntaje"],
                errors="coerce"
            )

            incrementos = pd.to_numeric(
                df["IncrementoVentasPct"],
                errors="coerce"
            )

            datos_validos = pd.DataFrame({
                "Puntaje": puntajes,
                "IncrementoVentasPct": incrementos
            }).dropna()

            if len(datos_validos) >= 3:

                r = datos_validos["Puntaje"].corr(
                    datos_validos["IncrementoVentasPct"]
                )

                st.divider()
                st.markdown("#### 💗 Relación entre puntaje e incremento de ventas")

                st.metric(
                    "Correlación de Pearson",
                    f"{r:.2f}"
                )

                st.caption(
                    "Calculada sobre solo 5 influencers: es una indicación, "
                    "no una prueba estadística."
                )

                if pd.notna(r):
                    if r > 0:
                        st.info(
                            "La relación observada es positiva: "
                            "a mayores puntajes, tienden a observarse "
                            "mayores incrementos de ventas."
                        )
                    elif r < 0:
                        st.info(
                            "La relación observada es negativa: "
                            "a mayores puntajes, tienden a observarse "
                            "menores incrementos de ventas."
                        )
                    else:
                        st.info(
                            "No se observa una relación lineal en estos datos."
                        )

# --------------------------------------------------
# PIE DE PÁGINA
# --------------------------------------------------

st.divider()

st.markdown("""
<div style="text-align:center; color:#947C8B; padding:10px;">
    <b>AquaLife</b> · Selector de consultas SQL<br>
    <small>Proyecto final · Bases de Datos · 2026-2027</small>
</div>
""", unsafe_allow_html=True)
