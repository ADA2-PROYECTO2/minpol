"""Genera las tablas de LaTeX del informe a partir de los CSV de informe/resultados.

Uso (desde la raíz del repositorio): python informe/generar_tablas.py
Cada CSV lo produce pruebas/bateria.py.
"""
import csv
import os
import re

RES = "informe/resultados"
SALIDA = "informe"


def leer(nombre):
    ruta = os.path.join(RES, nombre)
    if not os.path.exists(ruta):
        return {}
    with open(ruta, newline="") as f:
        return {fila["instancia"]: fila for fila in csv.DictReader(f)}


def dimensiones(instancia):
    """(n, m) de una instancia leyendo su .dzn."""
    for carpeta in ("DatosProyecto", "MisInstancias"):
        for ext in (".dzn", ".mpl"):
            ruta = os.path.join(carpeta, instancia + ext)
            if os.path.exists(ruta):
                texto = open(ruta).read()
                if ext == ".dzn":
                    return (int(re.search(r"\bn\s*=\s*(\d+)", texto).group(1)),
                            int(re.search(r"\bm\s*=\s*(\d+)", texto).group(1)))
                lineas = texto.split("\n")
                return int(lineas[0]), int(lineas[1])
    return None, None


def numero(x, dec=3):
    return "--" if x in ("", None) else f"{float(x):.{dec}f}"


def celda_solver(fila, esperado):
    """Valor obtenido y tiempo; '$^{\\dagger}$' si no se probó optimalidad."""
    if not fila or fila["estado"] == "SIN_SOLUCION":
        return "--", "--"
    valor = numero(fila["obtenido"])
    marca = "" if fila["estado"] == "OPTIMO" else r"$^{\dagger}$"
    return valor + marca, f"{float(fila['tiempo_s']):.2f}"


def tabla(nombre_salida, instancias, cbc, gecode, esperados):
    filas = []
    for nombre in instancias:
        n, m = dimensiones(nombre)
        esp = esperados.get(nombre)
        v_cbc, t_cbc = celda_solver(cbc.get(nombre), esp)
        v_ge, t_ge = celda_solver(gecode.get(nombre), esp)
        filas.append(
            f"{nombre} & {n} & {m} & {numero(esp)} & {v_cbc} & {t_cbc} & {v_ge} & {t_ge} \\\\")
    cuerpo = "\n".join(filas)
    with open(os.path.join(SALIDA, nombre_salida), "w") as f:
        f.write("% Generado por informe/generar_tablas.py; no editar a mano.\n")
        f.write("\\begin{tabular}{lrrrrrrr}\n\\toprule\n")
        f.write("Instancia & $n$ & $m$ & Esperado & CBC & $t$ (s) & Gecode & $t$ (s) \\\\\n\\midrule\n")
        f.write(cuerpo + "\n\\bottomrule\n\\end{tabular}\n")


def celda(fila):
    """Valor y tiempo en una sola celda: '605.278 (52.7 s)'; $^{\\dagger}$ si no hay prueba."""
    if not fila or fila["estado"] == "SIN_SOLUCION":
        return "sin solución"
    marca = "" if fila["estado"] == "OPTIMO" else r"$^{\dagger}$"
    return f"{float(fila['obtenido']):.3f}{marca} ({float(fila['tiempo_s']):.1f})"


def tabla_versiones(final_cbc, v1_cbc, final_ge, v1_ge):
    """Modelo con implicaciones (v1) frente al modelo final, en las instancias que más cambian."""
    filas = []
    for nombre in ("MinPol11", "MinPol19", "MinPol20", "MinPol28", "MiInstancia3", "MiInstancia4", "MiInstancia5"):
        n, m = dimensiones(nombre)
        filas.append(
            f"{nombre} & {m} & {celda(v1_cbc.get(nombre))} & {celda(final_cbc.get(nombre))} & "
            f"{celda(v1_ge.get(nombre))} & {celda(final_ge.get(nombre))} \\\\")
    with open(os.path.join(SALIDA, "tabla_versiones.tex"), "w") as f:
        f.write("% Generado por informe/generar_tablas.py; no editar a mano.\n")
        f.write("\\begin{tabular}{lrllll}\n\\toprule\n")
        f.write(" & & \\multicolumn{2}{c}{CBC} & \\multicolumn{2}{c}{Gecode} \\\\\n")
        f.write("\\cmidrule(lr){3-4}\\cmidrule(lr){5-6}\n")
        f.write("Instancia & $m$ & implicaciones & binarias & implicaciones & binarias \\\\\n\\midrule\n")
        f.write("\n".join(filas) + "\n\\bottomrule\n\\end{tabular}\n")


def tabla_resumen(series):
    """Resumen sobre las 30 instancias oficiales: óptimos probados, tiempo total y máximo."""
    filas = []
    for etiqueta, datos in series:
        if not datos:
            continue
        claves = [f"MinPol{i}" for i in range(1, 31)]
        opt = sum(datos[k]["estado"] == "OPTIMO" for k in claves)
        tiempos = [float(datos[k]["tiempo_s"]) for k in claves]
        filas.append(f"{etiqueta} & {opt} de 30 & {sum(tiempos):.1f} & {max(tiempos):.1f} \\\\")
    with open(os.path.join(SALIDA, "tabla_resumen.tex"), "w") as f:
        f.write("% Generado por informe/generar_tablas.py; no editar a mano.\n")
        f.write("\\begin{tabular}{lrrr}\n\\toprule\n")
        f.write("Solver y modelo & Óptimos probados & Tiempo total (s) & Máximo (s) \\\\\n\\midrule\n")
        f.write("\n".join(filas) + "\n\\bottomrule\n\\end{tabular}\n")


def esperados_de(ruta):
    with open(ruta, newline="") as f:
        return {r[0]: r[1] for r in csv.reader(f) if r and r[0] != "prueba"}


def main():
    cbc_of, ge_of = leer("cbc_oficial.csv"), leer("gecode_oficial.csv")
    cbc_pr, ge_pr = leer("cbc_propias.csv"), leer("gecode_propias.csv")
    esp_of = esperados_de("DatosProyecto/resultados_esperados.csv")
    esp_pr = esperados_de("MisInstancias/resultados_esperados.csv")

    oficiales = [f"MinPol{i}" for i in range(1, 31)] + (["Prueba31"] if "Prueba31" in cbc_of else [])
    tabla("tabla_oficial.tex", oficiales, cbc_of, ge_of, esp_of)
    tabla("tabla_propias.tex", [f"MiInstancia{i}" for i in range(1, 6)], cbc_pr, ge_pr, esp_pr)

    v1_cbc_of, v1_ge_of = leer("v1_cbc_oficial.csv"), leer("v1_gecode_oficial.csv")
    v1_cbc_pr, v1_ge_pr = leer("v1_cbc_propias.csv"), leer("v1_gecode_propias.csv")
    tabla_versiones(cbc_of | cbc_pr, v1_cbc_of | v1_cbc_pr, ge_of | ge_pr, v1_ge_of | v1_ge_pr)
    tabla_resumen([("CBC, binarias (final)", cbc_of), ("CBC, implicaciones", v1_cbc_of),
                   ("Gecode, binarias (final)", ge_of), ("Gecode, implicaciones", v1_ge_of)])


if __name__ == "__main__":
    main()
