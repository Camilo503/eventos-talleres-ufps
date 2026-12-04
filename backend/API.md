# Contrato de la API — Eventos y Talleres UFPS

Documentación de referencia de la API para el equipo y el frontend en React. Incluye autenticación con Firebase, permisos por creador y `/api/yo/`.

## Rutas base y documentación

- **Raíz del router:** `/api/`
- **Documentación interactiva (Swagger):** `/api/docs/`
- **Esquema OpenAPI (JSON):** `/api/schema/?format=json`
- **Panel administrativo:** `/admin/`

En local: `http://127.0.0.1:8000/api/`

## Paginación global

Todas las listas (`GET` sin detalle) usan `PageNumberPagination` con `PAGE_SIZE = 10` (`?page=1`, `?page=2`, etc.):

```json
{
  "count": 12,
  "next": "https://tu-api.onrender.com/api/eventos/?page=2",
  "previous": null,
  "results": []
}
```

## Autenticación y permisos

**Token.** Las peticiones con sesión llevan `Authorization: Bearer <idToken>` (ID token de Firebase). La API lo verifica en cada petición (firma, vencimiento, audiencia, emisor y correo verificado). No hay endpoint de login ni contraseñas. La primera vez que alguien entra, se crea su usuario de Django a partir del `uid` del token.

- **Sin encabezado `Authorization`:** la petición es anónima y solo puede leer.
- **Encabezado presente pero token inválido, alterado o vencido:** `401`, incluso en lecturas públicas.

| | Leer | Crear | Editar / borrar | Acción POST |
|---|---|---|---|---|
| Sin sesión | 200 | 401 | 401 | 401 |
| Con sesión, registro ajeno | 200 | 201 | 403 | 403 |
| Con sesión, registro propio | 200 | 201 | 200 / 204 | 200 |

**`creado_por`.**
- Los tres modelos lo incluyen (`ForeignKey` a `AUTH_USER_MODEL`, `null=True`, `blank=True`, `on_delete=PROTECT`).
- Es **de solo lectura**: lo asigna el servidor con el usuario del token y se ignora si el cliente lo envía.
- Devuelve el `id` numérico del usuario de Django (o `null`). `EventoSerializer` agrega `creado_por_nombre` (nombre completo, `username` si no tiene, o `null`).
- Ese `id` coincide con el que devuelve `GET /api/yo/`, y el frontend lo compara para saber qué registros son del usuario.

**Quién puede modificar.**
- Solo quien creó un registro puede editarlo, borrarlo o ejecutarle una acción POST (`marcar-asistencia` exige ser el creador **de la inscripción**).
- `GET /api/eventos/{id}/inscritos/` es público.
- **Datos de ejemplo:** los cargados con `cargar_datos.py` antes de existir la autenticación tienen `creado_por = null`; nadie puede editarlos o borrarlos por la API (solo desde `/admin/`).
- El borrado protegido (`409`) vive en `backend/eventos/mixins.py` (`BorradoProtegidoMixin`) y se mantiene para el dueño del registro.

---

## Endpoints

### 1. Eventos — `/api/eventos/` y `/api/eventos/{id}/`

Métodos: `GET`, `POST`, `PUT`, `PATCH`, `DELETE`.

| Campo | Tipo | Requerido | Solo lectura | Notas |
|---|---|---|---|---|
| `id` | integer | — | Sí | Identificador único |
| `nombre` | string (max 150) | Sí | No | Nombre del evento o taller |
| `descripcion` | string | No | No | Opcional (`""` por defecto) |
| `fecha` | datetime (ISO 8601) | Sí | No | Fecha y hora del evento |
| `lugar` | string (max 150) | Sí | No | Lugar o aula |
| `cupo` | integer (>= 1) | Sí | No | Capacidad máxima |
| `cupos_disponibles` | integer | — | Sí | Calculado (`cupo - inscritos`, mínimo `0`) |
| `creado_por` | integer \| null | — | Sí | `id` del usuario creador |
| `creado_por_nombre` | string \| null | — | Sí | Nombre completo o `username` |

**Filtros, búsqueda y orden:**
- Filtros exactos (`lugar` insensible a mayúsculas):
  - `?lugar=Auditorio%20UFPS`
  - `?fecha__date__gte=2026-12-01`
  - `?fecha__date__lte=2026-12-31`
- Búsqueda (`?search=`): busca en `nombre` y `descripcion`.
- Ordenación (`?ordering=`): `fecha`, `-fecha`, `cupo`, `-cupo`. **Orden por defecto:** `fecha`.

**Validación (400):**
- `cupo < 1`: `{"cupo": ["El cupo del evento debe ser al menos 1."]}`

**Borrado protegido (409):**
- `DELETE /api/eventos/{id}/` cuando tiene inscripciones asociadas:
  `{"detail": "No se puede borrar este evento porque tiene inscripciones asociadas."}`

---

### 2. Asistentes — `/api/asistentes/` y `/api/asistentes/{id}/`

Métodos: `GET`, `POST`, `PUT`, `PATCH`, `DELETE`.

| Campo | Tipo | Requerido | Solo lectura | Notas |
|---|---|---|---|---|
| `id` | integer | — | Sí | Identificador único |
| `nombre` | string (max 150) | Sí | No | Nombre completo |
| `correo` | email | Sí | No | Único en el sistema |
| `programa` | string (max 120) | Sí | No | Programa académico |
| `creado_por` | integer \| null | — | Sí | `id` del usuario creador |

