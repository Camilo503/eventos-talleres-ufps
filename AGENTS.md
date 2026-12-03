# AGENTS.md — Eventos y Talleres UFPS

## Qué es el proyecto

Proyecto de Programación Web (UFPS, Grupo 3, Variante C): **Eventos y Talleres UFPS**.
La facultad publica eventos con cupo limitado y los estudiantes se inscriben.
Se construye una API REST en Django REST Framework (`backend/`) consumida por un frontend en React con autenticación de Google (Firebase). Backend en Render, frontend en Vercel.

## Estructura de carpetas

- `backend/`: código fuente del backend en Django (`config/`, `manage.py`, `requirements.txt`, `build.sh`, `.env.example`, `herramientas/` con `verificar.py` y `cargar_datos.py`, y la app `eventos/`).
- `frontend/`: aplicación web en React + Vite (Estudiante 3): `src/`, `vercel.json`, `.env.example`, `package.json`.
- `evidencias/` y `colecciones/`: entregables gestionados por el Estudiante 2.
- `render.yaml`: blueprint de Render en la raíz del repositorio con `rootDir: backend`.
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
- **Git (regla absoluta):** los agentes NO ejecutan `git add`, `commit`, `push`, `pull`, `merge`, `rebase`, `reset`, `stash`, `checkout`, `switch`, `branch` (para crear), `tag`, `cherry-pick`, `restore`, `mv`, `rm` ni crean pull requests. Solo comandos de lectura (`git status`, `git diff`, `git log`, `git branch --show-current`). Los commits y PR los hace cada estudiante desde su propia cuenta, una rama por tarea, y otro integrante revisa antes de mezclar a `main`.
- **Secretos:** nunca en el código, en archivos subidos ni en el chat. No abrir ni leer archivos `.env`. Solo los `.env.example` van al repositorio, con nombres y sin valores.
- **Librerías:** backend, solo las de `backend/requirements.txt`. Frontend, solo `react`, `react-dom`, `react-router-dom` y `firebase`. Preguntar antes de añadir otra.
- **División:** Estudiante 1: `backend/` (modelos, serializadores, validaciones, viewsets, acciones, Swagger, `API.md`) y Render. Estudiante 2: Firebase en la API, permisos, `creado_por`, `/api/yo/`, `DECISIONES.md`, `evidencias/`, `colecciones/`. Estudiante 3: `frontend/` y Vercel.
- **Estilo:** mensajes de la API y textos de la interfaz en español; serializadores con `fields` explícitos (nunca `"__all__"`); código simple, que cualquier integrante pueda explicar, con comentarios breves en español donde la lógica no sea obvia.
- **Verificación:** no decir que algo funciona sin ejecutarlo (`runserver`, `curl`, pruebas, `npm run build`).

## Seguridad

Criterios de clase (Autenticación y permisos). Aplican a cada tarea, no solo cuando se pidan.

**Autenticación y autorización**
- Son dos preguntas distintas. **401** = no sé quién eres (sin credencial, inválida o vencida). **403** = sé quién eres y no te dejo (no es tu registro).
- La clase de autenticación debe definir `authenticate_header` (`Bearer`). Sin él, DRF responde 403 en lugar de 401 a quien no tiene sesión.
- Sin header `Authorization`, la petición sigue como anónima. Con un token inválido, vencido o alterado, la API corta con **401 aunque el endpoint sea público**.
- Verificar el token de Firebase de verdad: firma, `exp`, `aud` (ID del proyecto), `iss` y `sub`. Nunca decodificar el JWT sin verificar. El payload se lee sin clave; solo la firma lo protege.
- La API no recibe contraseñas ni tiene login propio. Los usuarios se identifican por el `uid` de Firebase, no por el correo, y se crean con contraseña inutilizable y sin `is_staff` ni `is_superuser`.

**Permisos**
- Leer es público; crear, editar, borrar y las acciones POST piden sesión. Editar, borrar y las acciones POST, además, solo las hace quien creó el registro (permiso por objeto con `has_object_permission`).
- `creado_por` lo pone el servidor desde el usuario autenticado (`perform_create`). **Nunca** del cuerpo de la petición: `creado_por` es de solo lectura en los serializadores.
- Un registro con `creado_por` vacío no lo puede modificar nadie por la API.
- **Proteger solo el frontend no protege la API.** Ocultar un botón no impide la petición directa. El frontend oculta botones por comodidad y aun así maneja los 401 y 403.
- Riesgo principal a vigilar (OWASP A01, control de acceso roto): probar siempre con un usuario ajeno y con uno anónimo.

**Secretos y configuración**
- La `SECRET_KEY` firma todo: quien la lea fabrica tokens válidos. Solo en variable de entorno, nunca en el repo ni en commits anteriores. El proyecto no debe arrancar en producción si falta.
- `DEBUG` apagado en producción. Todo lo que cambia entre equipo y producción va en variables de entorno de Render y Vercel (OWASP A02, mala configuración).
- Todo por HTTPS. En producción, `SESSION_COOKIE_SECURE` y `CSRF_COOKIE_SECURE` activos. El admin de Django sigue con sesión y cookies; la API usa el token en el header.
- Credenciales y llaves privadas (por ejemplo un JSON de cuenta de servicio) no se usan ni se suben. El `firebaseConfig` no es secreto, pero va en variables `VITE_*`, no escrito en el código.
- Antes de cada commit: leer el `git diff` y los archivos nuevos buscando llaves, tokens y archivos que no tenían por qué cambiar. Antes de entregar: `git log --all -p | Select-String "AIza|eyJ|PRIVATE KEY"` sin resultados.

**Tokens**
- El token `Bearer` da acceso a quien lo presente: robarlo equivale a robar la sesión. Nunca registrarlo en consola, en logs, en mensajes de error, en capturas, ni guardarlo en la colección de Bruno.
- Frontend: la sesión de Firebase persiste en el navegador (necesario para que F5 la conserve), así que el riesgo es XSS. Mitigación: no usar `dangerouslySetInnerHTML` ni `eval`, mostrar lo que devuelve la API como texto, y pedir el token con `getIdToken()` en cada petición (el SDK lo renueva).
- Los errores de la API no revelan detalles internos.
- Las pruebas de autenticación simulan la verificación del token; no llaman a Firebase.

## Diseño del frontend

Pendiente: el Estudiante 3 anota aquí la tipografía, el color de acento y la escala de espaciado para que todas las páginas salgan iguales.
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
