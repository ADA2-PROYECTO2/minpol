# Cómo trabajamos

## Flujo
1. Toma un issue del tablero (Projects → kanban) y muévelo a **In Progress**. Asígnatelo.
2. Crea la rama desde `main` actualizado con el nombre que indica el issue:
   ```
   git switch main && git pull
   git switch -c feature/nombre-corto
   ```
3. Haz commits pequeños siguiendo la convención de abajo.
4. Antes de abrir el PR: `git pull --rebase origin main` y corre las pruebas (`uv run pytest`).
5. Abre un PR hacia `main` con `Closes #<número>` en la descripción. Otro integrante lo revisa y aprueba.
6. Merge con **Squash and merge** y borra la rama. El issue pasa solo a **Done**.

`main` está protegida: no se hace push directo, todo entra por PR con una aprobación.

## Nombres de ramas
`<tipo>/<descripcion-en-kebab-case>`, en minúsculas y sin tildes.

| tipo | para qué |
|---|---|
| `feature/` | funcionalidad nueva |
| `fix/` | corrección de un error |
| `refactor/` | cambio de código sin cambiar el comportamiento |
| `test/` | pruebas |
| `docs/` | informe, README, documentación |
| `chore/` | configuración, dependencias, entrega |

Ejemplos: `feature/heuristica`, `fix/mediana-n-par`, `docs/informe`.

## Commits (Conventional Commits)
`<tipo>(<alcance opcional>): <descripción en imperativo>`

```
feat(modelo): agrega restricción de movimientos máximos
fix(vista): corrige la tabla cuando m cambia
test: agrega casos de la batería 1-10
docs(informe): explica el árbol de branch and bound
chore: actualiza dependencias
```

- Tipos: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `style`, `perf`.
- Descripción corta (≤ 72 caracteres), en minúscula y sin punto final.
- Un commit = un cambio lógico.

## Revisión de PRs
- El PR hace una sola cosa y enlaza su issue.
- Las pruebas pasan y la app corre.
- Sin archivos generados (`.venv/`, `node_modules/`, `dist/`, `__pycache__/`).
