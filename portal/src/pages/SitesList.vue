<template>
  <div class="sites-list-page">
    <header class="topbar">
      <h1>Buscar sitios</h1>
      <div class="search-row">
        <input v-model="q" @keydown.enter="applySearch" placeholder="Buscar por nombre o descripción" />
        <button @click="applySearch">Buscar</button>
        <button class="btn-clear" @click="resetFilters">Limpiar</button>
      </div>

      <button class="filters-toggle" @click="showFilters = !showFilters">
        Filtros
      </button>

      <div v-if="showFilters" class="filters-accordion">
        <label>Ciudad
          <input v-model="city" placeholder="Ej: La Plata" />
        </label>
        <label>Provincia
          <select v-model="province">
            <option value="">(Todas)</option>
            <option value="Buenos Aires">Buenos Aires</option>
            <option value="Santa Fe">Santa Fe</option>
            <option value="Río Negro">Río Negro</option>
          </select>
        </label>
        <label>Tags (coma-sep)
          <input v-model="tagsText" placeholder="historico,cultural" />
        </label>
        <label>
          <input type="checkbox" v-model="favorites" /> Favoritos
        </label>
        <label>Orden
          <select v-model="orderBy">
            <option value="latest">Recientes (fecha desc)</option>
            <option value="latest_asc">Recientes (fecha asc)</option>
            <option value="name_asc">Nombre A→Z</option>
            <option value="name_desc">Nombre Z→A</option>
            <option value="best">Mejor puntuados</option>
            <option value="popular">Más visitados</option>
          </select>
        </label>
        <button @click="applyFilters">Aplicar</button>
      </div>
    </header>

    <main>
      <div class="results-meta">
        <div>{{ metaText }}</div>
      </div>

      <div class="grid">
        <SiteCard v-for="s in items" :key="s.id" :site="s" />
      </div>

      <div class="pagination">
        <button :disabled="page <= 1" @click="goToPage(page - 1)">Anterior</button>
        <span>Página {{ page }} / {{ totalPages }}</span>
        <button :disabled="page >= totalPages" @click="goToPage(page + 1)">Siguiente</button>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import SiteCard from "@/components/SiteCard.vue";
import { fetchSites } from "@/services/sitesService.js";

const route = useRoute();
const router = useRouter();

const items = ref([]);
const meta = ref({ page: 1, per_page: 12, total: 0 });
const loading = ref(false);

// local states mapped to query params
const q = ref(route.query.name || route.query.q || "");
const city = ref(route.query.city || "");
const province = ref(route.query.province || "");
const tagsText = ref((route.query.tags && Array.isArray(route.query.tags)) ? route.query.tags.join(",") : (route.query.tags || ""));
const favorites = ref(route.query.favorites === "1" || route.query.favorites === "true");
const orderBy = ref(route.query.order_by || "latest");
const page = ref(parseInt(route.query.page || "1", 10) || 1);
const perPage = ref(parseInt(route.query.per_page || "12", 10) || 12);

const showFilters = ref(false);

const tags = computed(() => tagsText.value ? tagsText.value.split(",").map(t => t.trim()).filter(Boolean) : []);

const totalPages = computed(() => Math.max(1, Math.ceil((meta.value.total || 0) / meta.value.per_page)));

const metaText = computed(() => {
  return `${meta.value.total || 0} resultados — página ${meta.value.page || 1}`;
});

async function load() {
  loading.value = true;
  try {
    const resp = await fetchSites({
      page: page.value,
      perPage: perPage.value,
      orderBy: orderBy.value,
      name: q.value || undefined,
      city: city.value || undefined,
      province: province.value || undefined,
      tags: tags.value.length ? tags.value : undefined,
      favorites: favorites.value ? true : undefined
    });
    items.value = resp.items;
    meta.value = resp.meta;
  } catch (err) {
    console.error("fetchSites error", err);
    items.value = [];
    meta.value = { page: page.value, per_page: perPage.value, total: 0 };
  } finally {
    loading.value = false;
  }
}

function pushQuery() {
  const qp = {
    page: page.value,
    per_page: perPage.value,
    order_by: orderBy.value
  };
  if (q.value) qp.name = q.value;
  if (city.value) qp.city = city.value;
  if (province.value) qp.province = province.value;
  if (tags.value.length) qp.tags = tags.value.join(",");
  if (favorites.value) qp.favorites = "1";
  router.replace({ name: route.name || "SitesList", query: qp }).catch(()=>{});
}

function applySearch() {
  page.value = 1;
  pushQuery();
  load();
}
function applyFilters() {
  page.value = 1;
  pushQuery();
  load();
}
function resetFilters() {
  q.value = "";
  city.value = "";
  province.value = "";
  tagsText.value = "";
  favorites.value = false;
  orderBy.value = "latest";
  page.value = 1;
  pushQuery();
  load();
}
function goToPage(p) {
  page.value = p;
  pushQuery();
  load();
}

// react to back/forward changes
watch(() => route.query, (nv) => {
  // sync local state from query (keeps back button working)
  q.value = nv.name || nv.q || "";
  city.value = nv.city || "";
  province.value = nv.province || "";
  tagsText.value = nv.tags || "";
  favorites.value = nv.favorites === "1" || nv.favorites === "true";
  orderBy.value = nv.order_by || "latest";
  page.value = parseInt(nv.page || "1", 10) || 1;
  perPage.value = parseInt(nv.per_page || "12", 10) || 12;
  load();
}, { immediate: true });

onMounted(() => {
  // initial load done in watcher via immediate: true
});
</script>

<style scoped>
.sites-list-page { padding: 1rem; }
.topbar { display:flex; flex-direction:column; gap:0.5rem; }
.search-row { display:flex; gap:0.5rem; }
.search-row input { flex:1; padding:0.5rem; }
.filters-toggle { display:block; margin-top:0.5rem; }
.filters-accordion { display:flex; flex-direction:column; gap:0.5rem; margin-top:0.5rem; }

.grid {
  display:grid;
  grid-template-columns: 1fr;
  gap:0.75rem;
  margin-top:1rem;
}
/* tablet/desktop */
@media(min-width:720px){
  .grid { grid-template-columns: repeat(2, 1fr); }
}
@media(min-width:1024px){
  .grid { grid-template-columns: repeat(3, 1fr); }
}
.pagination { display:flex; justify-content:center; gap:1rem; margin:1rem 0; align-items:center; }
.btn-clear { background:transparent; border:1px solid #e5e7eb; padding:0.3rem 0.6rem; border-radius:6px; }
</style>