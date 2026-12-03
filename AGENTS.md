# AGENTS.md — Eventos y Talleres UFPS

## Qué es el proyecto

Proyecto de Programación Web (UFPS, Grupo 3, Variante C): **Eventos y Talleres UFPS**.
La facultad publica eventos con cupo limitado y los estudiantes se inscriben.
Se construye una API REST en Django REST Framework (`backend/`) consumida por un frontend en React con autenticación de Google (Firebase).

## Estructura de carpetas

- `backend/`: código fuente del backend en Django (`config/`, `manage.py`, `requirements.txt`, `build.sh`, `.env.example`, `herramientas/` con `verificar.py` y `cargar_datos.py`, y la app `eventos/`).
- `frontend/`: aplicación web en React + Vite (Estudiante 3): `src/`, `vercel.json`, `.env.example`, `package.json`.
- `evidencias/` y `colecciones/`: entregables gestionados por el Estudiante 2.
- `render.yaml`: blueprint de Render en la raíz del repositorio con `rootDir: backend`.

## Comandos principales

```bash
cd backend && python manage.py runserver
cd backend && python manage.py migrate
cd backend && python manage.py test
python backend/herramientas/verificar.py <URL_PUBLICA> --repo .

# Frontend
cd frontend && npm install
cd frontend && npm run dev
cd frontend && npm run build
```

## Convenciones de trabajo

- **Git (regla absoluta):** los agentes NO ejecutan `git add`, `commit`, `push`, `pull`, `merge`, `rebase`, `reset`, `stash`, `checkout`, `switch`, `branch` (para crear), `tag`, `cherry-pick`, `restore`, `mv`, `rm` ni crean pull requests. Solo pueden ejecutar comandos de lectura (`git status`, `git diff`, `git log`, `git branch --show-current`). Los commits y PRs los hace cada estudiante desde su propia cuenta.
- **Secretos:** nunca escribir secretos en el código, en archivos subidos ni en el chat. No abrir ni leer archivos `.env`. Solo `.env.example` va al repositorio, con nombres de variables y sin valores.
- **Librerías:** usar únicamente las incluidas en `backend/requirements.txt` (incluye `django-cors-headers`). Consultar antes de añadir nuevas dependencias.
- **División de responsabilidades:**
  - Estudiante 1: estructura del monorepo, despliegue inicial en Render y API base (`backend/`, modelos, serializadores, validaciones, viewsets, acciones, Swagger, `API.md`).
  - Estudiante 2: verificación de tokens Firebase, permisos, respuestas 401/403, asignación de `creado_por`, `/api/yo/`, `DECISIONES.md`, `evidencias/` y `colecciones/`.
  - Estudiante 3: `frontend/`.
- **Estilo del código:** mensajes de error y respuestas de la API en español; serializadores con `fields` explícitos (nunca `"__all__"`); código simple, legible y con comentarios breves en español cuando la lógica no sea obvia.
- **Verificación:** no reportar que algo funciona sin ejecutarlo (`runserver`, `curl`, pruebas automatizadas, `npm run build`).
- **Diseño del frontend:** tipografía `Inter` (con respaldo del sistema), color de acento rojo institucional UFPS (`#B91C1C`) sobre fondo claro (`#F8FAFC`) y grises neutros, diseño responsivo y foco visible en controles interactivos.

## Seguridad

Pendiente: el equipo escribe aquí las reglas de seguridad vistas en clase
