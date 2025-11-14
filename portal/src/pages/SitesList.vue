<template>
  <div class="sites-list-page">
    <header class="topbar">
      <h1>Buscar sitios</h1>

      <div class="search-row">
        <input
          v-model="q"
          @keydown.enter="applySearch"
          placeholder="Buscar por nombre o descripción"
        />
        <button @click="applySearch">Buscar</button>
        <button class="btn-clear" @click="resetFilters">Limpiar</button>

        <div class="sort-control" title="Ordenar resultados">
          <label for="sort-criterion" class="sr">Ordenar por</label>
          <select id="sort-criterion" v-model="sortCriterion" @change="onSortChange">
            <option value="name">Nombre</option>
            <option value="score">Puntaje</option>
            <option value="visits">Visitas</option>
            <option value="date">Fecha de registro</option>
          </select>

          <label for="sort-direction" class="sr">Dirección</label>
          <select id="sort-direction" v-model="sortDirection" @change="onSortChange">
            <option value="desc">Descendente</option>
            <option value="asc">Ascendente</option>
          </select>
        </div>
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

        <fieldset class="tags-filter" v-if="availableTags.length">
          <legend>Tags:</legend>
          <div class="tags-list">
            <label v-for="t in availableTags" :key="tagKey(t)">
              <input type="checkbox" :value="tagValue(t)" v-model="selectedTags" />
              {{ t.nombre || t.name || t.slug || tagValue(t) }}
            </label>
          </div>
        </fieldset>

        <label v-else>Tags (no disponibles aún)</label>

        <label>
          <input type="checkbox" v-model="favorites" /> Favoritos
        </label>

        <button @click="applyFilters">Aplicar</button>
      </div>

      <!-- MAPA: componente que emite 'update-location' -->
      <div class="map-wrapper">
        <MapSearch
          :initialLat="mapLat"
          :initialLong="mapLong"
          :initialRadius="mapRadius"
          :sites="items"     
          @update-location="onMapUpdate"
        />
        <div v-if="mapLat && mapLong" class="map-hint">
          Buscando alrededor de {{ mapLat.toFixed(5) }}, {{ mapLong.toFixed(5) }}
          — radio {{ mapRadius }} m
        </div>
      </div>
    </header>

    <main>
      <div class="results-meta">
        <div>{{ metaText }}</div>
        <div class="ordered-by">Ordenado por:
          <strong>{{ orderedByLabel }}</strong>
        </div>
      </div>

      <div class="grid">
        <SiteCard v-for="s in items" :key="s.id" :site="s" />
      </div>

      <div class="pagination">
        <button :disabled="page <= 1" @click="goToPage(page - 1)">
          Anterior
        </button>
        <span>Página {{ page }} / {{ totalPages }}</span>
        <button :disabled="page >= totalPages" @click="goToPage(page + 1)">
          Siguiente
        </button>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import SiteCard from "@/components/SiteCard.vue";
import MapSearch from "@/components/MapSearch.vue";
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
const favorites = ref(route.query.favorites === "1" || route.query.favorites === "true");
const page = ref(parseInt(route.query.page || "1", 10) || 1);
const perPage = ref(parseInt(route.query.per_page || "12", 10) || 12);

const showFilters = ref(false);

// sorting: separate criterion + direction
const sortCriterion = ref("date");
const sortDirection = ref("desc");

// tags state
const availableTags = ref([]);
const selectedTags = ref(
  route.query.tags ? String(route.query.tags).split(",").map(s => s.trim()).filter(Boolean) : []
);

// map selection
const mapLat = ref(route.query.lat ? Number(route.query.lat) : null);
const mapLong = ref(route.query.long ? Number(route.query.long) : null);
const mapRadius = ref(route.query.radius ? Number(route.query.radius) : 1000);

// initialize sorting from incoming order_by param
function parseOrderParam(ob) {
  if (!ob) return { c: "date", d: "desc" };
  const s = String(ob).toLowerCase();
  if (s.startsWith("name")) {
    return { c: "name", d: s.endsWith("_asc") ? "asc" : "desc" };
  }
  if (s.startsWith("best") || s.startsWith("score") || s.startsWith("puntaje")) {
    return { c: "score", d: s.endsWith("_asc") ? "asc" : "desc" };
  }
  if (s.startsWith("popular") || s.startsWith("visits")) {
    return { c: "visits", d: s.endsWith("_asc") ? "asc" : "desc" };
  }
  if (s.startsWith("latest") || s.startsWith("date")) {
    return { c: "date", d: s.endsWith("_asc") ? "asc" : "desc" };
  }
  return { c: "date", d: "desc" };
}

const parsed = parseOrderParam(route.query.order_by || route.query.orderBy || route.query.orden || "");
sortCriterion.value = parsed.c;
sortDirection.value = parsed.d;

// helpers to normalize tag identity/value
function tagValue(t) {
  return (t && t.id !== undefined && t.id !== null) ? String(t.id) : (t && (t.slug || t.nombre || t.name) || String(t));
}
function tagKey(t) { return tagValue(t); }

const totalPages = computed(() => Math.max(1, Math.ceil((meta.value.total || 0) / meta.value.per_page)));
const metaText = computed(() => `${meta.value.total || 0} resultados — página ${meta.value.page || 1}`);

const orderedByLabel = computed(() => {
  const dirLabel = sortDirection.value === "asc" ? "ascendente" : "descendente";
  if (sortCriterion.value === "name") return `Nombre (${dirLabel})`;
  if (sortCriterion.value === "score") return `Puntaje (${dirLabel})`;
  if (sortCriterion.value === "visits") return `Visitas (${dirLabel})`;
  return `Fecha de registro (${dirLabel})`;
});

