import { Link, useParams } from "react-router-dom";

export default function DetalleEventoPage() {
  const { id } = useParams();

  return (
    <section className="tarjeta">
      <h1>Detalle del evento #{id}</h1>
      <p className="texto-secundario">
        Aquí se mostrará la información completa del evento, sus cupos
        disponibles y el enlace a los inscritos.
      </p>
      <Link to="/">Volver a la lista de eventos</Link>
    </section>
  );
}
