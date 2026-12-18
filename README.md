# MinPol

Proyecto II de Análisis de Algoritmos II (Univalle): minimizar la polarización de una población con un modelo MiniZinc (`Proyecto.mzn`) y una interfaz gráfica (pywebview con backend Qt).

El modelo resuelve las 30 instancias oficiales con prueba de optimalidad usando CBC; la interfaz carga o edita la entrada, genera `DatosProyecto.dzn`, ejecuta el modelo y muestra la solución. El informe está en `informe/` (LaTeX).

## Instalación

1. `uv sync`
2. Instalar MiniZinc (Arch: paquete AUR `minizinc-ide-bin`, o el bundle oficial de minizinc.org).
3. Verificar que los solvers estén disponibles: `minizinc --solvers` (se usan `cbc` y `gecode`; `highs` aparece en la interfaz pero solo funciona si MiniZinc lo tiene instalado).

## Ejecución

- Interfaz: `uv run python main.py`
- Pruebas (no requieren MiniZinc): `uv run pytest -q`
- Modelo por línea de comandos: `minizinc --solver cbc Proyecto.mzn DatosProyecto/MinPol1.dzn`

## Estructura

| Ruta | Contenido |
|---|---|
| `Proyecto.mzn` | Modelo MiniZinc (parámetros, variables, restricciones y función objetivo; centro de polarización elegido con variables binarias) |
| `DatosProyecto/` | Las 30 instancias `MinPol1..30.dzn` y `resultados_esperados.csv`. En los archivos del curso 8 usaban `c`/`C` y 7 `maxM`; aquí todos se normalizaron a `costo` y `MaxMovs` |
| `MisInstancias/` | Las 5 instancias propias del grupo |
| `modelo/entrada.py` | `Instancia`, `leer_mpl`, `leer_dzn`, `a_dzn` |
| `modelo/polarizacion.py` | Mediana, polarización, costo y movimientos calculados en Python (verifican la salida del modelo) |
| `modelo/solver.py` | `Solucion`, `minizinc_disponible`, `resolver` (invoca `minizinc`) |
| `controlador/controller.py` | Clase `Api` expuesta a la interfaz |
| `vista/` | Interfaz HTML, JS y CSS |
| `main.py` | Punto de entrada |
| `pruebas/` | Pruebas con pytest |
| `casos/ejemplo.mpl` | Ejemplo de la sección 2.4 del enunciado |
| `informe/` | Informe en LaTeX (`informe.tex`, `arboles.tex`), tablas generadas y resultados de las pruebas |

## Mediana

Con cantidad par de personas la mediana es la persona central inferior (posición `(N-1)//2` al ordenar por opinión). El enunciado no lo precisa; es la decisión del grupo y está documentada en el informe.

## Entrega

Archivo `CódigoEstudiante1-CódigoEstudiante2-CódigoEstudiante3-CódigoEstudiante4-Proyecto2-AdaII.zip` con:

- `Readme.txt`
- `Informe.pdf` (con el enlace al video)
- `Proyecto.mzn`
- `DatosProyecto/`
- `ProyectoGUIFuentes/` (`modelo/`, `controlador/`, `vista/`, `casos/`, `main.py`, `pyproject.toml`, `uv.lock`; `Proyecto.mzn` queda en la carpeta superior y la interfaz lo encuentra allí)
- `MisInstancias/`

Fecha límite: 15 de diciembre de 2026, 23:59, por el campus virtual (lo sube un solo integrante).
