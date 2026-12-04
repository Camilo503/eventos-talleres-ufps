// Cliente único para hablar con la API REST en Django.
// Todas las respuestas de error se normalizan a { estado, detalle, campos }.

let manejadorNoAutorizado = null;

/**
 * Permite que AuthContext registre una acción global cuando una petición
 * autenticada responde 401 (token vencido o inválido).
 */
export function registrarManejador401(fn) {
  manejadorNoAutorizado = typeof fn === "function" ? fn : null;
}

function obtenerUrlBase() {
  const base = (import.meta.env.VITE_API_URL || "").trim().replace(/\/+$/, "");
  if (!base) {
    throw {
      estado: 0,
      detalle:
        "Falta configurar VITE_API_URL en las variables de entorno del frontend.",
      campos: {},
    };
  }
  return base;
}

/**
 * Convierte cualquier respuesta de error de DRF en { estado, detalle, campos }.
 */
export function normalizarError(estado, cuerpo) {
  const campos = {};
  let detalle = "";

  if (cuerpo && typeof cuerpo === "object" && !Array.isArray(cuerpo)) {
    if (typeof cuerpo.detail === "string") {
      detalle = cuerpo.detail;
    } else {
      for (const [clave, valor] of Object.entries(cuerpo)) {
        const mensaje = Array.isArray(valor)
          ? valor.map(String).join(" ")
          : String(valor);

        if (clave === "non_field_errors") {
          detalle = detalle ? `${detalle} ${mensaje}` : mensaje;
        } else {
          campos[clave] = mensaje;
        }
      }
    }
  }

  if (!detalle) {
    if (Object.keys(campos).length > 0) {
      detalle = "Revisa los campos marcados en el formulario.";
    } else if (estado === 401) {
      detalle = "Tu sesión expiró o no has iniciado sesión.";
    } else if (estado === 403) {
      detalle = "No tienes permiso para realizar esta acción.";
    } else if (estado === 404) {
      detalle = "No se encontró el recurso solicitado.";
    } else if (estado === 409) {
      detalle = "No se pudo completar la acción porque existen registros asociados.";
    } else if (estado >= 500) {
      detalle = "El servidor tuvo un problema al procesar la solicitud. Intenta de nuevo.";
    } else {
      detalle = "Ocurrió un error al comunicarse con el servidor.";
    }
  }

  return { estado, detalle, campos };
}

/**
 * Realiza una petición JSON a la API usando VITE_API_URL.
 * Soporta cancelación con AbortController (signal) y token Bearer opcional.
 */
export async function peticionApi(
  ruta,
  { metodo = "GET", cuerpo, token, obtenerToken, signal } = {}
) {
  const base = obtenerUrlBase();
  const rutaLimpia = ruta.startsWith("/") ? ruta : `/${ruta}`;
  const url = `${base}${rutaLimpia}`;

  let tokenFinal = token || null;
  if (!tokenFinal && typeof obtenerToken === "function") {
    tokenFinal = await obtenerToken();
  }

  const headers = {
    Accept: "application/json",
  };

  if (cuerpo !== undefined) {
    headers["Content-Type"] = "application/json";
  }

  if (tokenFinal) {
    headers.Authorization = `Bearer ${tokenFinal}`;
  }

  let respuesta;
  try {
    respuesta = await fetch(url, {
      method: metodo,
      headers,
      body: cuerpo !== undefined ? JSON.stringify(cuerpo) : undefined,
      signal,
    });
  } catch (err) {
    // Si se canceló al desmontar el componente, propagamos AbortError sin tratarlo como fallo de red.
    if (err?.name === "AbortError") {
      throw err;
    }
    throw {
      estado: 0,
      detalle:
        "No se pudo conectar con el servidor. Verifica tu conexión e intenta de nuevo.",
      campos: {},
    };
  }

  if (respuesta.status === 204) {
    return null;
  }

  let datos = null;
  try {
    datos = await respuesta.json();
  } catch {
    datos = null;
  }

  if (!respuesta.ok) {
    const error = normalizarError(respuesta.status, datos);
    if (respuesta.status === 401 && tokenFinal && manejadorNoAutorizado) {
      manejadorNoAutorizado(error);
    }
    throw error;
  }

  return datos;
}
