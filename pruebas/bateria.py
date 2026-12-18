"""Corre Proyecto.mzn sobre una carpeta de .dzn y guarda un CSV con valor, estado y tiempo.

Uso: python pruebas/bateria.py SOLVER LIMITE_S SALIDA.csv ESPERADOS.csv ARCHIVO.dzn...
"""
import csv
import os
import re
import subprocess
import sys
import time

solver, limite, salida, esperados, *archivos = sys.argv[1:]
limite = int(limite)
MODELO = os.environ.get("MODELO", "Proyecto.mzn")
esp = {}
for fila in csv.reader(open(esperados)):
    if fila and fila[0] != "prueba":
        esp[fila[0]] = fila[1]


def clave(ruta):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", ruta)]


with open(salida, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["instancia", "solver", "esperado", "obtenido", "estado", "tiempo_s"])
    for ruta in sorted(archivos, key=clave):
        nombre = os.path.basename(ruta)[:-4]
        t = time.time()
        try:
            r = subprocess.run(
                ["minizinc", "--solver", solver, "--time-limit", str(limite * 1000),
                 MODELO, ruta],
                capture_output=True, text=True, timeout=limite + 60)
            out = r.stdout
        except subprocess.TimeoutExpired:
            out = ""
        dt = time.time() - t
        m = re.search(r"Polarizacion: ([\d.]+)", out)
        if "==========" in out:
            estado = "OPTIMO"
        elif m:
            estado = "SIN_PRUEBA"
        else:
            estado = "SIN_SOLUCION"
        w.writerow([nombre, solver, esp.get(nombre, ""), m.group(1) if m else "", estado, f"{dt:.2f}"])
        f.flush()
