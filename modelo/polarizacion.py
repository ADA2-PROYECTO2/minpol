from modelo.entrada import Instancia

# devuelve la mediana (duh) de las personas ordenadas por el valor de su opinión
def mediana(p: list, v: list):
    total = sum(p) # total de personas
    if total == 0:
        return 0.0
    objetivo = (total - 1) // 2 # persona mediana
    acumulado = 0
    for cantidad, valor in sorted(zip(p, v), key=lambda t: t[1]): # calcula la mediana ordenando por el valor, no por la persona
        acumulado += cantidad
        if acumulado > objetivo:
            return valor # retorna el valor de la persona mediana

# Sacado de la definición de polarización del enunciado
def polarizacion(p: list, v: list):
    med = mediana(p, v)
    return sum(pi * abs(vi - med) for pi, vi in zip(p, v))


# resultado de aplicar los esfuerzos x en la instancia inst
def aplicar(inst: Instancia, x: list[list]) -> list[int]:
    m = inst.m # Número de opiniones
    return [
        inst.p[j] - sum(x[j][k] for k in range(m) if k != j) + sum(x[i][j] for i in range(m) if i != j)
        for j in range(m) # pa cada p_i restele las personas que ahora opinen otra cosa y sumele las q antes pensabasn distinto y ahora p_i
    ]

# el costo de una solucion es la suma de los costos de los movimientos
def costo(inst: Instancia, x: list[list]):
    total = 0.0 # costo de la solución
    for i in range(inst.m):
        for j in range(inst.m):
            if i == j or x[i][j] == 0: # si no se han habido esfuerzos de la op i a la j, pase
                continue
            unitario = inst.c[i][j] * (1 + inst.p[i] / inst.n) # definicion de costo de mov del enunciado
            if inst.p[j] == 0: # si inicialmente la opinion j no tenia "seguidores", sumele el costo extra
                unitario += inst.ce[j]
            total += unitario * x[i][j] # ahora sumele el costo del movimiento por el total de movimientos
    return total

# solo suma la cantidad de movimientos (uno solo es |j-i|)
def movimientos(x):
    return sum(abs(j - i) * x[i][j] for i in range(len(x)) for j in range(len(x)))
