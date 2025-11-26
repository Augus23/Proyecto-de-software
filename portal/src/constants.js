// Detecta entorno por hostname (puedes ajustar la lógica si cambia el dominio del portal)
const PROD_API = "https://admin-grupo07.proyecto2025.linti.unlp.edu.ar";
const DEV_API = "http://localhost:5000";

// Permite override manual antes de cargar el bundle:
// <script>window.__API_BASE__="http://127.0.0.1:5000"</script>
const override = typeof window !== "undefined" && window.__API_BASE__;

const isProdHost =
  typeof window !== "undefined" &&
  /proyecto2025\.linti\.unlp\.edu\.ar$/i.test(window.location.hostname);

const API_BASE = (override || (isProdHost ? PROD_API : DEV_API)).replace(/\/+$/, "");

const constants = {
  VITE_API_URL: API_BASE,
  API_BASE, // alias
  MINIO_BASE: "https://minio.proyecto2025.linti.unlp.edu.ar",
  MINIO_BUCKET: "/grupo07/sitios"
};

export default constants;