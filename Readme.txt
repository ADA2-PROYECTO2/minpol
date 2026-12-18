MinPol - Proyecto II, Análisis de Algoritmos II

Contenido:
- Informe.pdf: informe del proyecto (incluye el enlace al video).
- Proyecto.mzn: modelo MiniZinc genérico.
- DatosProyecto/: instancias MinPol1..30.dzn (más Prueba31.dzn) y resultados_esperados.csv.
- ProyectoGUIFuentes/: fuentes de la interfaz gráfica (Python + pywebview/Qt).
    main.py            punto de entrada
    modelo/            lectura de .mpl/.dzn, cálculo de polarización y llamada a MiniZinc
    controlador/       funciones que la interfaz invoca
    vista/             interfaz HTML, CSS y JS
    casos/ejemplo.mpl  ejemplo 2.4 del enunciado
    pyproject.toml, uv.lock, .python-version: dependencias
- MisInstancias/: 5 instancias propuestas por el grupo (.mpl), con su salida esperada
  (resultados_esperados.csv).

Requisitos:
- Python 3.12 o superior y uv (https://docs.astral.sh/uv/).
- MiniZinc (probado con 2.10.1) con los solvers cbc (COIN-BC) y gecode. La interfaz también lista
  highs, que solo funciona si MiniZinc lo tiene instalado.

Ejecución de la interfaz:
1. Entrar a ProyectoGUIFuentes y ejecutar: uv sync
2. Ejecutar: uv run python main.py
3. Cargar un archivo .mpl o .dzn (botón "Cargar archivo"), o escribir los datos a mano, elegir el
   solver y pulsar "Ejecutar". La interfaz crea DatosProyecto.dzn (dentro de ProyectoGUIFuentes),
   ejecuta Proyecto.mzn y muestra la polarización, el costo, los movimientos y la distribución
   final. El límite de tiempo por ejecución es de 60 s.

Ejecución del modelo por línea de comandos:
  minizinc --solver cbc Proyecto.mzn DatosProyecto/MinPol1.dzn

Integrantes:
- Santiago Arias Rojas (2416285)
- Sebastián Calvo Carvajal (2419118)
- Sebastian Rubio Piedrahita (2459628)
