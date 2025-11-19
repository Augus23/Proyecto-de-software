/**
 * Lista todos los favoritos del usuario autenticado
 */
export async function listUserFavorites(page = 1, perPage = 20) {
  const res = await fetch(
    `/api/me/favorites?page=${page}&per_page=${perPage}`,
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
    `/api/sites/${siteId}/favorite`,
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
    `/api/sites/${siteId}/favorite`,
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
    `/api/sites/${siteId}/favorite`,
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