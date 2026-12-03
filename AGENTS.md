# AGENTS.md — Eventos y Talleres UFPS

## Qué es el proyecto

Proyecto de Programación Web (UFPS, Grupo 3, Variante C): **Eventos y Talleres UFPS**.
La facultad publica eventos con cupo limitado y los estudiantes se inscriben.
Se construye una API REST en Django REST Framework (`backend/`) consumida por un frontend en React con autenticación de Google (Firebase).

## Estructura de carpetas

- `backend/`: código fuente del backend en Django (`config/`, `manage.py`, `requirements.txt`, `build.sh`, `.env.example`, `herramientas/` con `verificar.py` y `cargar_datos.py`, y la app `eventos/`).
- `frontend/`: reservado para el Estudiante 3 (no crear ni modificar desde el trabajo del backend).
- `evidencias/` y `colecciones/`: entregables gestionados por el Estudiante 2.
- `render.yaml`: blueprint de Render en la raíz del repositorio con `rootDir: backend`.

## Comandos principales

```bash
cd backend && python manage.py runserver
cd backend && python manage.py migrate
cd backend && python manage.py test
python backend/herramientas/verificar.py <URL_PUBLICA> --repo .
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
- **Verificación:** no reportar que algo funciona sin ejecutarlo (`runserver`, `curl`, pruebas automatizadas).

## Seguridad
Criterios de la clase (Autenticación y permisos) aplicados a este proyecto:
- 401 = no sé quién eres (sin token, token alterado o vencido). 403 = sé quién eres y no puedes. Nunca mezclarlos.
- Token alterado o vencido responde 401 aunque la lectura sea pública. Sin header Authorization, la petición es anónima.
- La clase de autenticación define authenticate_header ("Bearer") para que el anónimo reciba 401 y no 403.
- Se verifica el token de Firebase de verdad: firma con los certificados públicos de Google, exp, aud (ID del proyecto), iss y sub no vacío. Se rechaza email_verified en falso.
- El usuario se identifica por el uid de Firebase, no por el correo. Se crea con contraseña inutilizable, sin is_staff ni is_superuser.
- creado_por lo asigna el servidor con request.user; nada que mande el cliente lo cambia.
- Solo el creador edita, borra o ejecuta acciones POST (permiso por objeto). Registros sin creador: nadie por la API.
- Lecturas públicas, escrituras con sesión. Ocultar botones en el frontend no sustituye ninguna regla de la API.
- Sin secretos en el repo ni en el historial: SECRET_KEY, DATABASE_URL y contraseña del superusuario van en variables de entorno; .env.example sin valores.
- Producción con DEBUG apagado, HTTPS y cookies del admin con Secure. No registrar tokens en logs ni en errores.
- OWASP de la clase: A01 Control de acceso, A02 Mala configuración, A04 Criptografía, A07 Fallos de autenticación.
