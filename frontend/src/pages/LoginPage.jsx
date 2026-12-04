import { useEffect } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import Cargando from "../components/Cargando";
import { useAuth } from "../context/AuthContext";

export default function LoginPage() {
  const {
    usuario,
    cargandoSesion,
    iniciando,
    errorAuth,
    iniciarSesion,
    limpiarErrorAuth,
  } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();

  const desde = location.state?.desde;
  const destino = desde
    ? `${desde.pathname}${desde.search || ""}`
    : "/";

  useEffect(() => {
    if (!cargandoSesion && usuario) {
      navigate(destino, { replace: true });
    }
  }, [cargandoSesion, usuario, destino, navigate]);

  if (cargandoSesion) {
    return <Cargando mensaje="Verificando sesión..." />;
  }

  return (
    <section className="tarjeta login-tarjeta">
      <h1>Iniciar sesión</h1>
      <p className="texto-secundario">
        {desde
          ? "Necesitas iniciar sesión con tu cuenta de Google para acceder a esa página."
          : "Entra con tu cuenta de Google para crear y administrar tus eventos e inscripciones."}
      </p>

      {errorAuth && (
        <div className="aviso-inline aviso-error" role="alert">
          <p>{errorAuth}</p>
          <button
            type="button"
            className="boton-cerrar-aviso"
            onClick={limpiarErrorAuth}
            aria-label="Cerrar mensaje"
          >
            ×
          </button>
        </div>
      )}

      <div className="login-acciones">
        <button
          type="button"
          className="boton-primario"
          onClick={iniciarSesion}
          disabled={iniciando}
        >
          {iniciando ? "Abriendo Google…" : "Entrar con Google"}
        </button>
      </div>
    </section>
  );
}
