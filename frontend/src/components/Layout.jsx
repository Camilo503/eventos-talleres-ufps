import { Link, NavLink, Outlet } from "react-router-dom";

export default function Layout() {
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
            <Link to="/login" className="boton-primario">
              Entrar
            </Link>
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
