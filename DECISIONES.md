# Decisiones del proyecto — Eventos y Talleres UFPS

## 1. Decisiones de seguridad en la autenticación

- **Delegación de contraseñas a Firebase:** El inicio de sesión se gestiona únicamente mediante Firebase con Google. La API no almacena contraseñas ni expone endpoints de login; solo valida el token recibido en la cabecera `Authorization: Bearer <token>`.
- **Verificación criptográfica del JWT en el backend:** El servidor verifica cada token contra las llaves públicas de Google comprobando la firma, la expiración (`exp`), la audiencia (`aud`), el emisor (`iss` con el ID de nuestro proyecto) y que `sub` no esté vacío. Nunca se decodifica el token sin validarlo.
- **Separación estricta entre `401` y `403`:** Se devuelve `401 Unauthorized` cuando falta el token, está vencido o fue alterado (configurando `authenticate_header = "Bearer"`), incluso en rutas de lectura pública si se envía un header inválido. El código `403 Forbidden` se reserva para usuarios autenticados que intentan modificar recursos ajenos.
- **Identificación por `uid` y cuentas sin privilegios:** Los usuarios se vinculan en Django usando su `uid` único de Firebase (y no su correo) para evitar suplantaciones de identidad. Se crean con contraseña inutilizable, sin permisos de `is_staff` ni `is_superuser`, exigiendo `email_verified = True` y manejando condiciones de carrera en peticiones simultáneas.
- **Propiedad y permisos en la API:** El campo `creado_por` es de solo lectura y el servidor lo asigna directamente desde `request.user`. La lectura de eventos es pública, pero crear requiere sesión, y editar, borrar o marcar asistencia solo se permite al creador del registro. Los datos semilla con `creado_por = null` solo pueden editarse desde el panel de administración.
- **Protección en producción y logs:** Los tokens nunca se imprimen en logs ni en respuestas de error. En producción (`Render`), `DEBUG` está desactivado y se fuerzan HTTPS y cookies con atributo `Secure`.

## 2. Qué es secreto y dónde está guardado

| Valor | ¿Secreto? | Dónde vive |
| :--- | :---: | :--- |
| `SECRET_KEY` de Django | Sí | Variable de entorno en Render; `.env` local (ignorado por Git) |
| `DATABASE_URL` | Sí | Variable de entorno en Render (PostgreSQL); `.env` local |
| `DJANGO_SUPERUSER_PASSWORD` | Sí | Panel de Render (`sync: false`) |
| Tokens de sesión (JWT) | Sí | Nunca se suben al repositorio; en Bruno se manejan como variable secreta |
| `FIREBASE_PROJECT_ID` | No | Variable de entorno en Render |
| `firebaseConfig` (`VITE_FIREBASE_*`) | No | Variables de entorno en Vercel y `.env` local del frontend |
| `VITE_API_URL` y `CORS_ALLOWED_ORIGINS` | No | Variables de entorno en Vercel y Render |

En el repositorio solo existen plantillas `.env.example` sin valores reales. Antes de la entrega se auditó el historial completo con `git log --all -p` buscando `AIza`, `eyJ` y `PRIVATE KEY`. Las únicas coincidencias fueron el texto de `AGENTS.md` que menciona ese mismo comando; no hay llaves ni tokens. Las capturas de `evidencias/` muestran `{{token}}`, no el token.

## 3. Qué tuve que corregir de lo que generó el agente

- **Configuración de CORS y dominios autorizados en despliegue:** Al desplegar el frontend en Vercel (`vercel.json`) y el backend en Render, las peticiones fallaban por bloqueo de CORS y por dominio no autorizado en Firebase Authentication. Tuve que agregar manualmente la URL de producción de Vercel tanto en `CORS_ALLOWED_ORIGINS` de Render como en los dominios autorizados de la consola de Firebase.
- **Validación de permisos en pruebas con Bruno (`editar ajeno` y `sin token`):** El agente asumió que ocultar los botones de edición en React (`DetalleEventoPage.jsx`) era suficiente. Al probar los endpoints directamente desde las colecciones de Bruno (`crear sin token.yml` y `editar ajeno.yml`), noté que faltaba reforzar la validación a nivel de objeto en la vista para garantizar los códigos `401` y `403` esperados.
- **Limpieza de cambios innecesarios tras revisar `git diff`:** En una de las iteraciones, el agente modificó archivos de configuración base y estilos globales (`styles.css`) que no hacían parte de la tarea solicitada; revertí esos bloques manualmente antes de hacer commit para mantener el historial limpio.

## 4. Nota sobre `verificar.py`

El verificador envía un POST vacío **sin token** y espera un 400. Como crear exige sesión, la API responde 401 antes de validar, así que ese punto sale en rojo por diseño de la Parte 2. Se comprobó localmente que, con sesión, los tres recursos responden 400 con errores por campo (`{"campo": ["mensaje"]}`). No se abrió el POST para que el verificador pasara.
