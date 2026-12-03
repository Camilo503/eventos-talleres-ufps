"""Autenticación de peticiones mediante ID tokens de Firebase."""

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import IntegrityError
from drf_spectacular.extensions import OpenApiAuthenticationExtension
from google.auth.exceptions import GoogleAuthError
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token
import requests
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed

_TRANSPORTE_GOOGLE = google_requests.Request()


def verificar_token_firebase(token: str) -> dict:
    """Verifica firma, expiración, audiencia, emisor y correo verificado del token."""
    project_id = getattr(settings, "FIREBASE_PROJECT_ID", "").strip()
    if not project_id:
        raise AuthenticationFailed("La autenticación de Firebase no está configurada.")

    try:
        claims = id_token.verify_firebase_token(
            token,
            _TRANSPORTE_GOOGLE,
            audience=project_id,
        )
    except (ValueError, GoogleAuthError, requests.RequestException) as exc:
        raise AuthenticationFailed("Token de autenticación inválido o vencido.") from exc

    if not isinstance(claims, dict):
        raise AuthenticationFailed("Token de autenticación inválido.")

    emisor_esperado = f"https://securetoken.google.com/{project_id}"
    uid = (claims.get("sub") or "").strip()
    if claims.get("aud") != project_id or claims.get("iss") != emisor_esperado or not uid:
        raise AuthenticationFailed("Token de autenticación inválido.")

    if claims.get("email_verified") is not True:
        raise AuthenticationFailed("El correo de la cuenta no está verificado.")

    return claims


def _dividir_nombre(nombre: str) -> tuple[str, str]:
    """Separa el nombre completo para los campos first_name y last_name de Django."""
    limpio = nombre.strip()
    if not limpio:
        return "", ""
    partes = limpio.split(" ", 1)
    first_name = partes[0][:150]
    last_name = partes[1][:150] if len(partes) > 1 else ""
    return first_name, last_name


def _obtener_o_crear_usuario(claims: dict):
    """Obtiene o crea el usuario de Django identificado por el uid de Firebase."""
    User = get_user_model()
    uid = (claims.get("sub") or "").strip()
    correo = (claims.get("email") or "").strip()
    first_name, last_name = _dividir_nombre(claims.get("name") or "")

    try:
        usuario, creado = User.objects.get_or_create(
            username=uid,
            defaults={
                "email": correo,
                "first_name": first_name,
                "last_name": last_name,
                "is_staff": False,
                "is_superuser": False,
            },
        )
    except IntegrityError:
        # Evita error si dos primeras peticiones con el mismo uid llegan al tiempo
        usuario = User.objects.get(username=uid)
        creado = False

    if creado:
        usuario.set_unusable_password()
        usuario.save(update_fields=["password"])

    if not usuario.is_active:
        raise AuthenticationFailed("Usuario inactivo.")

    return usuario


class FirebaseAuthentication(BaseAuthentication):
    """Autentica usuarios de DRF a partir del Bearer token de Firebase."""

    def authenticate(self, request):
        auth = get_authorization_header(request).split()
        if not auth:
            return None

        if len(auth) != 2 or auth[0].lower() != b"bearer":
            raise AuthenticationFailed(
                "Encabezado Authorization inválido. Usa Bearer <token>."
            )

        try:
            token = auth[1].decode("utf-8")
        except UnicodeError as exc:
            raise AuthenticationFailed("Token de autenticación inválido.") from exc

        if not token:
            raise AuthenticationFailed("Token de autenticación inválido.")

        claims = verificar_token_firebase(token)
        uid = (claims.get("sub") or "").strip()
        if not uid:
            raise AuthenticationFailed("Token de autenticación inválido.")
        if claims.get("email_verified") is not True:
            raise AuthenticationFailed("El correo de la cuenta no está verificado.")

        usuario = _obtener_o_crear_usuario(claims)
        return (usuario, claims)

    def authenticate_header(self, request) -> str:
        # Obligatorio para que DRF devuelva 401 (y no 403) al usuario sin sesión
        return "Bearer"


class FirebaseAuthenticationScheme(OpenApiAuthenticationExtension):
    """Registra el esquema Bearer JWT de Firebase en la documentación Swagger."""

    target_class = "eventos.authentication.FirebaseAuthentication"
    name = "BearerAuth"

    def get_security_definition(self, auto_schema):
        return {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
