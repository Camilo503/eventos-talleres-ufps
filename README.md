# Eventos y Talleres UFPS

Monorepo del proyecto de Programación Web (UFPS · Grupo 3 · Variante C): API en Django REST Framework (`backend/`) y frontend en React + Vite (`frontend/`).

## URLs públicas

- **Backend API (Render):** https://api-drf-atza.onrender.com/api/
- **Documentación Swagger:** https://api-drf-atza.onrender.com/api/docs/
- **Frontend (Vercel):** https://frontend-beta-five-20.vercel.app

## Estructura del repositorio

- `backend/`: proyecto Django + Django REST Framework (`config/`, `manage.py`, `requirements.txt`, `build.sh`, `.env.example`, `herramientas/`).
- `frontend/`: aplicación web en React + Vite (`src/`, `vercel.json`, `.env.example`, `package.json`).
- `evidencias/`: capturas de verificación de la API.
- `colecciones/`: colecciones de peticiones para clientes HTTP.
- `render.yaml`: configuración del despliegue en Render (`rootDir: backend`).

## Cómo levantar el backend en local

1. Entra a la carpeta del backend y crea un entorno virtual:

```bash
cd backend
python -m venv .venv
```

2. Activa el entorno virtual e instala las dependencias:

```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

3. Crea tu archivo `.env` local a partir de la plantilla y completa al menos `SECRET_KEY` y `DEBUG=True`:

```bash
cp .env.example .env
```

4. Aplica migraciones y levanta el servidor:

```bash
python manage.py migrate
python manage.py runserver
```

5. Comprueba en el navegador:
   - Swagger UI: `http://127.0.0.1:8000/api/docs/`
   - Panel admin: `http://127.0.0.1:8000/admin/`

## Cómo levantar el frontend en local

1. Entra a la carpeta del frontend e instala las dependencias:

```bash
cd frontend
npm install
```

2. Crea tu archivo `.env` local a partir de la plantilla y completa `VITE_API_URL` y las variables `VITE_FIREBASE_*`:

```bash
# Windows (PowerShell)
Copy-Item .env.example .env
# Linux / macOS
cp .env.example .env
```

3. Levanta el servidor de desarrollo:

```bash
npm run dev
```

4. Para generar la compilación de producción:

```bash
npm run build
```
