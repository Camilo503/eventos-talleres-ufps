"""
Configuración del proyecto.

Lee lo sensible de variables de entorno, así el mismo código corre en tu
Codespace (modo desarrollo, SQLite) y en Render (modo producción, Postgres).
"""
import os
from pathlib import Path

import dj_database_url
from django.core.exceptions import ImproperlyConfigured
from django.core.management.utils import get_random_secret_key

BASE_DIR = Path(__file__).resolve().parent.parent


def _cargar_env_local(ruta_env: Path) -> None:
    """Carga variables desde .env en local sin sobrescribir variables reales del entorno."""
    if not ruta_env.is_file():
        return
    for linea in ruta_env.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        clave = clave.strip()
        valor = valor.strip().strip('"').strip("'")
        if clave and valor:
            os.environ.setdefault(clave, valor)


def _lista_env(nombre: str) -> list[str]:
    """Convierte una variable separada por comas en una lista limpia."""
    valor = os.environ.get(nombre, "")
    return [item.strip() for item in valor.split(",") if item.strip()]


_cargar_env_local(BASE_DIR / ".env")

# ----------------------------------------------------------------------
# Entorno
# ----------------------------------------------------------------------
EN_RENDER = "RENDER" in os.environ          # Render define esta variable
EN_CODESPACES = "CODESPACES" in os.environ  # GitHub Codespaces también

DEBUG = os.environ.get("DEBUG", "False").strip().lower() in ("true", "1", "yes")

SECRET_KEY = os.environ.get("SECRET_KEY", "").strip()
if not SECRET_KEY:
    if DEBUG:
        # En desarrollo local permite arrancar si aún no se definió SECRET_KEY
        SECRET_KEY = get_random_secret_key()
    else:
        raise ImproperlyConfigured("Falta la variable de entorno SECRET_KEY en producción.")

ALLOWED_HOSTS = ["localhost", "127.0.0.1"] + [
    h for h in _lista_env("ALLOWED_HOSTS") if h not in ("localhost", "127.0.0.1")
]
CSRF_TRUSTED_ORIGINS = _lista_env("CSRF_TRUSTED_ORIGINS")
CORS_ALLOWED_ORIGINS = _lista_env("CORS_ALLOWED_ORIGINS")

# Render: el dominio público llega en RENDER_EXTERNAL_HOSTNAME
render_host = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
if render_host:
    ALLOWED_HOSTS.append(render_host)
    CSRF_TRUSTED_ORIGINS.append(f"https://{render_host}")

# Codespaces: el puerto 8000 se publica en <nombre>-8000.<dominio>
codespace = os.environ.get("CODESPACE_NAME")
dominio_cs = os.environ.get("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN")
if codespace and dominio_cs:
    host_cs = f"{codespace}-8000.{dominio_cs}"
    ALLOWED_HOSTS.append(host_cs)
    CSRF_TRUSTED_ORIGINS.append(f"https://{host_cs}")

# Render y Codespaces reciben la petición por HTTPS y la reenvían a Django.
# Esto hace que los enlaces que arma DRF (next, previous) salgan con https.
if EN_RENDER or EN_CODESPACES:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

if EN_RENDER:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

# ----------------------------------------------------------------------
# Autenticación externa (Firebase)
# ----------------------------------------------------------------------
FIREBASE_PROJECT_ID = os.environ.get("FIREBASE_PROJECT_ID", "").strip()

# ----------------------------------------------------------------------
# Aplicaciones
# ----------------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Terceros
    "corsheaders",
    "rest_framework",
    "django_filters",
    "drf_spectacular",
    # Tus apps: agrégalas aquí
    "eventos",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# ----------------------------------------------------------------------
# Base de datos
# Sin DATABASE_URL usa SQLite (tu Codespace). En Render, DATABASE_URL
# apunta a la base Postgres.
# ----------------------------------------------------------------------
if os.environ.get("DATABASE_URL", "").strip():
    DATABASES = {
        "default": dj_database_url.config(
            conn_max_age=600,
        )
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "es"
TIME_ZONE = "America/Bogota"
USE_I18N = True
USE_TZ = True

# ----------------------------------------------------------------------
# Archivos estáticos (estilos del admin y de la API navegable)
# WhiteNoise los sirve en Render sin un servidor aparte.
# ----------------------------------------------------------------------
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
        if not DEBUG
        else "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ----------------------------------------------------------------------
# Django REST Framework
# Completa este diccionario con lo que pide el contrato (paginación,
# filtros por defecto...). El esquema ya está configurado para Swagger.
# ----------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "eventos.authentication.FirebaseAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
        "eventos.permissions.EsCreadorOLectura",
    ],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 10,
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
}

SPECTACULAR_SETTINGS = {
    "TITLE": "Eventos y Talleres UFPS",
    "DESCRIPTION": "API REST para la gestión de eventos académicos con cupo limitado, asistentes e inscripciones.",
    "VERSION": "1.0.0",
}
