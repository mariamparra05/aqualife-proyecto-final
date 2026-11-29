# AquaLife — Proyecto Final de Bases de Datos

Proyecto desarrollado para la asignatura **Bases de Datos** (Licenciatura en Ciencia de Datos, curso 2026-2027), sobre la plataforma **AquaLife** (comunidad de acuarismo y tienda en línea).

**Integrantes:**
* Mariam Parra Cárdenas
* Angie Rosquet Rodríguez
* Henry Reyes Beausoleil

---

## Qué abarca el proyecto

A partir de la base de datos inicial y la orientación del curso, el trabajo cubre:

* **Modelo conceptual (MERX):** Diagrama del modelo entidad-relación extendido en `docs/Merx_aqualife.png`.
* **Consultas, trigger y procedimiento en MySQL:** Consultas analíticas (`3a`–`3i`), auditoría automática de precios en `Historial_Precios` mediante `trg_auditoria_precios`, procedimiento almacenado `sp_analisis_usuario` y vistas/scripts auxiliares.
* **Hilos de comentarios (relacional vs. grafo):** Extensión relacional con respuestas anidadas (`IDC`, `IDC_Padre`, `Fecha`) e implementación equivalente en **Neo4j** conservando los mismos identificadores de comentario (`IDC`).
* **Documentación jerárquica de especies (MongoDB):** Fichas principales de especies vinculadas con los identificadores de MySQL y documentos secundarios de estructura variable (certificado sanitario, guía de alimentación estacional, manual de tratamiento de enfermedades, historial de crecimiento y análisis de agua).
* **Aplicación web en Streamlit:** Panel multipágina conectado mediante drivers nativos y SQL explícito, **sin uso de ORM**.
* **Pruebas automatizadas:** Suite de verificación en `pruebas/probar_proyecto.py`.

---

## Estructura del repositorio

```text
aqualife/
├── app/
│   ├── main.py
│   ├── db.py
│   ├── estilo.py
│   ├── hilos.py
│   ├── documentos.py
│   ├── requirements.txt
│   └── pages/
│       ├── 1_Selector_de_consultas.py
│       ├── 2_Analisis_de_usuario.py
│       ├── 3_Gestion_de_conversaciones.py
│       ├── 4_Explorador_de_documentos.py
│       └── 5_Gestor_de_precios.py
├── docs/
│   ├── Merx_aqualife.png
│   └── informe/
│       ├── datos.json
│       ├── generar_informe.py
│       └── requirements.txt
├── nosql/
│   ├── benchmark_hilos.py
│   ├── documentos_mongo/
│   │   ├── cargar_fichas.py
│   │   └── consulta_especie.py
│   └── hilos_neo4j/
│       ├── cargar_hilo_neo4j.py
│       └── consultas.cypher
├── pruebas/
│   └── probar_proyecto.py
├── sql/
│   ├── 01_consultas/
│   │   ├── 3a.sql
│   │   ├── 3b.sql
│   │   ├── 3c.sql
│   │   ├── 3d.sql
│   │   ├── 3e.sql
│   │   ├── 3h2.sql
│   │   ├── 3h4.sql
│   │   └── 3i.sql
│   ├── 09_archivados_ddl/
│   │   ├── 3f.sql
│   │   ├── 3g.sql
│   │   ├── 3h1.sql
│   │   └── 3h3.sql
│   ├── 02_trigger_historial_precios.sql
│   ├── 03_sp_analisis_usuario.sql
│   ├── 04_hilos_comentarios.sql
│   ├── 05_mejoras_diseno.sql
│   ├── 06_casos_prueba_3i.sql
│   ├── 07_vistas_3h.sql
│   ├── 08_limpiar_duplicados.sql
│   ├── cargar_sql.sh
│   └── LEEME.md
├── .env.example
├── .gitignore
├── 000-hash-init.sh
├── aplicar.sh
├── docker-compose.yml
├── Dockerfile
├── generate_init_sql.py
├── LICENSE
├── README.md
└── zzz-cleanup.sh