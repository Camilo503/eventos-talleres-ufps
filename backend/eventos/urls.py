from rest_framework.routers import DefaultRouter

from .views import AsistenteViewSet, EventoViewSet, InscripcionViewSet

router = DefaultRouter()
router.register("eventos", EventoViewSet, basename="evento")
router.register("asistentes", AsistenteViewSet, basename="asistente")
router.register("inscripciones", InscripcionViewSet, basename="inscripcion")

urlpatterns = router.urls
