import constants from "../constants.js";

const API_BASE = 'http://localhost:5000';

/**
 * Lista todos los favoritos del usuario autenticado
 * @param {number} page - Número de página
 * @param {number} perPage - Elementos por página
 * @returns {Promise<Object>} - { data: [...], meta: {...} }
 */
export async function listUserFavorites(page = 1, perPage = 20) {
  const res = await fetch(
    `${API_BASE}/api/me/favorites?page=${page}&per_page=${perPage}`,
    { credentials: "include" }
  );
  
  if (!res.ok) {
    throw new Error(`Error ${res.status}`);
  }
  
  return await res.json();
}

/**
 * Verifica si un sitio está en favoritos del usuario
 * @param {number} siteId - ID del sitio
 * @returns {Promise<Object>} - { is_favorite: boolean }
 */
export async function checkFavorite(siteId) {
  const res = await fetch(
    `${API_BASE}/api/sites/${siteId}/favorite`,
    { credentials: "include" }
  );
  
  // Si no está autenticado, retornar false
  if (res.status === 401) {
    return { is_favorite: false };
  }
  
  if (!res.ok) {
    throw new Error(`Error ${res.status}`);
  }
  
  return await res.json();
}

/**
 * Agrega un sitio a favoritos
 * @param {number} siteId - ID del sitio
 * @returns {Promise<Object>} - { success: boolean }
 */
export async function addFavorite(siteId) {
  const res = await fetch(
    `${API_BASE}/api/sites/${siteId}/favorite`,
    {
      method: "PUT",
      credentials: "include",
    }
  );
  
  if (!res.ok) {
    throw new Error(`Error ${res.status}`);
  }
  
  return { success: true };
}

/**
 * Quita un sitio de favoritos
 * @param {number} siteId - ID del sitio
 * @returns {Promise<Object>} - { success: boolean }
 */
export async function removeFavorite(siteId) {
  const res = await fetch(
    `${API_BASE}/api/sites/${siteId}/favorite`,
    {
      method: "DELETE",
      credentials: "include",
    }
  );
  
  if (!res.ok) {
    throw new Error(`Error ${res.status}`);
  }
  
  return { success: true };
}