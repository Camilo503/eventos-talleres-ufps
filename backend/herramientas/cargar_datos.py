#!/usr/bin/env python3
"""
Carga datos de ejemplo en la API de Eventos y Talleres UFPS vía HTTP.

Uso:
    BASE_URL=http://127.0.0.1:8000 python backend/herramientas/cargar_datos.py
    BASE_URL=https://tu-api.onrender.com TOKEN=... python backend/herramientas/cargar_datos.py

Solo usa la biblioteca estándar de Python.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

ZONA_BOGOTA = timezone(timedelta(hours=-5))


def normalizar_base_url(url: str) -> str:
    base = url.strip().rstrip("/")
    if base.endswith("/api"):
        base = base[:-4]
    return base


def hacer_peticion(
    url: str,
    metodo: str = "GET",
    cuerpo: dict | None = None,
    token: str = "",
    timeout: int = 60,
) -> tuple[int, dict | list | str | None]:
    datos = json.dumps(cuerpo).encode("utf-8") if cuerpo is not None else None
    req = urllib.request.Request(url, data=datos, method=metodo)
    req.add_header("Accept", "application/json")
    req.add_header("User-Agent", "cargar-datos-ufps")
    if datos is not None:
        req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            texto = resp.read().decode("utf-8", "replace")
            return resp.status, json.loads(texto) if texto else None
    except urllib.error.HTTPError as exc:
        texto = exc.read().decode("utf-8", "replace")
        try:
            return exc.code, json.loads(texto) if texto else None
        except ValueError:
            return exc.code, texto


def despertar_servidor(base_url: str, token: str) -> None:
    """Espera a que el servicio responda (útil cuando Render despierta del reposo)."""
    for intento in range(1, 5):
        try:
            codigo, _ = hacer_peticion(f"{base_url}/api/", token=token, timeout=60)
            if codigo in (200, 401, 403):
                return
            print(f"Intento {intento}: {base_url}/api/ respondió HTTP {codigo}. Esperando...")
        except Exception as exc:
            print(f"Intento {intento}: esperando respuesta de {base_url} ({exc})...")
        time.sleep(5)
    raise RuntimeError(f"No fue posible conectar con {base_url}/api/")


def listar_todos(url_inicial: str, token: str) -> list[dict]:
    """Recorre todas las páginas de un recurso paginado."""
    elementos: list[dict] = []
    siguiente: str | None = url_inicial
    while siguiente:
        codigo, payload = hacer_peticion(siguiente, token=token)
        if codigo != 200:
            raise RuntimeError(f"Error al consultar {siguiente}: HTTP {codigo} -> {payload}")
        if isinstance(payload, dict) and "results" in payload:
            elementos.extend(payload["results"])
            siguiente = payload.get("next")
        elif isinstance(payload, list):
            elementos.extend(payload)
            siguiente = None
        else:
            siguiente = None
    return elementos


def construir_datos_ejemplo() -> tuple[list[dict], list[dict], list[tuple[str, str]]]:
    ahora = datetime.now(ZONA_BOGOTA).replace(minute=0, second=0, microsecond=0)

    asistentes = [
        {
            "nombre": "Camila Andrea Torres",
            "correo": "camila.torres@ufps.edu.co",
            "programa": "Ingeniería de Sistemas",
        },
        {
            "nombre": "Mateo Alejandro Rojas",
            "correo": "mateo.rojas@ufps.edu.co",
            "programa": "Ingeniería de Sistemas",
        },
        {
            "nombre": "Valentina Suárez Pérez",
            "correo": "valentina.suarez@ufps.edu.co",
            "programa": "Ingeniería Electrónica",
        },
        {
            "nombre": "Julián David Mendoza",
            "correo": "julian.mendoza@ufps.edu.co",
            "programa": "Ingeniería Industrial",
        },
        {
            "nombre": "Sofía Carolina Vargas",
            "correo": "sofia.vargas@ufps.edu.co",
            "programa": "Ingeniería Civil",
        },
    ]

    eventos = [
        {
            "nombre": "Taller de APIs REST con Django",
            "descripcion": "Diseño de modelos, serializadores y Swagger con DRF.",
            "fecha": (ahora + timedelta(days=3, hours=2)).isoformat(),
            "lugar": "Auditorio Eustorgio Colmenares",
            "cupo": 25,
        },
        {
            "nombre": "Introducción a React y Vite",
            "descripcion": "Componentes, estado y consumo de APIs REST.",
            "fecha": (ahora + timedelta(days=7, hours=4)).isoformat(),
            "lugar": "Laboratorio de Sistemas 201",
            "cupo": 20,
        },
        {
            "nombre": "Seguridad Web y Autenticación con Firebase",
            "descripcion": "Validación de tokens JWT y buenas prácticas OWASP.",
            "fecha": (ahora + timedelta(days=12, hours=3)).isoformat(),
            "lugar": "Sala de Conferencias Edificio Cread",
            "cupo": 30,
        },
        {
            "nombre": "Despliegue en la Nube con Render y Postgres",
            "descripcion": "Variables de entorno, migraciones y monitoreo en producción.",
            "fecha": (ahora + timedelta(days=18, hours=5)).isoformat(),
            "lugar": "Auditorio Eustorgio Colmenares",
            "cupo": 15,
        },
        {
            "nombre": "Control de Versiones Colaborativo con Git",
            "descripcion": "Flujo de ramas, pull requests y revisión de código.",
            "fecha": (ahora + timedelta(days=25, hours=1)).isoformat(),
            "lugar": "Laboratorio de Sistemas 104",
            "cupo": 18,
        },
    ]

    # Pares (nombre_evento, correo_asistente) respetando siempre los cupos
    inscripciones = [
        ("Taller de APIs REST con Django", "camila.torres@ufps.edu.co"),
        ("Taller de APIs REST con Django", "mateo.rojas@ufps.edu.co"),
        ("Introducción a React y Vite", "valentina.suarez@ufps.edu.co"),
        ("Seguridad Web y Autenticación con Firebase", "julian.mendoza@ufps.edu.co"),
        ("Despliegue en la Nube con Render y Postgres", "sofia.vargas@ufps.edu.co"),
        ("Control de Versiones Colaborativo con Git", "camila.torres@ufps.edu.co"),
    ]

    return asistentes, eventos, inscripciones


def main() -> int:
    base_url = normalizar_base_url(
        os.environ.get("BASE_URL", "http://127.0.0.1:8000")
    )
    token = os.environ.get("TOKEN", "").strip()

    print(f"Cargando datos de ejemplo en {base_url} ...")
    despertar_servidor(base_url, token)

    asistentes_data, eventos_data, inscripciones_data = construir_datos_ejemplo()

    # 1. Asistentes
    existentes_asistentes = {
        a["correo"].lower(): a["id"]
        for a in listar_todos(f"{base_url}/api/asistentes/", token)
    }
    asistentes_creados = 0
    asistentes_omitidos = 0
    for item in asistentes_data:
        correo = item["correo"].lower()
        if correo in existentes_asistentes:
            asistentes_omitidos += 1
            continue
        codigo, resp = hacer_peticion(
            f"{base_url}/api/asistentes/", "POST", item, token=token
        )
        if codigo == 201 and isinstance(resp, dict):
            existentes_asistentes[correo] = resp["id"]
            asistentes_creados += 1
        else:
            print(f"Aviso asistente ({item['correo']}): HTTP {codigo} -> {resp}")

    # 2. Eventos
    existentes_eventos = {
        e["nombre"]: e["id"]
        for e in listar_todos(f"{base_url}/api/eventos/", token)
    }
    eventos_creados = 0
    eventos_omitidos = 0
    for item in eventos_data:
        nombre = item["nombre"]
        if nombre in existentes_eventos:
            eventos_omitidos += 1
            continue
        codigo, resp = hacer_peticion(
            f"{base_url}/api/eventos/", "POST", item, token=token
        )
        if codigo == 201 and isinstance(resp, dict):
            existentes_eventos[nombre] = resp["id"]
            eventos_creados += 1
        else:
            print(f"Aviso evento ({nombre}): HTTP {codigo} -> {resp}")

    # 3. Inscripciones
    existentes_inscripciones = {
        (ins["evento"], ins["asistente"])
        for ins in listar_todos(f"{base_url}/api/inscripciones/", token)
    }
    inscripciones_creadas = 0
    inscripciones_omitidas = 0
    for nombre_evento, correo_asistente in inscripciones_data:
        evento_id = existentes_eventos.get(nombre_evento)
        asistente_id = existentes_asistentes.get(correo_asistente.lower())
        if not evento_id or not asistente_id:
            print(
                f"Aviso inscripción omitida: faltan IDs para ({nombre_evento}, {correo_asistente})"
            )
            continue
        clave = (evento_id, asistente_id)
        if clave in existentes_inscripciones:
            inscripciones_omitidas += 1
            continue
        codigo, resp = hacer_peticion(
            f"{base_url}/api/inscripciones/",
            "POST",
            {"evento": evento_id, "asistente": asistente_id},
            token=token,
        )
        if codigo == 201:
            existentes_inscripciones.add(clave)
            inscripciones_creadas += 1
        else:
            print(
                f"Aviso inscripción ({nombre_evento} / {correo_asistente}): HTTP {codigo} -> {resp}"
            )

    print("\nResumen de carga:")
    print(
        f"- Asistentes: {asistentes_creados} creados, {asistentes_omitidos} ya existían "
        f"(total: {len(existentes_asistentes)})"
    )
    print(
        f"- Eventos: {eventos_creados} creados, {eventos_omitidos} ya existían "
        f"(total: {len(existentes_eventos)})"
    )
    print(
        f"- Inscripciones: {inscripciones_creadas} creadas, {inscripciones_omitidas} ya existían "
        f"(total: {len(existentes_inscripciones)})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
