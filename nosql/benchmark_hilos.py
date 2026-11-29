
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from hilos import get_hilo_sql, get_hilo_neo4j


def medir(funcion, raiz, repeticiones):
    funcion(raiz)                                   # la primera llamada se descarta (calentamiento)
    tiempos = []
    for _ in range(repeticiones):
        t = time.perf_counter()
        n = len(funcion(raiz))
        tiempos.append((time.perf_counter() - t) * 1000)
    return n, tiempos


if __name__ == "__main__":
    raiz = int(sys.argv[1]) if len(sys.argv) > 1 else 2000001
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    print(f"Hilo {raiz}, {reps} repeticiones (tiempos en milisegundos)\n")
    print(f"{'Motor':<18}{'comentarios':>12}{'media':>9}{'mediana':>9}{'minimo':>9}{'maximo':>9}")
    for nombre, f in (("MySQL (recursiva)", get_hilo_sql), ("Neo4j (grafo)", get_hilo_neo4j)):
        try:
            n, t = medir(f, raiz, reps)
            print(f"{nombre:<18}{n:>12}{statistics.mean(t):>9.1f}{statistics.median(t):>9.1f}{min(t):>9.1f}{max(t):>9.1f}")
        except Exception as e:
            print(f"{nombre:<18} no se pudo medir: {str(e)[:70]}")
    print("\nCopien estas cifras en docs/informe/datos.json, campo mediciones_hilos.")
