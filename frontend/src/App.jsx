import { BrowserRouter, Link, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import Layout from "./components/Layout";
import RutaProtegida from "./components/RutaProtegida";
import InicioPage from "./pages/InicioPage";
import DetalleEventoPage from "./pages/DetalleEventoPage";
import InscritosEventoPage from "./pages/InscritosEventoPage";
import FormularioEventoPage from "./pages/FormularioEventoPage";
import LoginPage from "./pages/LoginPage";

function NoEncontradaPage() {
  return (
    <section className="tarjeta">
      <h1>Página no encontrada</h1>
      <p className="texto-secundario">
        La ruta que intentaste abrir no existe.
      </p>
      <Link to="/">Ir al inicio</Link>
    </section>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route element={<Layout />}>
            <Route path="/" element={<InicioPage />} />
            <Route
              path="/eventos/nuevo"
              element={
                <RutaProtegida>
                  <FormularioEventoPage />
                </RutaProtegida>
              }
            />
            <Route
              path="/eventos/:id/editar"
              element={
                <RutaProtegida>
                  <FormularioEventoPage />
                </RutaProtegida>
              }
            />
            <Route path="/eventos/:id" element={<DetalleEventoPage />} />
            <Route
              path="/eventos/:id/inscritos"
              element={<InscritosEventoPage />}
            />
            <Route path="/login" element={<LoginPage />} />
            <Route path="*" element={<NoEncontradaPage />} />
          </Route>
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}