const orderByStr = computed(() => {
  if (sortCriterion.value === "name") return sortDirection.value === "asc" ? "name_asc" : "name_desc";
  if (sortCriterion.value === "score") return sortDirection.value === "asc" ? "best_asc" : "best";
  if (sortCriterion.value === "visits") return sortDirection.value === "asc" ? "popular_asc" : "popular";
  return sortDirection.value === "asc" ? "latest_asc" : "latest";
});

function collectTagsFromItems(itemsArr) {
  const map = new Map();
  for (const s of itemsArr || []) {
    const tlist = s.tags || s.tag_list || s.tags_list || [];
    if (!Array.isArray(tlist)) continue;
    for (const t of tlist) {
      const key = (t && (t.id || t.slug || t.nombre)) ? (t.id ? String(t.id) : (t.slug || t.nombre)) : String(t);
      if (!map.has(key)) {
        const obj = typeof t === "string" ? { slug: t } : { id: t.id, nombre: t.nombre || t.name, slug: t.slug };
        map.set(key, obj);
      }
    }
  }
  const merged = Array.from(map.values());
  const existingKeys = new Set(availableTags.value.map(tagValue));
  for (const nt of merged) {
    if (!existingKeys.has(tagValue(nt))) availableTags.value.push(nt);
  }
  if (availableTags.value.length === 0) availableTags.value = merged;
}

async function load() {
  loading.value = true;
  try {
    const resp = await fetchSites({
      page: page.value,
      perPage: perPage.value,
      orderBy: orderByStr.value,
      name: q.value || undefined,
      city: city.value || undefined,
      province: province.value || undefined,
      tags: selectedTags.value.length ? selectedTags.value : undefined,
      favorites: favorites.value ? true : undefined,
      lat: mapLat.value || undefined,
      long: mapLong.value || undefined,
      radius: mapRadius.value || undefined
    });
    items.value = resp.items;
    meta.value = resp.meta;
    collectTagsFromItems(resp.items || []);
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
    order_by: orderByStr.value
  };
  if (q.value) qp.name = q.value;
  if (city.value) qp.city = city.value;
  if (province.value) qp.province = province.value;
  if (selectedTags.value.length) qp.tags = selectedTags.value.join(",");
  if (favorites.value) qp.favorites = "1";
  if (mapLat.value && mapLong.value) {
    qp.lat = String(mapLat.value);
    qp.long = String(mapLong.value);
    qp.radius = String(mapRadius.value || 1000);
  } else {
    // remove any map params if not set
    // (router.replace merges, so explicitly don't add)
  }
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
  selectedTags.value = [];
  favorites.value = false;
  sortCriterion.value = "date";
  sortDirection.value = "desc";
  mapLat.value = null;
  mapLong.value = null;
  mapRadius.value = 1000;
  page.value = 1;
  pushQuery();
  load();
}
function goToPage(p) {
  page.value = p;
  pushQuery();
  load();
}

function onSortChange() {
  page.value = 1;
  pushQuery();
  load();
}

function onMapUpdate(payload) {
  mapLat.value = payload.lat;
  mapLong.value = payload.long;
  mapRadius.value = payload.radius || mapRadius.value;
  page.value = 1;
  pushQuery();
  load();
}

// react to back/forward changes
watch(() => route.query, (nv) => {
  q.value = nv.name || nv.q || "";
  city.value = nv.city || "";
  province.value = nv.province || "";
  selectedTags.value = nv.tags ? String(nv.tags).split(",").map(s => s.trim()).filter(Boolean) : [];
  favorites.value = nv.favorites === "1" || nv.favorites === "true";
  page.value = parseInt(nv.page || "1", 10) || 1;
  perPage.value = parseInt(nv.per_page || "12", 10) || 12;

  const p = parseOrderParam(nv.order_by || nv.orderBy || nv.orden || "");
  sortCriterion.value = p.c;
  sortDirection.value = p.d;

  mapLat.value = nv.lat ? Number(nv.lat) : null;
  mapLong.value = nv.long ? Number(nv.long) : null;
  mapRadius.value = nv.radius ? Number(nv.radius) : 1000;

  load();
}, { immediate: true });

onMounted(() => {
  // initial load handled by watcher
});
</script>

<style scoped>
.sites-list-page { padding: 1rem; }
.topbar { display:flex; flex-direction:column; gap:0.5rem; }
.search-row { display:flex; gap:0.5rem; align-items:center; flex-wrap:wrap; }
.search-row input { flex:1; min-width:180px; padding:0.5rem; }
.sort-control { display:inline-flex; gap:0.45rem; align-items:center; margin-left:0.5rem; }
.sort-control select { padding:0.35rem 0.5rem; border-radius:6px; border:1px solid #d1d5db; background:#fff; }
.filters-toggle { display:block; margin-top:0.5rem; }
.filters-accordion { display:flex; flex-direction:column; gap:0.5rem; margin-top:0.5rem; }

.tags-list { display:flex; gap:0.6rem; flex-wrap:wrap; }
.tags-list label { display:inline-flex; align-items:center; gap:0.3rem; }

.results-meta { display:flex; gap:1rem; align-items:center; color:#374151; margin-top:0.5rem; }
.ordered-by { color:#4b5563; font-size:0.95rem; }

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
.sr { position:absolute; left:-9999px; top:auto; width:1px; height:1px; overflow:hidden; }
.map-wrapper {
  margin-top:0.75rem;
  display:flex;
  justify-content:center;
}
.map-search {
  width:100%;
  max-width:860px; /* ajusta según tu preferencia */
}
@media (max-width:600px){
  .map-search { max-width:100%; }
}
.map-hint { color:#6b7280; font-size:0.95rem; margin-top:0.25rem; }
</style>