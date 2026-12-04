# AGENTS.md — Eventos y Talleres UFPS

## Qué es el proyecto

Proyecto de Programación Web (UFPS, Grupo 3, Variante C): **Eventos y Talleres UFPS**.
La facultad publica eventos con cupo limitado y los estudiantes se inscriben.
Se construye una API REST en Django REST Framework (`backend/`) consumida por un frontend en React con autenticación de Google (Firebase). Backend en Render, frontend en Vercel.

## Estructura de carpetas

- `backend/`: Django (`config/`, `manage.py`, `requirements.txt`, `build.sh`, `.env.example`, `herramientas/` con `verificar.py`, `cargar_datos.py` y `obtener_token.html`, y la app `eventos/`). Contrato de la API en `backend/API.md`.
- `frontend/`: React con Vite (Estudiante 3). Se despliega en Vercel con Root Directory `frontend`.
- `evidencias/` y `colecciones/`: entregables del Estudiante 2.
- `render.yaml`: blueprint de Render en la raíz, con `rootDir: backend`.

## Comandos principales

```bash
cd backend && python manage.py runserver
cd backend && python manage.py migrate
cd backend && python manage.py test
cd frontend && npm run dev
cd frontend && npm run build
python backend/herramientas/verificar.py <URL_PUBLICA> --repo .
```

## Convenciones de trabajo

- **Git (regla absoluta):** los agentes NO ejecutan `git add`, `commit`, `push`, `pull`, `merge`, `rebase`, `reset`, `stash`, `checkout`, `switch`, `branch` (para crear), `tag`, `cherry-pick`, `restore`, `mv`, `rm` ni crean pull requests. Solo comandos de lectura (`git status`, `git diff`, `git log`, `git branch --show-current`). Los commits y PR los hace cada estudiante desde su propia cuenta, una rama por tarea, y otro integrante revisa antes de mezclar a `main`.
- **Secretos:** nunca en el código, en archivos subidos ni en el chat. No abrir ni leer archivos `.env`. Solo los `.env.example` van al repositorio, con nombres y sin valores.
- **Librerías:** backend, solo las de `backend/requirements.txt`. Frontend, solo `react`, `react-dom`, `react-router-dom` y `firebase`. Preguntar antes de añadir otra.
- **División:** Estudiante 1: `backend/` (modelos, serializadores, validaciones, viewsets, acciones, Swagger, `API.md`) y Render. Estudiante 2: Firebase en la API, permisos, `creado_por`, `/api/yo/`, `DECISIONES.md`, `evidencias/`, `colecciones/`. Estudiante 3: `frontend/` y Vercel.
- **Estilo:** mensajes de la API y textos de la interfaz en español; serializadores con `fields` explícitos (nunca `"__all__"`); código simple, que cualquier integrante pueda explicar, con comentarios breves en español donde la lógica no sea obvia.
- **Verificación:** no decir que algo funciona sin ejecutarlo (`runserver`, `curl`, pruebas, `npm run build`).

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

### Frontend y tokens
- El token Bearer da acceso a quien lo presente: robarlo equivale a robar la sesión. Nunca registrarlo en consola, logs, mensajes de error ni capturas, y nunca guardarlo en la colección de Bruno.
- La sesión de Firebase persiste en el navegador (necesario para que F5 la conserve), así que el riesgo es XSS. Mitigación: no usar `dangerouslySetInnerHTML` ni `eval`, mostrar lo que devuelve la API como texto y pedir el token con `getIdToken()` en cada petición (el SDK lo renueva).
- El `firebaseConfig` no es secreto, pero va en variables `VITE_*` (Vercel y `.env` local ignorado), no escrito en el código. Credenciales y llaves privadas (por ejemplo un JSON de cuenta de servicio) no se usan ni se suben.
- Los errores de la API no revelan detalles internos. Las pruebas de autenticación simulan la verificación del token; no llaman a Firebase.
- Antes de cada commit: leer el `git diff` y los archivos nuevos buscando llaves, tokens y archivos que no tenían por qué cambiar. Antes de entregar: `git log --all -p | Select-String "AIza|eyJ|PRIVATE KEY"` sin resultados.

## Diseño del frontend

Definido en `frontend/index.html` y `frontend/src/styles.css`:

- **Tipografía:** `Inter` (Google Fonts, pesos 400, 500, 600 y 700), con respaldo `system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif` e interlineado base `1.5`. Títulos principales `1.5rem`–`1.65rem`, subtítulos `1rem`–`1.1rem`, controles/cuerpo `0.9rem`–`0.95rem`, etiquetas/insignias `0.78rem`–`0.88rem`.
- **Paleta y color de acento (`:root`):** acento `--color-acento: #b91c1c` (hover `--color-acento-oscuro: #991b1b`, fondo suave `--color-acento-suave: #fef2f2`), fondo `--color-fondo: #f8fafc`, superficies `--color-superficie: #ffffff`, bordes `--color-borde: #e2e8f0`, texto `--color-texto: #0f172a` y secundario `--color-texto-secundario: #475569`. Avisos e insignias de estado usan verde (`#ecfdf5` / `#065f46`), rojo (`#fef2f2` / `#991b1b` o `#b91c1c`), ámbar (`#fffbeb` / `#92400e`) y gris (`#f1f5f9` / `#475569`).
- **Radio y foco:** `--radio: 8px` en tarjetas, campos y botones (`999px` en insignias, `50%` en avatares y spinner); foco visible con `outline: 2px solid var(--color-acento)` y `outline-offset: 2px`.
- **Espaciado y diseño responsivo:** sin variables CSS de espaciado; se aplican valores directos en `rem`. Contenedor centrado de `max-width: 1040px` (`padding: 1.5rem 1rem 2.5rem` en el contenido principal y `0.875rem 1rem` en la barra superior), tarjetas con `padding: 1.5rem` (`1.25rem` en tarjetas de evento y panel de filtros), separaciones habituales `gap: 1.25rem` (bloques de página y detalle), `1rem` (rejilla de eventos, formularios y paginación), `0.75rem`–`0.9rem` (navegación, acciones y filtros) y `0.35rem`–`0.5rem` (campos y metadatos); botones `0.5rem 0.95rem` (chicos `0.35rem 0.7rem`) e inputs `0.5rem 0.65rem`. Anchos máximos específicos: `480px` en login y `720px` en formularios. Responsividad con `flex-wrap`, rejillas `auto-fit`/`auto-fill` y tabla con `overflow-x: auto`.
