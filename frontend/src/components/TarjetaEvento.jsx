import { Link } from "react-router-dom";
import { formatearFechaBogota } from "../utils/fechas";

/**
 * Tarjeta responsiva para mostrar un evento en la lista pública.
 */
export default function TarjetaEvento({ evento }) {
  const sinCupos = evento.cupos_disponibles === 0;
  const creador = evento.creado_por_nombre || "Sin creador (dato de ejemplo)";

  return (
    <article className="evento-tarjeta">
      <div className="evento-encabezado">
        <h2 className="evento-titulo">
          <Link to={`/eventos/${evento.id}`}>{evento.nombre}</Link>
        </h2>
        <span
          className={sinCupos ? "insignia insignia-agotado" : "insignia insignia-cupo"}
        >
          {sinCupos
            ? "Sin cupos"
            : `${evento.cupos_disponibles} de ${evento.cupo} cupos`}
        </span>
      </div>

      {evento.descripcion && (
        <p className="evento-descripcion">{evento.descripcion}</p>
      )}

      <dl className="evento-meta">
        <div>
          <dt>Fecha</dt>
          <dd>{formatearFechaBogota(evento.fecha)}</dd>
        </div>
        <div>
          <dt>Lugar</dt>
          <dd>{evento.lugar}</dd>
        </div>
        <div>
          <dt>Creado por</dt>
          <dd>{creador}</dd>
        </div>
      </dl>

      <div className="evento-acciones">
        <Link to={`/eventos/${evento.id}`} className="boton-primario">
          Ver detalle
        </Link>
      </div>
    </article>
  );
}
