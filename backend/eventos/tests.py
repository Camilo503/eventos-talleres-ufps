import json
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db.models import Count
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.test import APIRequestFactory, APITestCase

from .models import Asistente, Evento, Inscripcion
from .serializers import AsistenteSerializer, EventoSerializer, InscripcionSerializer

User = get_user_model()


class ValidacionesSerializadoresTests(APITestCase):
    """Pruebas de las validaciones de Evento, Asistente e Inscripcion."""

    def setUp(self):
        self.factory = APIRequestFactory()
        self.ahora = timezone.now()
        self.evento_futuro = Evento.objects.create(
            nombre="Taller de Django",
            descripcion="API REST con DRF",
            fecha=self.ahora + timedelta(days=5),
            lugar="Auditorio UFPS",
            cupo=2,
        )
        self.evento_pasado = Evento.objects.create(
            nombre="Charla pasada",
            descripcion="",
            fecha=self.ahora - timedelta(days=2),
            lugar="Sala 101",
            cupo=5,
        )
        self.asistente_1 = Asistente.objects.create(
            nombre="Ana Pérez",
            correo="ana@ufps.edu.co",
            programa="Ingeniería de Sistemas",
        )
        self.asistente_2 = Asistente.objects.create(
            nombre="Luis Gómez",
            correo="luis@ufps.edu.co",
            programa="Ingeniería de Sistemas",
        )

    def _post_vista(self, serializer_cls, datos):
        vista = generics.CreateAPIView.as_view(
            serializer_class=serializer_cls,
            permission_classes=[AllowAny],
        )
        req = self.factory.post("/api/test/", datos, format="json")
        resp = vista(req)
        resp.render()
        return resp.status_code, json.loads(resp.content.decode("utf-8"))

    def test_cupo_minimo_1_falla_y_pasa(self):
        codigo_mal, cuerpo_mal = self._post_vista(
            EventoSerializer,
            {
                "nombre": "Sin cupo",
                "fecha": (self.ahora + timedelta(days=3)).isoformat(),
                "lugar": "Aula 201",
                "cupo": 0,
            },
        )
        self.assertEqual(codigo_mal, status.HTTP_400_BAD_REQUEST)
        self.assertIn("cupo", cuerpo_mal)
        self.assertIsInstance(cuerpo_mal["cupo"], list)
        self.assertIn("al menos 1", cuerpo_mal["cupo"][0])

        codigo_ok, cuerpo_ok = self._post_vista(
            EventoSerializer,
            {
                "nombre": "Con cupo válido",
                "fecha": (self.ahora + timedelta(days=3)).isoformat(),
                "lugar": "Aula 201",
                "cupo": 1,
            },
        )
        self.assertEqual(codigo_ok, status.HTTP_201_CREATED)
        self.assertEqual(cuerpo_ok["cupos_disponibles"], 1)

    def test_correo_unico_asistente_falla_y_pasa(self):
        codigo_mal, cuerpo_mal = self._post_vista(
            AsistenteSerializer,
            {
                "nombre": "Ana Duplicada",
                "correo": "ana@ufps.edu.co",
                "programa": "Ingeniería Civil",
            },
        )
        self.assertEqual(codigo_mal, status.HTTP_400_BAD_REQUEST)
        self.assertIn("correo", cuerpo_mal)
        self.assertIn("correo", cuerpo_mal["correo"][0].lower())

        codigo_ok, _ = self._post_vista(
            AsistenteSerializer,
            {
                "nombre": "María Ruiz",
                "correo": "maria@ufps.edu.co",
                "programa": "Ingeniería Electrónica",
            },
        )
        self.assertEqual(codigo_ok, status.HTTP_201_CREATED)

    def test_evento_pasado_falla_y_evento_futuro_pasa(self):
        codigo_mal, cuerpo_mal = self._post_vista(
            InscripcionSerializer,
            {"evento": self.evento_pasado.id, "asistente": self.asistente_1.id},
        )
        self.assertEqual(codigo_mal, status.HTTP_400_BAD_REQUEST)
        self.assertIn("evento", cuerpo_mal)
        self.assertIn("pasó", cuerpo_mal["evento"][0])

        codigo_ok, cuerpo_ok = self._post_vista(
            InscripcionSerializer,
            {"evento": self.evento_futuro.id, "asistente": self.asistente_1.id},
        )
        self.assertEqual(codigo_ok, status.HTTP_201_CREATED)
        self.assertEqual(cuerpo_ok["evento_nombre"], self.evento_futuro.nombre)
        self.assertEqual(cuerpo_ok["asistente_nombre"], self.asistente_1.nombre)
        self.assertFalse(cuerpo_ok["asistio"])

    def test_inscripcion_repetida_falla_y_distinto_asistente_pasa(self):
        Inscripcion.objects.create(evento=self.evento_futuro, asistente=self.asistente_1)

        codigo_mal, cuerpo_mal = self._post_vista(
            InscripcionSerializer,
            {"evento": self.evento_futuro.id, "asistente": self.asistente_1.id},
        )
        self.assertEqual(codigo_mal, status.HTTP_400_BAD_REQUEST)
        self.assertIn("asistente", cuerpo_mal)
        self.assertIn("ya está inscrito", cuerpo_mal["asistente"][0])

        codigo_ok, _ = self._post_vista(
            InscripcionSerializer,
            {"evento": self.evento_futuro.id, "asistente": self.asistente_2.id},
        )
        self.assertEqual(codigo_ok, status.HTTP_201_CREATED)

    def test_cupo_lleno_falla_y_con_cupo_pasa(self):
        evento_pequeno = Evento.objects.create(
            nombre="Taller limitado",
            fecha=self.ahora + timedelta(days=4),
            lugar="Lab 2",
            cupo=1,
        )
        codigo_ok, _ = self._post_vista(
            InscripcionSerializer,
            {"evento": evento_pequeno.id, "asistente": self.asistente_1.id},
        )
        self.assertEqual(codigo_ok, status.HTTP_201_CREATED)

        codigo_mal, cuerpo_mal = self._post_vista(
            InscripcionSerializer,
            {"evento": evento_pequeno.id, "asistente": self.asistente_2.id},
        )
        self.assertEqual(codigo_mal, status.HTTP_400_BAD_REQUEST)
        self.assertIn("evento", cuerpo_mal)
        self.assertIn("cupo", cuerpo_mal["evento"][0].lower())

    def test_evento_serializer_campos_creador_y_cupos_anotados(self):
        usuario = User.objects.create_user(
            username="docente1",
            first_name="Carlos",
            last_name="Rojas",
        )
        evento = Evento.objects.create(
            nombre="Seminario",
            fecha=self.ahora + timedelta(days=6),
            lugar="Biblioteca",
            cupo=3,
            creado_por=usuario,
        )
        Inscripcion.objects.create(evento=evento, asistente=self.asistente_1)

        qs = (
            Evento.objects.filter(pk=evento.pk)
            .select_related("creado_por")
            .annotate(inscripciones_count=Count("inscripciones"))
        )
        with self.assertNumQueries(1):
            data = EventoSerializer(qs, many=True).data[0]

        self.assertEqual(data["cupos_disponibles"], 2)
        self.assertEqual(data["creado_por"], usuario.id)
        self.assertEqual(data["creado_por_nombre"], "Carlos Rojas")


