// src/services/siteDetailService.js
import constants from "../constants.js";
const API_BASE = constants.VITE_API_URL || "https://admin-grupo07.proyecto2025.linti.unlp.edu.ar";
const API_URL = `${API_BASE.replace(/\/+$/, "")}/api/sites`;

export async function fetchSiteById(id) {
  if (!id) throw new Error("Se requiere un ID de sitio.");

  const url = `${API_URL}/${id}`;
  const res = await fetch(url, { credentials: "include" });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Error al obtener sitio ${id}: ${text}`);
  }

  const json = await res.json();
  return json.data;
}

