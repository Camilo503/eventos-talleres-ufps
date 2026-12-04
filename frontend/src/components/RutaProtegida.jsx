import { Navigate, useLocation } from "react-router-dom";
import Cargando from "./Cargando";
import { useAuth } from "../context/AuthContext";

/**
 * Protege rutas que requieren sesión.
 * Mientras cargandoSesion es verdadero NO redirige, para que F5 conserve la sesión.
 */
export default function RutaProtegida({ children }) {
  const { usuario, cargandoSesion } = useAuth();
  const location = useLocation();

  if (cargandoSesion) {
    return <Cargando mensaje="Verificando sesión..." />;
  }

  if (!usuario) {
    return <Navigate to="/login" replace state={{ desde: location }} />;
  }

  return children;
}
