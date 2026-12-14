import csv
from pathlib import Path

import pytest

from modelo.entrada import leer_dzn
from modelo.solver import minizinc_disponible, resolver

RAIZ = Path(__file__).resolve().parent.parent

with open(RAIZ / "DatosProyecto" / "resultados_esperados.csv") as f:
    ESPERADOS = {fila["prueba"]: float(fila["valor"]) for fila in csv.DictReader(f)}


@pytest.mark.skipif(not minizinc_disponible(), reason="MiniZinc no instalado")
@pytest.mark.parametrize("prueba", ["MinPol1", "MinPol10", "MinPol13", "MinPol18", "MinPol26"])
def test_modelo_alcanza_el_optimo(prueba):
    ruta = RAIZ / "DatosProyecto" / f"{prueba}.dzn"
    inst = leer_dzn(ruta)
    sol = resolver(str(ruta), str(RAIZ / "Proyecto.mzn"))
    assert sol.polarizacion == pytest.approx(ESPERADOS[prueba], abs=2e-3)
    assert sol.costo <= inst.ct + 1e-6
    assert sol.movimientos <= inst.max_movs
