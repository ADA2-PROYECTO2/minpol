const $ = (id) => document.getElementById(id);

const lista = (texto) => texto.split(",").map((t) => t.trim()).filter(Boolean);

// Lo escrito en la matriz se guarda aparte para no perderlo al cambiar m.
let costos = [];
let ejecutando = false;
let revision = 0;

function dibujarCostos() {
  const m = parseInt($("m").value) || 0;
  $("costos").innerHTML = "";
  for (let i = 0; i < m; i++) {
    const fila = $("costos").insertRow();
    for (let j = 0; j < m; j++) {
      const input = document.createElement("input");
      input.type = "number";
      input.step = "any";
      input.value = costos[i]?.[j] ?? 0;
      input.addEventListener("input", () => ((costos[i] ??= [])[j] = input.value));
      fila.insertCell().appendChild(input);
    }
  }
}

function cargarDatos(d) {
  ["n", "m", "ct", "max_movs"].forEach((k) => ($(k).value = d[k]));
  ["p", "v", "ce"].forEach((k) => ($(k).value = d[k].join(",")));
  costos = d.c;
  dibujarCostos();
  revisar();
}

// Se envía el texto tal cual: convertir y validar es cosa de Python.
function leerDatos() {
  return {
    n: $("n").value,
    m: $("m").value,
    p: lista($("p").value),
    v: lista($("v").value),
    ce: lista($("ce").value),
    c: [...$("costos").rows].map((f) => [...f.querySelectorAll("input")].map((i) => i.value)),
    ct: $("ct").value,
    max_movs: $("max_movs").value,
  };
}

function habilitar(valida) {
  $("btn-ejecutar").disabled = !valida || ejecutando;
  $("btn-guardar").disabled = !valida;
}

async function revisar() {
  const actual = ++revision;
  habilitar(false);
  const { error } = await pywebview.api.validar(leerDatos());
  if (actual !== revision) return; // llegó tarde: ya se escribió otra cosa
  $("errores").textContent = error || "";
  habilitar(!error);
}

// Se arma con textContent: nada de lo que llega de Python se interpreta como HTML.
function tabla(id, encabezados, filas, resaltar) {
  const t = $(id);
  t.innerHTML = "";
  const cabeza = t.createTHead().insertRow();
  encabezados.forEach((h) => (cabeza.appendChild(document.createElement("th")).textContent = h));
  const cuerpo = t.createTBody();
  filas.forEach((f, i) => {
    const fila = cuerpo.insertRow();
    fila.appendChild(document.createElement("th")).textContent = i + 1;
    f.forEach((v) => {
      const celda = fila.insertCell();
      celda.textContent = v;
      if (resaltar && v !== 0) celda.className = "activa";
    });
  });
}

function mostrar(r) {
  $("resultados").hidden = false;
  const sinSolucion = r.error || r.x === null;
  const incumple = !sinSolucion && !r.factible;
  $("mensaje").textContent = (r.error || r.mensaje) + (incumple ? " La solución no cumple ct o MaxMovs." : "");
  $("mensaje").className = sinSolucion || incumple ? "error" : "";
  $("detalle").hidden = !!sinSolucion;
  $("linea-tiempo").hidden = r.tiempo === undefined;
  $("tiempo").textContent = r.tiempo?.toFixed(2) ?? "";
  if (sinSolucion) return;
  tabla("matriz-x", ["i \\ j", ...r.x.map((_, j) => j + 1)], r.x, true);
  tabla("distribucion", ["Opinión", "v", "Inicial", "Final"], r.inicial.map((p, i) => [r.v[i], p, r.distribucion[i]]));
  $("mediana").textContent = r.mediana;
  $("polarizacion").textContent = r.polarizacion.toFixed(3);
  $("costo").textContent = r.costo.toFixed(3);
  $("ct-max").textContent = r.ct;
  $("movimientos").textContent = r.movimientos;
  $("movs-max").textContent = r.max_movs;
  $("estado").textContent = r.estado;
}

$("m").addEventListener("input", dibujarCostos);
$("entrada").addEventListener("input", revisar);

$("btn-cargar").addEventListener("click", async () => {
  const datos = await pywebview.api.abrir_dialogo();
  if (datos?.error) return mostrar(datos);
  if (datos) cargarDatos(datos);
});

$("btn-guardar").addEventListener("click", async () => {
  const r = await pywebview.api.guardar_mpl(leerDatos());
  if (r?.error) $("errores").textContent = r.error;
});

$("btn-ejecutar").addEventListener("click", async () => {
  ejecutando = true;
  $("btn-ejecutar").disabled = true;
  $("resultados").hidden = false;
  $("mensaje").textContent = "Ejecutando...";
  $("mensaje").className = "";
  $("detalle").hidden = $("linea-tiempo").hidden = true;
  try {
    mostrar(await pywebview.api.ejecutar(leerDatos(), $("solver").value));
  } finally {
    ejecutando = false;
    revisar();
  }
});

dibujarCostos();
window.addEventListener("pywebviewready", revisar);
