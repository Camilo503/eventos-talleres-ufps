import { useEffect, useState } from "react";
import { Link, useLocation, useParams } from "react-router-dom";
import {
  marcarAsistencia,
  obtenerCreadoresDeInscripciones,
} from "../api/inscripciones";
import Cargando from "../components/Cargando";
import ErrorRed from "../components/ErrorRed";
import SinResultados from "../components/SinResultados";
import { useAuth } from "../context/AuthContext";
import { useApi } from "../hooks/useApi";
import { formatearFechaBogota } from "../utils/fechas";

export default function InscritosEventoPage() {
  const { id } = useParams();
  const location = useLocation();
  const { usuario, yo, obtenerToken } = useAuth();

  const {
    datos: evento,
    cargando: cargandoEvento,
    error: errorEvento,
    recargar: recargarEvento,
  } = useApi(`/eventos/${id}/`);

  const {
    datos: inscritosApi,
    cargando: cargandoInscritos,
    error: errorInscritos,
    recargar: recargarInscritos,
  } = useApi(`/eventos/${id}/inscritos/`);

  const [inscritos, setInscritos] = useState([]);
  const [mapaCreadores, setMapaCreadores] = useState(new Map());
  const [cargandoCreadores, setCargandoCreadores] = useState(false);
  const [enviandoIds, setEnviandoIds] = useState({});
  const [aviso, setAviso] = useState(null);

  useEffect(() => {
    if (Array.isArray(inscritosApi)) {
      setInscritos(inscritosApi);
    }
  }, [inscritosApi]);

  // Carga el mapa de creado_por (Solución B) solo si el usuario tiene sesión
  // y la respuesta de inscritos todavía no incluye creado_por.
  useEffect(() => {
    if (!usuario || !Array.isArray(inscritosApi) || inscritosApi.length === 0) {
      setMapaCreadores(new Map());
      setCargandoCreadores(false);
      return undefined;
    }

    const yaTraeCreador = Object.prototype.hasOwnProperty.call(
      inscritosApi[0],
      "creado_por"
    );
    if (yaTraeCreador) {
      setCargandoCreadores(false);
      return undefined;
    }

    const controlador = new AbortController();
    let cancelado = false;
    setCargandoCreadores(true);

    obtenerCreadoresDeInscripciones(id, { signal: controlador.signal })
      .then((mapa) => {
        if (!cancelado) {
          setMapaCreadores(mapa);
          setCargandoCreadores(false);
        }
      })
      .catch((err) => {
        if (!cancelado && err?.name !== "AbortError") {
          setMapaCreadores(new Map());
          setCargandoCreadores(false);
        }
      });

    return () => {
      cancelado = true;
      controlador.abort();
    };
  }, [id, usuario, inscritosApi]);

  function obtenerCreador(fila) {
    if (Object.prototype.hasOwnProperty.call(fila, "creado_por")) {
      return fila.creado_por;
    }
    return mapaCreadores.get(fila.inscripcion_id) ?? null;
  }

  async function manejarMarcarAsistencia(fila) {
    const inscripcionId = fila.inscripcion_id;
    if (enviandoIds[inscripcionId]) return;

    setEnviandoIds((prev) => ({ ...prev, [inscripcionId]: true }));
    setAviso(null);

    try {
      await marcarAsistencia(inscripcionId, { obtenerToken });
      // Actualiza únicamente la fila modificada.
      setInscritos((prev) =>
        prev.map((item) =>
          item.inscripcion_id === inscripcionId
            ? { ...item, asistio: true }
            : item
        )
      );
      setAviso({
        tipo: "exito",
        mensaje: `Asistencia marcada para ${fila.nombre}.`,
      });
    } catch (err) {
      if (err?.estado === 400) {
        setAviso({
          tipo: "error",
          mensaje: err.detalle || "La asistencia ya estaba marcada.",
        });
        setInscritos((prev) =>
          prev.map((item) =>
            item.inscripcion_id === inscripcionId
              ? { ...item, asistio: true }
              : item
          )
        );
      } else if (err?.estado === 401) {
        setAviso({
          tipo: "error",
          mensaje:
            err.detalle ||
            "Tu sesión expiró. Inicia sesión nuevamente para marcar asistencia.",
        });
      } else if (err?.estado === 403) {
        setAviso({
          tipo: "error",
          mensaje: err.detalle || "Esta inscripción no es tuya.",
        });
      } else {
        setAviso({
          tipo: "error",
          mensaje:
            err?.detalle || "No se pudo marcar la asistencia. Intenta de nuevo.",
        });
      }
    } finally {
      setEnviandoIds((prev) => {
        const copia = { ...prev };
        delete copia[inscripcionId];
        return copia;
      });
    }
  }

  const cargando = cargandoEvento || cargandoInscritos;
  const error = errorInscritos || errorEvento;

  if (cargando) {
    return <Cargando mensaje="Cargando lista de inscritos..." />;
  }

  if (error?.estado === 404) {
    return (
      <section className="estado-caja">
        <p className="estado-titulo">Evento no encontrado (404)</p>
        <p className="texto-secundario estado-nota">
          El evento #{id} no existe o fue eliminado.
        </p>
        <Link to="/" className="boton-primario">
          Volver a eventos
        </Link>
      </section>
    );
  }

  if (error) {
    return (
      <ErrorRed
        error={error}
        alReintentar={() => {
          recargarEvento();
          recargarInscritos();
        }}
      />
    );
  }

  return (
    <div className="pagina-bloque">
      <div className="miga-volver">
        <Link to={`/eventos/${id}`}>← Volver al detalle del evento</Link>
      </div>

      <section className="tarjeta">
        <header className="detalle-encabezado">
          <div>
            <h1>Inscritos</h1>
            <p className="texto-secundario">
              {evento ? evento.nombre : `Evento #${id}`} ·{" "}
              <strong>{inscritos.length}</strong>{" "}
              {inscritos.length === 1 ? "inscrito" : "inscritos"}
            </p>
          </div>
          <Link to={`/eventos/${id}`} className="boton-secundario">
            Ver detalle del evento
          </Link>
        </header>

        {aviso && (
          <div
            className={
              aviso.tipo === "exito"
                ? "aviso-inline aviso-exito"
                : "aviso-inline aviso-error"
            }
            role={aviso.tipo === "exito" ? "status" : "alert"}
          >
            <p>{aviso.mensaje}</p>
            <button
              type="button"
              className="boton-cerrar-aviso"
              onClick={() => setAviso(null)}
              aria-label="Cerrar aviso"
            >
              ×
            </button>
          </div>
        )}

        {inscritos.length === 0 ? (
          <div style={{ marginTop: "1rem" }}>
            <SinResultados
              titulo="Aún no hay inscritos"
              mensaje="Todavía no se han registrado asistentes para este evento."
            />
          </div>
        ) : (
          <div className="tabla-contenedor">
            <table className="tabla">
              <thead>
                <tr>
                  <th>Nombre</th>
                  <th>Correo</th>
                  <th>Programa</th>
                  <th>Fecha de inscripción</th>
                  <th>Asistencia</th>
                  <th>Acción</th>
                </tr>
              </thead>
              <tbody>
                {inscritos.map((fila) => {
                  const creadorId = obtenerCreador(fila);
                  const esPropia = Boolean(yo && creadorId === yo.id);
                  const estaEnviando = Boolean(enviandoIds[fila.inscripcion_id]);

                  return (
                    <tr key={fila.inscripcion_id}>
                      <td className="celda-fuerte">{fila.nombre}</td>
                      <td>{fila.correo}</td>
                      <td>{fila.programa}</td>
                      <td>{formatearFechaBogota(fila.fecha_inscripcion)}</td>
                      <td>
                        <span
                          className={
                            fila.asistio
                              ? "insignia insignia-cupo"
                              : "insignia insignia-pendiente"
                          }
                        >
                          {fila.asistio ? "Asistió" : "Pendiente"}
                        </span>
                      </td>
                      <td>
                        {fila.asistio ? (
                          <span className="etiqueta-sutil">Confirmada</span>
                        ) : !usuario ? (
                          <Link
                            to="/login"
                            state={{ desde: location }}
                            className="enlace-sutil"
                          >
                            Entra para marcar asistencia
                          </Link>
                        ) : cargandoCreadores ? (
                          <span className="etiqueta-sutil">Verificando…</span>
                        ) : esPropia ? (
                          <button
                            type="button"
                            className="boton-primario boton-chico"
                            onClick={() => manejarMarcarAsistencia(fila)}
                            disabled={estaEnviando}
                          >
                            {estaEnviando ? "Marcando…" : "Marcar asistencia"}
                          </button>
                        ) : creadorId === null ? (
                          <span className="etiqueta-sutil">Dato de ejemplo</span>
                        ) : (
                          <span className="etiqueta-sutil">
                            Creada por otra persona
                          </span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
