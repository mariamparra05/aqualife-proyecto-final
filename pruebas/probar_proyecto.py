
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "app"))
from db import run_query, call_procedure, get_mysql_conn, get_mongo_db, get_neo4j_driver  # noqa: E402

resultados = []


def registrar(grupo, nombre, ok, detalle=""):
    resultados.append((grupo, nombre, "OK" if ok else "FALLO", str(detalle)))


def omitir(grupo, nombre, motivo):
    resultados.append((grupo, nombre, "OMITIDO", motivo))


def comprobar(grupo, nombre):
    """Decorador: ejecuta la funcion al definirla; debe devolver True/False o (True/False, detalle)."""
    def deco(f):
        try:
            r = f()
            ok, det = r if isinstance(r, tuple) else (bool(r), "")
            registrar(grupo, nombre, ok, det)
        except Exception as e:
            registrar(grupo, nombre, False, f"error: {str(e)[:100]}")
        return f
    return deco


def es_lectura(sql):
    limpio = re.sub(r"(?m)^\s*(--|#).*$", "", sql)
    limpio = re.sub(r"/\*.*?\*/", "", limpio, flags=re.S)
    limpio = re.sub(r"'(?:[^']|'')*'", "''", limpio).strip()
    return bool(re.match(r"(?is)^(select|with)\b", limpio)) and ";" not in limpio.rstrip(";")


G = "1 Estructura"
TABLAS = ["Usuario", "Video", "Foto", "Publicacion", "Comentar", "Reaccionar", "Producto", "TipoAgua", "Temporada",
          "Cuidados_Especificos", "Especie", "Gustar", "Compra", "Tener_Foto", "Contribucion", "Contribucion_Foto", "Contribucion_Video"]


@comprobar(G, "Existen las 17 tablas originales")
def _():
    tengo = {r["TABLE_NAME"] for r in run_query("SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE()")}
    faltan = [t for t in TABLAS if t not in tengo]
    return not faltan, f"faltan: {faltan}" if faltan else "17 de 17"


@comprobar(G, "Mejoras de diseño aplicadas (Publicacion.Fecha, Comentar.IDC/IDC_Padre/Fecha, Historial_Precios)")
def _():
    cols = {(r["TABLE_NAME"], r["COLUMN_NAME"]) for r in run_query(
        "SELECT TABLE_NAME, COLUMN_NAME FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE()")}
    need = [("Publicacion", "Fecha"), ("Comentar", "IDC"), ("Comentar", "IDC_Padre"), ("Comentar", "Fecha"), ("Historial_Precios", "IDProd")]
    faltan = [n for n in need if n not in cols]
    return not faltan, f"faltan: {faltan}" if faltan else "ok (ejecutar sql/05_mejoras_diseno.sql si falta algo)"


@comprobar(G, "Un solo trigger de auditoría sobre Producto (si hay dos, cada cambio se registra dos veces)")
def _():
    t = [r["TRIGGER_NAME"] for r in run_query(
        "SELECT TRIGGER_NAME FROM information_schema.TRIGGERS WHERE EVENT_OBJECT_SCHEMA = DATABASE() "
        "AND EVENT_OBJECT_TABLE = 'Producto' AND EVENT_MANIPULATION = 'UPDATE'")]
    return len(t) == 1, ", ".join(t) or "ninguno"


@comprobar(G, "Existen sp_analisis_usuario y sp_hilo_comentarios")
def _():
    r = {x["ROUTINE_NAME"] for x in run_query("SELECT ROUTINE_NAME FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA = DATABASE()")}
    faltan = [p for p in ("sp_analisis_usuario", "sp_hilo_comentarios") if p not in r]
    return not faltan, f"faltan: {faltan}" if faltan else "ok"

# ------------------------------------------------------------------ consultas
G = "2 Consultas"
carpeta = RAIZ / "sql" / "01_consultas"
archivos = sorted(carpeta.glob("*.sql"))
filas_de = {}
for f in archivos:
    sql = f.read_text(encoding="utf-8")
    nombre = f"{f.name}"
    if not es_lectura(sql):
        registrar(G, f"{nombre} es una consulta de lectura", False, "crea o modifica objetos: moverlo fuera de 01_consultas")
        continue
    try:
        filas = run_query(sql)
        filas_de[f.stem] = filas
        registrar(G, f"{nombre} se ejecuta y devuelve filas", len(filas) > 0, f"{len(filas)} filas")
    except Exception as e:
        registrar(G, f"{nombre} se ejecuta", False, str(e)[:100])


def buscar(prefijo):
    return [(k, v) for k, v in filas_de.items() if k.lower().startswith(prefijo)]


