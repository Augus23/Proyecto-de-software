<template>
  <div class="content">
    <!-- Botón Volver -->
    <router-link :to="{ name: 'SitesList', query: $route.query }" class="back-link">
      <span class="arrow">←</span> Volver al listado
    </router-link>

    <!-- Encabezado -->
    <header class="site-header">
      <div class="header-section">
        <h1>{{ site.name }}</h1>
        <button 
          v-if="user" 
          @click="toggleFavorite" 
          :disabled="loadingFavorite"
          class="btn-favorite"
          :class="{ 'is-favorite': isFavorite }"
        >
          <span v-if="loadingFavorite">...</span>
          <span v-else>{{ isFavorite ? '★' : '☆' }}</span>
          {{ isFavorite ? 'Quitar de favoritos' : 'Agregar a favoritos' }}
        </button>
      </div>

      <p class="location">{{ site.city }}, {{ site.province }}</p>
      <span class="chip" :class="`chip-${site.state_of_conservation?.toLowerCase()}`">
        {{ site.state_of_conservation }}
      </span>
    </header>

    <!-- Imágenes -->
    <section class="images-section">
      <div class="hero-image">Imagen de portada (espacio reservado)</div>
      <div class="gallery">
        <div v-for="i in 4" :key="i" class="gallery-item">Imagen {{ i }}</div>
      </div>
    </section>

    <!-- Descripción -->
    <section class="description-section">
      <h2>Descripción</h2>
      <p>{{ showFull ? site.description : site.short_description }}</p>
      <button class="toggle-btn" @click="showFull = !showFull">
        {{ showFull ? "Ver menos ▲" : "Ver más ▼" }}
      </button>
    </section>

    <!-- MAPA REAL -->
    <section class="map-section">
      <h2>Ubicación</h2>
      <MapDetail :sitio="site" />
    </section>

    <!-- TAGS -->
    <section class="tags-section">
      <h2>Tags</h2>

      <div v-if="site.tags?.length" class="tags-list">
        <router-link
          v-for="tag in site.tags"
          :key="tag.id || tag.slug || tag"
          :to="{ name: 'SitesList', query: { tags: tag.id || tag.slug || tag } }"
          class="tag"
        >
          {{ tag.nombre || tag.name || tag }}
        </router-link>
      </div>

      <p v-else class="no-tags">Este sitio no tiene tags asociados.</p>
    </section>

    <!-- Calificación -->
    <section class="rating-section">
      <div class="rating-info">
        <h2>Calificación promedio</h2>
        <div class="stars">
          <span
            v-for="n in 5"
            :key="n"
            :class="{ filled: n <= Math.round(site.puntaje_promedio) }"
          >
            {{ n <= Math.round(site.puntaje_promedio) ? "★" : "☆" }}
          </span>
        </div>

        <span class="score">
          {{ site.puntaje_promedio?.toFixed(1) || "0.0" }}
        </span>
      </div>
    </section>

    <!-- Reseñas -->
    <section class="reviews-section">
      <div class="reviews-header">
        <h2>Reseñas</h2>

        <button class="add-review-btn" @click="openReviewForm">
          Agregar reseña
        </button>
      </div>

      <ReviewList :siteId="site.id" />
    </section>

  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import MapDetail from "@/components/MapDetail.vue";
import { useAuth } from "@/composables/useAuth";
import ReviewList from "@/components/ReviewList.vue";
import { addFavorite, removeFavorite, checkFavorite } from '@/services/favoritesService';
import { user } from '@/services/authService';

const props = defineProps({
  site: { type: Object, required: true }
});

const showFull = ref(false);
const isFavorite = ref(false);
const loadingFavorite = ref(false);

const { isAuthenticated, requireAuth } = useAuth();
const router = useRouter();

onMounted(async () => {
  await loadFavoriteStatus();
});

async function loadFavoriteStatus() {
  if (!user.value) return;
  
  try {
    const result = await checkFavorite(props.site.id);
    isFavorite.value = result.is_favorite;
  } catch (err) {
    console.error('Error verificando favorito:', err);
  }
}

async function toggleFavorite() {
  if (!user.value) {
    alert('Debes iniciar sesión para agregar favoritos');
    return;
  }

  loadingFavorite.value = true;
  
  try {
    if (isFavorite.value) {
      await removeFavorite(props.site.id);
      isFavorite.value = false;
    } else {
      await addFavorite(props.site.id);
      isFavorite.value = true;
    }
  } catch (err) {
    console.error('Error al actualizar favorito:', err);
    alert('Error al actualizar favorito');
  } finally {
    loadingFavorite.value = false;
  }
}

function openReviewForm() {
  if (!requireAuth()) return; // si no está logueado, bloquear
  router.push({ name: "SiteReviews", params: { siteId: props.site.id } });
}

</script>

<style scoped>
.content {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  padding: 1rem;
  max-width: 1100px;
  margin: 0 auto;
}

