// reviewsService.js
// Servicio según especificación vigente: listar reseñas aprobadas y crear/eliminar.
// No incluye endpoints /me (el backend no los expone según aclaración).

import { user } from "./authService";

import constants from "@/constants.js";
const API_BASE = constants.API_BASE;

function base() { return API_BASE.replace(/\/+$/, ''); }
function sitePath(siteId) { return `${base()}/api/sites/${encodeURIComponent(siteId)}`; }

// Lista sólo reseñas aprobadas (moderación coherente). El backend filtra por estado.
export async function listApprovedReviews(siteId, { page = 1, perPage = 2 } = {}) {
  const url = `${sitePath(siteId)}/reviews?page=${page}&per_page=${perPage}`; // backend ya filtra sólo aprobadas
  const res = await fetch(url, { credentials: 'include' });
  if (!res.ok) {
    const msg = await parseErrorResponse(res);
    throw new Error(msg);
  }
  const json = await res.json();
  return {
    items: json.items || json.reviews || json.data || [],
    meta: json.meta || { page, per_page: perPage, total: json.total || 0, total_pages: 1 },
  };
}

// (Sin función getMyReview: no existe endpoint especificado para obtener la reseña del usuario)

export async function getMyReview(siteId) {
  const url = `${sitePath(siteId)}/reviews/me`;
  const res = await fetch(url, { credentials: 'include' });
  if (!res.ok) {
    // devolver null si no autenticado o no existe
    if (res.status === 401) return { review: null, notAuthenticated: true };
    const msg = await parseErrorResponse(res);
    throw new Error(msg);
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
    const msg = await parseErrorResponse(res);
    throw new Error(msg);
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
    const msg = await parseErrorResponse(res);
    throw new Error(msg);
  }
  return { ok: true };
}
  
// Nueva función para obtener MIS reseñas (usuario autenticado)
export async function getMyReviews({ page = 1, perPage = 2 } = {}) {
  const url = `${base()}/api/sites/reviews/me?page=${page}&per_page=${perPage}`
  const res = await fetch(url, {
    method: 'GET',
    credentials: 'include',
    headers: { 'Accept': 'application/json' }
  })
  if (!res.ok) {
    const txt = await res.text()
    throw new Error(`Error ${res.status}: ${txt}`)
  }
  const json = await res.json()
  return {
    items: json.items || [],
    meta: json.meta || { page, per_page: perPage, total: 0, total_pages: 1 }
  };
}


async function parseErrorResponse(res) {
  // Try to parse JSON error payloads produced by the backend, and turn them
  // into a readable single-line message for the UI.
  let text = '';
  try {
    const json = await res.json();
    // Backend uses { error: { code: '...', message: '...', details: {...} } }
    if (json?.error) {
      const err = json.error;
      if (err.message) text = String(err.message);
      // If there are details, try to flatten them
      if (!text && err.details) {
        const parts = [];
        for (const k of Object.keys(err.details || {})) {
          const v = err.details[k];
          if (Array.isArray(v)) parts.push(`${k}: ${v.join(', ')}`);
          else parts.push(`${k}: ${String(v)}`);
        }
        text = parts.join(' / ');
      }
    }
    // Fallbacks
    if (!text && json?.message) text = String(json.message);
    if (!text && typeof json === 'string') text = json;
  } catch (e) {
    // not JSON or parse error
  }

  if (!text) {
    // Use status and statusText as a last resort
    text = `${res.status} ${res.statusText || ''}`.trim();
  }

  // Map some common backend codes/messages to friendlier Spanish messages
  // (extend as needed)
  if (/unauthorized|No autenticado|401/i.test(text)) return 'Debes iniciar sesión para realizar esta acción.';
  if (/not_found|Sitio no encontrado|Reseña no encontrada|404/i.test(text)) return 'El recurso solicitado no existe.';
  if (/invalid_data|Datos de entrada inválidos|invalid_data/i.test(text)) {
    // Prefer showing the backend message if present
    return text || 'Los datos proporcionados son inválidos. Revisa el formulario.';
  }

  return text;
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