**Búsqueda y orden:**
- Búsqueda (`?search=`): busca en `nombre`, `correo` y `programa`.
- Orden por defecto: `nombre`.

**Validación (400):**
- Correo duplicado: `{"correo": ["Ya existe un asistente registrado con este correo."]}`

**Borrado protegido (409):**
- `DELETE /api/asistentes/{id}/` cuando tiene inscripciones asociadas:
  `{"detail": "No se puede borrar este asistente porque tiene inscripciones asociadas."}`

---

### 3. Inscripciones — `/api/inscripciones/` y `/api/inscripciones/{id}/`

Métodos: `GET`, `POST`, `PUT`, `PATCH`, `DELETE`.

| Campo | Tipo | Requerido | Solo lectura | Notas |
|---|---|---|---|---|
| `id` | integer | — | Sí | Identificador único |
| `evento` | integer (FK) | Sí | No | ID de `Evento` |
| `evento_nombre` | string | — | Sí | Tomado de `evento.nombre` |
| `asistente` | integer (FK) | Sí | No | ID de `Asistente` |
| `asistente_nombre` | string | — | Sí | Tomado de `asistente.nombre` |
| `fecha_inscripcion` | datetime (ISO 8601) | — | Sí | Asignada automáticamente al crear |
| `asistio` | boolean | — | Sí | `false` al crear; solo cambia con `marcar-asistencia` |
| `creado_por` | integer \| null | — | Sí | `id` del usuario creador |

**Filtros:**
- `?evento=<id>`
- `?asistente=<id>`
- `?asistio=true` o `?asistio=false`

**Validaciones (400):**
- Evento cuya fecha ya pasó (solo al crear):
  `{"evento": ["No se puede inscribir a alguien en un evento que ya pasó."]}`
- Asistente ya inscrito en el mismo evento:
  `{"asistente": ["Este asistente ya está inscrito en el evento."]}`
- Evento sin cupos disponibles (solo al crear):
  `{"evento": ["El evento ya alcanzó su cupo máximo."]}`

---

### 4. Usuario autenticado — `GET /api/yo/`

Requiere encabezado `Authorization: Bearer <idToken>` (sin token o con token inválido responde `401`). Devuelve el perfil básico del usuario de Django asociado al token:

```json
{
  "id": 3,
  "nombre": "Camila Andrea Torres",
  "correo": "camila.torres@ufps.edu.co"
}
```

- El campo `id` coincide con el valor de `creado_por` en eventos, asistentes e inscripciones para que el frontend identifique los registros propios.

---

## Acciones personalizadas

### `GET /api/eventos/{id}/inscritos/`

Devuelve un arreglo JSON **sin paginar** ordenado por `fecha_inscripcion` ascendente con los datos de cada asistente inscrito, el ID de su inscripción (`inscripcion_id`), si asistió (`asistio`), la fecha de inscripción (`fecha_inscripcion`) y quién creó la inscripción (`creado_por`, entero o `null`):

```json
[
  {
    "id": 1,
    "nombre": "Camila Andrea Torres",
    "correo": "camila.torres@ufps.edu.co",
    "programa": "Ingeniería de Sistemas",
    "inscripcion_id": 10,
    "asistio": false,
    "fecha_inscripcion": "2026-12-02T21:40:00-05:00",
    "creado_por": 3
  }
]
```

- `creado_por` es el `id` del usuario de Django; compáralo con el `id` de `GET /api/yo/` para decidir si ofrecer Marcar asistencia.
- Si el evento no existe: `404 Not Found`.

### `POST /api/inscripciones/{id}/marcar-asistencia/`

Requiere sesión y ser el creador de la inscripción. No requiere cuerpo JSON. Marca `asistio = true` en la inscripción y devuelve el objeto completo de `Inscripcion` con código `200 OK`:

```json
{
  "id": 10,
  "evento": 1,
  "evento_nombre": "Taller de APIs REST con Django",
  "asistente": 1,
  "asistente_nombre": "Camila Andrea Torres",
  "fecha_inscripcion": "2026-12-02T21:40:00-05:00",
  "asistio": true,
  "creado_por": 3
}
```

- Si la asistencia ya estaba marcada (`asistio == true`): responde `400 Bad Request` con:
  `{"detail": "La asistencia ya estaba marcada."}`
- Sin sesión: `401`. Con sesión pero sin ser el creador de la inscripción: `403`.

---

## Formato de errores de la API

- **Validación de campos / reglas de negocio (`400 Bad Request`):**
  Objeto con el nombre del campo y una lista de mensajes en español:
  ```json
  {
    "evento": ["El evento ya alcanzó su cupo máximo."]
  }
  ```
- **Error de acción (`400 Bad Request` en `marcar-asistencia`):**
  ```json
  {
    "detail": "La asistencia ya estaba marcada."
  }
  ```
- **No autenticado (`401 Unauthorized`):** sin token en una operación que lo exige, o token inválido, alterado o vencido:
  ```json
  {
    "detail": "Las credenciales de autenticación no se proveyeron."
  }
  ```
- **Sin permiso (`403 Forbidden`):** sesión válida, pero el registro es de otra persona:
  ```json
  {
    "detail": "No tienes permiso para modificar o eliminar un registro de otro usuario."
  }
  ```
- **Borrado protegido (`409 Conflict` cuando existe `ProtectedError`):**
  ```json
  {
    "detail": "No se puede borrar este evento porque tiene inscripciones asociadas."
  }
  ```
