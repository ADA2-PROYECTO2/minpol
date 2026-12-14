import subprocess

import pytest

from controlador.controller import _mensaje
from modelo import solver
from modelo.solver import LIMITE_S, Solucion


@pytest.mark.parametrize(
    "x, estado, tiempo, texto",
    [
        ([[1]], "OPTIMAL_SOLUTION", 1, "Solución óptima"),
        ([[1]], "SATISFIED", LIMITE_S, "no óptima"),
        ([[1]], "SATISFIED", 1, "sin demostración"),
        (None, "UNSATISFIABLE", 1, "insatisfacible"),
        (None, "UNKNOWN", LIMITE_S, "límite"),
        (None, "ERROR", 1, "sin solución"),
    ],
)
def test_mensaje(x, estado, tiempo, texto):
    assert texto in _mensaje(Solucion(x, None, None, None, estado, tiempo))


def test_timeout_del_proceso(monkeypatch):
    def colgado(cmd, **kw):
        raise subprocess.TimeoutExpired(cmd, kw["timeout"])

    monkeypatch.setattr(solver, "minizinc_disponible", lambda: True)
    monkeypatch.setattr(solver.subprocess, "run", colgado)
    with pytest.raises(RuntimeError, match="no respondió"):
        solver.resolver("x.dzn")
