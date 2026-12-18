"""Ejemplo de la sección 2.4 del enunciado: salidas válidas y optimalidad por enumeración."""
from pathlib import Path

import pytest

from modelo.entrada import leer_mpl
from modelo.polarizacion import aplicar, costo, mediana, movimientos, polarizacion
from modelo.solver import minizinc_disponible, resolver

RAIZ = Path(__file__).resolve().parent.parent
INST = leer_mpl(RAIZ / "casos" / "ejemplo.mpl")


def matriz(movs):
    """Matriz x (m x m) con sólo los movimientos de {(i, j): personas}, opiniones desde 1."""
    x = [[0] * INST.m for _ in range(INST.m)]
    for (i, j), q in movs.items():
        x[i - 1][j - 1] = q
    return x


# (movimientos, distribución final, costo, movimientos totales, polarización)
SALIDAS = {
    "A": ({}, [12, 4, 0, 4, 0], 0.0, 0, 4.0),
    "B": ({(4, 2): 4}, [12, 8, 0, 0, 0], 9.6, 8, 2.0),
    "C": ({(4, 1): 4}, [16, 4, 0, 0, 0], 19.2, 12, 1.0),
    "D": ({(2, 1): 4, (4, 1): 2, (4, 2): 2}, [18, 2, 0, 0, 0], 19.2, 14, 0.5),
}


@pytest.mark.parametrize("nombre", SALIDAS)
def test_salidas_del_ejemplo(nombre):
    movs, pf_esperado, costo_esperado, movs_esperados, pol_esperada = SALIDAS[nombre]
    x = matriz(movs)
    pf = aplicar(INST, x)
    assert pf == pf_esperado
    assert costo(INST, x) == pytest.approx(costo_esperado)
    assert movimientos(x) == movs_esperados
    assert polarizacion(pf, INST.v) == pytest.approx(pol_esperada)
    assert costo(INST, x) <= INST.ct and movimientos(x) <= INST.max_movs


def mejor_polarizacion_por_enumeracion():
    """Prueba todas las formas de repartir a las personas de cada opinión (con poda)."""
    m = INST.m
    mejor = [float("inf")]

    def repartir(i, j, restantes, x, gasto, movs):
        if gasto > INST.ct + 1e-9 or movs > INST.max_movs:
            return
        if i == m:
            pol = polarizacion(aplicar(INST, x), INST.v)
            mejor[0] = min(mejor[0], pol)
            return
        # la última columna de cada fila recibe lo que queda de esa opinión
        rango = [restantes] if j == m - 1 else range(restantes + 1)
        for q in rango:
            x[i][j] = q
            extra = 0.0
            if i != j and q:
                extra = (INST.c[i][j] * (1 + INST.p[i] / INST.n)
                         + (INST.ce[j] if INST.p[j] == 0 else 0)) * q
            if j == m - 1:
                repartir(i + 1, 0, INST.p[i + 1] if i + 1 < m else 0, x,
                         gasto + extra, movs + abs(j - i) * q)
            else:
                repartir(i, j + 1, restantes - q, x, gasto + extra, movs + abs(j - i) * q)
        x[i][j] = 0

    x = [[0] * m for _ in range(m)]
    repartir(0, 0, INST.p[0], x, 0.0, 0)
    return mejor[0]


def test_el_optimo_del_ejemplo_es_0_5():
    assert mejor_polarizacion_por_enumeracion() == pytest.approx(0.5)


@pytest.mark.skipif(not minizinc_disponible(), reason="MiniZinc no instalado")
@pytest.mark.parametrize("solver", ["cbc", "gecode"])
def test_modelo_resuelve_el_ejemplo(solver, tmp_path):
    from modelo.entrada import a_dzn

    dzn = tmp_path / "ejemplo.dzn"
    dzn.write_text(a_dzn(INST))
    sol = resolver(str(dzn), str(RAIZ / "Proyecto.mzn"), solver=solver)
    assert sol.estado == "OPTIMAL_SOLUTION"
    assert sol.polarizacion == pytest.approx(0.5)
    assert mediana(aplicar(INST, sol.x), INST.v) == 0.0
