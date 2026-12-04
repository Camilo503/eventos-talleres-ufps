import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Layout() {
  const {
    usuario,
    cargandoSesion,
    iniciando,
    iniciarSesion,
    cerrarSesion,
  } = useAuth();
  const navigate = useNavigate();

  async function manejarEntrar() {
    const ok = await iniciarSesion();
    if (!ok) {
      navigate("/login");
    }
  }

  async function manejarSalir() {
    await cerrarSesion();
  }

  const inicial = (usuario?.nombre || "U").trim().charAt(0).toUpperCase();

  return (
    <div className="app-contenedor">
      <header className="barra-superior">
        <div className="barra-contenido">
          <Link to="/" className="marca">
            <span className="marca-punto" aria-hidden="true" />
            Eventos y Talleres UFPS
          </Link>

          <nav className="navegacion" aria-label="Navegación principal">
            <NavLink
              to="/"
              end
              className={({ isActive }) =>
                isActive ? "enlace-nav activo" : "enlace-nav"
              }
            >
              Eventos
            </NavLink>

            {cargandoSesion ? (
              <span className="sesion-cargando">Verificando sesión…</span>
            ) : usuario ? (
              <div className="usuario-barra">
                {usuario.foto ? (
                  <img
                    src={usuario.foto}
                    alt={`Foto de ${usuario.nombre}`}
                    className="usuario-avatar"
                    referrerPolicy="no-referrer"
                  />
                ) : (
                  <span className="usuario-avatar usuario-inicial" aria-hidden="true">
                    {inicial}
                  </span>
                )}
                <span className="usuario-nombre">{usuario.nombre}</span>
                <button
                  type="button"
                  className="boton-secundario"
                  onClick={manejarSalir}
                >
                  Salir
                </button>
              </div>
            ) : (
              <button
                type="button"
                className="boton-primario"
                onClick={manejarEntrar}
                disabled={iniciando}
              >
                {iniciando ? "Abriendo Google…" : "Entrar con Google"}
              </button>
            )}
          </nav>
        </div>
      </header>

      <main className="contenido-principal">
        <Outlet />
      </main>

      <footer className="pie-pagina">
        Eventos y Talleres UFPS · Programación Web
      </footer>
    </div>
  );
}
