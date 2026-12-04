/**
 * Estado vacío reutilizable cuando una consulta no devuelve registros.
 */
export default function SinResultados({
  titulo = "No se encontraron resultados",
  mensaje = "Prueba cambiando los filtros o la búsqueda.",
  accion,
}) {
  return (
    <div className="estado-caja">
      <p className="estado-titulo">{titulo}</p>
      <p className="texto-secundario estado-nota">{mensaje}</p>
      {accion}
    </div>
  );
}
