import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function FormularioEventoPage() {
  const { usuario, yo } = useAuth();

  return (
    <section className="tarjeta">
      <h1>Nuevo evento</h1>
      <p className="texto-secundario">
        Ruta protegida activa para <strong>{usuario?.nombre}</strong>
        {yo?.id ? ` (ID en API: ${yo.id})` : ""}. El formulario completo de
        creación y edición se implementará en la Fase 6.
      </p>
      <Link to="/" className="boton-secundario">
        Volver a eventos
      </Link>
    </section>
  );
}
