from pathlib import Path

import pytest

from modelo.entrada import a_dzn, a_mpl, de_dict, leer_dzn, leer_mpl

RAIZ = Path(__file__).resolve().parent.parent


def test_leer_mpl_ejemplo():
    inst = leer_mpl(RAIZ / "casos" / "ejemplo.mpl")
    assert (inst.n, inst.m, inst.ct, inst.max_movs) == (20, 5, 20, 18)
    assert inst.p == [12, 4, 0, 4, 0]
    assert inst.v == [0, 0.25, 0.5, 0.75, 1]
    assert inst.ce == [1, 2, 1, 1, 3]
    assert inst.c[4] == [8, 5, 3, 2, 0]


def test_ida_y_vuelta_dzn(tmp_path):
    inst = leer_mpl(RAIZ / "casos" / "ejemplo.mpl")
    ruta = tmp_path / "x.dzn"
    ruta.write_text(a_dzn(inst))
    assert leer_dzn(ruta) == inst


@pytest.mark.parametrize("ruta", ["casos/ejemplo.mpl", "DatosProyecto/MinPol1.dzn"])
def test_ida_y_vuelta_mpl(tmp_path, ruta):
    lector = leer_mpl if ruta.endswith(".mpl") else leer_dzn
    inst = lector(RAIZ / ruta)
    copia = tmp_path / "x.mpl"
    copia.write_text(a_mpl(inst))
    assert leer_mpl(copia) == inst


def test_de_dict_desde_texto_de_la_gui():
    inst = leer_mpl(RAIZ / "casos" / "ejemplo.mpl")
    datos = {k: str(getattr(inst, k)) for k in ("n", "m", "ct", "max_movs")}
    datos |= {k: [str(x) for x in getattr(inst, k)] for k in ("p", "v", "ce")}
    datos["c"] = [[str(x) for x in f] for f in inst.c]
    assert de_dict(datos) == inst
    with pytest.raises(ValueError, match=r"p: '4.5' no es un entero"):
        de_dict(datos | {"p": ["4.5"]})
    with pytest.raises(ValueError, match=r"fila 1 de costos: '' no es un número"):
        de_dict(datos | {"c": [[""]]})


def test_leer_dzn_minpol1():
    inst = leer_dzn(RAIZ / "DatosProyecto" / "MinPol1.dzn")
    assert (inst.n, inst.m, inst.ct, inst.max_movs) == (5, 5, 16.38, 5)
    assert inst.p == [1] * 5
    assert inst.c[0][1] == 2.427
    assert inst.c[4][4] == 0


def test_a_dzn_formato_minpol1():
    ruta = RAIZ / "DatosProyecto" / "MinPol1.dzn"
    assert a_dzn(leer_dzn(ruta)) == ruta.read_text()


# --- Casos borde ---------------------------------------------------------

DATOS = RAIZ / "DatosProyecto"
EJEMPLO = (RAIZ / "casos" / "ejemplo.mpl").read_text()
MINPOL1 = (DATOS / "MinPol1.dzn").read_text()


def escribir(tmp_path, nombre, texto):
    # write_bytes deja los \r\n tal cual, sin traducirlos.
    ruta = tmp_path / nombre
    ruta.write_bytes(texto.encode("utf-8"))
    return ruta


def mpl_con(**cambios):
    """El ejemplo con algunas líneas reemplazadas: cambios = {índice: texto}."""
    lineas = EJEMPLO.splitlines()
    for i, texto in cambios.items():
        lineas[int(i[1:])] = texto
    return "\n".join(lineas) + "\n"


@pytest.fixture
def ejemplo():
    return leer_mpl(RAIZ / "casos" / "ejemplo.mpl")


def test_mpl_espacios_alrededor_de_comas(tmp_path, ejemplo):
    texto = mpl_con(l2=" 12 , 4,0 ,  4,\t0 ", l3="0, 0.25, 0.5, 0.75, 1", l9="8 ,5 ,3 ,2 ,0")
    assert leer_mpl(escribir(tmp_path, "a.mpl", texto)) == ejemplo


def test_mpl_lineas_vacias(tmp_path, ejemplo):
    texto = "\n\n" + EJEMPLO.replace("\n5\n", "\n5\n\n   \n") + "\n\n  \n"
    assert leer_mpl(escribir(tmp_path, "a.mpl", texto)) == ejemplo


def test_mpl_saltos_de_linea_windows_y_bom(tmp_path, ejemplo):
    texto = "﻿" + EJEMPLO.replace("\n", "\r\n") + "\r\n"
    assert leer_mpl(escribir(tmp_path, "a.mpl", texto)) == ejemplo


def test_mpl_coma_decimal_en_valor_suelto(tmp_path):
    inst = leer_mpl(escribir(tmp_path, "a.mpl", mpl_con(l10="20,5")))
    assert inst.ct == 20.5


def test_mpl_enteros_escritos_como_reales(tmp_path, ejemplo):
    inst = leer_mpl(escribir(tmp_path, "a.mpl", mpl_con(l0="20.0", l11="18.0")))
    assert (inst.n, inst.max_movs) == (20, 18)
    assert isinstance(inst.n, int)


