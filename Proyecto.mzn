%  MinPol - Minimizar la polarización de una población
%  Modelo genérico (Proyecto.mzn)
%  INTEGRANTES:
%  Santiago Arias Rojas (2416285)
%  Sebastián Calvo Carvajal (2419118)
%  Sebastian Rubio Piedrahita (2459628)

% Parámetros (mismos nombres que los .dzn de DatosProyecto)
int: n;                             % número de personas
int: m;                             % número de opiniones
set of int: OP = 1..m;
array[OP] of int: p;                % distribución inicial de personas por opinión
array[OP] of float: v;              % valor de cada opinión, en [0, 1]
array[OP] of float: ce;             % costo extra si la opinión destino estaba vacía
array[OP, OP] of float: costo;      % costo de mover una persona de i a j
float: ct;                          % costo total máximo permitido
int: MaxMovs;                       % número máximo de movimientos permitidos

% Variables
% x[i,j] = personas que pasan de la opinión i a la j; x[i,i] = las que se quedan en i
array[OP, OP] of var 0..n: x;

% de la opinión i no pueden salir más personas de las que había (dominio ajustado)
constraint forall(i, j in OP)(x[i,j] <= p[i]);

% distribución final: las que se quedan en j más las que llegan a j
array[OP] of var 0..n: pf;
constraint forall(j in OP)(pf[j] = sum(i in OP)(x[i,j]));

% Restricciones
% conservación: de cada opinión salen (o se quedan) exactamente las que había
constraint forall(i in OP)(sum(j in OP)(x[i,j]) = p[i]);

% la población final suma n (redundante con la anterior, ayuda al solver)
constraint sum(j in OP)(pf[j]) = n;

% costo total: costo[i,j]*(1 + p[i]/n)*x[i,j], más ce[j]*x[i,j] si la opinión j estaba vacía
var float: costoTotal =
  sum(i, j in OP where i != j)(
      ( costo[i,j] * (1.0 + int2float(p[i]) / int2float(n))
        + (if p[j] = 0 then ce[j] else 0.0 endif) )
      * int2float(x[i,j]) );
constraint costoTotal <= ct;

% movimientos: mover una persona de i a j cuenta |j - i|
var int: movs = sum(i, j in OP)(abs(j - i) * x[i,j]);
constraint movs <= MaxMovs;

% Polarización. Se usa que la mediana es el centro c que minimiza sum_j pf[j]*|v[j]-c|
% (propiedad de la mediana, ver informe). Como además se minimiza la polarización, no
% hace falta obligar a que el centro sea la mediana: basta elegir un centro cualquiera
% y minimizar. Siempre habrá una solución óptima cuyo centro es la mediana.
%   y[c]   = 1 si c es el centro elegido (exactamente uno)
%   w[c,j] = personas de la opinión final j "asignadas" al centro c (sólo si y[c] = 1)
array[OP] of var 0..1: y;
constraint sum(c in OP)(y[c]) = 1;
array[OP, OP] of var 0..n: w;
constraint forall(c, j in OP)(w[c,j] <= n * y[c]);       % Big-M: n es la cota natural
constraint forall(j in OP)(sum(c in OP)(w[c,j]) = pf[j]);

% opinión elegida como centro (la mediana en el óptimo; se usa sólo para la salida)
var OP: k = sum(c in OP)(c * y[c]);

% polarización final: Pol = sum_j pf[j] * |v[j] - v[k]| = sum_{c,j} |v[j] - v[c]| * w[c,j]
float: maxPol = int2float(n) * (max(v) - min(v));         % cota superior de la polarización
var 0.0..maxPol: polarizacion =
  sum(c, j in OP)( abs(v[j] - v[c]) * int2float(w[c,j]) );

% Función objetivo
solve minimize polarizacion;

% Salida
output [
  "Polarizacion: ", show_float(0, 4, polarizacion), "\n",
  "Mediana: opinion ", show(k), " (valor ", show(v[fix(k)]), ")\n",
  "Costo: ", show_float(0, 3, costoTotal), " (max ", show(ct), ")\n",
  "Movimientos: ", show(movs), " (max ", show(MaxMovs), ")\n",
  "Distribucion final: ", show(pf), "\n",
  "x (fila = origen, columna = destino, diagonal = se quedan):\n"
] ++
[ show(x[i,j]) ++ if j == m then "\n" else " " endif | i, j in OP ];
