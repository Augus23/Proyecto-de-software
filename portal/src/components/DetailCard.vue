<template>
  <div class="content">
    <!-- Botón Volver: usar historial si existe, fallback a SitesList con query -->
    <a href="#" class="back-link" @click.prevent="goBack" role="button">
      <span class="arrow">←</span> Volver al listado
    </a>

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
      </div>

      <!-- Formulario integrado -->
      <div class="form-wrapper">
        <div v-if="!currentUser" class="auth-hint">
          <p>Para escribir una reseña, iniciá sesión.</p>
          <button class="btn-login-google" @click="loginWithGoogle">
            <svg class="google-icon" width="18" height="18" viewBox="0 0 18 18">
              <path fill="#4285F4" d="M17.64 9.2c0-.637-.057-1.251-.164-1.84H9v3.481h4.844c-.209 1.125-.843 2.078-1.796 2.717v2.258h2.908c1.702-1.567 2.684-3.875 2.684-6.615z"/>
              <path fill="#34A853" d="M9 18c2.43 0 4.467-.806 5.956-2.184l-2.908-2.258c-.806.54-1.837.86-3.048.86-2.344 0-4.328-1.584-5.036-3.711H.957v2.332C2.438 15.983 5.482 18 9 18z"/>
              <path fill="#FBBC05" d="M3.964 10.707c-.18-.54-.282-1.117-.282-1.707 0-.593.102-1.17.282-1.709V4.958H.957C.347 6.173 0 7.548 0 9c0 1.452.348 2.827.957 4.042l3.007-2.335z"/>
              <path fill="#EA4335" d="M9 3.58c1.321 0 2.508.454 3.44 1.345l2.582-2.58C13.463.891 11.426 0 9 0 5.482 0 2.438 2.017.957 4.958L3.964 7.29C4.672 5.163 6.656 3.58 9 3.58z"/>
            </svg>
            Iniciar sesión
          </button>
        </div>
        <Suspense v-else>
          <template #default>
            <ReviewForm
              :site-id="site.id"
              :existing-review="myReview"
              :current-user="currentUser"
              @saved="handleSaved"
              @deleted="handleDeleted"
            />
          </template>
          <template #fallback>
            <div>Cargando formulario…</div>
          </template>
        </Suspense>
      </div>

      <!-- Lista de reseñas aprobadas -->
      <Suspense>
        <template #default>
          <ReviewList :siteId="site.id" ref="listRef" />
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
import { checkFavorite, addFavorite, removeFavorite } from "@/services/favoritesService";
import { getMyReview } from "@/services/reviewsService.js";
import ImageCarousel from "@/components/ImageCarousel.vue";
import SiteHeader from "@/components/SiteHeader.vue";
import SiteDescription from "@/components/SiteDescription.vue";
import SiteRating from "@/components/SiteRating.vue";

const MapDetail = defineAsyncComponent(() => import("@/components/MapDetail.vue"));
const ReviewList = defineAsyncComponent(() => import("@/components/ReviewList.vue"));
const ReviewForm = defineAsyncComponent(() => import("@/components/ReviewForm.vue"));

const props = defineProps({
  site: { type: Object, required: true }
});

const isFavorite = ref(false);
const isLoadingFavorite = ref(false);
const { requireAuth } = useAuth();
const router = useRouter();
const currentUser = user; // ref proveniente de authService
const listRef = ref(null);
const myReview = ref(null);

// Login con Google (mismo flujo que navbar, con redirect a la ruta actual)
function loginWithGoogle() {
  const redirect = router.currentRoute.value.fullPath;
  // use the centralized requireAuth/login flow so host and params stay consistent
  requireAuth(redirect);
}

// Go back to previous page when possible, otherwise fallback to SitesList
function goBack() {
  try {
    // If there's a meaningful history length, go back (preserves previous URL and its query)
    if (window.history && window.history.length > 1) {
      router.back();
      return;
    }
  } catch (e) {
    // ignore and fallback
  }

  // fallback: navigate to SitesList keeping current query (often carried from the list)
  const q = router.currentRoute.value?.query || {};
  router.push({ name: "SitesList", query: q }).catch(() => {});
}

/* ✅ Función helper para construir URLs (IGUAL QUE EN SITECARD) */
function buildImageUrl(url) {
  if (!url) return null;
  
  // Si ya es URL completa, devolverla
  if (url.startsWith('http://') || url.startsWith('https://')) {
    return url;
  }
  
  // Si es ruta relativa, construir URL de MinIO
  return `https://minio.proyecto2025.linti.unlp.edu.ar/grupo07/${url}`;
}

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
      url: buildImageUrl(i.url || i.path) || "/placeholder.jpg",  // ✅ Usar helper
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
  if (currentUser.value) loadMyReview();
});

/* Vigilar cambios en el usuario */
watch(() => user.value, (newValue) => {
  if (newValue) {
    checkFavoriteStatus();
    loadMyReview();
  } else {
    isFavorite.value = false;
    myReview.value = null;
  }
});

/* Vigilar cambios en el ID del sitio */
watch(() => props.site.id, () => {
  checkFavoriteStatus();
  loadMyReview();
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

async function loadMyReview() {
  myReview.value = null;
  if (!currentUser.value) return;
  try {
    const resp = await getMyReview(props.site.id);
    myReview.value = resp?.review ?? null;
  } catch (e) {
    console.error('Error cargando mi reseña:', e);
  }
}

function handleSaved(reviewObj) {
  myReview.value = reviewObj;
  listRef.value?.reload?.();
}

function handleDeleted() {
  myReview.value = null;
  listRef.value?.reload?.();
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

.form-wrapper { margin-bottom: 1rem; }
.auth-hint { border:1px dashed #94a3b8; border-radius:8px; padding:.9rem; font-size:.85rem; background:#f8fafc; color:#334155; }
.btn-login-google { display:inline-block; margin-top:.6rem; background:#fff; border:1px solid #d1d5db; color:#111827; padding:.45rem .9rem; border-radius:6px; text-decoration:none; font-weight:500; }
.btn-login-google:hover { background:#f3f4f6; }

@media (max-width: 720px) {
  .back-link { width: 100%; justify-content: center; }
}

/* Ensure exact centering and spacing on small devices */
@media (max-width: 480px) {
  .back-link {
    /* Make back-link a centered block with constrained width so it
       visually aligns with cards and other content on small screens */
    display: block;
    width: auto;
    max-width: calc(100% - 2rem);
    margin: 0.6rem auto;
    padding: 0.65rem 1rem;
    justify-content: center;
    text-align: center;
    box-shadow: 0 2px 8px rgba(14, 165, 233, 0.18);
  }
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
    /* ensure comfortable tap target on small tablets */
    display: block;
    width: auto;
    max-width: calc(100% - 2rem);
    margin: 0.5rem auto;
    padding: 0.75rem 1rem;
    font-size: 1rem;
    text-align: center;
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
