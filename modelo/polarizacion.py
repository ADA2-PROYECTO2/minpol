def mediana(p, v):
    total = sum(p)
    if total == 0:
        return 0.0
    objetivo = (total - 1) // 2
    acumulado = 0
    for cantidad, valor in sorted(zip(p, v), key=lambda t: t[1]):
        acumulado += cantidad
        if acumulado > objetivo:
            return valor


def polarizacion(p, v):
    med = mediana(p, v)
    return sum(pi * abs(vi - med) for pi, vi in zip(p, v))


def aplicar(inst, x):
    m = inst.m
    return [
        inst.p[j] - sum(x[j][k] for k in range(m) if k != j) + sum(x[i][j] for i in range(m) if i != j)
        for j in range(m)
    ]


def costo(inst, x):
    total = 0.0
    for i in range(inst.m):
        for j in range(inst.m):
            if i == j or x[i][j] == 0:
                continue
            unitario = inst.c[i][j] * (1 + inst.p[i] / inst.n)
            if inst.p[j] == 0:
                unitario += inst.ce[j]
            total += unitario * x[i][j]
    return total


def movimientos(x):
    return sum(abs(j - i) * x[i][j] for i in range(len(x)) for j in range(len(x)))