/* Botón Volver - Azul/Celeste cuadrado redondeado */
.back-link {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1.5rem;
  background: linear-gradient(135deg, #0EA5E9 0%, #06B6D4 100%);
  color: white;
  text-decoration: none;
  font-weight: 600;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(14, 165, 233, 0.3);
  transition: all 0.3s ease;
  width: fit-content;
}

.back-link:hover {
  background: linear-gradient(135deg, #0284C7 0%, #0891B2 100%);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(14, 165, 233, 0.4);
}

.back-link .arrow {
  font-size: 1.2rem;
  transition: transform 0.3s ease;
}

.back-link:hover .arrow {
  transform: translateX(-3px);
}

/* Header */
.site-header {
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 1.25rem;
  box-shadow: 0 1px 3px rgba(0,0,0,0.06);
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  align-items: flex-start;
}

.header-section {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 1.5rem;
  flex-wrap: wrap;
}

.header-section h1 {
  margin: 0;
  flex: 1;
}

.btn-favorite {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1.5rem;
  border: 2px solid #1976d2;
  background: white;
  color: #1976d2;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
  font-size: 0.9rem;
  transition: all 0.2s;
  white-space: nowrap;
}

.btn-favorite:hover:not(:disabled) {
  background: #1976d2;
  color: white;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(25, 118, 210, 0.3);
}

.btn-favorite.is-favorite {
  background: #1976d2;
  color: white;
}

.btn-favorite.is-favorite span:first-of-type {
  color: #ffd700;
  font-size: 1.2rem;
}

.btn-favorite:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.site-header h1 {
  font-size: 2rem;
  margin: 0 0 0.5rem;
  color: #111827;
}

.location {
  color: #6b7280;
  font-size: 1.1rem;
  margin: 0 0 0.5rem;
}

.chip {
  display: inline-block;
  padding: 0.4rem 0.8rem;
  border-radius: 1rem;
  font-size: 0.85rem;
  font-weight: 600;
  text-transform: capitalize;
  width: auto; 
}

.chip-bueno {
  background: #d1fae5;
  color: #065f46;
}

.chip-regular {
  background: #fef3c7;
  color: #92400e;
}

.chip-malo {
  background: #fee2e2;
  color: #991b1b;
}

/* Images */
.images-section {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.hero-image {
  width: 100%;
  height: 300px;
  background: #e5e7eb;
  border-radius: 0.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #6b7280;
}

.gallery {
  display: flex;
  gap: 0.5rem;
  overflow-x: auto;
}

.gallery-item {
  min-width: 150px;
  height: 120px;
  background: #f3f4f6;
  border-radius: 0.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
  font-size: 0.9rem;
}

/* Description */
.description-section {
  background: #fff;
  padding: 1.25rem;
  border-radius: 0.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.description-section h2 {
  margin: 0 0 0.75rem;
  font-size: 1.5rem;
  color: #111827;
}

.description-section p {
  line-height: 1.6;
  color: #374151;
  margin: 0 0 0.75rem;
}

/* Botón Ver más/menos - Azul/Celeste cuadrado redondeado */
.toggle-btn {
  padding: 0.6rem 1.2rem;
  background: linear-gradient(135deg, #3B82F6 0%, #06B6D4 100%);
  color: white;
  border: none;
  border-radius: 10px;
  cursor: pointer;
  font-weight: 600;
  font-size: 0.95rem;
  box-shadow: 0 2px 8px rgba(59, 130, 246, 0.3);
  transition: all 0.3s ease;
}

.toggle-btn:hover {
  background: linear-gradient(135deg, #2563EB 0%, #0891B2 100%);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
}

.toggle-btn:active {
  transform: translateY(0);
}

/* Tags */
.tags-section h2 {
  font-size: 1.25rem;
  margin: 0 0 0.75rem;
  color: #111827;
}

.tags-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.tag {
  display: inline-block;
  padding: 0.5rem 0.75rem;
  background: #dbeafe;
  color: #1e40af;
  border-radius: 1rem;
  font-size: 0.9rem;
  font-weight: 500;
  text-decoration: none; /* quita subrayado de link */
  cursor: pointer;
  transition: background 0.2s;
}

.tag:hover {
  background: #bfdbfe; /* opcional, efecto hover igual que otros botones */
}


/* Map */
.map-section h2 {
  font-size: 1.5rem;
  margin: 0 0 0.75rem;
  color: #111827;
}

.map-placeholder {
  width: 100%;
  height: 350px;
  background: #e5e7eb;
  border-radius: 0.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #6b7280;
}

/* Rating */
.rating-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  background: #fff;
  padding: 1.25rem;
  border-radius: 0.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.rating-info h2 {
  font-size: 1.25rem;
  margin: 0 0 0.5rem;
  color: #111827;
}

.stars {
  font-size: 1.5rem;
  color: #d1d5db;
}

.stars .filled {
  color: #fbbf24;
}

.score {
  font-size: 1.1rem;
  font-weight: 600;
  color: #374151;
  margin-left: 0.5rem;
}

.favorite-btn {
  padding: 0.65rem 1.4rem;
  background: #fda4af;
  color: #7f1d1d;
  border: none;
  border-radius: 9999px;
  cursor: pointer;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
  transition: background 0.2s, transform 0.2s;
}

.favorite-btn:hover {
  background: #fb7185;
  transform: translateY(-2px);
}

.favorite-btn.favorited {
  background: #f87171;
  color: white;
}

.reviews-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.75rem;
}

.add-review-btn {
  padding: 0.6rem 1.2rem;
  background: linear-gradient(135deg, #3B82F6 0%, #06B6D4 100%);
  color: white;
  border: none;
  border-radius: 10px;
  cursor: pointer;
  font-weight: 600;
  font-size: 0.95rem;
  box-shadow: 0 2px 8px rgba(59, 130, 246, 0.3);
  transition: all 0.3s ease;
}

.add-review-btn:hover {
  background: #111827;
}


/* Responsive */
@media (max-width: 720px) {
  .site-header h1 {
    font-size: 1.5rem;
  }
  
  .rating-section {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .favorite-btn {
    width: 100%;
    justify-content: center;
  }
  
  .back-link {
    width: 100%;
    justify-content: center;
  }

}

@media (max-width: 640px) {
  .header-section {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .btn-favorite {
    width: 100%;
    justify-content: center;
  }
}
</style>
