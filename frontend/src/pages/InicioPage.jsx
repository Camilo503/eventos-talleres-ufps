import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import Cargando from "../components/Cargando";
import ErrorRed from "../components/ErrorRed";
import SinResultados from "../components/SinResultados";
import TarjetaEvento from "../components/TarjetaEvento";
import { useApi } from "../hooks/useApi";

const TAMANO_PAGINA = 10;

export default function InicioPage() {
  const [searchParams, setSearchParams] = useSearchParams();

  // Parámetros sincronizados con la URL para conservar la vista al recargar (F5).
  const searchUrl = searchParams.get("search") || "";
  const lugarUrl = searchParams.get("lugar") || "";
  const fechaDesde = searchParams.get("fecha_desde") || "";
  const fechaHasta = searchParams.get("fecha_hasta") || "";
  const ordering = searchParams.get("ordering") || "fecha";
  const paginaActual = Math.max(1, Number.parseInt(searchParams.get("page") || "1", 10) || 1);

  const [textoBusqueda, setTextoBusqueda] = useState(searchUrl);
  const [textoLugar, setTextoLugar] = useState(lugarUrl);

  // Sincroniza los campos de texto si cambia la URL (ej. botón atrás o limpiar filtros).
  useEffect(() => {
    setTextoBusqueda(searchUrl);
  }, [searchUrl]);

  useEffect(() => {
    setTextoLugar(lugarUrl);
  }, [lugarUrl]);

  // Pausa de ~400 ms al escribir en búsqueda antes de consultar la API.
  useEffect(() => {
    const limpio = textoBusqueda.trim();
    if (limpio === searchUrl) return undefined;

    const temporizador = setTimeout(() => {
      setSearchParams(
        (prev) => {
          const next = new URLSearchParams(prev);
          if (limpio) {
            next.set("search", limpio);
          } else {
            next.delete("search");
          }
          next.delete("page");
          return next;
        },
        { replace: true }
      );
    }, 400);

    return () => clearTimeout(temporizador);
  }, [textoBusqueda, searchUrl, setSearchParams]);

  // Pausa de ~400 ms al escribir en el filtro de lugar.
  useEffect(() => {
    const limpio = textoLugar.trim();
    if (limpio === lugarUrl) return undefined;

    const temporizador = setTimeout(() => {
      setSearchParams(
        (prev) => {
          const next = new URLSearchParams(prev);
          if (limpio) {
            next.set("lugar", limpio);
          } else {
            next.delete("lugar");
          }
          next.delete("page");
          return next;
        },
        { replace: true }
      );
    }, 400);

    return () => clearTimeout(temporizador);
  }, [textoLugar, lugarUrl, setSearchParams]);

  // Construye la ruta exacta para que la API resuelva búsqueda, filtros, orden y paginación.
  const rutaApi = useMemo(() => {
    const params = new URLSearchParams();
    if (searchUrl) params.set("search", searchUrl);
    if (lugarUrl) params.set("lugar", lugarUrl);
    if (fechaDesde) params.set("fecha__date__gte", fechaDesde);
    if (fechaHasta) params.set("fecha__date__lte", fechaHasta);
    if (ordering) params.set("ordering", ordering);
    if (paginaActual > 1) params.set("page", String(paginaActual));

    const query = params.toString();
    return query ? `/eventos/?${query}` : "/eventos/";
  }, [searchUrl, lugarUrl, fechaDesde, fechaHasta, ordering, paginaActual]);

  const { datos, cargando, error, recargar } = useApi(rutaApi);

  const hayFiltros = Boolean(
    searchUrl || lugarUrl || fechaDesde || fechaHasta || ordering !== "fecha"
  );

  function actualizarParametro(clave, valor) {
    setSearchParams((prev) => {
      const next = new URLSearchParams(prev);
      if (valor) {
        next.set(clave, valor);
      } else {
        next.delete(clave);
      }
      next.delete("page");
      return next;
    });
  }

  function limpiarFiltros() {
    setTextoBusqueda("");
    setTextoLugar("");
    setSearchParams({});
  }

  function irAPagina(nuevaPagina) {
    setSearchParams((prev) => {
      const next = new URLSearchParams(prev);
      if (nuevaPagina <= 1) {
        next.delete("page");
      } else {
        next.set("page", String(nuevaPagina));
      }
      return next;
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  const totalResultados = datos?.count ?? 0;
  const totalPaginas = Math.max(1, Math.ceil(totalResultados / TAMANO_PAGINA));
  const eventos = datos?.results ?? [];

  return (
    <div className="pagina-bloque">
      <section className="encabezado-pagina">
        <div>
          <h1>Eventos y talleres UFPS</h1>
          <p className="texto-secundario">
            Consulta los eventos publicados por la facultad, filtra por lugar o
            fecha y revisa los cupos disponibles.
          </p>
        </div>
      </section>

      <section className="tarjeta filtros-panel" aria-label="Filtros de eventos">
        <div className="filtros-grid">
          <div className="campo">
            <label htmlFor="filtro-busqueda">Buscar</label>
            <input
              id="filtro-busqueda"
              type="search"
              placeholder="Nombre o descripción..."
              value={textoBusqueda}
              onChange={(e) => setTextoBusqueda(e.target.value)}
            />
          </div>

          <div className="campo">
            <label htmlFor="filtro-lugar">Lugar (exacto)</label>
            <input
              id="filtro-lugar"
              type="text"
              placeholder="Ej: Auditorio UFPS"
              value={textoLugar}
              onChange={(e) => setTextoLugar(e.target.value)}
            />
          </div>

          <div className="campo">
            <label htmlFor="filtro-desde">Desde</label>
            <input
              id="filtro-desde"
              type="date"
              value={fechaDesde}
              onChange={(e) => actualizarParametro("fecha_desde", e.target.value)}
            />
          </div>

          <div className="campo">
            <label htmlFor="filtro-hasta">Hasta</label>
            <input
              id="filtro-hasta"
              type="date"
              value={fechaHasta}
              onChange={(e) => actualizarParametro("fecha_hasta", e.target.value)}
            />
          </div>

          <div className="campo">
            <label htmlFor="filtro-orden">Ordenar por</label>
            <select
              id="filtro-orden"
              value={ordering}
              onChange={(e) => actualizarParametro("ordering", e.target.value)}
            >
              <option value="fecha">Fecha (más próximos)</option>
              <option value="-fecha">Fecha (más lejanos)</option>
              <option value="-cupo">Cupo (mayor a menor)</option>
              <option value="cupo">Cupo (menor a mayor)</option>
            </select>
          </div>
        </div>

        {hayFiltros && (
          <div className="filtros-pie">
            <button
              type="button"
              className="boton-secundario"
              onClick={limpiarFiltros}
            >
              Limpiar filtros
            </button>
          </div>
        )}
      </section>

      {cargando && <Cargando mensaje="Cargando eventos..." />}

      {!cargando && error && (
        <ErrorRed error={error} alReintentar={recargar} />
      )}

      {!cargando && !error && datos && eventos.length === 0 && (
        <SinResultados
          titulo="No se encontraron eventos"
          mensaje={
            hayFiltros
              ? "No hay eventos que coincidan con los filtros actuales."
              : "Aún no hay eventos publicados."
          }
          accion={
            hayFiltros ? (
              <button
                type="button"
                className="boton-secundario"
                onClick={limpiarFiltros}
              >
                Limpiar filtros
              </button>
            ) : null
          }
        />
      )}

      {!cargando && !error && datos && eventos.length > 0 && (
        <>
          <div className="resumen-lista">
            <p className="texto-secundario">
              Mostrando <strong>{eventos.length}</strong> de{" "}
              <strong>{totalResultados}</strong>{" "}
              {totalResultados === 1 ? "evento" : "eventos"}
            </p>
          </div>

          <div className="eventos-grid">
            {eventos.map((evento) => (
              <TarjetaEvento key={evento.id} evento={evento} />
            ))}
          </div>

          <nav className="paginacion" aria-label="Paginación de eventos">
            <button
              type="button"
              className="boton-secundario"
              disabled={!datos.previous || paginaActual <= 1}
              onClick={() => irAPagina(paginaActual - 1)}
            >
              Anterior
            </button>
            <span className="paginacion-info">
              Página {paginaActual} de {totalPaginas}
            </span>
            <button
              type="button"
              className="boton-secundario"
              disabled={!datos.next || paginaActual >= totalPaginas}
              onClick={() => irAPagina(paginaActual + 1)}
            >
              Siguiente
            </button>
          </nav>
        </>
      )}
    </div>
  );
}
