const $ = (id) => document.getElementById(id);

const lista = (texto, conv) => texto.split(",").map((t) => t.trim()).filter(Boolean).map(conv);

function dibujarCostos(c) {
  const m = parseInt($("m").value) || 0;
  $("costos").innerHTML = "";
  for (let i = 0; i < m; i++) {
    const fila = $("costos").insertRow();
    for (let j = 0; j < m; j++) {
      const input = document.createElement("input");
      input.type = "number";
      input.step = "any";
      input.value = c && c[i] && c[i][j] !== undefined ? c[i][j] : 0;
      fila.insertCell().appendChild(input);
    }
  }
}

function leerCostos() {
  return [...$("costos").rows].map((f) => [...f.querySelectorAll("input")].map((i) => parseFloat(i.value) || 0));
}

function cargarDatos(d) {
  ["n", "m", "ct", "max_movs"].forEach((k) => ($(k).value = d[k]));
  ["p", "v", "ce"].forEach((k) => ($(k).value = d[k].join(",")));
  dibujarCostos(d.c);
}

function leerDatos() {
  return {
    n: parseInt($("n").value),
    m: parseInt($("m").value),
    p: lista($("p").value, (t) => parseInt(t)),
    v: lista($("v").value, parseFloat),
    ce: lista($("ce").value, parseFloat),
    c: leerCostos(),
    ct: parseFloat($("ct").value),
    max_movs: parseInt($("max_movs").value),
  };
}

function validar(d) {
  if (![d.p, d.v, d.ce].every((a) => a.length === d.m)) return "p, v y ce deben tener m valores.";
  if (d.p.reduce((a, b) => a + b, 0) !== d.n) return "La suma de p debe ser n.";
  return null;
}

function mostrar(r) {
  $("resultados").hidden = false;
  const error = r.error || (r.x === null ? `Sin solución (${r.estado}).` : null);
  $("mensaje").textContent = error || (r.factible ? "" : "La solución no cumple ct o MaxMovs.");
  $("mensaje").className = error || !r.factible ? "error" : "";
  $("detalle").hidden = !!error;
  if (error) return;
  $("matriz-x").innerHTML = r.x.map((f) => "<tr>" + f.map((v) => `<td>${v}</td>`).join("") + "</tr>").join("");
  $("distribucion").textContent = r.distribucion.join(", ");
  $("polarizacion").textContent = r.polarizacion.toFixed(3);
  $("costo").textContent = r.costo.toFixed(3);
  $("movimientos").textContent = r.movimientos;
  $("estado").textContent = r.estado;
  $("tiempo").textContent = r.tiempo.toFixed(2);
}

$("m").addEventListener("change", () => dibujarCostos(leerCostos()));

$("btn-cargar").addEventListener("click", async () => {
  const datos = await pywebview.api.abrir_dialogo();
  if (datos?.error) return mostrar(datos);
  if (datos) cargarDatos(datos);
});

$("btn-ejecutar").addEventListener("click", async () => {
  const datos = leerDatos();
  const problema = validar(datos);
  if (problema) return mostrar({ error: problema });
  $("btn-ejecutar").disabled = true;
  try {
    mostrar(await pywebview.api.ejecutar(datos, $("solver").value));
  } finally {
    $("btn-ejecutar").disabled = false;
  }
});

dibujarCostos(null);
