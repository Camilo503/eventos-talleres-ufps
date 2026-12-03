from django.db.models import Count
from drf_spectacular.utils import OpenApiResponse, extend_schema, inline_serializer
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .filters import EventoFilter
from .mixins import BorradoProtegidoMixin
from .models import Asistente, Evento, Inscripcion
from .serializers import (
    AsistenteSerializer,
    EventoSerializer,
    InscripcionSerializer,
    InscritoEventoSerializer,
)


class EventoViewSet(BorradoProtegidoMixin, viewsets.ModelViewSet):
    """CRUD, filtros, búsqueda, ordenación e inscritos de eventos."""

    queryset = (
        Evento.objects.select_related("creado_por")
        .annotate(inscripciones_count=Count("inscripciones"))
        .order_by("fecha")
    )
    serializer_class = EventoSerializer
    filterset_class = EventoFilter
    search_fields = ["nombre", "descripcion"]
    ordering_fields = ["fecha", "cupo"]
    ordering = ["fecha"]
    mensaje_borrado_protegido = (
        "No se puede borrar este evento porque tiene inscripciones asociadas."
    )

    def perform_create(self, serializer):
        # Estudiante 2: aquí se asigna creado_por desde el token.
        serializer.save()

    @extend_schema(
        summary="Listar asistentes inscritos en el evento",
        responses={200: InscritoEventoSerializer(many=True)},
    )
    @action(detail=True, methods=["get"], url_path="inscritos")
    def inscritos(self, request, pk=None):
        evento = self.get_object()
        inscripciones = evento.inscripciones.select_related("asistente").order_by(
            "fecha_inscripcion"
        )
        serializer = InscritoEventoSerializer(inscripciones, many=True)
        return Response(serializer.data)


class AsistenteViewSet(BorradoProtegidoMixin, viewsets.ModelViewSet):
    """CRUD y búsqueda de asistentes."""

    queryset = Asistente.objects.select_related("creado_por").order_by("nombre")
    serializer_class = AsistenteSerializer
    search_fields = ["nombre", "correo", "programa"]
    mensaje_borrado_protegido = (
        "No se puede borrar este asistente porque tiene inscripciones asociadas."
    )

    def perform_create(self, serializer):
        # Estudiante 2: aquí se asigna creado_por desde el token.
        serializer.save()


class InscripcionViewSet(BorradoProtegidoMixin, viewsets.ModelViewSet):
    """CRUD, filtros y control de asistencia de inscripciones."""

    queryset = Inscripcion.objects.select_related(
        "evento", "asistente", "creado_por"
    ).order_by("fecha_inscripcion")
    serializer_class = InscripcionSerializer
    filterset_fields = ["evento", "asistente", "asistio"]

    def perform_create(self, serializer):
        # Estudiante 2: aquí se asigna creado_por desde el token.
        serializer.save()

    @extend_schema(
        summary="Marcar asistencia de una inscripción",
        request=None,
        responses={
            200: InscripcionSerializer,
            400: OpenApiResponse(
                response=inline_serializer(
                    name="ErrorAsistenciaYaMarcada",
                    fields={"detail": serializers.CharField()},
                ),
                description="La asistencia ya estaba marcada.",
            ),
        },
    )
    @action(detail=True, methods=["post"], url_path="marcar-asistencia")
    def marcar_asistencia(self, request, pk=None):
        inscripcion = self.get_object()
        if inscripcion.asistio:
            return Response(
                {"detail": "La asistencia ya estaba marcada."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        inscripcion.asistio = True
        inscripcion.save(update_fields=["asistio"])
        serializer = self.get_serializer(inscripcion)
        return Response(serializer.data, status=status.HTTP_200_OK)
