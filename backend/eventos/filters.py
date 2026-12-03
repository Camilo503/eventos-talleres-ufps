import django_filters

from .models import Evento


class EventoFilter(django_filters.FilterSet):
    """Filtros explícitos para eventos por lugar y rango de fechas."""

    lugar = django_filters.CharFilter(field_name="lugar", lookup_expr="iexact")
    fecha__date__gte = django_filters.DateFilter(
        field_name="fecha", lookup_expr="date__gte"
    )
    fecha__date__lte = django_filters.DateFilter(
        field_name="fecha", lookup_expr="date__lte"
    )

    class Meta:
        model = Evento
        fields = ("lugar", "fecha__date__gte", "fecha__date__lte")
