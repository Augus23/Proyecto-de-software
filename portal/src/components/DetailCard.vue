<template>
  <div class="content">
    <!-- Botón Volver -->
    <router-link :to="{ name: 'SitesList', query: $route.query }" class="back-link">
      <span class="arrow">←</span> Volver al listado
    </router-link>

    <!-- Encabezado -->
    <SiteHeader
      :title="site.name"
      :city="site.city"
      :province="site.province"
      :conservation="site.state_of_conservation"
    />

    <!-- Imágenes -->
    <section class="images-section" v-if="allImages.length">
      <div class="hero-image">
        <img :src="cover.url" :alt="cover.alt" />
      </div>
      <ImageCarousel
        v-if="carouselImages.length"
        :images="carouselImages"
        :slideWidth="200"
        :autoPlay="carouselImages.length > 1"
        :interval="5000"
      />
    </section>
    <section class="images-section" v-else>
      <div class="no-images">📷 Este sitio no tiene imágenes disponibles.</div>
    </section>

    <!-- Descripción -->
    <SiteDescription
      :shortDescription="site.short_description"
      :fullDescription="site.description"
    />

    <!-- Mapa -->
    <section class="map-section">
      <h2>Ubicación</h2>
      <Suspense>
        <template #default>
          <MapDetail :sitio="site" />
        </template>
        <template #fallback>
          <div style="height:240px;background:#f3f4f6;border-radius:8px"></div>
        </template>
      </Suspense>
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
    <SiteRating
      :rating="site.puntaje_promedio || site.avg_rating || 0"
      :reviewsCount="site.reviews_count || 0"
      :isFavorite="isFavorite"
      @toggle-favorite="toggleFavorite"
    />

    <!-- Reseñas -->
    <section class="reviews-section">
      <div class="reviews-header">
        <h2>Reseñas</h2>
        <button class="add-review-btn" @click="openReviewForm">
          Agregar reseña
        </button>
      </div>
      <Suspense>
        <template #default>
          <ReviewList :siteId="site.id" />
        </template>
        <template #fallback>
          <div>Cargando reseñas…</div>
        </template>
      </Suspense>
    </section>
  </div>
</template>

<script setup>
import { ref, computed, defineAsyncComponent, onMounted } from "vue";
import { useRouter } from "vue-router";
import { useAuth } from "@/composables/useAuth";
import ReviewList from "@/components/ReviewList.vue";
import { addFavorite, removeFavorite, checkFavorite } from '@/services/favoritesService';
import { user } from '@/services/authService';
import { buildPublicImageUrl } from "@/utils/minio.js";
import ImageCarousel from "@/components/ImageCarousel.vue";
import SiteHeader from "@/components/SiteHeader.vue";
import SiteDescription from "@/components/SiteDescription.vue";
import SiteRating from "@/components/SiteRating.vue";

const MapDetail = defineAsyncComponent(() => import("@/components/MapDetail.vue"));
const ReviewList = defineAsyncComponent(() => import("@/components/ReviewList.vue"));

const props = defineProps({
  site: { type: Object, required: true }
});

const isFavorite = ref(props.site.favorito || false);
const { requireAuth } = useAuth();
const router = useRouter();

/* Imagenes */
const rawImages = computed(() => {
  const arr = props.site.images || [];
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
      alt: props.site.name || "imagen sitio"
    }))
    .sort((a,b) => a.order - b.order)
);

const cover = computed(() =>
  allImages.value.find(i => i.portrait) ||
  allImages.value[0] ||
  { url: "/placeholder.jpg", alt: "sin imagen" }
);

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
  // Construir la ruta destino (reseñas del sitio)
  const targetRoute = router.resolve({
    name: "SiteReviews",
    params: { siteId: props.site.id }
  }).fullPath;

  // Si no está autenticado, enviar esa ruta como redirect
  if (!requireAuth(targetRoute)) return;

  // Ya autenticado, navegar directamente
  router.push(targetRoute);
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
  max-width: 600px;
  aspect-ratio: 1 / 1;
  margin: 0 auto;
  background: #e5e7eb;
  border-radius: 12px;
  overflow: hidden;
  display: block;
  position: relative;
}
.hero-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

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
.back-link .arrow { font-size: 1.2rem; transition: transform 0.3s ease; }
.back-link:hover .arrow { transform: translateX(-3px); }

/* Tags */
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

@media (max-width: 720px) {
  .back-link { width: 100%; justify-content: center; }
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
