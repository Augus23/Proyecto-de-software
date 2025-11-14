<template>
  <div class="content">
    <router-link to="/" class="back-link">
      <span class="arrow">←</span> Volver al listado
    </router-link>

    <!-- Encabezado -->
    <header class="site-header">
      <h1>{{ site.nombre }}</h1>
      <p class="location">{{ site.ciudad }}, {{ site.provincia }}</p>
      <span class="chip" :class="`chip-${site.estado_conservacion?.toLowerCase()}`">
        {{ site.estado_conservacion }}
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
      <p>{{ showFull ? site.descripcion_completa : site.descripcion_breve }}</p>
      <button class="toggle-btn" @click="showFull = !showFull">
        {{ showFull ? "Ver menos ▲" : "Ver más ▼" }}
      </button>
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

    <!-- MAPA REAL -->
    <section class="map-section">
      <h2>Ubicación</h2>
      <MapDetail :sitio="site" />
    </section>

    <!-- Calificación -->
    <section class="rating-section">
      <div class="rating-info">
        <h2>Calificación promedio</h2>
        <div class="stars">
          <span v-for="n in 5" :key="n" :class="{ filled: n <= Math.round(site.puntaje_promedio) }">
            {{ n <= Math.round(site.puntaje_promedio) ? "★" : "☆" }}
          </span>
        </div>
        <span class="score">{{ site.puntaje_promedio?.toFixed(1) || "0.0" }}</span>
      </div>

      <button
        class="favorite-btn"
        :class="{ favorited: isFavorite }"
        @click="toggleFavorite"
      >
        <span>{{ isFavorite ? '❤️' : '🤍' }}</span>
        {{ isFavorite ? 'Favorito' : 'Marcar como favorito' }}
      </button>
    </section>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import MapDetail from "@/components/MapDetail.vue";
import { useAuth } from "@/composables/useAuth";

const props = defineProps({
  site: { type: Object, required: true }
});

const showFull = ref(false);
const isFavorite = ref(props.site.favorito || false);

const { isAuthenticated, requireAuth } = useAuth();
const router = useRouter();

function toggleFavorite() {
  if (!requireAuth()) return; // redirige si no está logueado

  isFavorite.value = !isFavorite.value;

  // TODO: llamar a la API para persistir el cambio
  // await toggleFavoriteAPI(props.site.id, isFavorite.value);
}
</script>

<style scoped>
.site-detail-page {
  padding: 1rem;
  max-width: 1100px;
  margin: 0 auto;
}

.loading, .error {
  text-align: center;
  padding: 2rem;
  font-size: 1.1rem;
}

.error {
  color: #dc2626;
}

.content {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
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
</style>
