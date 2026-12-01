# MinPol

Proyecto II de Análisis de Algoritmos II (Univalle): minimizar la polarización de una población con un modelo MiniZinc (`Proyecto.mzn`) y una interfaz gráfica (pywebview con backend Qt).

Esta es la base del proyecto: la estructura, los tipos de datos y la aplicación de extremo a extremo funcionan, pero el modelo MiniZinc es solo un esqueleto que compila y no resuelve el problema.

## Instalación

1. `uv sync`
2. Instalar MiniZinc (Arch: paquete AUR `minizinc-ide-bin`, o el bundle oficial de minizinc.org).
3. Verificar que los solvers estén disponibles: `minizinc --solvers` (se usan `cbc`, `gecode` y `highs`).

## Ejecución

- Interfaz: `uv run python main.py`
- Pruebas (no requieren MiniZinc): `uv run pytest -q`
- Modelo por línea de comandos: `minizinc --solver cbc Proyecto.mzn DatosProyecto/MinPol1.dzn`

## Estructura

| Ruta | Contenido |
|---|---|
| `Proyecto.mzn` | Modelo MiniZinc (esqueleto con secciones: parámetros, variables, restricciones, función objetivo) |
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
| `informe/informe.tex` | Esqueleto del informe |

## Decisión pendiente

La mediana con cantidad par de personas se definió como la persona central inferior (la de posición `(N-1)//2` al ordenar por valor de opinión). El enunciado no lo precisa: el equipo debe confirmarlo antes de modelar la función objetivo, y si cambia se ajusta `modelo/polarizacion.py`.

## Reparto sugerido

| # | Tarea | Archivos principales |
|---|---|---|
| 1 | Modelo: parámetros y variables | `Proyecto.mzn` |
| 2 | Modelo: restricciones | `Proyecto.mzn` |
| 3 | Modelo: mediana y función objetivo | `Proyecto.mzn` |
| 4 | Lectura `.mpl`/`.dzn` y pruebas | `modelo/entrada.py`, `pruebas/` |
| 5 | GUI: editor de entrada | `vista/` |
| 6 | GUI: ejecución y resultados | `vista/`, `controlador/controller.py` |
| 7 | Batería de las 30 pruebas y tabla | `DatosProyecto/`, `informe/` |
| 8 | MisInstancias (5 instancias con su salida esperada) | `MisInstancias/` |
| 9 | Análisis de los árboles de Branch and Bound | `informe/` |
| 10 | Informe | `informe/informe.tex` |
| 11 | Video (hasta 15 min, todos participan) | enlace en el informe |
| 12 | Entrega: zip | ver abajo |

## Entrega

Archivo `CódigoEstudiante1-CódigoEstudiante2-CódigoEstudiante3-CódigoEstudiante4-Proyecto2-AdaII.zip` con:

- `Readme.txt`
- `Informe.pdf` (con el enlace al video)
- `Proyecto.mzn`
- `DatosProyecto/`
- `ProyectoGUIFuentes/` (el contenido de `modelo/`, `controlador/`, `vista/`, `main.py`, `pyproject.toml`)
- `MisInstancias/`

Fecha límite: 15 de diciembre de 2026, 23:59, por el campus virtual (lo sube un solo integrante).
