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

      <!-- Carrusel -->
      <div class="carousel" v-if="carouselImages.length">
        <button class="nav prev" @click="prev" aria-label="Imagen anterior">‹</button>
        <div class="viewport">
          <div
            class="track"
            :style="{ transform: `translateX(-${currentIndex * slideWidth}px)` }"
          >
            <div
              v-for="img in carouselImages"
              :key="img.id"
              class="slide"
              :style="{ width: slideWidth + 'px' }"
            >
              <img :src="img.url" :alt="img.alt" loading="lazy" />
            </div>
          </div>
        </div>
        <button class="nav next" @click="next" aria-label="Imagen siguiente">›</button>

        <div class="dots">
          <button
            v-for="(img, i) in carouselImages"
            :key="img.id || i"
            :class="['dot', { active: i === currentIndex }]"
            @click="go(i)"
            :aria-label="`Ir a imagen ${i + 1} de ${carouselImages.length}`"
          >
            <span aria-hidden="true"></span>
          </button>
        </div>

      </div>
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
import { ref, computed, onMounted, onBeforeUnmount } from "vue";
import { useRouter } from "vue-router";
import MapDetail from "@/components/MapDetail.vue";
import { useAuth } from "@/composables/useAuth";
import ReviewList from "@/components/ReviewList.vue";
import { buildPublicImageUrl } from "@/utils/minio.js";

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

/* Carrusel */
const currentIndex = ref(0);
const slideWidth = 150; // px ancho fijo (puedes ajustar)

function next() {
  if (!carouselImages.value.length) return;
  currentIndex.value =
    (currentIndex.value + 1) % carouselImages.value.length;
}
function prev() {
  if (!carouselImages.value.length) return;
  currentIndex.value =
    (currentIndex.value - 1 + carouselImages.value.length) %
    carouselImages.value.length;
}
function go(i) {
  if (i >= 0 && i < carouselImages.value.length) currentIndex.value = i;
}

/* Auto-play opcional (comentar si no se quiere) */
let timer = null;
onMounted(() => {
  if (carouselImages.value.length > 1) {
    timer = setInterval(next, 5000);
  }
});
onBeforeUnmount(() => {
  if (timer) clearInterval(timer);
});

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

/* Carrusel */
/* espacio para los botones dentro del carrusel */
.carousel {
  position: relative;
  background: #fff;
  border: 1px solid #e5e7eb;
  padding: .75rem .75rem 1.75rem;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0,0,0,.06);
  overflow: visible; /* permitir que los botones sobresalgan */
}

/* dejo espacio lateral dentro de la viewport para que no se tapen las slides */
.viewport {
  overflow-x: auto;     /* scroll horizontal */
  overflow-y: hidden;
  width: 100%;
  padding: 0 56px;
  box-sizing: border-box;
}


/* Contenedor interno del carrusel */
.track {
  display: flex;       /* en fila */
  flex-wrap: nowrap;   /* no saltar */
  transition: transform 0.3s ease; /* por si movés con JS */
}

/* botones por encima de todo */
.nav {
  position: absolute;
  top: calc(50% - 18px);
  width: 36px;
  height: 36px;
  border: none;
  background: rgba(0,0,0,.35);
  color: #fff;
  font-size: 20px;
  border-radius: 50%;
  cursor: pointer;
  display:flex;
  align-items:center;
  justify-content:center;
  backdrop-filter: blur(2px);
  transition: background .2s;
  z-index: 20;            /* <<< importante */
}

/* ajusto posición para que queden fuera del contenido y centrados verticalmente */
.nav.prev { left: 12px; }
.nav.next { right: 12px; }

/* Reduce posibilidad de interacción involuntaria con la imagen debajo del botón */
.nav { pointer-events: auto; }

/* Slides: definimos un ancho fijo que se respeta en JS */
.slide {
  flex: 0 0 auto;
  width: 200px;   /* <-- Mantener coherencia con slideWidth en JS */
  height: 140px;
  border-radius: 8px;
  background: #f3f4f6;
  overflow: hidden;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}
.slide img {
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


.nav {
  position: absolute;
  top: calc(50% - 18px);
  width: 36px;
  height: 36px;
  border: none;
  background: rgba(0,0,0,.35);
  color: #fff;
  font-size: 20px;
  border-radius: 50%;
  cursor: pointer;
  display:flex;
  align-items:center;
  justify-content:center;
  backdrop-filter: blur(2px);
  transition: background .2s;
}
.nav:hover { background: rgba(0,0,0,.55); }
.nav.prev { left: 8px; }
.nav.next { right: 8px; }

.dots {
  position: absolute;
  left: 0;
  bottom: .4rem;
  width: 100%;
  display:flex;
  justify-content:center;
  gap:.4rem;
}
.dot {
  width:10px;
  height:10px;
  border-radius:50%;
  background:#d1d5db;
  border:none;
  cursor:pointer;
  transition: background .25s, transform .25s;
}
.dot.active {
  background:#0EA5E9;
  transform: scale(1.25);
}

.dots button span {
  display: none;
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
