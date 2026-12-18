import os
from dataclasses import asdict
from pathlib import Path

import webview

from modelo.entrada import a_dzn, a_mpl, de_dict, leer_dzn, leer_mpl
from modelo.polarizacion import aplicar, mediana
from modelo.solver import LIMITE_S, resolver

RAIZ = Path(__file__).resolve().parent.parent


def _modelo():
    """Proyecto.mzn junto a las fuentes o, en la entrega, en la carpeta superior."""
    for carpeta in (RAIZ, RAIZ.parent):
        ruta = carpeta / "Proyecto.mzn"
        if ruta.exists():
            return ruta
    raise FileNotFoundError("No se encontró Proyecto.mzn")


def _mensaje(sol):
    agotado = sol.tiempo >= LIMITE_S
    if sol.x is not None:
        if sol.estado == "OPTIMAL_SOLUTION":
            return "Solución óptima."
        if agotado:
            return f"Solución no óptima: se alcanzó el límite de {LIMITE_S} s. Es la mejor encontrada."
        return "Solución factible, sin demostración de que sea óptima."
    if sol.estado == "UNSATISFIABLE":
        return "Instancia insatisfacible: ninguna solución cumple las restricciones del modelo."
    if sol.estado in ("UNBOUNDED", "UNSAT_OR_UNBOUNDED"):
        return "El modelo es insatisfacible o no está acotado."
    if agotado:
        return f"No se encontró ninguna solución en el límite de {LIMITE_S} s."
    return f"El solver terminó sin solución (estado {sol.estado})."


class Api:
    def cargar_archivo(self, ruta):
        lector = leer_mpl if os.path.splitext(ruta)[1].lower() == ".mpl" else leer_dzn
        try:
            return asdict(lector(ruta))
        except Exception as e:
            return {"error": f"No se pudo leer {os.path.basename(ruta)}: {e}"}

    def validar(self, datos):
        try:
            de_dict(datos)
        except ValueError as e:
            return {"error": str(e)}
        return {"error": None}

    def guardar_mpl(self, datos):
        try:
            texto = a_mpl(de_dict(datos))
            sel = webview.windows[0].create_file_dialog(
                webview.FileDialog.SAVE, save_filename="instancia.mpl",
                file_types=("Instancias (*.mpl)",),
            )
            if not sel:
                return None
            ruta = sel if isinstance(sel, str) else sel[0]
            if not ruta.lower().endswith(".mpl"):
                ruta += ".mpl"
            Path(ruta).write_text(texto, encoding="utf-8")
        except (ValueError, OSError) as e:
            return {"error": str(e)}
        return {"ruta": ruta}

    def guardar_dzn(self, datos):
        ruta = RAIZ / "DatosProyecto.dzn"
        ruta.write_text(a_dzn(de_dict(datos)), encoding="utf-8")
        return str(ruta)

    def ejecutar(self, datos, solver="cbc"):
        try:
            inst = de_dict(datos)
            ruta = self.guardar_dzn(datos)
            sol = resolver(ruta, str(_modelo()), solver)
        except Exception as e:
            return {"error": str(e)}
        resultado = asdict(sol) | {"mensaje": _mensaje(sol)}
        if sol.x is not None:
            final = aplicar(inst, sol.x)
            resultado |= {
                "inicial": inst.p,
                "distribucion": final,
                "v": inst.v,
                "mediana": mediana(final, inst.v),
                "ct": inst.ct,
                "max_movs": inst.max_movs,
                "factible": sol.costo <= inst.ct + 1e-6 and sol.movimientos <= inst.max_movs,
            }
        return resultado

    def abrir_dialogo(self):
        sel = webview.windows[0].create_file_dialog(
            webview.FileDialog.OPEN, file_types=("Instancias (*.mpl;*.dzn)",)
        )
        return self.cargar_archivo(sel[0]) if sel else None
