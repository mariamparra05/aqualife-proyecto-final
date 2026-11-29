import streamlit as st
from db import run_query, get_mongo_db, get_neo4j_driver

st.set_page_config(page_title="AquaLife - Panel de control", page_icon="🐠", layout="wide")
from estilo import aplicar, tarjeta  # noqa: E402
aplicar()

st.title("AquaLife · Panel de control")
st.write("Herramienta para los directivos de AquaSolutions y para la comunidad de AquaLife. Elige una sección:")

fila1 = st.columns(3)
fila2 = st.columns(3)
with fila1[0]:
    tarjeta("Selector de consultas", "Las consultas analíticas de las tareas 3.a a 3.i con sus resultados en tabla.", "pages/1_Selector_de_consultas.py", "🔎")
with fila1[1]:
    tarjeta("Análisis de usuario", "Perfil de actividad de un acuarista en un período, con el procedimiento sp_analisis_usuario.", "pages/2_Analisis_de_usuario.py", "👤")
with fila1[2]:
    tarjeta("Gestión de conversaciones", "Hilos de comentarios en MySQL y en Neo4j: leer, navegar por ramas y responder.", "pages/3_Gestion_de_conversaciones.py", "💬")
with fila2[0]:
    tarjeta("Explorador de documentos", "Ficha de cada especie y sus documentos secundarios, guardados en MongoDB.", "pages/4_Explorador_de_documentos.py", "📚")
with fila2[1]:
    tarjeta("Gestor de precios", "Cambia el precio de un producto y consulta la auditoría que registra el trigger.", "pages/5_Gestor_de_precios.py", "💲")

st.subheader("Estado de las conexiones")
if st.button("Probar conexiones"):
    try:
        run_query("SELECT 1 AS ok")
        st.success("MySQL conectado")
    except Exception as e:
        st.error(f"MySQL: {e}")
    try:
        get_mongo_db().command("ping")
        st.success("MongoDB conectado")
    except Exception as e:
        st.error(f"MongoDB: {e}")
    try:
        get_neo4j_driver().verify_connectivity()
        st.success("Neo4j conectado")
    except Exception as e:
        st.error(f"Neo4j: {e}")

st.subheader("La base de datos de un vistazo")
if st.button("Ver tamaño aproximado de las tablas"):
    try:
        filas = run_query("SELECT TABLE_NAME AS tabla, TABLE_ROWS AS filas FROM information_schema.TABLES "
                          "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_TYPE = 'BASE TABLE' ORDER BY TABLE_ROWS DESC LIMIT 6")
        cols = st.columns(len(filas)) if filas else []
        for c, f in zip(cols, filas):
            c.metric(f["tabla"], f"{int(f['filas']):,}".replace(",", "."))
        st.caption("Son estimaciones del motor; sirven para tener una idea del volumen de datos.")
    except Exception as e:
        st.error(f"No se pudo leer el tamaño de las tablas: {e}")