class AccionesYBorradoProtegidoTests(APITestCase):
    """Pruebas de inscritos, marcar-asistencia y borrado protegido (409)."""

    def setUp(self):
        ahora = timezone.now()
        self.evento = Evento.objects.create(
            nombre="Taller de APIs",
            descripcion="DRF y Swagger",
            fecha=ahora + timedelta(days=5),
            lugar="Auditorio UFPS",
            cupo=5,
        )
        self.asistente_1 = Asistente.objects.create(
            nombre="Laura Díaz",
            correo="laura@ufps.edu.co",
            programa="Ingeniería de Sistemas",
        )
        self.asistente_2 = Asistente.objects.create(
            nombre="Pedro Mora",
            correo="pedro@ufps.edu.co",
            programa="Ingeniería Industrial",
        )
        self.inscripcion_1 = Inscripcion.objects.create(
            evento=self.evento,
            asistente=self.asistente_1,
        )
        self.inscripcion_2 = Inscripcion.objects.create(
            evento=self.evento,
            asistente=self.asistente_2,
        )

    def test_listar_inscritos_evento_sin_paginar_y_ordenado(self):
        resp = self.client.get(
            f"/api/eventos/{self.evento.id}/inscritos/",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIsInstance(resp.data, list)
        self.assertEqual(len(resp.data), 2)
        self.assertEqual(resp.data[0]["id"], self.asistente_1.id)
        self.assertEqual(resp.data[0]["inscripcion_id"], self.inscripcion_1.id)
        self.assertEqual(resp.data[0]["correo"], "laura@ufps.edu.co")
        self.assertEqual(resp.data[0]["programa"], "Ingeniería de Sistemas")
        self.assertFalse(resp.data[0]["asistio"])
        self.assertIn("fecha_inscripcion", resp.data[0])

    def test_listar_inscritos_evento_inexistente_404(self):
        resp = self.client.get(
            "/api/eventos/99999/inscritos/",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_marcar_asistencia_exito_y_repetida_400(self):
        url = f"/api/inscripciones/{self.inscripcion_1.id}/marcar-asistencia/"

        resp_ok = self.client.post(url, HTTP_HOST="localhost")
        self.assertEqual(resp_ok.status_code, status.HTTP_200_OK)
        self.assertTrue(resp_ok.data["asistio"])
        self.inscripcion_1.refresh_from_db()
        self.assertTrue(self.inscripcion_1.asistio)

        resp_repetida = self.client.post(url, HTTP_HOST="localhost")
        self.assertEqual(resp_repetida.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            resp_repetida.data,
            {"detail": "La asistencia ya estaba marcada."},
        )

    def test_borrado_protegido_409_y_borrado_libre_204(self):
        resp_evento = self.client.delete(
            f"/api/eventos/{self.evento.id}/",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp_evento.status_code, status.HTTP_409_CONFLICT)
        self.assertIn("inscripciones asociadas", resp_evento.data["detail"])

        resp_asistente = self.client.delete(
            f"/api/asistentes/{self.asistente_1.id}/",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp_asistente.status_code, status.HTTP_409_CONFLICT)
        self.assertIn("inscripciones asociadas", resp_asistente.data["detail"])

        # Al borrar las inscripciones asociadas ya se puede eliminar el evento
        self.inscripcion_1.delete()
        self.inscripcion_2.delete()
        resp_ok = self.client.delete(
            f"/api/eventos/{self.evento.id}/",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp_ok.status_code, status.HTTP_204_NO_CONTENT)

