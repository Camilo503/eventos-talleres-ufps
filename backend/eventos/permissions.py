"""Permisos personalizados basados en el creador del registro."""

from rest_framework.permissions import SAFE_METHODS, BasePermission


class EsCreadorOLectura(BasePermission):
    """Permite lectura a cualquiera y escritura solo al usuario creador del objeto."""

    message = "No tienes permiso para modificar o eliminar un registro de otro usuario."

    def has_permission(self, request, view) -> bool:
        if request.method in SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj) -> bool:
        if request.method in SAFE_METHODS:
            return True
        if not (request.user and request.user.is_authenticated):
            return False
        # Registros sin creador (creado_por=None) no se pueden modificar por la API
        return obj.creado_por_id is not None and obj.creado_por_id == request.user.id
