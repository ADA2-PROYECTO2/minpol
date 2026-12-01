from pathlib import Path

from modelo.entrada import a_dzn, leer_dzn, leer_mpl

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


def test_leer_dzn_minpol1():
    inst = leer_dzn(RAIZ / "DatosProyecto" / "MinPol1.dzn")
    assert (inst.n, inst.m, inst.ct, inst.max_movs) == (5, 5, 16.38, 5)
    assert inst.p == [1] * 5
    assert inst.c[0][1] == 2.427
    assert inst.c[4][4] == 0


def test_a_dzn_formato_minpol1():
    ruta = RAIZ / "DatosProyecto" / "MinPol1.dzn"
    assert a_dzn(leer_dzn(ruta)) == ruta.read_text()
