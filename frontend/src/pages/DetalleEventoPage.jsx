import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { peticionApi } from "../api/cliente";
import Cargando from "../components/Cargando";
import ErrorRed from "../components/ErrorRed";
import { useAuth } from "../context/AuthContext";
import { useApi } from "../hooks/useApi";
import { formatearFechaBogota } from "../utils/fechas";

export default function DetalleEventoPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { yo, obtenerToken } = useAuth();
  const { datos: evento, cargando, error, recargar } = useApi(`/eventos/${id}/`);

  const [borrando, setBorrando] = useState(false);
  const [errorAccion, setErrorAccion] = useState("");

  async function manejarBorrar() {
    if (!evento || borrando) return;

    const confirmado = window.confirm(
      `¿Seguro que deseas borrar el evento "${evento.nombre}"? Esta acción no se puede deshacer.`
    );
    if (!confirmado) return;

    setBorrando(true);
    setErrorAccion("");

    try {
      await peticionApi(`/eventos/${evento.id}/`, {
        metodo: "DELETE",
        obtenerToken,
      });

      navigate("/", {
        replace: true,
        state: {
          aviso: {
            tipo: "exito",
            mensaje: `Evento "${evento.nombre}" eliminado correctamente.`,
          },
        },
      });
    } catch (err) {
      if (err?.estado === 409) {
        setErrorAccion(
          err.detalle ||
            "No se puede borrar este evento porque tiene inscripciones asociadas."
        );
      } else if (err?.estado === 403) {
        setErrorAccion(
          err.detalle || "Este registro no es tuyo. No puedes borrarlo."
        );
      } else if (err?.estado === 401) {
        setErrorAccion(
          err.detalle || "Tu sesión expiró. Inicia sesión nuevamente para borrar."
        );
      } else {
        setErrorAccion(
          err?.detalle || "No se pudo borrar el evento. Intenta de nuevo."
        );
      }
    } finally {
      setBorrando(false);
    }
  }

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
  const esPropio = Boolean(
    yo && evento.creado_por !== null && evento.creado_por === yo.id
  );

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

        {errorAccion && (
          <div className="aviso-inline aviso-error" role="alert">
            <p>{errorAccion}</p>
            <button
              type="button"
              className="boton-cerrar-aviso"
              onClick={() => setErrorAccion("")}
              aria-label="Cerrar error"
            >
              ×
            </button>
          </div>
        )}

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

          {esPropio ? (
            <>
              <Link
                to={`/eventos/${evento.id}/editar`}
                className="boton-secundario"
              >
                Editar
              </Link>
              <button
                type="button"
                className="boton-peligro"
                onClick={manejarBorrar}
                disabled={borrando}
              >
                {borrando ? "Borrando…" : "Borrar"}
              </button>
            </>
          ) : (
            <span className="etiqueta-sutil etiqueta-dueno">
              {evento.creado_por === null
                ? "Dato de ejemplo"
                : "Creado por otra persona"}
            </span>
          )}
        </div>
      </article>
    </div>
  );
}
