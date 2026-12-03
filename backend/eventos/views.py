from django.db.models import Count
from rest_framework import viewsets

from .filters import EventoFilter
from .models import Asistente, Evento, Inscripcion
from .serializers import AsistenteSerializer, EventoSerializer, InscripcionSerializer


class EventoViewSet(viewsets.ModelViewSet):
    """CRUD, filtros, búsqueda y ordenación de eventos."""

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

    def perform_create(self, serializer):
        # Estudiante 2: aquí se asigna creado_por desde el token.
        serializer.save()


class AsistenteViewSet(viewsets.ModelViewSet):
    """CRUD y búsqueda de asistentes."""

    queryset = Asistente.objects.select_related("creado_por").order_by("nombre")
    serializer_class = AsistenteSerializer
    search_fields = ["nombre", "correo", "programa"]

    def perform_create(self, serializer):
        # Estudiante 2: aquí se asigna creado_por desde el token.
        serializer.save()


class InscripcionViewSet(viewsets.ModelViewSet):
    """CRUD y filtros de inscripciones."""

    queryset = Inscripcion.objects.select_related(
        "evento", "asistente", "creado_por"
    ).order_by("fecha_inscripcion")
    serializer_class = InscripcionSerializer
    filterset_fields = ["evento", "asistente", "asistio"]

    def perform_create(self, serializer):
        # Estudiante 2: aquí se asigna creado_por desde el token.
        serializer.save()
