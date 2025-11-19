<template>
  <div class="review-list">
    <div v-if="error" class="error">{{ error }}</div>
    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>Cargando reseñas…</p>
    </div>
    <div v-else>
      <p v-if="!reviews.length" class="empty">{{ emptyMessage }}</p>
      
      <!-- Grid de reseñas con el mismo estilo de MyReviews -->
      <div v-else class="reviews-grid">
        <article v-for="r in reviews" :key="r.id || r._id" class="review-card">
          <div class="card-header">
            <!-- Si showSiteName, mostrar link al sitio (modo "Mis Reseñas") -->
            <RouterLink 
              v-if="showSiteName" 
              :to="`/sitios/${r.site_id || r.sitio_id}`" 
              class="site-link"
            >
              <svg class="icon-small" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path d="M3 9l9-7 9 7v11a2 2 0 01-2 2H5a2 2 0 01-2-2z"></path>
                <polyline points="9 22 9 12 15 12 15 22"></polyline>
              </svg>
              <span>Sitio #{{ r.site_id || r.sitio_id }}</span>
            </RouterLink>

            <div class="rating">
              <span class="stars">{{ '★'.repeat(r.rating ?? r.score ?? r.puntuacion) }}{{ '☆'.repeat(5 - (r.rating ?? r.score ?? r.puntuacion)) }}</span>
              <span class="rating-value">{{ r.rating ?? r.score ?? r.puntuacion }}/5</span>
            </div>
          </div>

          <div class="card-body">
            <p class="review-text">{{ r.comment ?? r.text ?? r.texto }}</p>
          </div>

          <div class="card-footer">
            <div class="metadata">
              <time v-if="r.inserted_at" class="date" :datetime="r.inserted_at">
                {{ formatDate(r.inserted_at) }}
              </time>
              <span v-if="r.updated_at" class="edited">
                • Editada {{ formatDate(r.updated_at) }}
              </span>
            </div>
            <button
              v-if="r.is_owner"
              @click="onDelete(r)"
              :disabled="deletingId === r.id"
              class="btn-delete"
              title="Eliminar reseña"
            >
              <svg v-if="deletingId !== r.id" class="icon-small" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <polyline points="3 6 5 6 21 6"></polyline>
                <path d="M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a2 2 0 012-2h4a2 2 0 012 2v2"></path>
              </svg>
              <span v-else class="spinner-small"></span>
              {{ deletingId === r.id ? 'Eliminando...' : 'Eliminar' }}
            </button>
          </div>
        </article>
      </div>

      <!-- Paginación -->
      <nav v-if="showPagination && totalPages > 1" class="pagination" aria-label="Paginación de reseñas">
        <button 
          @click="changePage(page - 1)" 
          :disabled="page <= 1"
          class="btn-page"
          aria-label="Página anterior"
        >
          <svg class="icon-small" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <polyline points="15 18 9 12 15 6"></polyline>
          </svg>
          Anterior
        </button>
        
        <span class="page-info">Página {{ page }} de {{ totalPages }}</span>
        
        <button 
          @click="changePage(page + 1)" 
          :disabled="page >= totalPages"
          class="btn-page"
          aria-label="Página siguiente"
        >
          Siguiente
          <svg class="icon-small" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <polyline points="9 18 15 12 9 6"></polyline>
          </svg>
        </button>
      </nav>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue';
import { RouterLink } from 'vue-router';
import { listApprovedReviews, deleteReview } from '@/services/reviewsService.js';

const props = defineProps({
  siteId: { type: [String, Number], default: null },
  showSiteName: { type: Boolean, default: false }, // true en modo "Mis Reseñas"
  hideTitle: { type: Boolean, default: false },
  emptyMessage: { type: String, default: 'No hay reseñas aprobadas aún.' },
  showPagination: { type: Boolean, default: true },
  initialReviews: { type: Array, default: null }, // Para modo controlado desde padre
  initialMeta: { type: Object, default: null },
});

const emit = defineEmits(['loaded', 'page-change', 'review-deleted']);

const reviews = ref(props.initialReviews || []);
const meta = ref(props.initialMeta || { page: 1, per_page: 10, total: 0 });
const page = ref(props.initialMeta?.page || 1);
const loading = ref(false);
const error = ref('');
const deletingId = ref(null);

const totalPages = computed(() => Math.max(1, Math.ceil((meta.value.total || 0) / meta.value.per_page)));

function formatDate(isoString) {
  if (!isoString) return '';
  try {
    const date = new Date(isoString);
    return new Intl.DateTimeFormat('es-AR', {
      day: '2-digit',
      month: 'short',
      year: 'numeric'
    }).format(date);
  } catch {
    return isoString;
  }
}

async function load() {
  // Si tiene initialReviews, no cargar (modo controlado)
  if (props.initialReviews) return;
  
  loading.value = true;
  error.value = '';
  try {
    const resp = await listApprovedReviews(props.siteId, { page: page.value, perPage: meta.value.per_page });
    reviews.value = resp.items;
    meta.value = resp.meta;
    emit('loaded', { reviews: resp.items, meta: resp.meta });
  } catch (e) {
    error.value = e?.message || 'Error cargando reseñas';
    reviews.value = [];
  } finally {
    loading.value = false;
  }
}

