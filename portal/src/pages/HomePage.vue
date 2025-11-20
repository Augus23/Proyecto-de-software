<template>
  <div class="home-page">
    <!-- Hero opcional -->
    <HeroSection @search="onSearch" />

    <!-- Secciones destacadas -->
    <main class="container">
      <!-- Nueva sección de Favoritos (solo si está autenticado) -->
      <SectionGrid
        v-if="user"
        title="Mis favoritos"
        :sites="favoriteSites"
        :loading="loadingFavorites"
        :showViewAll="favoriteSites.length > 0"
        @view-all="goToFavorites"
      />

      <SectionGrid
        title="Más visitados"
        :sites="popularSites"
        :loading="loadingPopular"
        @view-all="goToList('popular_desc')"
      />

      <SectionGrid
        title="Recientes"
        :sites="sites"
        :loading="loading"
        @view-all="goToList('latest')"
      />

      <SectionGrid
        title="Mejor puntuados"
        :sites="bestSites"
        :loading="loadingBest"
        @view-all="goToList('rating-5-1')"
      />
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import HeroSection from "@/components/HeroSection.vue";
import SectionGrid from "@/components/SectionGrid.vue";
import { fetchSites } from "@/services/sitesService.js";
import { listUserFavorites } from "@/services/favoritesService.js";
import { user } from "@/services/authService";
import { useAuth } from "@/composables/useAuth";

const router = useRouter();
const sites = ref([]);
const loading = ref(false);
const page = ref(1);
const perPage = 6;
const popularSites = ref([]);
const loadingPopular = ref(false);
const bestSites = ref([]);
const loadingBest = ref(false);
const favoriteSites = ref([]);
const loadingFavorites = ref(false);
const { requireAuth } = useAuth();

async function loadSites({ pageNum = 1, q = null } = {}) {
  loading.value = true;
  try {
    const resp = await fetchSites({ page: pageNum, perPage, orderBy: "latest", name: q || undefined });
    sites.value = resp.items || [];
  } finally {
    loading.value = false;
  }
}

async function loadPopular() {
  loadingPopular.value = true;
  try {
    const resp = await fetchSites({ page: 1, perPage, orderBy: "popular_desc" });
    popularSites.value = resp.items || [];
  } finally {
    loadingPopular.value = false;
  }
}

async function loadBest() {
  loadingBest.value = true;
  try {
    const resp = await fetchSites({ page: 1, perPage, orderBy: "rating-5-1" });
    bestSites.value = resp.items || [];
  } finally {
    loadingBest.value = false;
  }
}

async function loadFavorites() {
  if (!user.value) return;
  
  loadingFavorites.value = true;
  try {
    const resp = await listUserFavorites(1, perPage);
    favoriteSites.value = resp.data || [];
  } catch (err) {
    console.error("Error cargando favoritos:", err);
    favoriteSites.value = [];
  } finally {
    loadingFavorites.value = false;
  }
}

// MODIFICADO: redirigir a SitesList con el término como filtro
function onSearch(term) {
  const value = (term || "").trim();
  router.push({
    name: "SitesList",
    query: {
      name: value || undefined,
      order_by: "latest",
      page: 1
    }
  }).catch(()=>{});
}

function goToList(orderBy = "latest") {
  router.push({ name: "SitesList", query: { order_by: orderBy } }).catch(()=>{});
}

function goToFavorites() {
  // Asegurar autenticación (por seguridad extra)
  if (!requireAuth(router.currentRoute.value.fullPath)) return;
  router.push({
    name: "SitesList",
    query: {
      favorites: 1,
      order_by: "latest",
      page: 1
    }
  }).catch(()=>{});
}

onMounted(() => {
  loadSites({ pageNum: page.value });
  loadFavorites(); 
  setTimeout(loadPopular, 250);
  setTimeout(loadBest, 400);
});
</script>

<style scoped>
.container {
  max-width: 1100px;
  margin: 0 auto;
  padding: 1rem;
}
.home-page {
  padding: 1rem 0;
}
</style>