@comprobar(G, "3.a devuelve una fila por publicación")
def _():
    c = buscar("3a")
    n = run_query("SELECT COUNT(*) AS n FROM Publicacion")[0]["n"]
    return bool(c) and len(c[0][1]) == n, f"{len(c[0][1]) if c else 0} de {n}"


@comprobar(G, "3.c calcula rangos de edad y los porcentajes suman 100")
def _():
    c = buscar("3c")
    if not c:
        return False, "no existe el archivo 3c"
    filas = c[0][1]
    cols = [k.lower() for k in filas[0]]
    if not any("rango" in k for k in cols):
        return False, "no hay columna de rango de edad: la consulta no es la 3.c"
    col = next(k for k in filas[0] if "porcent" in k.lower())
    return abs(sum(float(f[col]) for f in filas) - 100) < 0.5, f"{len(filas)} rangos"


@comprobar(G, "3.e devuelve 5 vendedores")
def _():
    c = buscar("3e")
    return bool(c) and len(c[0][1]) == 5, f"{len(c[0][1]) if c else 0} filas"


@comprobar(G, "3.h devuelve 5 influencers con incremento y conversión")
def _():
    c = [(k, v) for k, v in buscar("3h") if v and any("conver" in x.lower() for x in v[0])]
    if not c:
        return False, "ninguna consulta 3.h devuelve la tasa de conversión"
    return len(c[0][1]) == 5, f"{c[0][0]}: {len(c[0][1])} filas"


@comprobar(G, "3.i existe y devuelve vendedores sospechosos")
def _():
    c = buscar("3i")
    if not c:
        return False, "falta la consulta 3.i en sql/01_consultas"
    return len(c[0][1]) > 0, f"{len(c[0][1])} filas (si es 0: cargar sql/06_casos_prueba_3i.sql)"

# ------------------------------------------------------------------ 3.f trigger
G = "3 Trigger 3.f"


@comprobar(G, "Un UPDATE de precio registra exactamente una fila, con % y usuario correctos")
def _():
    p = run_query("SELECT IDProd, Precio FROM Producto WHERE Precio > 50 ORDER BY IDProd LIMIT 1")[0]
    conn = get_mysql_conn()
    try:
        cur = conn.cursor(dictionary=True)
        conn.start_transaction()
        cur.execute("SELECT COUNT(*) AS n FROM Historial_Precios WHERE IDProd = %s", (p["IDProd"],)); antes = cur.fetchone()["n"]
        cur.execute("SET @usuario_app = 'prueba_automatica'")
        cur.execute("UPDATE Producto SET Precio = ROUND(Precio * 1.10, 2) WHERE IDProd = %s", (p["IDProd"],))
        cur.execute("SELECT PorcentajeCambio, Usuario FROM Historial_Precios WHERE IDProd = %s ORDER BY FechaHora DESC LIMIT 1", (p["IDProd"],)); ult = cur.fetchone()
        cur.execute("SELECT COUNT(*) AS n FROM Historial_Precios WHERE IDProd = %s", (p["IDProd"],)); despues = cur.fetchone()["n"]
        cur.execute("UPDATE Producto SET Precio = Precio WHERE IDProd = %s", (p["IDProd"],))
        cur.execute("SELECT COUNT(*) AS n FROM Historial_Precios WHERE IDProd = %s", (p["IDProd"],)); sin_cambio = cur.fetchone()["n"]
        conn.rollback()
    finally:
        conn.close()
    ok = (despues - antes == 1 and abs(float(ult["PorcentajeCambio"]) - 10) < 0.1 and ult["Usuario"] == "prueba_automatica" and sin_cambio == despues)
    return ok, f"filas nuevas: {despues - antes}; %: {ult['PorcentajeCambio']}; usuario: {ult['Usuario']}; sin cambio: +{sin_cambio - despues}"

# ------------------------------------------------------------------ 3.g procedimiento
G = "4 Procedimiento 3.g"


@comprobar(G, "sp_analisis_usuario devuelve métricas coherentes con los datos")
def _():
    u = run_query("SELECT IDU FROM Usuario ORDER BY IDU LIMIT 1")[0]["IDU"]
    res = call_procedure("sp_analisis_usuario", (u, "2000-01-01", "2030-12-31"))
    m = res[0][0]
    real = run_query("SELECT COUNT(*) AS n, COALESCE(SUM(Precio * Cantidad), 0) AS t FROM Compra WHERE IDUC = %s", (u,))[0]
    return (int(m["TotalCompras"]) == real["n"] and abs(float(m["MontoGastado"]) - float(real["t"])) < 0.05), f"compras {m['TotalCompras']} / monto {m['MontoGastado']}"


def _error(args, texto):
    try:
        call_procedure("sp_analisis_usuario", args)
    except Exception as e:
        return texto in str(e).lower(), str(e)[:70]
    return False, "no dio error"


