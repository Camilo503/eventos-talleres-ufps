import { peticionApi } from "./cliente";

/**
 * Solución B (aislada): como GET /api/eventos/{id}/inscritos/ aún no incluye
 * creado_por, consultamos todas las páginas de GET /api/inscripciones/?evento={id}
 * para mapear { [inscripcion_id]: creado_por }.
 *
 * Cuando el Estudiante 1 agregue creado_por al serializador de inscritos (Solución A),
 * bastará con leer fila.creado_por directamente y eliminar esta consulta extra.
 */
export async function obtenerCreadoresDeInscripciones(eventoId, { signal } = {}) {
  const mapa = new Map();
  let pagina = 1;
  let tieneSiguiente = true;

  while (tieneSiguiente) {
    const datos = await peticionApi(
      `/inscripciones/?evento=${encodeURIComponent(eventoId)}&page=${pagina}`,
      { signal }
    );

    const resultados = Array.isArray(datos?.results) ? datos.results : [];
    for (const inscripcion of resultados) {
      mapa.set(inscripcion.id, inscripcion.creado_por ?? null);
    }

    tieneSiguiente = Boolean(datos?.next);
    pagina += 1;
  }

  return mapa;
}

/**
 * Marca la asistencia de una inscripción (POST sin cuerpo).
 * Solo permitido para quien creó la inscripción.
 */
export function marcarAsistencia(inscripcionId, { obtenerToken }) {
  return peticionApi(`/inscripciones/${inscripcionId}/marcar-asistencia/`, {
    metodo: "POST",
    obtenerToken,
  });
}