function changePage(p) {
  page.value = p;
  if (props.initialReviews) {
    // Modo controlado: emitir evento para que el padre maneje
    emit('page-change', p);
  } else {
    // Modo autónomo: cargar internamente
    load();
  }
}

async function onDelete(r) {
  if (!r?.id) return;
  if (!confirm('¿Estás seguro de que deseas eliminar esta reseña?\n\nEsta acción no se puede deshacer.')) return;

  deletingId.value = r.id;
  try {
    const siteIdToUse = props.showSiteName ? (r.site_id || r.sitio_id) : props.siteId;
    if (!siteIdToUse) {
      throw new Error('ID de sitio no disponible');
    }

    await deleteReview(siteIdToUse, r.id);
    
    if (props.initialReviews) {
      // Modo controlado: emitir evento
      emit('review-deleted', r.id);
    } else {
      // Modo autónomo: recargar
      await load();
    }
  } catch (e) {
    error.value = e?.message || 'Error eliminando la reseña';
    alert(error.value);
  } finally {
    deletingId.value = null;
  }
}

// Watchers
watch(() => props.siteId, () => {
  if (!props.initialReviews) {
    page.value = 1;
    load();
  }
});

watch(() => props.initialReviews, (newVal) => {
  if (newVal) reviews.value = newVal;
}, { immediate: true });

watch(() => props.initialMeta, (newVal) => {
  if (newVal) {
    meta.value = newVal;
    page.value = newVal.page || 1;
  }
}, { immediate: true });

onMounted(() => {
  if (!props.initialReviews && props.siteId) {
    load();
  }
});

// API pública del componente
defineExpose({ reload: load });
</script>

<style scoped>
.review-list {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.title {
  margin: 0 0 1.5rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid #e5e7eb;
  font-size: 1.05rem;
  font-weight: 600;
  color: #111827;
}

.loading-state {
  text-align: center;
  padding: 2rem;
}

.spinner {
  width: 48px;
  height: 48px;
  margin: 0 auto 1rem;
  border: 4px solid #e5e7eb;
  border-top-color: #3b82f6;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-state p {
  font-size: 0.9rem;
  color: #6b7280;
  margin: 0;
}

.empty {
  font-size: 0.9rem;
  color: #6b7280;
  text-align: center;
  padding: 2rem;
  margin: 0;
}

.error {
  color: #b91c1c;
  font-size: 0.85rem;
  margin-bottom: 1rem;
  padding: 0.75rem;
  background: #fee;
  border-radius: 6px;
}

/* Grid de reseñas */
.reviews-grid {
  display: grid;
  gap: 1rem;
}

.review-card {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 1rem;
  background: #fafafa;
  transition: all 0.2s;
}

.review-card:hover {
  border-color: #d1d5db;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  margin-bottom: 0.75rem;
}

.site-link {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  font-size: 0.9rem;
  font-weight: 600;
  color: #1976d2;
  text-decoration: none;
  transition: color 0.2s;
}

.site-link:hover {
  color: #1565c0;
}

.author {
  font-size: 0.9rem;
  font-weight: 600;
  color: #374151;
}

.rating {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  white-space: nowrap;
}

.stars {
  color: #f59e0b;
  font-size: 1rem;
  letter-spacing: 1px;
}

.rating-value {
  font-size: 0.85rem;
  font-weight: 600;
  color: #6b7280;
}

.card-body {
  margin-bottom: 0.75rem;
}

.review-text {
  font-size: 0.9rem;
  line-height: 1.5;
  color: #374151;
  margin: 0;
  white-space: pre-wrap;
  word-break: break-word;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  padding-top: 0.75rem;
  border-top: 1px solid #e5e7eb;
}

.metadata {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  font-size: 0.8rem;
  color: #9ca3af;
}

.date {
  color: #6b7280;
}

.edited {
  color: #9ca3af;
}

.btn-delete {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  padding: 0.375rem 0.75rem;
  font-size: 0.8rem;
  font-weight: 500;
  color: #dc2626;
  background: transparent;
  border: 1px solid #dc2626;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-delete:hover:not(:disabled) {
  background: #dc2626;
  color: white;
}

.btn-delete:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.spinner-small {
  width: 14px;
  height: 14px;
  border: 2px solid currentColor;
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

/* Paginación */
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  margin-top: 2rem;
  padding-top: 1.5rem;
  border-top: 1px solid #e5e7eb;
}

.btn-page {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  padding: 0.5rem 1rem;
  font-size: 0.875rem;
  font-weight: 500;
  color: #374151;
  background: white;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-page:hover:not(:disabled) {
  background: #f9fafb;
  border-color: #9ca3af;
}

.btn-page:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.page-info {
  font-size: 0.875rem;
  font-weight: 500;
  color: #6b7280;
}

.icon-small {
  width: 16px;
  height: 16px;
  stroke-width: 2;
}

/* Responsive */
@media (max-width: 640px) {
  .card-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .card-footer {
    flex-direction: column;
    align-items: flex-start;
  }

  .btn-delete {
    width: 100%;
    justify-content: center;
  }
}
</style>
