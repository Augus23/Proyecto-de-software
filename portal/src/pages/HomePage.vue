<template>
  <div class="home-page">
    <!-- Hero opcional -->
    <HeroSection @search="onSearch" />

    <!-- Secciones destacadas -->
    <main class="container">
      <SectionGrid
        title="Recientes"
        :sites="sites"
        :loading="loading"
        @view-all="goToList('latest')"
      />

      <SectionGrid
        title="Más visitados"
        :sites="popularSites"
        :loading="loadingPopular"
        @view-all="goToList('popular')"
      />

      <SectionGrid
        title="Mejor puntuados"
        :sites="bestSites"
        :loading="loadingBest"
        @view-all="goToList('best')"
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

const router = useRouter();
const sites = ref([]);
const loading = ref(false);
const page = ref(1);
const perPage = 6;

// sección "Más visitados"
const popularSites = ref([]);
const loadingPopular = ref(false);

// nueva sección "Mejor puntuados"
const bestSites = ref([]);
const loadingBest = ref(false);

async function loadSites({ pageNum = 1, q = null } = {}) {
  loading.value = true;
  try {
    const items = await fetchSites({ page: pageNum, perPage, orderBy: "latest", name: q || undefined });
    sites.value = items || [];
  } finally {
    loading.value = false;
  }
}

async function loadPopular() {
  loadingPopular.value = true;
  try {
    popularSites.value = await fetchSites({ page: 1, perPage, orderBy: "popular" });
  } finally {
    loadingPopular.value = false;
  }
}

async function loadBest() {
  loadingBest.value = true;
  try {
    bestSites.value = await fetchSites({ page: 1, perPage, orderBy: "best" });
  } finally {
    loadingBest.value = false;
  }
}

function onSearch(term) {
  page.value = 1;
  loadSites({ pageNum: 1, q: term });
}

function goToList(orderBy) {
  return () => {
    const q = {};
    if (orderBy) q.order_by = orderBy;
    router.push({ name: "SitesList", query: q });
  };
}

onMounted(() => {
  loadSites({ pageNum: page.value });
  // carga perezosa de "Más visitados"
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
