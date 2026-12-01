from pathlib import Path

import pytest

from modelo.entrada import Instancia, leer_mpl
from modelo.polarizacion import aplicar, costo, mediana, movimientos, polarizacion

RAIZ = Path(__file__).resolve().parent.parent


@pytest.fixture
def seccion_2_2():
    return Instancia(
        n=10, m=3, p=[8, 0, 2], v=[0, 0.5, 1], ce=[0, 0, 0],
        c=[[0, 3, 5], [2, 0, 3], [4, 3, 0]], ct=9, max_movs=4,
    )


def test_consenso_sin_polarizacion():
    assert polarizacion([0, 10, 0], [0, 0.5, 1]) == 0


def test_mediana_par_toma_el_central_inferior():
    assert mediana([1, 1], [0.2, 0.8]) == 0.2


def test_polarizacion_ejemplo_2_4():
    inst = leer_mpl(RAIZ / "casos" / "ejemplo.mpl")
    assert polarizacion(inst.p, inst.v) == pytest.approx(4)


def test_seccion_2_2(seccion_2_2):
    x = [[0, 0, 0], [0, 0, 0], [2, 0, 0]]
    assert aplicar(seccion_2_2, x) == [10, 0, 0]
    assert polarizacion(aplicar(seccion_2_2, x), seccion_2_2.v) == 0
    assert costo(seccion_2_2, x) == pytest.approx(9.6)
    assert movimientos(x) == 4


def test_costo_extra_opinion_vacia(seccion_2_2):
    x = [[0, 1, 0], [0, 0, 0], [0, 0, 0]]
    assert costo(seccion_2_2, x) == pytest.approx(3 * 1.8)
    seccion_2_2.ce = [0, 2, 0]
    assert costo(seccion_2_2, x) == pytest.approx(3 * 1.8 + 2)
