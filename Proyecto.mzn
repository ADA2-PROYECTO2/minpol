% Parámetros
int: n;
int: m;
array[1..m] of int: p;
array[1..m] of float: v;
array[1..m] of float: ce;
array[1..m, 1..m] of float: costo;
float: ct;
int: MaxMovs;

% Variables
array[1..m, 1..m] of var 0..n: x;

% Restricciones
constraint forall(i, j in 1..m)(x[i, j] = if i = j then p[i] else 0 endif);

% Función objetivo
solve satisfy;
