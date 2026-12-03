import json
from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db.models import Count
from django.test import override_settings
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, APITestCase
from rest_framework.views import APIView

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
            authentication_classes=[],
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
        self.usuario = User.objects.create_user(username="uid-acciones")
        self.usuario.set_unusable_password()
        self.usuario.save(update_fields=["password"])
        self.evento = Evento.objects.create(
            nombre="Taller de APIs",
            descripcion="DRF y Swagger",
            fecha=ahora + timedelta(days=5),
            lugar="Auditorio UFPS",
            cupo=5,
            creado_por=self.usuario,
        )
        self.asistente_1 = Asistente.objects.create(
            nombre="Laura Díaz",
            correo="laura@ufps.edu.co",
            programa="Ingeniería de Sistemas",
            creado_por=self.usuario,
        )
        self.asistente_2 = Asistente.objects.create(
            nombre="Pedro Mora",
            correo="pedro@ufps.edu.co",
            programa="Ingeniería Industrial",
            creado_por=self.usuario,
        )
        self.inscripcion_1 = Inscripcion.objects.create(
            evento=self.evento,
            asistente=self.asistente_1,
            creado_por=self.usuario,
        )
        self.inscripcion_2 = Inscripcion.objects.create(
            evento=self.evento,
            asistente=self.asistente_2,
            creado_por=self.usuario,
        )

    def test_listar_inscritos_evento_sin_paginar_y_ordenado(self):
        asistente_3 = Asistente.objects.create(
            nombre="Sofía Castro",
            correo="sofia.castro@ufps.edu.co",
            programa="Ingeniería Civil",
            creado_por=None,
        )
        inscripcion_3 = Inscripcion.objects.create(
            evento=self.evento,
            asistente=asistente_3,
            creado_por=None,
        )

        with self.assertNumQueries(2):
            resp = self.client.get(
                f"/api/eventos/{self.evento.id}/inscritos/",
                HTTP_HOST="localhost",
            )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIsInstance(resp.data, list)
        self.assertEqual(len(resp.data), 3)
        self.assertEqual(resp.data[0]["id"], self.asistente_1.id)
        self.assertEqual(resp.data[0]["inscripcion_id"], self.inscripcion_1.id)
        self.assertEqual(resp.data[0]["correo"], "laura@ufps.edu.co")
        self.assertEqual(resp.data[0]["programa"], "Ingeniería de Sistemas")
        self.assertFalse(resp.data[0]["asistio"])
        self.assertIn("fecha_inscripcion", resp.data[0])
        self.assertEqual(resp.data[0]["creado_por"], self.usuario.id)
        self.assertEqual(resp.data[2]["inscripcion_id"], inscripcion_3.id)
        self.assertIsNone(resp.data[2]["creado_por"])

    def test_listar_inscritos_evento_inexistente_404(self):
        resp = self.client.get(
            "/api/eventos/99999/inscritos/",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_marcar_asistencia_exito_y_repetida_400(self):
        self.client.force_authenticate(user=self.usuario)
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
        self.client.force_authenticate(user=self.usuario)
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


class _VistaProtegidaPrueba(APIView):
    """Vista mínima protegida para validar 401 y creación de usuario en Fase 2."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        return Response(
            {"id": request.user.id, "username": request.user.username},
            status=status.HTTP_201_CREATED,
        )


@override_settings(FIREBASE_PROJECT_ID="eventos-talleres-ufps-956eb")
class AutenticacionFirebaseTests(APITestCase):
    """Pruebas de FirebaseAuthentication con mock de verificación de token."""

    def setUp(self):
        self.factory = APIRequestFactory()
        self.vista_protegida = _VistaProtegidaPrueba.as_view()

    def _claims_validos(self, uid="uid-camila-123", correo="camila@ufps.edu.co"):
        return {
            "sub": uid,
            "aud": "eventos-talleres-ufps-956eb",
            "iss": "https://securetoken.google.com/eventos-talleres-ufps-956eb",
            "email": correo,
            "email_verified": True,
            "name": "Camila Torres",
        }

    def test_post_sin_token_responde_401_no_403(self):
        req = self.factory.post("/api/protegido/", {}, format="json")
        resp = self.vista_protegida(req)
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(resp.get("WWW-Authenticate"), "Bearer")

    @patch("eventos.authentication.id_token.verify_firebase_token")
    def test_token_alterado_o_vencido_responde_401(self, mock_verify):
        mock_verify.side_effect = ValueError("Token inválido")
        resp = self.client.get(
            "/api/eventos/",
            HTTP_AUTHORIZATION="Bearer token-alterado",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_encabezado_autorizacion_malformado_responde_401(self):
        resp = self.client.get(
            "/api/eventos/",
            HTTP_AUTHORIZATION="Token no-es-bearer",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    @patch("eventos.authentication.id_token.verify_firebase_token")
    def test_correo_no_verificado_responde_401(self, mock_verify):
        claims = self._claims_validos(uid="uid-sin-verificar")
        claims["email_verified"] = False
        mock_verify.return_value = claims

        req = self.factory.post(
            "/api/protegido/",
            {},
            format="json",
            HTTP_AUTHORIZATION="Bearer token-no-verificado",
        )
        resp = self.vista_protegida(req)
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(User.objects.filter(username="uid-sin-verificar").exists())

    @patch("eventos.authentication.id_token.verify_firebase_token")
    def test_token_valido_crea_usuario_por_uid_y_reutiliza_en_segunda_peticion(
        self, mock_verify
    ):
        # Aunque exista un admin con el mismo correo, no debe suplantarlo
        User.objects.create_superuser(
            username="admin_real",
            email="camila@ufps.edu.co",
            password="ClaveSeguraAdmin123!",
        )
        mock_verify.return_value = self._claims_validos()

        req_1 = self.factory.post(
            "/api/protegido/",
            {},
            format="json",
            HTTP_AUTHORIZATION="Bearer token-valido",
        )
        resp_1 = self.vista_protegida(req_1)
        self.assertEqual(resp_1.status_code, status.HTTP_201_CREATED)

        usuario = User.objects.get(username="uid-camila-123")
        self.assertEqual(resp_1.data["id"], usuario.id)
        self.assertEqual(usuario.email, "camila@ufps.edu.co")
        self.assertEqual(usuario.first_name, "Camila")
        self.assertEqual(usuario.last_name, "Torres")
        self.assertFalse(usuario.has_usable_password())
        self.assertFalse(usuario.is_staff)
        self.assertFalse(usuario.is_superuser)

        req_2 = self.factory.post(
            "/api/protegido/",
            {},
            format="json",
            HTTP_AUTHORIZATION="Bearer token-valido",
        )
        resp_2 = self.vista_protegida(req_2)
        self.assertEqual(resp_2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resp_2.data["id"], usuario.id)
        self.assertEqual(User.objects.filter(username="uid-camila-123").count(), 1)

    def test_esquema_openapi_incluye_bearer_auth(self):
        resp = self.client.get("/api/schema/?format=json", HTTP_HOST="localhost")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        esquemas = resp.json().get("components", {}).get("securitySchemes", {})
        self.assertIn("BearerAuth", esquemas)
        self.assertEqual(esquemas["BearerAuth"]["scheme"], "bearer")


@override_settings(FIREBASE_PROJECT_ID="eventos-talleres-ufps-956eb")
class EndpointYoTests(APITestCase):
    """Pruebas del endpoint GET /api/yo/."""

    def test_yo_sin_token_responde_401(self):
        resp = self.client.get("/api/yo/", HTTP_HOST="localhost")
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(resp.get("WWW-Authenticate"), "Bearer")

    @patch("eventos.authentication.id_token.verify_firebase_token")
    def test_yo_con_token_valido_responde_200_con_id_nombre_y_correo(self, mock_verify):
        mock_verify.return_value = {
            "sub": "uid-yo-123",
            "aud": "eventos-talleres-ufps-956eb",
            "iss": "https://securetoken.google.com/eventos-talleres-ufps-956eb",
            "email": "estudiante@ufps.edu.co",
            "email_verified": True,
            "name": "Pedro Gómez",
        }
        resp = self.client.get(
            "/api/yo/",
            HTTP_AUTHORIZATION="Bearer token-valido",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        usuario = User.objects.get(username="uid-yo-123")
        self.assertEqual(
            resp.data,
            {
                "id": usuario.id,
                "nombre": "Pedro Gómez",
                "correo": "estudiante@ufps.edu.co",
            },
        )

    def test_esquema_openapi_documenta_endpoint_yo(self):
        resp = self.client.get("/api/schema/?format=json", HTTP_HOST="localhost")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        paths = resp.json().get("paths", {})
        self.assertIn("/api/yo/", paths)
        self.assertIn("get", paths["/api/yo/"])


class PermisosYCreadoPorTests(APITestCase):
    """Pruebas de la matriz de permisos (401/403/200/201/204/409) y creado_por."""

    def setUp(self):
        self.ahora = timezone.now()
        self.dueno = User.objects.create_user(
            username="uid-dueno",
            email="dueno@ufps.edu.co",
            first_name="Laura",
            last_name="Díaz",
        )
        self.dueno.set_unusable_password()
        self.dueno.save(update_fields=["password"])

        self.otro = User.objects.create_user(
            username="uid-otro",
            email="otro@ufps.edu.co",
            first_name="Carlos",
            last_name="Pérez",
        )
        self.otro.set_unusable_password()
        self.otro.save(update_fields=["password"])

        self.evento = Evento.objects.create(
            nombre="Taller propio",
            descripcion="Descripción",
            fecha=self.ahora + timedelta(days=5),
            lugar="Auditorio UFPS",
            cupo=10,
            creado_por=self.dueno,
        )
        self.asistente = Asistente.objects.create(
            nombre="Sofía León",
            correo="sofia@ufps.edu.co",
            programa="Ingeniería de Sistemas",
            creado_por=self.dueno,
        )
        self.inscripcion = Inscripcion.objects.create(
            evento=self.evento,
            asistente=self.asistente,
            creado_por=self.dueno,
        )
        self.evento_sin_creador = Evento.objects.create(
            nombre="Evento ejemplo",
            fecha=self.ahora + timedelta(days=8),
            lugar="Sala 2",
            cupo=20,
            creado_por=None,
        )

    def test_lecturas_publicas_sin_sesion_200(self):
        for ruta in (
            "/api/eventos/",
            f"/api/eventos/{self.evento.id}/",
            f"/api/eventos/{self.evento.id}/inscritos/",
            "/api/asistentes/",
            "/api/inscripciones/",
        ):
            resp = self.client.get(ruta, HTTP_HOST="localhost")
            self.assertEqual(resp.status_code, status.HTTP_200_OK, ruta)

    def test_escrituras_y_accion_post_sin_sesion_responden_401(self):
        r_post = self.client.post(
            "/api/eventos/",
            {
                "nombre": "Nuevo",
                "fecha": (self.ahora + timedelta(days=3)).isoformat(),
                "lugar": "Aula 1",
                "cupo": 5,
            },
            format="json",
            HTTP_HOST="localhost",
        )
        self.assertEqual(r_post.status_code, status.HTTP_401_UNAUTHORIZED)

        r_patch = self.client.patch(
            f"/api/eventos/{self.evento.id}/",
            {"nombre": "Editado"},
            format="json",
            HTTP_HOST="localhost",
        )
        self.assertEqual(r_patch.status_code, status.HTTP_401_UNAUTHORIZED)

        r_delete = self.client.delete(
            f"/api/eventos/{self.evento.id}/",
            HTTP_HOST="localhost",
        )
        self.assertEqual(r_delete.status_code, status.HTTP_401_UNAUTHORIZED)

        r_accion = self.client.post(
            f"/api/inscripciones/{self.inscripcion.id}/marcar-asistencia/",
            HTTP_HOST="localhost",
        )
        self.assertEqual(r_accion.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_creado_por_se_asigna_del_usuario_y_no_acepta_suplantacion_en_cuerpo(self):
        self.client.force_authenticate(user=self.dueno)

        resp_ev = self.client.post(
            "/api/eventos/",
            {
                "nombre": "Taller Python",
                "fecha": (self.ahora + timedelta(days=4)).isoformat(),
                "lugar": "Lab 1",
                "cupo": 15,
                "creado_por": self.otro.id,
            },
            format="json",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp_ev.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resp_ev.data["creado_por"], self.dueno.id)

        resp_as = self.client.post(
            "/api/asistentes/",
            {
                "nombre": "Juan Ortiz",
                "correo": "juan.ortiz@ufps.edu.co",
                "programa": "Ingeniería Civil",
                "creado_por": self.otro.id,
            },
            format="json",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp_as.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resp_as.data["creado_por"], self.dueno.id)

        resp_ins = self.client.post(
            "/api/inscripciones/",
            {
                "evento": resp_ev.data["id"],
                "asistente": resp_as.data["id"],
                "creado_por": self.otro.id,
            },
            format="json",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp_ins.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resp_ins.data["creado_por"], self.dueno.id)

        # PUT y PATCH tampoco permiten cambiar creado_por
        resp_patch = self.client.patch(
            f"/api/eventos/{resp_ev.data['id']}/",
            {"lugar": "Lab 2", "creado_por": self.otro.id},
            format="json",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp_patch.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_patch.data["creado_por"], self.dueno.id)

        resp_put = self.client.put(
            f"/api/eventos/{resp_ev.data['id']}/",
            {
                "nombre": "Taller Python 2",
                "descripcion": "",
                "fecha": (self.ahora + timedelta(days=4)).isoformat(),
                "lugar": "Lab 3",
                "cupo": 15,
                "creado_por": self.otro.id,
            },
            format="json",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp_put.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_put.data["creado_por"], self.dueno.id)

    def test_con_sesion_registro_ajeno_responde_403(self):
        self.client.force_authenticate(user=self.otro)

        self.assertEqual(
            self.client.get(
                f"/api/eventos/{self.evento.id}/", HTTP_HOST="localhost"
            ).status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.patch(
                f"/api/eventos/{self.evento.id}/",
                {"nombre": "Secuestrado"},
                format="json",
                HTTP_HOST="localhost",
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.delete(
                f"/api/eventos/{self.evento.id}/", HTTP_HOST="localhost"
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.patch(
                f"/api/asistentes/{self.asistente.id}/",
                {"programa": "Otro"},
                format="json",
                HTTP_HOST="localhost",
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.delete(
                f"/api/inscripciones/{self.inscripcion.id}/", HTTP_HOST="localhost"
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertEqual(
            self.client.post(
                f"/api/inscripciones/{self.inscripcion.id}/marcar-asistencia/",
                HTTP_HOST="localhost",
            ).status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_marcar_asistencia_exige_creador_de_la_inscripcion(self):
        # Inscripción creada por self.otro sobre un evento cuyo dueño es self.dueno
        inscripcion_ajena = Inscripcion.objects.create(
            evento=self.evento_sin_creador,
            asistente=self.asistente,
            creado_por=self.otro,
        )

        # El dueño del evento NO puede marcar asistencia de una inscripción creada por otro
        inscripcion_de_otro_en_mi_evento = Inscripcion.objects.create(
            evento=self.evento,
            asistente=Asistente.objects.create(
                nombre="Mateo Silva",
                correo="mateo@ufps.edu.co",
                programa="Ingeniería Mecánica",
                creado_por=self.otro,
            ),
            creado_por=self.otro,
        )
        self.client.force_authenticate(user=self.dueno)
        resp_dueno_evento = self.client.post(
            f"/api/inscripciones/{inscripcion_de_otro_en_mi_evento.id}/marcar-asistencia/",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp_dueno_evento.status_code, status.HTTP_403_FORBIDDEN)

        # El creador de la inscripción SÍ puede marcar asistencia -> 200
        self.client.force_authenticate(user=self.otro)
        resp_ok = self.client.post(
            f"/api/inscripciones/{inscripcion_ajena.id}/marcar-asistencia/",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp_ok.status_code, status.HTTP_200_OK)
        self.assertTrue(resp_ok.data["asistio"])

    def test_registro_sin_creador_no_lo_modifica_nadie_por_api(self):
        self.client.force_authenticate(user=self.dueno)
        resp_patch = self.client.patch(
            f"/api/eventos/{self.evento_sin_creador.id}/",
            {"nombre": "Modificado"},
            format="json",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp_patch.status_code, status.HTTP_403_FORBIDDEN)

        resp_del = self.client.delete(
            f"/api/eventos/{self.evento_sin_creador.id}/",
            HTTP_HOST="localhost",
        )
        self.assertEqual(resp_del.status_code, status.HTTP_403_FORBIDDEN)

    def test_dueno_mantiene_409_si_tiene_inscripciones_y_204_si_no(self):
        self.client.force_authenticate(user=self.dueno)
        resp_409 = self.client.delete(
            f"/api/eventos/{self.evento.id}/", HTTP_HOST="localhost"
        )
        self.assertEqual(resp_409.status_code, status.HTTP_409_CONFLICT)

        # Borra sus inscripciones primero, luego su evento -> 204
        for ins in Inscripcion.objects.filter(evento=self.evento):
            ins.delete()
        resp_204 = self.client.delete(
            f"/api/eventos/{self.evento.id}/", HTTP_HOST="localhost"
        )
        self.assertEqual(resp_204.status_code, status.HTTP_204_NO_CONTENT)



