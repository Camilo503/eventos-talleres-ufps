import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { peticionApi } from "../api/cliente";
import Cargando from "../components/Cargando";
import ErrorRed from "../components/ErrorRed";
import { useAuth } from "../context/AuthContext";
import { useApi } from "../hooks/useApi";
import { inputLocalBogotaAIso, isoAInputLocalBogota } from "../utils/fechas";

const ESTADO_INICIAL = {
  nombre: "",
  descripcion: "",
  fecha: "",
  lugar: "",
  cupo: "30",
};

export default function FormularioEventoPage() {
  const { id } = useParams();
  const esEdicion = Boolean(id);
  const navigate = useNavigate();
  const { yo, obtenerToken } = useAuth();

  const {
    datos: eventoCargado,
    cargando: cargandoEvento,
    error: errorCarga,
    recargar,
  } = useApi(esEdicion ? `/eventos/${id}/` : null, { activo: esEdicion });

  const [valores, setValores] = useState(ESTADO_INICIAL);
  const [erroresCampo, setErroresCampo] = useState({});
  const [errorGeneral, setErrorGeneral] = useState("");
  const [guardando, setGuardando] = useState(false);

  // Precarga los datos del evento cuando estamos en modo edición.
  useEffect(() => {
    if (esEdicion && eventoCargado) {
      setValores({
        nombre: eventoCargado.nombre || "",
        descripcion: eventoCargado.descripcion || "",
        fecha: isoAInputLocalBogota(eventoCargado.fecha),
        lugar: eventoCargado.lugar || "",
        cupo:
          eventoCargado.cupo !== undefined && eventoCargado.cupo !== null
            ? String(eventoCargado.cupo)
            : "",
      });
    }
  }, [esEdicion, eventoCargado]);

  function manejarCambio(campo, valor) {
    setValores((prev) => ({ ...prev, [campo]: valor }));
    // Limpia el error del campo apenas el usuario empieza a corregirlo.
    if (erroresCampo[campo]) {
      setErroresCampo((prev) => {
        const copia = { ...prev };
        delete copia[campo];
        return copia;
      });
    }
  }

  async function manejarEnvio(e) {
    e.preventDefault();
    if (guardando) return;

    setGuardando(true);
    setErroresCampo({});
    setErrorGeneral("");

    const cupoLimpio = valores.cupo.trim();
    const cupoNumero = cupoLimpio === "" ? "" : Number(cupoLimpio);

    const cuerpo = {
      nombre: valores.nombre.trim(),
      descripcion: valores.descripcion.trim(),
      fecha: inputLocalBogotaAIso(valores.fecha),
      lugar: valores.lugar.trim(),
      cupo: Number.isNaN(cupoNumero) ? cupoLimpio : cupoNumero,
    };

    try {
      const ruta = esEdicion ? `/eventos/${id}/` : "/eventos/";
      const metodo = esEdicion ? "PUT" : "POST";

      const resultado = await peticionApi(ruta, {
        metodo,
        cuerpo,
        obtenerToken,
      });

      navigate(`/eventos/${resultado.id}`, { replace: true });
    } catch (err) {
      const campos = err?.campos || {};
      setErroresCampo(campos);

      if (err?.estado === 401) {
        setErrorGeneral(
          err.detalle || "Tu sesión expiró. Vuelve a iniciar sesión para guardar."
        );
      } else if (err?.estado === 403) {
        setErrorGeneral(
          err.detalle || "No tienes permiso para modificar este evento."
        );
      } else if (Object.keys(campos).length === 0) {
        setErrorGeneral(err?.detalle || "No se pudo guardar el evento.");
      } else {
        setErrorGeneral("Revisa los campos marcados antes de guardar.");
      }
    } finally {
      setGuardando(false);
    }
  }

  if (esEdicion && cargandoEvento) {
    return <Cargando mensaje="Cargando datos del evento..." />;
  }

  if (esEdicion && errorCarga?.estado === 404) {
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

  if (esEdicion && errorCarga) {
    return <ErrorRed error={errorCarga} alReintentar={recargar} />;
  }

  const esAjeno =
    esEdicion &&
    eventoCargado &&
    yo &&
    eventoCargado.creado_por !== yo.id;

  return (
    <div className="pagina-bloque">
      <div className="miga-volver">
        <Link to={esEdicion ? `/eventos/${id}` : "/"}>
          ← {esEdicion ? "Volver al detalle" : "Volver a la lista de eventos"}
        </Link>
      </div>

      <section className="tarjeta formulario-tarjeta">
        <h1>{esEdicion ? "Editar evento" : "Nuevo evento"}</h1>
        <p className="texto-secundario">
          {esEdicion
            ? "Actualiza la información del evento. Los cambios se validan directamente en la API."
            : "Completa los datos para publicar un nuevo evento o taller."}
        </p>

        {esAjeno && (
          <div className="aviso-inline aviso-advertencia" role="status">
            <p>
              Este evento pertenece a otra persona (o es un dato de ejemplo). Si
              intentas guardar, el servidor responderá 403 sin permiso.
            </p>
          </div>
        )}

        {errorGeneral && (
          <div className="aviso-inline aviso-error" role="alert">
            <p>{errorGeneral}</p>
          </div>
        )}

        {/* noValidate permite probar validaciones reales de la API (como cupo 0). */}
        <form className="formulario" onSubmit={manejarEnvio} noValidate>
          <div className="campo">
            <label htmlFor="campo-nombre">Nombre del evento</label>
            <input
              id="campo-nombre"
              type="text"
              maxLength={150}
              value={valores.nombre}
              onChange={(e) => manejarCambio("nombre", e.target.value)}
              className={erroresCampo.nombre ? "input-error" : ""}
              aria-invalid={Boolean(erroresCampo.nombre)}
              aria-describedby={erroresCampo.nombre ? "error-nombre" : undefined}
              placeholder="Ej: Taller de React y APIs REST"
            />
            {erroresCampo.nombre && (
              <p id="error-nombre" className="campo-error" role="alert">
                {erroresCampo.nombre}
              </p>
            )}
          </div>

          <div className="campo">
            <label htmlFor="campo-descripcion">Descripción (opcional)</label>
            <textarea
              id="campo-descripcion"
              rows={4}
              value={valores.descripcion}
              onChange={(e) => manejarCambio("descripcion", e.target.value)}
              className={erroresCampo.descripcion ? "input-error" : ""}
              aria-invalid={Boolean(erroresCampo.descripcion)}
              aria-describedby={
                erroresCampo.descripcion ? "error-descripcion" : undefined
              }
              placeholder="Temas, requisitos o notas para los asistentes..."
            />
            {erroresCampo.descripcion && (
              <p id="error-descripcion" className="campo-error" role="alert">
                {erroresCampo.descripcion}
              </p>
            )}
          </div>

          <div className="formulario-fila">
            <div className="campo">
              <label htmlFor="campo-fecha">Fecha y hora (hora de Bogotá)</label>
              <input
                id="campo-fecha"
                type="datetime-local"
                value={valores.fecha}
                onChange={(e) => manejarCambio("fecha", e.target.value)}
                className={erroresCampo.fecha ? "input-error" : ""}
                aria-invalid={Boolean(erroresCampo.fecha)}
                aria-describedby={erroresCampo.fecha ? "error-fecha" : undefined}
              />
              {erroresCampo.fecha && (
                <p id="error-fecha" className="campo-error" role="alert">
                  {erroresCampo.fecha}
                </p>
              )}
            </div>

            <div className="campo">
              <label htmlFor="campo-cupo">Cupo máximo</label>
              <input
                id="campo-cupo"
                type="number"
                value={valores.cupo}
                onChange={(e) => manejarCambio("cupo", e.target.value)}
                className={erroresCampo.cupo ? "input-error" : ""}
                aria-invalid={Boolean(erroresCampo.cupo)}
                aria-describedby={erroresCampo.cupo ? "error-cupo" : undefined}
                placeholder="Ej: 30"
              />
              {erroresCampo.cupo && (
                <p id="error-cupo" className="campo-error" role="alert">
                  {erroresCampo.cupo}
                </p>
              )}
            </div>
          </div>

          <div className="campo">
            <label htmlFor="campo-lugar">Lugar</label>
            <input
              id="campo-lugar"
              type="text"
              maxLength={150}
              value={valores.lugar}
              onChange={(e) => manejarCambio("lugar", e.target.value)}
              className={erroresCampo.lugar ? "input-error" : ""}
              aria-invalid={Boolean(erroresCampo.lugar)}
              aria-describedby={erroresCampo.lugar ? "error-lugar" : undefined}
              placeholder="Ej: Auditorio Eustorgio Colmenares"
            />
            {erroresCampo.lugar && (
              <p id="error-lugar" className="campo-error" role="alert">
                {erroresCampo.lugar}
              </p>
            )}
          </div>

          <div className="formulario-acciones">
            <button
              type="submit"
              className="boton-primario"
              disabled={guardando}
            >
              {guardando
                ? "Guardando…"
                : esEdicion
                  ? "Guardar cambios"
                  : "Crear evento"}
            </button>
            <button
              type="button"
              className="boton-secundario"
              onClick={() => navigate(-1)}
              disabled={guardando}
            >
              Cancelar
            </button>
          </div>
        </form>
      </section>
    </div>
  );
}
