<template>
  <div class="my-reviews-page">
    <header class="page-header">
      <h1>Mis Reseñas</h1>
      <p class="subtitle">Administra las reseñas que has publicado en diferentes sitios</p>
    </header>

    <div v-if="loading && !reviews.length" class="state-card loading-state">
      <div class="spinner"></div>
      <p>Cargando tus reseñas...</p>
    </div>

    <div v-else-if="error && !reviews.length" class="state-card error-state">
      <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
        <circle cx="12" cy="12" r="10"></circle>
        <line x1="12" y1="8" x2="12" y2="12"></line>
        <line x1="12" y1="16" x2="12.01" y2="16"></line>
      </svg>
      <h3>Error al cargar</h3>
      <p>{{ error }}</p>
      <button @click="loadMyReviews" class="btn-retry">Reintentar</button>
    </div>

    <div v-else-if="!reviews.length" class="state-card empty-state">
      <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
        <path d="M9 11l3 3L22 4"></path>
        <path d="M21 12v7a2 2 0 01-2 2H5a2 2 0 01-2-2V5a2 2 0 012-2h11"></path>
      </svg>
      <h3>No tienes reseñas aún</h3>
      <p>Explora sitios turísticos y comparte tu experiencia</p>
      <RouterLink to="/sitios" class="btn-primary">Explorar Sitios</RouterLink>
    </div>

    <div v-else class="reviews-wrapper">
      <div class="reviews-summary">
        <span class="count">{{ meta.total }} {{ meta.total === 1 ? 'reseña' : 'reseñas' }}</span>
        <span class="page-indicator">Página {{ meta.page }} de {{ totalPages }}</span>
      </div>
      
      <ReviewList
        :initial-reviews="reviews"
        :initial-meta="meta"
        :show-site-name="true"
        :hide-title="true"
        :show-pagination="false"
        empty-message="No tienes reseñas aún."
        @review-deleted="handleDelete"
      />

      <div class="pagination" v-if="totalPages > 1">
        <button 
          class="btn-page" 
          :disabled="meta.page <= 1"
          @click="changePage(meta.page - 1)"
        >
          Anterior
        </button>
        <span class="page-info">
          Página {{ meta.page }} de {{ totalPages }}
        </span>
        <button 
          class="btn-page" 
          :disabled="meta.page >= totalPages"
          @click="changePage(meta.page + 1)"
        >
          Siguiente
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import { getMyReviews } from '@/services/reviewsService'
import ReviewList from '@/components/ReviewList.vue'

const reviews = ref([])
const meta = ref({ page: 1, per_page: 2, total: 0, total_pages: 1 })
const loading = ref(true)
const error = ref('')

const totalPages = computed(() => meta.value.total_pages || 1)

async function loadMyReviews() {
  loading.value = true
  error.value = ''
  try {
    const response = await getMyReviews({ 
      page: meta.value.page, 
      perPage: meta.value.per_page 
    })
    
    reviews.value = response.items || []
    meta.value = response.meta || { 
      page: meta.value.page, 
      per_page: meta.value.per_page, 
      total: 0,
      total_pages: 1
    }
  } catch (err) {
    error.value = err?.message || 'No se pudieron cargar tus reseñas. Por favor, intenta más tarde.'
    reviews.value = []
  } finally {
    loading.value = false
  }
}

function changePage(newPage) {
  meta.value.page = newPage
  window.scrollTo({ top: 0, behavior: 'smooth' })
  loadMyReviews()
}

function handleDelete(reviewId) {
  reviews.value = reviews.value.filter(r => r.id !== reviewId)
  meta.value.total = Math.max(0, meta.value.total - 1)
  
  if (reviews.value.length === 0 && meta.value.page > 1) {
    meta.value.page--
    loadMyReviews()
  } else {
    loadMyReviews()
  }
}

onMounted(() => {
  loadMyReviews()
})
</script>

<style scoped>
.my-reviews-page {
  max-width: 900px;
  margin: 0 auto;
  padding: 2rem 1rem;
}

.page-header {
  margin-bottom: 2rem;
  text-align: center;
}

.page-header h1 {
  font-size: 2.25rem;
  font-weight: 700;
  color: #111827;
  margin: 0 0 0.5rem;
}

.subtitle {
  font-size: 1rem;
  color: #6b7280;
  margin: 0;
}

.state-card {
  background: white;
  border-radius: 12px;
  padding: 3rem 2rem;
  text-align: center;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.state-card .icon {
  width: 64px;
  height: 64px;
  margin: 0 auto 1rem;
  stroke-width: 1.5;
}

.state-card h3 {
  font-size: 1.25rem;
  font-weight: 600;
  color: #111827;
  margin: 0 0 0.5rem;
}

.state-card p {
  font-size: 0.95rem;
  color: #6b7280;
  margin: 0 0 1.5rem;
}

.loading-state .icon {
  color: #3b82f6;
}

.error-state .icon {
  color: #ef4444;
}

.empty-state .icon {
  color: #9ca3af;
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

.btn-primary,
.btn-retry {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1.5rem;
  font-size: 0.95rem;
  font-weight: 500;
  color: white;
  background: #1976d2;
  border: none;
  border-radius: 8px;
  text-decoration: none;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-primary:hover,
.btn-retry:hover {
  background: #1565c0;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(25, 118, 210, 0.3);
}

.reviews-wrapper {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.reviews-summary {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid #e5e7eb;
}

.count {
  font-size: 0.95rem;
  font-weight: 600;
  color: #374151;
}

.page-indicator {
  font-size: 0.85rem;
  color: #6b7280;
}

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
  padding: 0.5rem 1rem;
  font-size: 0.9rem;
  font-weight: 500;
  color: #374151;
  background: white;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-page:hover:not(:disabled) {
  background: #f3f4f6;
  border-color: #9ca3af;
}

.btn-page:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-info {
  font-size: 0.9rem;
  color: #6b7280;
  font-weight: 500;
}
</style>