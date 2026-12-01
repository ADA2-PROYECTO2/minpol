import os
from dataclasses import asdict
from pathlib import Path

import webview

from modelo.entrada import Instancia, a_dzn, leer_dzn, leer_mpl
from modelo.polarizacion import aplicar
from modelo.solver import resolver

RAIZ = Path(__file__).resolve().parent.parent


def _instancia(datos):
    return Instancia(
        n=int(datos["n"]),
        m=int(datos["m"]),
        p=[int(t) for t in datos["p"]],
        v=[float(t) for t in datos["v"]],
        ce=[float(t) for t in datos["ce"]],
        c=[[float(t) for t in f] for f in datos["c"]],
        ct=float(datos["ct"]),
        max_movs=int(datos["max_movs"]),
    )


class Api:
    def cargar_archivo(self, ruta):
        lector = leer_mpl if os.path.splitext(ruta)[1].lower() == ".mpl" else leer_dzn
        try:
            return asdict(lector(ruta))
        except Exception as e:
            return {"error": f"No se pudo leer {os.path.basename(ruta)}: {e}"}

    def guardar_dzn(self, datos):
        ruta = RAIZ / "DatosProyecto.dzn"
        ruta.write_text(a_dzn(_instancia(datos)), encoding="utf-8")
        return str(ruta)

    def ejecutar(self, datos, solver="cbc"):
        try:
            inst = _instancia(datos)
            ruta = self.guardar_dzn(datos)
            sol = resolver(ruta, str(RAIZ / "Proyecto.mzn"), solver)
        except Exception as e:
            return {"error": str(e)}
        resultado = asdict(sol)
        if sol.x is not None:
            resultado["distribucion"] = aplicar(inst, sol.x)
            resultado["factible"] = sol.costo <= inst.ct + 1e-6 and sol.movimientos <= inst.max_movs
        return resultado

    def abrir_dialogo(self):
        sel = webview.windows[0].create_file_dialog(
            webview.FileDialog.OPEN, file_types=("Instancias (*.mpl;*.dzn)",)
        )
        return self.cargar_archivo(sel[0]) if sel else None
