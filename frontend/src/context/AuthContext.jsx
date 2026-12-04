import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";
import { onAuthStateChanged, signInWithPopup, signOut } from "firebase/auth";
import { peticionApi, registrarManejador401 } from "../api/cliente";
import { auth, firebaseConfigurado, proveedorGoogle } from "../firebase";

export const AuthContext = createContext(null);

function traducirErrorFirebase(err) {
  const codigo = err?.code || "";
  if (codigo === "auth/popup-closed-by-user") {
    return "Cerraste la ventana de Google antes de completar el inicio de sesión.";
  }
  if (codigo === "auth/cancelled-popup-request") {
    return "Se canceló el inicio de sesión. Intenta nuevamente.";
  }
  if (codigo === "auth/popup-blocked") {
    return "Tu navegador bloqueó la ventana emergente de Google. Permite las ventanas emergentes e intenta de nuevo.";
  }
  if (codigo === "auth/unauthorized-domain") {
    return "Este dominio no está autorizado en Firebase. Pídele al Estudiante 2 que lo agregue en Dominios autorizados.";
  }
  if (codigo === "auth/network-request-failed") {
    return "No se pudo conectar con Google. Revisa tu conexión e intenta de nuevo.";
  }
  return "No se pudo iniciar sesión con Google. Intenta nuevamente.";
}

export function AuthProvider({ children }) {
  const [usuario, setUsuario] = useState(null);
  const [yo, setYo] = useState(null);
  const [cargandoSesion, setCargandoSesion] = useState(true);
  const [iniciando, setIniciando] = useState(false);
  const [errorAuth, setErrorAuth] = useState("");

  const cerrarSesionConMensaje = useCallback(async (mensaje = "") => {
    if (auth) {
      try {
        await signOut(auth);
      } catch {
        // Ignoramos errores al cerrar sesión localmente.
      }
    }
    setUsuario(null);
    setYo(null);
    setErrorAuth(mensaje);
  }, []);

  // Si cualquier petición autenticada recibe 401, cerramos la sesión local y avisamos.
  useEffect(() => {
    registrarManejador401(() => {
      cerrarSesionConMensaje(
        "Tu sesión expiró o dejó de ser válida. Inicia sesión nuevamente."
      );
    });
    return () => registrarManejador401(null);
  }, [cerrarSesionConMensaje]);

  // Escucha los cambios de sesión de Firebase y consulta GET /api/yo/ para obtener el id de Django.
  useEffect(() => {
    if (!firebaseConfigurado || !auth) {
      setErrorAuth(
        "Faltan variables VITE_FIREBASE_* en el entorno para habilitar el inicio de sesión."
      );
      setCargandoSesion(false);
      return undefined;
    }

    let activo = true;

    const cancelarSuscripcion = onAuthStateChanged(auth, async (firebaseUser) => {
      if (!activo) return;

      if (!firebaseUser) {
        setUsuario(null);
        setYo(null);
        setCargandoSesion(false);
        return;
      }

      setCargandoSesion(true);
      const datosUsuario = {
        uid: firebaseUser.uid,
        nombre: firebaseUser.displayName || firebaseUser.email || "Usuario",
        correo: firebaseUser.email || "",
        foto: firebaseUser.photoURL || "",
      };

      try {
        const token = await firebaseUser.getIdToken();
        const perfilDjango = await peticionApi("/yo/", { token });

        if (!activo) return;
        setUsuario(datosUsuario);
        setYo(perfilDjango);
        setErrorAuth("");
      } catch (err) {
        if (!activo) return;
        if (err?.estado === 401) {
          await cerrarSesionConMensaje(
            "El servidor rechazó tu sesión (401). Vuelve a iniciar sesión con Google."
          );
        } else {
          // Si falla la red al consultar /api/yo/, mantenemos el usuario de Firebase y avisamos.
          setUsuario(datosUsuario);
          setYo(null);
          setErrorAuth(
            err?.detalle ||
              "Iniciaste sesión en Google, pero no pudimos validar tu perfil con la API."
          );
        }
      } finally {
        if (activo) {
          setCargandoSesion(false);
        }
      }
    });

    return () => {
      activo = false;
      cancelarSuscripcion();
    };
  }, [cerrarSesionConMensaje]);

  const iniciarSesion = useCallback(async () => {
    if (!firebaseConfigurado || !auth) {
      setErrorAuth(
        "Faltan variables VITE_FIREBASE_* en el entorno para iniciar sesión."
      );
      return false;
    }

    setIniciando(true);
    setErrorAuth("");

    try {
      await signInWithPopup(auth, proveedorGoogle);
      return true;
    } catch (err) {
      setErrorAuth(traducirErrorFirebase(err));
      return false;
    } finally {
      setIniciando(false);
    }
  }, []);

  const cerrarSesion = useCallback(async () => {
    await cerrarSesionConMensaje("");
  }, [cerrarSesionConMensaje]);

  // Siempre pide un token fresco al SDK de Firebase; nunca lo guarda ni lo imprime.
  const obtenerToken = useCallback(async () => {
    if (!auth?.currentUser) return null;
    return auth.currentUser.getIdToken();
  }, []);

  const limpiarErrorAuth = useCallback(() => {
    setErrorAuth("");
  }, []);

  const valor = useMemo(
    () => ({
      usuario,
      yo,
      cargandoSesion,
      iniciando,
      errorAuth,
      iniciarSesion,
      cerrarSesion,
      obtenerToken,
      limpiarErrorAuth,
    }),
    [
      usuario,
      yo,
      cargandoSesion,
      iniciando,
      errorAuth,
      iniciarSesion,
      cerrarSesion,
      obtenerToken,
      limpiarErrorAuth,
    ]
  );

  return <AuthContext.Provider value={valor}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const contexto = useContext(AuthContext);
  if (!contexto) {
    throw new Error("useAuth debe usarse dentro de un AuthProvider.");
  }
  return contexto;
}
