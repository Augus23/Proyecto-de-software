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
        @view-all="goToList"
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

async function loadSites({ pageNum = 1, q = null } = {}) {
  loading.value = true;
  try {
    const items = await fetchSites({ page: pageNum, perPage, orderBy: "latest", name: q || undefined });
    sites.value = items || [];
  } finally {
    loading.value = false;
  }
}

function onSearch(term) {
  // busca por nombre en la API
  page.value = 1;
  loadSites({ pageNum: 1, q: term });
}

function goToList() {
  // redirige al listado público, ajusta la ruta si la tienes diferente
  router.push({ name: "SitesList" });
}

onMounted(() => {
  loadSites({ pageNum: page.value });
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