@pytest.mark.parametrize(
    "cambios, mensaje",
    [
        ({"l3": "0,0,25,0,5,0,75,1"}, r"v debe tener m = 5 valores y tiene 8 \(los decimales van con punto"),
        ({"l2": "12,4,0,4,1"}, r"la suma de p es 21 y debe ser igual a n = 20"),
        ({"l2": "12,4,0,4"}, r"p debe tener m = 5 valores y tiene 4"),
        ({"l4": "1,2,1,1,3,7"}, r"ce debe tener m = 5 valores y tiene 6"),
        ({"l7": "3,2,0,2"}, r"la fila 3 de costos debe tener m = 5 valores y tiene 4"),
        ({"l9": "8,5,3,2,0,5"}, r"la fila 5 de costos debe tener m = 5 valores y tiene 6 \(los decimales"),
        ({"l3": "0,0.25,dos,0.75,1"}, r"línea 4 \(v\): 'dos' no es un número"),
        ({"l0": "20.5"}, r"línea 1 \(n\): '20.5' no es un entero"),
        ({"l2": "12,4.5,0,3.5,0"}, r"línea 3 \(p\): '4.5' no es un entero"),
        ({"l10": "inf"}, r"línea 11 \(ct\): 'inf' no es un número finito"),
        ({"l3": "0,0.25,0.5,0.75,1.5"}, r"v deben estar entre 0 y 1"),
        ({"l5": "0,-2,4,5,7"}, r"la fila 1 de costos tiene valores negativos"),
        ({"l6": "1,1,3,4,6"}, r"el costo de la opinión 2 a sí misma debe ser 0"),
        ({"l2": "16,-4,0,4,4"}, r"p no puede tener valores negativos"),
        ({"l10": "-1"}, r"ct no puede ser negativo"),
    ],
)
def test_mpl_invalido(tmp_path, cambios, mensaje):
    with pytest.raises(ValueError, match=mensaje):
        leer_mpl(escribir(tmp_path, "a.mpl", mpl_con(**cambios)))


def test_mpl_falta_una_fila_de_costos(tmp_path):
    lineas = EJEMPLO.splitlines()
    del lineas[9]
    with pytest.raises(ValueError, match=r"con m = 5 el archivo debe tener 12 líneas con datos y tiene 11"):
        leer_mpl(escribir(tmp_path, "a.mpl", "\n".join(lineas)))


def test_mpl_vacio(tmp_path):
    with pytest.raises(ValueError, match=r"debe empezar con n y m"):
        leer_mpl(escribir(tmp_path, "a.mpl", "\n\n"))


def test_mpl_no_utf8(tmp_path):
    ruta = tmp_path / "a.mpl"
    ruta.write_bytes(b"\xff\xfe2\x000\x00")
    with pytest.raises(ValueError, match=r"no es texto UTF-8"):
        leer_mpl(ruta)


def test_dzn_espacios_comentarios_y_crlf(tmp_path):
    texto = (
        "% instancia de prueba\r\n"
        "n=5 ;\r\nm = 5;\r\n\r\n"
        "p = [ 1, 1 ,1,1, 1 ];  % uno por opinión\r\n"
        "v = [0.109, 0.391, 0.481, 0.789, 0.976];\r\n"
        "ce = [5.556,12.897,18.251,2.757,3.138];\r\n"
        "costo = [| 0, 2.427, 3.309, 2.866, 1.598\r\n"
        "         | 0.575, 0, 0.932, 2.23, 4.082\r\n"
        "         | 2.177, 3.632, 0, 2.745, 0.728\r\n"
        "         | 3.222, 0.569, 1.791, 0, 4.467\r\n"
        "         | 2.561, 2.53, 0.399, 3.137, 0 |];\r\n"
        "ct = 16,38;\r\nMaxMovs = 5;\r\n\r\n"
    )
    assert leer_dzn(escribir(tmp_path, "a.dzn", texto)) == leer_dzn(DATOS / "MinPol1.dzn")


@pytest.mark.parametrize(
    "viejo, nuevo, mensaje",
    [
        ("MaxMovs = 5;\n", "", r"faltan parámetros: MaxMovs"),
        ("p = [1,1,1,1,1];", "p = [1,1,1,1,2];", r"la suma de p es 6 y debe ser igual a n = 5"),
        ("p = [1,1,1,1,1];", "p = 1,1,1,1,1;", r"p: debe escribirse entre corchetes"),
        ("costo = [|", "costo = [", r"costo debe escribirse como matriz"),
        ("2.177,3.632,0,2.745,0.728|\n", "2.177,3.632,0,2.745|\n", r"la fila 3 de costos debe tener m = 5 valores y tiene 4"),
        ("2.561,2.53,0.399,3.137,0|", "", r"la matriz de costos debe tener m = 5 filas y tiene 4"),
        ("m = 5;", "m = 4;", r"p debe tener m = 4 valores y tiene 5"),
        ("ct = 16.38;", "ct = x;", r"ct: 'x' no es un número"),
    ],
)
def test_dzn_invalido(tmp_path, viejo, nuevo, mensaje):
    assert viejo in MINPOL1
    with pytest.raises(ValueError, match=mensaje):
        leer_dzn(escribir(tmp_path, "a.dzn", MINPOL1.replace(viejo, nuevo)))


# --- Las 30 instancias del proyecto --------------------------------------

INSTANCIAS = sorted(DATOS.glob("MinPol*.dzn"), key=lambda r: int(r.stem[6:]))


def test_estan_las_30_instancias():
    assert len(INSTANCIAS) == 30


@pytest.mark.parametrize("ruta", INSTANCIAS, ids=lambda r: r.stem)
def test_instancias_del_proyecto(ruta, tmp_path):
    inst = leer_dzn(ruta)
    assert sum(inst.p) == inst.n
    assert len(inst.p) == len(inst.v) == len(inst.ce) == len(inst.c) == inst.m
    assert all(len(fila) == inst.m for fila in inst.c)
    copia = tmp_path / "copia.dzn"
    copia.write_text(a_dzn(inst))
    assert leer_dzn(copia) == inst
