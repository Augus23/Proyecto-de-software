// reviewsService.js
// Servicio según especificación vigente: listar reseñas aprobadas y crear/eliminar.
// No incluye endpoints /me (el backend no los expone según aclaración).

import { user } from "./authService";

const API_BASE = 'http://localhost:5000';

function base() { return API_BASE.replace(/\/+$/, ''); }
function sitePath(siteId) { return `${base()}/api/sites/${encodeURIComponent(siteId)}`; }

// Lista sólo reseñas aprobadas (moderación coherente). El backend filtra por estado.
export async function listApprovedReviews(siteId, { page = 1, perPage = 10 } = {}) {
  const url = `${sitePath(siteId)}/reviews?page=${page}&per_page=${perPage}`; // backend ya filtra sólo aprobadas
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

// (Sin función getMyReview: no existe endpoint especificado para obtener la reseña del usuario)

export async function getMyReview(siteId) {
  const url = `${sitePath(siteId)}/reviews/me`;
  const res = await fetch(url, { credentials: 'include' });
  if (!res.ok) {
    // devolver null si no autenticado o no existe
    if (res.status === 401) return { review: null, notAuthenticated: true };
    const txt = await res.text();
    throw new Error(`Error obteniendo mi reseña (${res.status}): ${txt}`);
  }
  const json = await res.json();
  return json; // { review: {...} } o { review: null }
}

export async function createReview(siteId, { score, text }) {
  const url = `${sitePath(siteId)}/reviews`;
  const body = { rating: score, comment: text };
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
  const raw = await res.json();
  return {
    id: raw.id,
    site_id: raw.site_id,
    score: raw.rating,
    text: raw.comment,
    status: raw.status || raw.estado,
    estado: raw.estado,
    motivo_rechazo: raw.motivo_rechazo,
    inserted_at: raw.inserted_at,
    updated_at: raw.updated_at,
  };
}


export async function deleteReview(siteId, reviewId) {
  const url = `${sitePath(siteId)}/reviews/${encodeURIComponent(reviewId)}`;
  const res = await fetch(url, { method: 'DELETE', credentials: 'include' });
  if (res.status === 404) return { ok: false, notFound: true };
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
