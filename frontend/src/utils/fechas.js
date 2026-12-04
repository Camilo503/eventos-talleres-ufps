// Utilidades de fecha y hora en zona horaria de Bogotá (America/Bogota).

const formateadorFechaHora = new Intl.DateTimeFormat("es-CO", {
  dateStyle: "medium",
  timeStyle: "short",
  timeZone: "America/Bogota",
});

/**
 * Convierte una fecha ISO 8601 a texto legible en hora de Bogotá.
 */
export function formatearFechaBogota(fechaIso) {
  if (!fechaIso) return "Fecha no disponible";
  const fecha = new Date(fechaIso);
  if (Number.isNaN(fecha.getTime())) return fechaIso;
  return formateadorFechaHora.format(fecha);
}
