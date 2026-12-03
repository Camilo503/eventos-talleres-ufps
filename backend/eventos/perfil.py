"""Vista del perfil del usuario autenticado (/api/yo/)."""

from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView


class YoSerializer(serializers.Serializer):
    """Serializador de respuesta con los datos básicos del usuario autenticado."""

    id = serializers.IntegerField(read_only=True)
    nombre = serializers.CharField(read_only=True)
    correo = serializers.EmailField(read_only=True)


class YoView(APIView):
    """Devuelve el id, nombre y correo del usuario autenticado."""

    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Obtener perfil del usuario autenticado",
        description=(
            "Devuelve el id de Django, nombre y correo del usuario asociado al "
            "token Bearer de Firebase."
        ),
        responses={
            200: YoSerializer,
            401: OpenApiResponse(description="Falta el token o es inválido."),
        },
    )
    def get(self, request):
        usuario = request.user
        nombre = usuario.get_full_name().strip() or usuario.get_username()
        return Response(
            {
                "id": usuario.id,
                "nombre": nombre,
                "correo": usuario.email,
            },
            status=status.HTTP_200_OK,
        )
