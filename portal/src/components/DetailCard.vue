<template>
  <div class="content">
    <!-- Botón Volver -->
    <router-link :to="{ name: 'SitesList', query: $route.query }" class="back-link">
      <span class="arrow">←</span> Volver al listado
    </router-link>

    <!-- Encabezado con botón de favorito -->
    <SiteHeader
      :title="site.name"
      :city="site.city"
      :province="site.province"
      :conservation="site.state_of_conservation"
      :isFavorite="isFavorite"
      @toggle-favorite="toggleFavorite"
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

    <!-- Calificación (SIN botón de favorito) -->
    <SiteRating
      :rating="site.puntaje_promedio || site.avg_rating || 0"
      :reviewsCount="site.reviews_count || 0"
      :siteViews="site.visitas || 0"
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
import { ref, computed, defineAsyncComponent, onMounted, watch } from "vue";
import { useRouter } from "vue-router";
import { useAuth } from "@/composables/useAuth";
import { user } from "@/services/authService";
import { buildPublicImageUrl } from "@/utils/minio.js";
import { checkFavorite, addFavorite, removeFavorite } from "@/services/favoritesService";
import ImageCarousel from "@/components/ImageCarousel.vue";
import SiteHeader from "@/components/SiteHeader.vue";
import SiteDescription from "@/components/SiteDescription.vue";
import SiteRating from "@/components/SiteRating.vue";

const MapDetail = defineAsyncComponent(() => import("@/components/MapDetail.vue"));
const ReviewList = defineAsyncComponent(() => import("@/components/ReviewList.vue"));

const props = defineProps({
  site: { type: Object, required: true }
});

const isFavorite = ref(false);
const isLoadingFavorite = ref(false);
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

/* Función para verificar favorito */
async function checkFavoriteStatus() {
  if (!user.value) {
    isFavorite.value = false;
    return;
  }
  
  try {
    const result = await checkFavorite(props.site.id);
    isFavorite.value = result.is_favorite;
  } catch (error) {
    console.error("Error verificando favorito:", error);
    isFavorite.value = false;
  }
}

/* Verificar estado de favorito al montar */
onMounted(() => {
  checkFavoriteStatus();
});

/* Vigilar cambios en el usuario */
watch(() => user.value, (newValue) => {
  if (newValue) {
    checkFavoriteStatus();
  } else {
    isFavorite.value = false;
  }
});

/* Vigilar cambios en el ID del sitio */
watch(() => props.site.id, () => {
  checkFavoriteStatus();
});

/* Favoritos */
async function toggleFavorite() {
  if (!requireAuth()) return;
  
  if (isLoadingFavorite.value) return;
  
  isLoadingFavorite.value = true;
  const previousState = isFavorite.value;
  
  try {
    if (isFavorite.value) {
      await removeFavorite(props.site.id);
      isFavorite.value = false;
    } else {
      await addFavorite(props.site.id);
      isFavorite.value = true;
    }
  } catch (error) {
    console.error("Error al actualizar favorito:", error);
    isFavorite.value = previousState;
    alert("Error al actualizar favorito. Por favor, intenta de nuevo.");
  } finally {
    isLoadingFavorite.value = false;
  }
}

function openReviewForm() {
  const targetRoute = router.resolve({
    name: "SiteReviews",
    params: { siteId: props.site.id }
  }).fullPath;

  if (!requireAuth(targetRoute)) return;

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
.back-link .arrow { font-size: 1.2rem; transition: transform 0.3s ease; }
.back-link:hover .arrow { transform: translateX(-3px); }

/* Tags */
.tags-section {
  background: #fff;
  padding: 1.25rem;
  border-radius: 0.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}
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

.reviews-section {
  background: #fff;
  padding: 1.25rem;
  border-radius: 0.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}
.reviews-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.75rem;
  gap: 1rem;
  flex-wrap: wrap;
}
.reviews-header h2 {
  font-size: 1.5rem;
  color: #111827;
  margin: 0;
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
  white-space: nowrap;
}
.add-review-btn:hover { 
  background: linear-gradient(135deg, #2563EB 0%, #0891B2 100%);
  transform: translateY(-2px);
}

/* RESPONSIVE */
@media (max-width: 768px) {
  .content {
    padding: 0.75rem;
    gap: 1.25rem;
  }
  
  .hero-image {
    max-width: 100%;
    border-radius: 8px;
  }
  
  .no-images {
    height: 200px;
    font-size: 1rem;
  }
  
  .back-link {
    width: 100%;
    justify-content: center;
    padding: 0.75rem 1rem;
    font-size: 1rem;
  }
  
  .map-section h2,
  .tags-section h2,
  .reviews-header h2 {
    font-size: 1.25rem;
  }
  
  .reviews-header {
    flex-direction: column;
    align-items: stretch;
  }
  
  .add-review-btn {
    width: 100%;
    justify-content: center;
  }
}

@media (max-width: 480px) {
  .content {
    padding: 0.5rem;
    gap: 1rem;
  }
  
  .tag {
    font-size: 0.85rem;
    padding: 0.4rem 0.65rem;
  }
  
  .back-link {
    padding: 0.65rem 1rem;
    font-size: 0.95rem;
  }
}
</style>
