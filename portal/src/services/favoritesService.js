const API_URL = "https://admin-grupo07.proyecto2025.linti.unlp.edu.ar"  // ✅ AGREGADO

/**
 * Lista todos los favoritos del usuario autenticado
 */
export async function listUserFavorites(page = 1, perPage = 20) {
  const res = await fetch(
    `${API_URL}/api/me/favorites?page=${page}&per_page=${perPage}`,  // ✅ CON API_URL
    { credentials: "include" }
  );
  
  if (!res.ok) {
    throw new Error(`Error ${res.status}`);
  }
  
  return await res.json();
}

/**
 * Verifica si un sitio está en favoritos
 */
export async function checkFavorite(siteId) {
  const res = await fetch(
    `${API_URL}/api/sites/${siteId}/favorite`,  // ✅ CON API_URL
    { credentials: "include" }
  );
  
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
 */
export async function addFavorite(siteId) {
  const res = await fetch(
    `${API_URL}/api/sites/${siteId}/favorite`,  // ✅ CON API_URL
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
 */
export async function removeFavorite(siteId) {
  const res = await fetch(
    `${API_URL}/api/sites/${siteId}/favorite`,  // ✅ CON API_URL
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