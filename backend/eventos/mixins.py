from django.db.models.deletion import ProtectedError
from rest_framework import status
from rest_framework.response import Response


class BorradoProtegidoMixin:
    """Captura ProtectedError al eliminar y responde 409 con mensaje en español."""

    mensaje_borrado_protegido = (
        "No se puede borrar este registro porque tiene elementos asociados."
    )

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detail": self.mensaje_borrado_protegido},
                status=status.HTTP_409_CONFLICT,
            )
