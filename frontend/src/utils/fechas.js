// Utilidades de fecha y hora en zona horaria de Bogotá (America/Bogota, UTC-05:00).

const formateadorFechaHora = new Intl.DateTimeFormat("es-CO", {
  dateStyle: "medium",
  timeStyle: "short",
  timeZone: "America/Bogota",
});

const formateadorInputLocal = new Intl.DateTimeFormat("sv-SE", {
  timeZone: "America/Bogota",
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
  hour: "2-digit",
  minute: "2-digit",
  hour12: false,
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

/**
 * Convierte una fecha ISO 8601 al formato YYYY-MM-DDTHH:mm en hora de Bogotá
 * para precargar un <input type="datetime-local" />.
 */
export function isoAInputLocalBogota(fechaIso) {
  if (!fechaIso) return "";
  const fecha = new Date(fechaIso);
  if (Number.isNaN(fecha.getTime())) return "";
  // sv-SE devuelve "YYYY-MM-DD HH:mm"
  return formateadorInputLocal.format(fecha).replace(" ", "T");
}

/**
 * Convierte el valor de un <input type="datetime-local" /> (YYYY-MM-DDTHH:mm)
 * a ISO 8601 con desplazamiento fijo de Bogotá (-05:00).
 */
export function inputLocalBogotaAIso(valorLocal) {
  if (!valorLocal) return "";
  const limpio = valorLocal.trim();
  if (!limpio) return "";
  // Si solo trae horas y minutos (16 caracteres), agregamos segundos.
  const conSegundos = limpio.length === 16 ? `${limpio}:00` : limpio;
  return `${conSegundos}-05:00`;
}
