%  MinPol - Minimizar la polarización de una población
%  Modelo genérico (Proyecto.mzn)
%  INTEGRANTES:
%  Santiago Arias Rojas
%  Sebastián Calvo Carvajal
%  Sebastian Rubio Piedrahita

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

% índice de la opinión mediana de la distribución final (se restringe en #3)
var OP: k;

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

% Mediana: valor de la persona central inferior, la de posición (n-1) div 2 (contando
% desde 0) al ordenar a las personas por el valor de su opinión. Es la misma definición
% de mediana() en modelo/polarizacion.py. Con t = (n+1) div 2, la opinión k es la
% mediana si hay menos de t personas con valor menor y al menos t con valor <= v[k].
% Se compara por valor (no por índice), así que no exige que v esté ordenado.
int: t = (n + 1) div 2;
constraint forall(kk in OP)(
  k = kk -> (    sum(i in OP where v[i] <  v[kk])(pf[i]) <  t
              /\ sum(i in OP where v[i] <= v[kk])(pf[i]) >= t ));

% polarización final: Pol = sum_i pf[i] * |v[i] - v[k]|
float: maxPol = int2float(n) * (max(v) - min(v));   % cota superior de la polarización
var 0.0..maxPol: polarizacion;
constraint forall(kk in OP)(
  k = kk -> polarizacion = sum(i in OP)(abs(v[i] - v[kk]) * int2float(pf[i])));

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
