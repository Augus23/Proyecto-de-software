<template>
  <div class="page">
    <h1>Mis reseñas</h1>
    <p class="subtitle">Reseñas que dejaste en sitios turísticos</p>

    <!-- Loading -->
    <div v-if="loading" class="empty-state">
      <p>Cargando tus reseñas...</p>
    </div>

    <!-- Error -->
    <div v-else-if="error" class="empty-state error">
      <p>{{ error }}</p>
      <RouterLink to="/sitios" class="btn-primary">Explorar sitios</RouterLink>
    </div>

    <!-- Contenido -->
    <div v-else>
      <!-- Lista de reseñas (si hay) -->
      <div v-if="reviews.length > 0" class="reviews-list">
        <div v-for="r in reviews" :key="r.id" class="review-card">
          <div class="review-header">
            <RouterLink :to="`/sitios/${r.site_id || r.sitio_id}`" class="site-link">
              {{ r.sitio_nombre || `Sitio #${r.site_id || r.sitio_id}` }}
            </RouterLink>
            <span class="rating">
              <span v-for="i in 5" :key="i" class="star" :class="{ filled: i <= (r.puntuacion || r.rating || r.score) }">★</span>
              <span class="rating-num">{{ r.puntuacion || r.rating || r.score }}/5</span>
            </span>
          </div>
          <p class="comment">{{ r.texto || r.comment || r.text }}</p>
          <div class="meta">
            <span>Creada: {{ formatDate(r.inserted_at) }}</span>
            <span v-if="r.updated_at">· Actualizada: {{ formatDate(r.updated_at) }}</span>
          </div>
        </div>
      </div>

      <!-- Empty state (si no hay reseñas) -->
      <div v-else class="empty-state">
        <p>Aún no has dejado ninguna reseña.</p>
        <RouterLink to="/sitios" class="btn-primary">Explorar sitios</RouterLink>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import { getMyReviews } from '@/services/reviewsService'

const reviews = ref([])
const loading = ref(true)
const error = ref('')

function formatDate(iso) {
  if (!iso) return ''
  try {
    return new Date(iso).toLocaleDateString('es-AR', { day: '2-digit', month: 'short', year: 'numeric' })
  } catch {
    return iso
  }
}

onMounted(async () => {
  try {
    reviews.value = await getMyReviews({ page: 1, perPage: 50 })
  } catch (e) {
    console.error('Error cargando reseñas:', e)
    error.value = e?.message || 'No se pudieron cargar tus reseñas.'
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.page {
  padding: 2rem 0;
}
h1 {
  font-size: 2rem;
  margin-bottom: 0.5rem;
  color: #212121;
}
.subtitle {
  color: #616161;
  margin-bottom: 2rem;
}

/* Empty state y loading */
.empty-state {
  text-align: center;
  padding: 4rem 2rem;
  background: white;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}
.empty-state p {
  color: #757575;
  margin-bottom: 1.5rem;
}
.empty-state.error p {
  color: #d32f2f;
}
.btn-primary {
  display: inline-block;
  padding: 0.75rem 1.5rem;
  background: #1976d2;
  color: white;
  text-decoration: none;
  border-radius: 4px;
  font-weight: 500;
  transition: all 0.2s;
}
.btn-primary:hover {
  background: #1565c0;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(25, 118, 210, 0.3);
}

/* Lista de reseñas */
.reviews-list {
  display: grid;
  gap: 1rem;
}
.review-card {
  background: white;
  border-radius: 8px;
  padding: 1rem 1.25rem;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
  transition: box-shadow 0.2s;
}
.review-card:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}
.review-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}
.site-link {
  color: #1976d2;
  text-decoration: none;
  font-weight: 600;
  font-size: 1rem;
}
.site-link:hover {
  text-decoration: underline;
}
.rating {
  display: inline-flex;
  align-items: center;
  gap: 0.15rem;
  color: #ffa000;
}
.star {
  font-size: 1rem;
  opacity: 0.25;
}
.star.filled {
  opacity: 1;
}
.rating-num {
  color: #616161;
  font-size: 0.875rem;
  margin-left: 0.35rem;
}
.comment {
  color: #333;
  line-height: 1.5;
  margin: 0.5rem 0;
}
.meta {
  color: #757575;
  font-size: 0.85rem;
}
</style>