import { useEffect, useState } from "react";

/**
 * Indicador de carga. Si la petición supera ~4 segundos, avisa que el servidor
 * gratuito de Render puede estar despertando.
 */
export default function Cargando({ mensaje = "Cargando..." }) {
  const [tardaMucho, setTardaMucho] = useState(false);

  useEffect(() => {
    const temporizador = setTimeout(() => {
      setTardaMucho(true);
    }, 4000);

    return () => clearTimeout(temporizador);
  }, []);

  return (
    <div className="estado-caja" role="status" aria-live="polite">
      <span className="spinner" aria-hidden="true" />
      <p className="estado-titulo">{mensaje}</p>
      {tardaMucho && (
        <p className="texto-secundario estado-nota">
          El servidor está despertando, puede tardar hasta un minuto…
        </p>
      )}
    </div>
  );
}
