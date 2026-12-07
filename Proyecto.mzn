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
constraint forall(i, j in OP)(x[i,j] = if i = j then p[i] else 0 endif);

% Función objetivo
solve satisfy;
