// URL base de la API usada por la app (no incluir ruta /api)
const constants = {
  // Unificar host con el usado en el login (localhost) para que la cookie de sesión se envíe correctamente.
  VITE_API_URL: "http://localhost:5000/",
  VITE_MINIO_BASE: "https://minio.proyecto2025.linti.unlp.edu.ar/",
  VITE_MINIO_BUCKET: "/grupo07/sitios"
};

export default constants;