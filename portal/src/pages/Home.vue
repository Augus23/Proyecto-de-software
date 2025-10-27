<template>
  <div class="home-container">
    <!-- Hero opcional -->
    <HeroSection @search="handleSearch" />

    <!-- Secciones destacadas -->
    <SectionGrid
      title="Más visitados"
      :sites="mostVisited"
      :loading="loading.mostVisited"
      @view-all="() => goToList('visitas')"
    />
    <SectionGrid
      title="Mejor puntuados"
      :sites="bestRated"
      :loading="loading.bestRated"
      @view-all="() => goToList('puntuacion')"
    />
    <SectionGrid
      title="Recientemente agregados"
      :sites="recentlyAdded"
      :loading="loading.recent"
      @view-all="() => goToList('recientes')"
    />
    <SectionGrid
      v-if="isLoggedIn"
      title="Favoritos"
      :sites="favorites"
      :loading="loading.favorites"
      @view-all="() => goToList('favoritos')"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import HeroSection from "@/components/HeroSection.vue";
import SectionGrid from "@/components/SectionGrid.vue";
import { fetchSites } from "@/services/sitesService.js";
import { useRouter } from "vue-router";

const router = useRouter();
const isLoggedIn = false; // luego se puede conectar con Auth real

const mostVisited = ref([]);
const bestRated = ref([]);
const recentlyAdded = ref([]);
const favorites = ref([]);

const loading = ref({
  mostVisited: true,
  bestRated: true,
  recent: true,
  favorites: true,
});

async function loadSections() {
  mostVisited.value = await fetchSites("mostVisited");
  loading.value.mostVisited = false;

  bestRated.value = await fetchSites("bestRated");
  loading.value.bestRated = false;

  recentlyAdded.value = await fetchSites("recent");
  loading.value.recent = false;

  if (isLoggedIn) {
    favorites.value = await fetchSites("favorites");
    loading.value.favorites = false;
  }
}

function goToList(filter) {
  router.push({ name: "Listado", query: { filter } });
}

function handleSearch(term) {
  router.push({ name: "Listado", query: { search: term } });
}

onMounted(loadSections);
</script>

<style scoped>
.home-container {
  display: flex;
  flex-direction: column;
  gap: 2rem;
  padding: 1rem;
}
</style>
