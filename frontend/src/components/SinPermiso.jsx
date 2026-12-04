import { Link } from "react-router-dom";

/**
 * Aviso claro para respuestas 403 (el usuario tiene sesión pero no es dueño del registro).
 */
export default function SinPermiso({
  mensaje = "Este registro no es tuyo.",
  mostrarVolver = true,
}) {
  return (
    <div className="estado-caja estado-aviso" role="alert">
      <p className="estado-titulo">Sin permiso (403)</p>
      <p className="texto-secundario estado-nota">{mensaje}</p>
      {mostrarVolver && (
        <Link to="/" className="boton-secundario">
          Volver al inicio
        </Link>
      )}
    </div>
  );
}
