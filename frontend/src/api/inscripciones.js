import { peticionApi } from "./cliente";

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
