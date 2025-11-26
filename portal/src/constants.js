// Detecta entorno por hostname y permite override manual con window.__API_BASE__
const PROD_API = "https://admin-grupo07.proyecto2025.linti.unlp.edu.ar";
const CANDIDATES_DEV = ["http://127.0.0.1:5000", "http://localhost:5000"]; // 127 primero

const override = typeof window !== "undefined" && window.__API_BASE__;
const isProdHost =
  typeof window !== "undefined" &&
  /proyecto2025\.linti\.unlp\.edu\.ar$/i.test(window.location.hostname);

let devBase = CANDIDATES_DEV.find((c) =>
  typeof window !== "undefined" ? c.includes(window.location.hostname) : false
) || CANDIDATES_DEV[0];

const API_BASE = (override || (isProdHost ? PROD_API : devBase)).replace(/\/+$/, "");

export default {
  VITE_API_URL: API_BASE,
  API_BASE,
  MINIO_BASE: "https://minio.proyecto2025.linti.unlp.edu.ar",
  MINIO_BUCKET: "/grupo07/sitios"
};