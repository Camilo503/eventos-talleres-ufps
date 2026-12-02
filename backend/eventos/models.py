from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Evento(models.Model):
    """Evento o taller publicado por la facultad con cupo limitado."""

    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True)
    fecha = models.DateTimeField()
    lugar = models.CharField(max_length=150)
    cupo = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    # El Estudiante 2 asigna este campo a partir del usuario autenticado
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="eventos_creados",
    )

    class Meta:
        ordering = ["fecha"]
        verbose_name = "evento"
        verbose_name_plural = "eventos"

    def __str__(self) -> str:
        return f"{self.nombre} ({self.lugar})"


class Asistente(models.Model):
    """Estudiante o participante que se inscribe en los eventos."""

    nombre = models.CharField(max_length=150)
    correo = models.EmailField(unique=True)
    programa = models.CharField(max_length=120)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="asistentes_creados",
    )

    class Meta:
        ordering = ["nombre"]
        verbose_name = "asistente"
        verbose_name_plural = "asistentes"

    def __str__(self) -> str:
        return f"{self.nombre} <{self.correo}>"


class Inscripcion(models.Model):
    """Registro de un asistente en un evento y su control de asistencia."""

    evento = models.ForeignKey(
        Evento,
        on_delete=models.PROTECT,
        related_name="inscripciones",
    )
    asistente = models.ForeignKey(
        Asistente,
        on_delete=models.PROTECT,
        related_name="inscripciones",
    )
    fecha_inscripcion = models.DateTimeField(auto_now_add=True)
    asistio = models.BooleanField(default=False)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="inscripciones_creadas",
    )

    class Meta:
        ordering = ["fecha_inscripcion"]
        verbose_name = "inscripción"
        verbose_name_plural = "inscripciones"
        constraints = [
            models.UniqueConstraint(
                fields=["evento", "asistente"],
                name="uniq_inscripcion_evento_asistente",
            )
        ]

    def __str__(self) -> str:
        return f"{self.asistente.nombre} -> {self.evento.nombre}"
