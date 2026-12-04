import { useCallback, useEffect, useState } from "react";
import { peticionApi } from "../api/cliente";

/**
 * Hook de lectura para consultar la API con soporte de cancelación (AbortController)
 * y botón de recarga manual.
 */
export function useApi(ruta, { activo = true, obtenerToken } = {}) {
  const [datos, setDatos] = useState(null);
  const [cargando, setCargando] = useState(Boolean(activo && ruta));
  const [error, setError] = useState(null);
  const [intento, setIntento] = useState(0);

  const recargar = useCallback(() => {
    setIntento((n) => n + 1);
  }, []);

  useEffect(() => {
    if (!activo || !ruta) {
      setCargando(false);
      return undefined;
    }

    const controlador = new AbortController();
    let cancelado = false;

    setCargando(true);
    setError(null);

    peticionApi(ruta, {
      signal: controlador.signal,
      obtenerToken,
    })
      .then((resultado) => {
        if (!cancelado) {
          setDatos(resultado);
          setCargando(false);
        }
      })
      .catch((err) => {
        if (cancelado || err?.name === "AbortError") {
          return;
        }
        setError(err);
        setCargando(false);
      });

    return () => {
      cancelado = true;
      controlador.abort();
    };
  }, [ruta, activo, obtenerToken, intento]);

  return { datos, cargando, error, recargar };
}
