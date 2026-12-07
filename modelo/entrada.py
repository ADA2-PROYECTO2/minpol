import re
from dataclasses import dataclass


@dataclass
class Instancia:
    n: int                      # num de personas
    m: int                      # num de opiniones
    p: list[int]                # distribucipn de las personas por opinion
    v: list[float]              # valores de las opiniones (rango entre 0 y 1)
    ce: list[float]             # costos extras de las opiniones (si antes no tenian seguidores por asi decirles)
    c: list[list[float]]        # costos unitarios de mover una persona de la op i a la op j
    ct: float                   # limitador de cuanto es el costo maximo que se puede asumir
    max_movs: int               # limitador de cuantos son los movimientos maximos que se pueden asumir


# no comentaré estas funciones pa leer archivos, me aburro
def _fila(texto, tipo):
    return [tipo(t) for t in texto.split(",") if t.strip()]


def leer_mpl(ruta):
    with open(ruta, encoding="utf-8") as f:
        lineas = [l.strip() for l in f if l.strip()]
    m = int(lineas[1])
    return Instancia(
        n=int(lineas[0]),
        m=m,
        p=_fila(lineas[2], int),
        v=_fila(lineas[3], float),
        ce=_fila(lineas[4], float),
        c=[_fila(l, float) for l in lineas[5:5 + m]],
        ct=float(lineas[5 + m]),
        max_movs=int(lineas[6 + m]),
    )


def leer_dzn(ruta):
    with open(ruta, encoding="utf-8") as f:
        texto = f.read()
    d = {k: v.strip() for k, v in re.findall(r"(\w+)\s*=\s*(.*?);", texto, re.S)}
    matriz = re.sub(r"\s+", "", d["costo"]).strip("[]")
    return Instancia(
        n=int(d["n"]),
        m=int(d["m"]),
        p=_fila(d["p"].strip("[]"), int),
        v=_fila(d["v"].strip("[]"), float),
        ce=_fila(d["ce"].strip("[]"), float),
        c=[_fila(f, float) for f in matriz.split("|") if f],
        ct=float(d["ct"]),
        max_movs=int(d["MaxMovs"]),
    )


def _num(x):
    return format(x, ".15g")


def _lista(xs):
    return "[" + ",".join(_num(x) for x in xs) + "]"


def a_dzn(inst):
    filas = "\n".join(",".join(_num(x) for x in f) + "|" for f in inst.c)
    return (
        f"n = {inst.n};\n"
        f"m = {inst.m};\n"
        f"p = {_lista(inst.p)};\n"
        f"v = {_lista(inst.v)};\n"
        f"ce = {_lista(inst.ce)};\n"
        f"costo = [|{filas}];\n"
        f"ct = {_num(inst.ct)};\n"
        f"MaxMovs = {inst.max_movs};\n"
    )
