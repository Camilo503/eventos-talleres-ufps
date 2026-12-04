import SinPermiso from "./SinPermiso";

/**
 * Muestra un error de red o de la API con opción para reintentar.
 * Si el estado es 403, delega en SinPermiso.
 */
export default function ErrorRed({
  error,
  alReintentar,
  titulo = "No se pudo cargar la información",
}) {
  if (error?.estado === 403) {
    return <SinPermiso mensaje={error.detalle} />;
  }

  const mensaje =
    error?.detalle ||
    "Ocurrió un problema al conectar con el servidor. Intenta de nuevo.";

  return (
    <div className="estado-caja estado-error" role="alert">
      <p className="estado-titulo">{titulo}</p>
      <p className="texto-secundario estado-nota">{mensaje}</p>
      {alReintentar && (
        <button
          type="button"
          className="boton-primario"
          onClick={alReintentar}
        >
          Reintentar
        </button>
      )}
    </div>
  );
}
