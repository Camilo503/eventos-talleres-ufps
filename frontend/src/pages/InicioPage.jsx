import Cargando from "../components/Cargando";
import ErrorRed from "../components/ErrorRed";
import SinResultados from "../components/SinResultados";
import { useApi } from "../hooks/useApi";

export default function InicioPage() {
  const { datos, cargando, error, recargar } = useApi("/eventos/");

  return (
    <section className="tarjeta">
      <h1>Eventos y talleres</h1>
      <p className="texto-secundario">
        Conexión verificada mediante el cliente de API y estados reutilizables.
      </p>

      {cargando && <Cargando mensaje="Cargando eventos..." />}

      {!cargando && error && (
        <ErrorRed error={error} alReintentar={recargar} />
      )}

      {!cargando && !error && datos && datos.count === 0 && (
        <SinResultados
          titulo="Aún no hay eventos publicados"
          mensaje="Cuando se publiquen eventos aparecerán aquí."
        />
      )}

      {!cargando && !error && datos && datos.count > 0 && (
        <p>
          Conexión correcta con la API: hay <strong>{datos.count}</strong>{" "}
          eventos publicados. En la siguiente fase se mostrará la lista completa
          con búsqueda, filtros y paginación.
        </p>
      )}
    </section>
  );
}
