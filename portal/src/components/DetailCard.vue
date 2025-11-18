<template>
  <div class="content">
    <!-- Botón Volver -->
    <router-link :to="{ name: 'SitesList', query: $route.query }" class="back-link">
      <span class="arrow">←</span> Volver al listado
    </router-link>

    <!-- Encabezado -->
    <header class="site-header">
      <h1>{{ site.name || site.nombre }}</h1>
      <p class="location">{{ site.city || site.ciudad }}, {{ site.province || site.provincia }}</p>
      <span class="chip" :class="`chip-${(site.state_of_conservation || site.estado_conservacion)?.toLowerCase()}`">
        {{ site.state_of_conservation || site.estado_conservacion }}
      </span>
    </header>

    <!-- Imágenes (portada + carrusel) -->
    <section class="images-section" v-if="allImages.length">
      <!-- Portada -->
      <div class="hero-image">
        <img :src="cover.url" :alt="cover.alt" />
      </div>

      <!-- Carrusel extraído -->
      <ImageCarousel
        v-if="carouselImages.length"
        :images="carouselImages"
        :slideWidth="200"
        :autoPlay="carouselImages.length > 1"
        :interval="5000"
      />
    </section>

    <!-- ⚠️ Si no hay imágenes -->
    <section class="images-section" v-else>
      <div class="no-images">
        📷 Este sitio no tiene imágenes disponibles.
      </div>
    </section>


    <!-- Descripción -->
    <section class="description-section">
      <h2>Descripción</h2>
      <p>{{ showFull ? (site.description || site.descripcion_completa) : (site.short_description || site.descripcion_breve) }}</p>
      <button
        class="toggle-btn"
        @click="showFull = !showFull"
        :aria-expanded="showFull.toString()"
      >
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
      <div v-if="(site.tags && site.tags.length)" class="tags-list">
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
            :class="{ filled: n <= Math.round(site.puntaje_promedio || site.avg_rating || 0) }"
          >
            {{ n <= Math.round(site.puntaje_promedio || site.avg_rating || 0) ? "★" : "☆" }}
          </span>
        </div>
        <p class="reviews-count">
          {{ site.reviews_count || 0 }} reseña{{ (site.reviews_count || 0) === 1 ? '' : 's' }}
        </p>
      </div>
      <button
        class="favorite-btn"
        :class="{ favorited: isFavorite }"
        @click="toggleFavorite"
        :aria-pressed="isFavorite.toString()"
        :aria-label="isFavorite ? 'Quitar de favoritos' : 'Marcar como favorito'"
      >
        <span aria-hidden="true">{{ isFavorite ? '❤️' : '🤍 Favorito' }}</span>
        <span class="sr-only">
          {{ isFavorite ? 'Quitar de favoritos' : 'Marcar como favorito' }}
        </span>
      </button>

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
import { ref, computed } from "vue";
import { useRouter } from "vue-router";
import MapDetail from "@/components/MapDetail.vue";
import { useAuth } from "@/composables/useAuth";
import ReviewList from "@/components/ReviewList.vue";
import { buildPublicImageUrl } from "@/utils/minio.js";
import ImageCarousel from "@/components/ImageCarousel.vue";

const props = defineProps({
  site: { type: Object, required: true }
});

const showFull = ref(false);
const isFavorite = ref(props.site.favorito || false);
const { requireAuth } = useAuth();
const router = useRouter();

/* Imagenes */
const rawImages = computed(() => {
  // acepta site.images / site.imagenes
  const arr = props.site.images || props.site.imagenes || [];
  return Array.isArray(arr) ? arr : [];
});

const allImages = computed(() =>
  rawImages.value
    .filter(i => i && (i.url || i.path))
    .map(i => ({
      id: i.id,
      url: buildPublicImageUrl(i.url || i.path) || "/placeholder.jpg",
      portrait: !!i.portrait,
      order: i.order ?? 999,
      alt: props.site.name || props.site.nombre || "imagen sitio"
    }))
    .sort((a,b) => a.order - b.order)
);

const cover = computed(() => {
  return (
    allImages.value.find(i => i.portrait) ||
    allImages.value[0] ||
    { url: "/placeholder.jpg", alt: "sin imagen" }
  );
});

const carouselImages = computed(() =>
  allImages.value.filter(i => i.id !== cover.value.id)
);

/* Favoritos / reseñas */
function toggleFavorite() {
  if (!requireAuth()) return;
  isFavorite.value = !isFavorite.value;
  // TODO: API
}
function openReviewForm() {
  if (!requireAuth()) return;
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

/* Portada */
.hero-image {
  width: 100%;
  max-width: 600px;      /* opcional: ancho máximo en pantallas grandes */
  aspect-ratio: 1 / 1;   /* fuerza la proporción cuadrada */
  margin: 0 auto;        /* centra horizontalmente */
  background: #e5e7eb;
  border-radius: 12px;
  overflow: hidden;
  display: block;
  position: relative;
}

.hero-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;     /* recorta sin deformar */
  display: block;
}

/* Eliminado: estilos del carrusel, ahora están en ImageCarousel.vue */

.no-images {
  width: 100%;
  height: 300px;
  background: #f3f4f6;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #6b7280;
  font-size: 1.1rem;
  font-style: italic;
}


.map-section {
  background: #fff;
  padding: 1.25rem;
  border-radius: 0.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.map-section h2 {
  margin: 0 0 0.75rem;
  font-size: 1.5rem;
  color: #111827;
}


/* Botón Volver */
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
.back-link .arrow { font-size: 1.2rem; transition: transform 0.3s ease; }
.back-link:hover .arrow { transform: translateX(-3px); }

/* Header (resto igual) */
.site-header h1 {
  font-size: 2rem;
  margin: 0 0 0.5rem;
  color: #111827;
}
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
.chip-bueno { background: #d1fae5; color: #065f46; }
.chip-regular { background: #fef3c7; color: #92400e; }
.chip-malo { background: #fee2e2; color: #991b1b; }

/* Descripción / resto se mantiene */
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

/* Tags / rating / reviews (igual que antes) */
.tags-section h2 { font-size: 1.25rem; margin: 0 0 0.75rem; color: #111827; }
.tags-list { display: flex; flex-wrap: wrap; gap: 0.5rem; }
.tag {
  display: inline-block;
  padding: 0.5rem 0.75rem;
  background: #dbeafe;
  color: #1e40af;
  border-radius: 1rem;
  font-size: 0.9rem;
  font-weight: 500;
  text-decoration: none;
  cursor: pointer;
  transition: background 0.2s;
}
.tag:hover { background: #bfdbfe; }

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
.rating-info h2 { font-size: 1.25rem; margin: 0 0 0.5rem; color: #111827; }
.stars { font-size: 1.5rem; color: #d1d5db; }
.stars .filled { color: #fbbf24; }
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
.favorite-btn:hover { background: #fb7185; transform: translateY(-2px); }
.favorite-btn.favorited { background: #f87171; color: white; }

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
.add-review-btn:hover { background: #111827; }
.reviews-count { font-size: 0.95rem; color: #6b7280; margin-top: 0.25rem; }

/* Utilizado para accesibilidad: contenido solo visible para lectores de pantalla */
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}


/* Responsive */
@media (max-width: 720px) {
  .site-header h1 { font-size: 1.5rem; }
  .rating-section { flex-direction: column; align-items: flex-start; }
  .favorite-btn { width: 100%; justify-content: center; }
  .back-link { width: 100%; justify-content: center; }
  .nav.prev, .nav.next { top: calc(50% - 16px); }
  .slide { height: 90px; }
}
</style>
