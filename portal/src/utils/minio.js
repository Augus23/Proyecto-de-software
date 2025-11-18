import constants from "../constants.js";
export function buildPublicImageUrl(raw) {
  if (!raw) return null;
  const base = (constants.VITE_MINIO_BASE || "").replace(/\/+$/,"");
  const bucket = (constants.VITE_MINIO_BUCKET || "/").replace(/\/+$/,"");
  let key = String(raw).replace(/^\/+/,"");
  // Evitar duplicar 'sitios' si bucket ya termina en /sitios y key comienza con sitios/
  if (bucket.endsWith("/sitios") && key.startsWith("sitios/")) {
    key = key.replace(/^sitios\//,"");
  }
  return `${base}${bucket.startsWith("/") ? "" : "/"}${bucket}/${key}`.replace(/\/{2,}/g,"/");
}