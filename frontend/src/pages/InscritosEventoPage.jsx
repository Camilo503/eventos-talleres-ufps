import { Link, useParams } from "react-router-dom";

export default function InscritosEventoPage() {
  const { id } = useParams();

  return (
    <section className="tarjeta">
      <h1>Inscritos del evento #{id}</h1>
      <p className="texto-secundario">
        Aquí se mostrará la tabla de asistentes inscritos y la opción para
        marcar asistencia en la Fase 7.
      </p>
      <Link to={`/eventos/${id}`} className="boton-secundario">
        Volver al detalle del evento
      </Link>
    </section>
  );
}
