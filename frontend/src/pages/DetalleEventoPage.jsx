import { Link, useParams } from "react-router-dom";
import Cargando from "../components/Cargando";
import ErrorRed from "../components/ErrorRed";
import { useApi } from "../hooks/useApi";
import { formatearFechaBogota } from "../utils/fechas";

export default function DetalleEventoPage() {
  const { id } = useParams();
  const { datos: evento, cargando, error, recargar } = useApi(`/eventos/${id}/`);

  if (cargando) {
    return <Cargando mensaje="Cargando detalle del evento..." />;
  }

  if (error?.estado === 404) {
    return (
      <section className="estado-caja">
        <p className="estado-titulo">Evento no encontrado (404)</p>
        <p className="texto-secundario estado-nota">
          El evento #{id} no existe o fue eliminado.
        </p>
        <Link to="/" className="boton-primario">
          Volver a la lista de eventos
        </Link>
      </section>
    );
  }

  if (error) {
    return <ErrorRed error={error} alReintentar={recargar} />;
  }

  if (!evento) {
    return null;
  }

  const sinCupos = evento.cupos_disponibles === 0;
  const creador = evento.creado_por_nombre || "Sin creador (dato de ejemplo)";

  return (
    <div className="pagina-bloque">
      <div className="miga-volver">
        <Link to="/">← Volver a la lista de eventos</Link>
      </div>

      <article className="tarjeta detalle-tarjeta">
        <header className="detalle-encabezado">
          <div>
            <h1>{evento.nombre}</h1>
            <p className="texto-secundario">Evento #{evento.id}</p>
          </div>
          <span
            className={
              sinCupos ? "insignia insignia-agotado" : "insignia insignia-cupo"
            }
          >
            {sinCupos
              ? "Sin cupos disponibles"
              : `${evento.cupos_disponibles} de ${evento.cupo} cupos disponibles`}
          </span>
        </header>

        <section className="detalle-seccion">
          <h2>Descripción</h2>
          <p className="detalle-descripcion">
            {evento.descripcion ? evento.descripcion : "Sin descripción registrada."}
          </p>
        </section>

        <dl className="detalle-grid">
          <div className="detalle-dato">
            <dt>Fecha y hora (Bogotá)</dt>
            <dd>{formatearFechaBogota(evento.fecha)}</dd>
          </div>
          <div className="detalle-dato">
            <dt>Lugar</dt>
            <dd>{evento.lugar}</dd>
          </div>
          <div className="detalle-dato">
            <dt>Cupo total</dt>
            <dd>{evento.cupo}</dd>
          </div>
          <div className="detalle-dato">
            <dt>Cupos disponibles</dt>
            <dd>{evento.cupos_disponibles}</dd>
          </div>
          <div className="detalle-dato">
            <dt>Creado por</dt>
            <dd>{creador}</dd>
          </div>
        </dl>

        <div className="detalle-acciones">
          <Link to={`/eventos/${evento.id}/inscritos`} className="boton-primario">
            Ver inscritos
          </Link>
          <Link to="/" className="boton-secundario">
            Volver a eventos
          </Link>
        </div>
      </article>
    </div>
  );
}