@comprobar(G, "Usuario inexistente da un error claro")
def _():
    return _error((999999999, "2021-01-01", "2026-12-31"), "no existe")


@comprobar(G, "Fechas invertidas dan un error claro")
def _():
    return _error((1, "2026-12-31", "2021-01-01"), "fecha")

# ------------------------------------------------------------------ hilos
G = "5 Hilos 4.a"
hilo = []
try:
    res = call_procedure("sp_hilo_comentarios", (2000001,))
    hilo = res[0] if res else []
except Exception as e:
    registrar(G, "sp_hilo_comentarios(2000001) responde", False, str(e)[:90])
if hilo:
    ids = [h["IDC"] for h in hilo]
    registrar(G, "El hilo de prueba tiene al menos 21 respuestas (23 comentarios)", len(hilo) >= 22, f"{len(hilo)} comentarios")
    vistos, orden_ok = set(), True
    for h in hilo:
        if h["IDC_Padre"] is not None and h["IDC_Padre"] not in vistos:
            orden_ok = False
        vistos.add(h["IDC"])
    registrar(G, "Cada respuesta aparece después de su comentario padre", orden_ok)


@comprobar(G, "Una respuesta en otra publicación es rechazada (integridad del hilo)")
def _():
    conn = get_mysql_conn()
    try:
        cur = conn.cursor()
        conn.start_transaction()
        try:
            cur.execute("INSERT INTO Comentar (IDU, IDPub, Comentario, IDC_Padre) VALUES (1, 2, 'x', 2000001)")
            conn.rollback()
            return False, "se aceptó"
        except Exception as e:
            conn.rollback()
            return True, str(e)[:60]
    finally:
        conn.close()

# ------------------------------------------------------------------ 3.i con casos de prueba
G = "6 Casos de prueba 3.i"
if buscar("3i") and run_query("SELECT COUNT(*) AS n FROM Usuario WHERE IDU = 2001")[0]["n"]:
    f = buscar("3i")[0][1]
    registrar(G, "El vendedor de prueba (2001) encabeza la lista de sospechosos", bool(f) and int(f[0]["IDVendedor"]) == 2001,
              f"primero: {f[0]['IDVendedor'] if f else '-'}")
else:
    omitir(G, "Vendedor de prueba 2001", "no cargado (sql/06_casos_prueba_3i.sql)")

# ------------------------------------------------------------------ NoSQL (opcionales)
G = "7 MongoDB"
try:
    db = get_mongo_db(); db.command("ping")
    col = db["fichas_especie"]
    n = col.count_documents({})
    registrar(G, "Hay al menos 5 fichas", n >= 5, f"{n} fichas")
    pocas = [d["especie_id"] for d in col.find({}, {"especie_id": 1, "documentos_secundarios.tipo": 1}) if len({s["tipo"] for s in d["documentos_secundarios"]}) < 3]
    registrar(G, "Cada ficha tiene 3 o más tipos de documento secundario", not pocas, f"incumplen: {pocas[:5]}")
    ids = {d["especie_id"] for d in col.find({}, {"especie_id": 1})}
    ok = {r["IDProd"] for r in run_query("SELECT IDProd FROM Especie")}
    registrar(G, "Los especie_id existen en MySQL", ids <= ok)
except Exception as e:
    omitir(G, "MongoDB", f"no disponible: {str(e)[:60]}")

G = "8 Neo4j"
try:
    drv = get_neo4j_driver(); drv.verify_connectivity()
    with drv.session() as s:
        n4 = {r["idc"] for r in s.run("MATCH (c:Comentario)-[:RESPONDE_A*0..]->(:Comentario {idc: 2000001}) RETURN DISTINCT c.idc AS idc").data()}
    registrar(G, "El hilo 2000001 está en Neo4j con los mismos IDC que MySQL", bool(hilo) and n4 == {h["IDC"] for h in hilo}, f"{len(n4)} comentarios")
except Exception as e:
    omitir(G, "Neo4j", f"no disponible: {str(e)[:60]}")

# ------------------------------------------------------------------ informe
ancho = max(len(r[1]) for r in resultados)
print()
grupo_actual = None
for g, nombre, est, det in resultados:
    if g != grupo_actual:
        print(f"\n== {g} ==")
        grupo_actual = g
    marca = {"OK": "[ OK ]", "FALLO": "[FALLO]", "OMITIDO": "[omit]"}[est]
    print(f" {marca} {nombre}" + (f"  ->  {det}" if det else ""))
ok = sum(r[2] == "OK" for r in resultados); mal = sum(r[2] == "FALLO" for r in resultados); om = sum(r[2] == "OMITIDO" for r in resultados)
print(f"\nResumen: {ok} correctas, {mal} con fallo, {om} omitidas.")
sys.exit(1 if mal else 0)
