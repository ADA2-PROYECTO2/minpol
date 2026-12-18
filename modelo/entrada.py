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


# Conversores para _fila y los valores sueltos. Lanzan ValueError con un
# mensaje que la GUI muestra tal cual.
def _real(texto):
    t = texto.strip()
    try:
        x = float(t)
    except ValueError:
        # Coma decimal (0,5): solo llega aquí en valores sueltos como ct, porque
        # en las listas la coma ya se usó para separar los valores.
        if not re.fullmatch(r"[+-]?\d+,\d+", t):
            raise ValueError(f"'{t}' no es un número") from None
        x = float(t.replace(",", "."))
    if not abs(x) < float("inf"):
        raise ValueError(f"'{t}' no es un número finito")
    return x


def _entero(texto):
    x = _real(texto)
    if not x.is_integer():
        raise ValueError(f"'{texto.strip()}' no es un entero")
    return int(x)


def _lista_de(tipo):
    return lambda texto: _fila(texto, tipo)


def _campo(nombre, texto, tipo):
    try:
        return tipo(texto)
    except ValueError as e:
        raise ValueError(f"{nombre}: {e}") from None


def _leer_texto(ruta):
    # utf-8-sig quita el BOM que deja el Bloc de notas; open() en modo texto
    # convierte los saltos de línea de Windows (\r\n) en \n.
    try:
        with open(ruta, encoding="utf-8-sig") as f:
            return f.read()
    except UnicodeDecodeError:
        raise ValueError("el archivo no es texto UTF-8") from None


def validar(inst):
    """Revisa que la instancia cumpla la entrada de la sección 3.1 del enunciado."""
    n, m = inst.n, inst.m
    if n <= 0:
        raise ValueError(f"n debe ser positivo y es {n}")
    if m <= 0:
        raise ValueError(f"m debe ser positivo y es {m}")
    pista = " (los decimales van con punto: la coma separa los valores)"
    for nombre, xs in (("p", inst.p), ("v", inst.v), ("ce", inst.ce)):
        if len(xs) != m:
            extra = pista if len(xs) > m and nombre != "p" else ""
            raise ValueError(f"{nombre} debe tener m = {m} valores y tiene {len(xs)}{extra}")
    if len(inst.c) != m:
        raise ValueError(f"la matriz de costos debe tener m = {m} filas y tiene {len(inst.c)}")
    for i, fila in enumerate(inst.c, 1):
        if len(fila) != m:
            extra = pista if len(fila) > m else ""
            raise ValueError(
                f"la fila {i} de costos debe tener m = {m} valores y tiene {len(fila)}{extra}"
            )
    if any(x < 0 for x in inst.p):
        raise ValueError("p no puede tener valores negativos")
    if sum(inst.p) != n:
        raise ValueError(f"la suma de p es {sum(inst.p)} y debe ser igual a n = {n}")
    if any(not 0 <= x <= 1 for x in inst.v):
        raise ValueError("los valores de v deben estar entre 0 y 1")
    if any(x < 0 for x in inst.ce):
        raise ValueError("ce no puede tener valores negativos")
    for i, fila in enumerate(inst.c, 1):
        if any(x < 0 for x in fila):
            raise ValueError(f"la fila {i} de costos tiene valores negativos")
        if fila[i - 1] != 0:
            raise ValueError(f"el costo de la opinión {i} a sí misma debe ser 0")
    if inst.ct < 0:
        raise ValueError(f"ct no puede ser negativo y es {inst.ct:g}")
    if inst.max_movs < 0:
        raise ValueError(f"MaxMovs no puede ser negativo y es {inst.max_movs}")
    return inst


def de_dict(d):
    """Instancia validada a partir de los valores (texto o número) de la GUI."""

    def campo(nombre, x, tipo):
        return _campo(nombre, str(x), tipo)

    def lista(nombre, xs, tipo):
        return [campo(nombre, x, tipo) for x in xs]

    return validar(Instancia(
        n=campo("n", d["n"], _entero),
        m=campo("m", d["m"], _entero),
        p=lista("p", d["p"], _entero),
        v=lista("v", d["v"], _real),
        ce=lista("ce", d["ce"], _real),
        c=[lista(f"fila {i} de costos", f, _real) for i, f in enumerate(d["c"], 1)],
        ct=campo("ct", d["ct"], _real),
        max_movs=campo("MaxMovs", d["max_movs"], _entero),
    ))


def leer_mpl(ruta):
    # Cada elemento es (número de línea en el archivo, texto), sin las líneas vacías.
    lineas = [
        (i, l.strip()) for i, l in enumerate(_leer_texto(ruta).splitlines(), 1) if l.strip()
    ]
    if len(lineas) < 2:
        raise ValueError("el archivo debe empezar con n y m en líneas separadas")

    def campo(k, nombre, tipo):
        num, texto = lineas[k]
        return _campo(f"línea {num} ({nombre})", texto, tipo)

    n = campo(0, "n", _entero)
    m = campo(1, "m", _entero)
    if m <= 0:
        raise ValueError(f"m debe ser positivo y es {m}")
    if len(lineas) != 7 + m:
        raise ValueError(
            f"con m = {m} el archivo debe tener {7 + m} líneas con datos y tiene {len(lineas)}"
        )
    return validar(Instancia(
        n=n,
        m=m,
        p=campo(2, "p", _lista_de(_entero)),
        v=campo(3, "v", _lista_de(_real)),
        ce=campo(4, "ce", _lista_de(_real)),
        c=[campo(5 + i, f"fila {i + 1} de costos", _lista_de(_real)) for i in range(m)],
        ct=campo(5 + m, "ct", _real),
        max_movs=campo(6 + m, "MaxMovs", _entero),
    ))


def _arreglo(texto):
    if not (texto.startswith("[") and texto.endswith("]")):
        raise ValueError("debe escribirse entre corchetes [ ]")
    return texto[1:-1]


def leer_dzn(ruta):
    texto = re.sub(r"%[^\n]*", "", _leer_texto(ruta))  # comentarios de MiniZinc
    d = {k: v.strip() for k, v in re.findall(r"(\w+)\s*=\s*(.*?);", texto, re.S)}
    faltan = [k for k in ("n", "m", "p", "v", "ce", "costo", "ct", "MaxMovs") if k not in d]
    if faltan:
        raise ValueError("faltan parámetros: " + ", ".join(faltan))

    def lista(nombre, tipo):
        return _campo(nombre, d[nombre], lambda t: _fila(_arreglo(t), tipo))

    matriz = re.sub(r"\s+", "", d["costo"])
    if not (matriz.startswith("[|") and matriz.endswith("|]")):
        raise ValueError("costo debe escribirse como matriz [| ... | ... |]")
    filas = [f for f in matriz[2:-2].split("|") if f]
    return validar(Instancia(
        n=_campo("n", d["n"], _entero),
        m=_campo("m", d["m"], _entero),
        p=lista("p", _entero),
        v=lista("v", _real),
        ce=lista("ce", _real),
        c=[_campo(f"fila {i} de costos", f, _lista_de(_real)) for i, f in enumerate(filas, 1)],
        ct=_campo("ct", d["ct"], _real),
        max_movs=_campo("MaxMovs", d["MaxMovs"], _entero),
    ))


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


def a_mpl(inst):
    lineas = [str(inst.n), str(inst.m)]
    lineas += [",".join(_num(x) for x in f) for f in (inst.p, inst.v, inst.ce, *inst.c)]
    lineas += [_num(inst.ct), str(inst.max_movs)]
    return "\n".join(lineas) + "\n"
