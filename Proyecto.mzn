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

% Función objetivo
solve satisfy;
