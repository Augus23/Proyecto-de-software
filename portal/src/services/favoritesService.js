
import constants from "@/constants.js";
const API_BASE = constants.API_BASE;

export async function listUserFavorites(page = 1, perPage = 20) {
  const res = await fetch(
    `${API_BASE}/api/me/favorites?page=${page}&per_page=${perPage}`,
    { credentials: "include" }
  );
  if (!res.ok) throw new Error(`Error ${res.status}`);
  return await res.json();
}

export async function checkFavorite(siteId) {
  const res = await fetch(
    `${API_BASE}/api/sites/${siteId}/favorite`,
    { credentials: "include" }
  );
  if (res.status === 401) return { is_favorite: false };
  if (!res.ok) throw new Error(`Error ${res.status}`);
  return await res.json();
}

export async function addFavorite(siteId) {
  const res = await fetch(
    `${API_BASE}/api/sites/${siteId}/favorite`,
    { method: "PUT", credentials: "include" }
  );
  if (!res.ok) throw new Error(`Error ${res.status}`);
  return { success: true };
}

export async function removeFavorite(siteId) {
  const res = await fetch(
    `${API_BASE}/api/sites/${siteId}/favorite`,
    { method: "DELETE", credentials: "include" }
  );
  if (!res.ok) throw new Error(`Error ${res.status}`);
  return { success: true };
}