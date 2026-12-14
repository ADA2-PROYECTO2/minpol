import json
import shutil
import subprocess
import time
from dataclasses import dataclass

from modelo.entrada import leer_dzn
from modelo.polarizacion import aplicar, costo, movimientos, polarizacion

LIMITE_S = 60


@dataclass
class Solucion:
    x: list[list[int]] | None
    polarizacion: float | None
    costo: float | None
    movimientos: int | None
    estado: str
    tiempo: float


def minizinc_disponible():
    return shutil.which("minizinc") is not None


def resolver(ruta_dzn, modelo="Proyecto.mzn", solver="cbc", timeout_s=LIMITE_S):
    if not minizinc_disponible():
        raise RuntimeError("MiniZinc no está instalado o no está en el PATH. Instálalo desde minizinc.org y verifica con 'minizinc --solvers'.")
    cmd = [
        "minizinc", "--solver", solver, "--json-stream", "--output-mode", "json",
        "--time-limit", str(int(timeout_s * 1000)), modelo, ruta_dzn,
    ]
    inicio = time.perf_counter()
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s + 30)
    except subprocess.TimeoutExpired:
        raise RuntimeError(
            f"MiniZinc no respondió en {timeout_s + 30} s y se canceló la ejecución. "
            "Prueba con otro solver o con una instancia más pequeña."
        ) from None
    tiempo = time.perf_counter() - inicio
    x = None
    estado = "ERROR"
    for linea in proc.stdout.splitlines():
        try:
            msg = json.loads(linea)
        except json.JSONDecodeError:
            continue
        if msg.get("type") == "solution":
            x = msg["output"]["json"]["x"]
            estado = "SATISFIED"
        elif msg.get("type") == "status":
            estado = msg["status"]
        elif msg.get("type") == "error":
            lugar = msg.get("location") or {}
            donde = f" ({lugar['filename']}, línea {lugar['firstLine']})" if lugar.get("filename") else ""
            raise RuntimeError(f"Error del modelo: {msg.get('message', msg)}{donde}")
    if estado == "ERROR" and proc.returncode != 0:
        raise RuntimeError(f"MiniZinc falló: {proc.stderr.strip()}")
    if x is None:
        return Solucion(None, None, None, None, estado, tiempo)
    inst = leer_dzn(ruta_dzn)
    return Solucion(
        x, polarizacion(aplicar(inst, x), inst.v), costo(inst, x), movimientos(x), estado, tiempo
    )
