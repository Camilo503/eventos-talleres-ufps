from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from django.utils import timezone

from .models import Asistente, Evento, Inscripcion


class EventoSerializer(serializers.ModelSerializer):
    """Serializador de eventos con cupos disponibles y datos del creador."""

    cupos_disponibles = serializers.SerializerMethodField()
    creado_por_nombre = serializers.SerializerMethodField()

    class Meta:
        model = Evento
        fields = (
            "id",
            "nombre",
            "descripcion",
            "fecha",
            "lugar",
            "cupo",
            "cupos_disponibles",
            "creado_por",
            "creado_por_nombre",
        )
        read_only_fields = (
            "id",
            "cupos_disponibles",
            "creado_por",
            "creado_por_nombre",
        )
        # Reemplaza el mensaje de MinValueValidator para garantizar error en español
        extra_kwargs = {
            "cupo": {
                "min_value": 1,
                "validators": [],
                "error_messages": {
                    "min_value": "El cupo del evento debe ser al menos 1.",
                },
            }
        }

    def get_cupos_disponibles(self, obj: Evento) -> int:
        # Usa la anotación del queryset cuando exista para evitar consultas N+1
        inscritos = getattr(obj, "inscripciones_count", None)
        if inscritos is None:
            inscritos = obj.inscripciones.count()
        return max(0, obj.cupo - inscritos)

    def get_creado_por_nombre(self, obj: Evento) -> str | None:
        if not obj.creado_por:
            return None
        nombre_completo = obj.creado_por.get_full_name().strip()
        return nombre_completo or obj.creado_por.get_username()


class AsistenteSerializer(serializers.ModelSerializer):
    """Serializador de asistentes con validación de correo único en español."""

    correo = serializers.EmailField(
        validators=[
            UniqueValidator(
                queryset=Asistente.objects.all(),
                message="Ya existe un asistente registrado con este correo.",
            )
        ]
    )

    class Meta:
        model = Asistente
        fields = ("id", "nombre", "correo", "programa", "creado_por")
        read_only_fields = ("id", "creado_por")


class InscripcionSerializer(serializers.ModelSerializer):
    """Serializador de inscripciones con reglas de vigencia, unicidad y cupo."""

    evento_nombre = serializers.CharField(source="evento.nombre", read_only=True)
    asistente_nombre = serializers.CharField(source="asistente.nombre", read_only=True)

    class Meta:
        model = Inscripcion
        fields = (
            "id",
            "evento",
            "evento_nombre",
            "asistente",
            "asistente_nombre",
            "fecha_inscripcion",
            "asistio",
            "creado_por",
        )
        read_only_fields = ("id", "fecha_inscripcion", "asistio", "creado_por")
        # Desactiva UniqueTogetherValidator automático (su mensaje sale en inglés)
        validators = []

    def validate(self, attrs: dict) -> dict:
        es_creacion = self.instance is None
        evento = attrs.get("evento", getattr(self.instance, "evento", None))
        asistente = attrs.get("asistente", getattr(self.instance, "asistente", None))

        if es_creacion and evento and evento.fecha <= timezone.now():
            raise serializers.ValidationError(
                {"evento": "No se puede inscribir a alguien en un evento que ya pasó."}
            )

        if evento and asistente:
            ya_inscrito = Inscripcion.objects.filter(
                evento=evento,
                asistente=asistente,
            )
            if self.instance is not None:
                ya_inscrito = ya_inscrito.exclude(pk=self.instance.pk)
            if ya_inscrito.exists():
                raise serializers.ValidationError(
                    {"asistente": "Este asistente ya está inscrito en el evento."}
                )

        if es_creacion and evento and evento.inscripciones.count() >= evento.cupo:
            raise serializers.ValidationError(
                {"evento": "El evento ya alcanzó su cupo máximo."}
            )

        return attrs


class InscritoEventoSerializer(serializers.Serializer):
    """Serializador de lectura para los asistentes inscritos en un evento."""

    id = serializers.IntegerField(source="asistente.id", read_only=True)
    nombre = serializers.CharField(source="asistente.nombre", read_only=True)
    correo = serializers.EmailField(source="asistente.correo", read_only=True)
    programa = serializers.CharField(source="asistente.programa", read_only=True)
    inscripcion_id = serializers.IntegerField(source="id", read_only=True)
    asistio = serializers.BooleanField(read_only=True)
    fecha_inscripcion = serializers.DateTimeField(read_only=True)
    creado_por = serializers.IntegerField(
        source="creado_por_id", read_only=True, allow_null=True
    )

