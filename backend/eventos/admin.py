from django.contrib import admin

from .models import Asistente, Evento, Inscripcion


@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    """Administración de eventos y talleres."""

    list_display = ("id", "nombre", "fecha", "lugar", "cupo", "creado_por")
    search_fields = ("nombre", "descripcion", "lugar")
    list_filter = ("lugar",)
    readonly_fields = ("creado_por",)


@admin.register(Asistente)
class AsistenteAdmin(admin.ModelAdmin):
    """Administración de asistentes registrados."""

    list_display = ("id", "nombre", "correo", "programa", "creado_por")
    search_fields = ("nombre", "correo", "programa")
    readonly_fields = ("creado_por",)


@admin.register(Inscripcion)
class InscripcionAdmin(admin.ModelAdmin):
    """Administración de inscripciones y asistencia."""

    list_display = (
        "id",
        "evento",
        "asistente",
        "fecha_inscripcion",
        "asistio",
        "creado_por",
    )
    search_fields = ("evento__nombre", "asistente__nombre", "asistente__correo")
    list_filter = ("asistio", "evento")
    readonly_fields = ("fecha_inscripcion", "creado_por")
