// reviewsService.js
// Servicio para operaciones de reseñas. Mantiene el scope limitado al issue:
// listar reseñas aprobadas y crear/editar/eliminar la reseña del usuario autenticado.
// Asume endpoints REST bajo /api/sites/:siteId/reviews.

const API_BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:5000';

function base() { return API_BASE.replace(/\/+$/, ''); }
function sitePath(siteId) { return `${base()}/api/sites/${encodeURIComponent(siteId)}`; }

// Lista sólo reseñas aprobadas (moderación coherente).
export async function listApprovedReviews(siteId, { page = 1, perPage = 10 } = {}) {
  const url = `${sitePath(siteId)}/reviews?status=approved&page=${page}&per_page=${perPage}`;
  const res = await fetch(url, { credentials: 'include' });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Error listando reseñas (${res.status}): ${text}`);
  }
  const json = await res.json();
  return {
    items: json.items || json.reviews || json.data || [],
    meta: json.meta || { page, per_page: perPage, total: json.total || (json.items ? json.items.length : 0) },
  };
}

// Obtiene la reseña propia (si existe) para permitir editarla.
// Se asume endpoint /reviews/me. Si no existe aún, devuelve null.
export async function getMyReview(siteId) {
  const url = `${sitePath(siteId)}/reviews/me`;
  const res = await fetch(url, { credentials: 'include' });
  if (res.status === 401) return null; // no autenticado
  if (res.status === 404) return null; // no creada
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Error obteniendo reseña propia (${res.status}): ${text}`);
  }
  return await res.json();
}

export async function createReview(siteId, { score, text }) {
  const url = `${sitePath(siteId)}/reviews`;
  const body = { score, text };
  const res = await fetch(url, {
    method: 'POST',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const textBody = await res.text();
    throw new Error(`No se pudo crear la reseña (${res.status}): ${textBody}`);
  }
  return await res.json();
}

export async function updateMyReview(siteId, { score, text }) {
  const url = `${sitePath(siteId)}/reviews/me`;
  const res = await fetch(url, {
    method: 'PUT',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ score, text }),
  });
  if (!res.ok) {
    const textBody = await res.text();
    throw new Error(`No se pudo actualizar la reseña (${res.status}): ${textBody}`);
  }
  return await res.json();
}

export async function deleteMyReview(siteId) {
  const url = `${sitePath(siteId)}/reviews/me`;
  const res = await fetch(url, { method: 'DELETE', credentials: 'include' });
  if (!res.ok) {
    const textBody = await res.text();
    throw new Error(`No se pudo eliminar la reseña (${res.status}): ${textBody}`);
  }
  return { ok: true };
}

// Helper de validación (puede reutilizarse en componentes sin duplicar lógica).
export function validateReviewFields({ score, text }) {
  if (typeof score !== 'number' || score < 1 || score > 5) {
    return 'La puntuación debe estar entre 1 y 5.';
  }
  const len = (text || '').length;
  if (len < 20 || len > 1000) {
    return 'El texto debe tener entre 20 y 1000 caracteres.';
  }
  return null;
}
