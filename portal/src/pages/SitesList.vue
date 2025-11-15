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
          <label for="order-by" class="sr">Ordenar</label>
          <select id="order-by" v-model="orderBy" @change="onSortChange">
            <option value="latest">Más recientes</option>
            <option value="oldest">Más antiguos</option>
            <option value="nombre_asc">Nombre A→Z</option>
            <option value="nombre_desc">Nombre Z→A</option>
            <option value="rating-5-1">Mejor puntaje</option>
            <option value="rating-1-5">Peor puntaje</option>
            <option value="popular_desc">Más visitados</option>
            <option value="popular">Menos visitados</option>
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
            <option v-for="p in provincesList" :key="p" :value="p">{{ p }}</option>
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
          :resetKey="mapResetKey"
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

const provincesList = [
  "Buenos Aires","Catamarca","Chaco","Chubut","Córdoba","Corrientes",
  "Entre Ríos","Formosa","Jujuy","La Pampa","La Rioja","Mendoza",
  "Misiones","Neuquén","Río Negro","Salta","San Juan","San Luis",
  "Santa Cruz","Santa Fe","Santiago del Estero","Tierra del Fuego","Tucumán"
];

const items = ref([]);
const meta = ref({ page: 1, per_page: 12, total: 0 });
const loading = ref(false);

// local states mapped to query params
const q = ref(route.query.name || route.query.q || "");
const city = ref(route.query.city || "");
const province = ref(route.query.provincia || route.query.province || ""); // unificar
const favorites = ref(route.query.favorites === "1" || route.query.favorites === "true");
const page = ref(parseInt(route.query.page || "1", 10) || 1);
const perPage = ref(parseInt(route.query.per_page || "12", 10) || 12);

const showFilters = ref(false);

// sorting: separate criterion + direction
const orderBy = ref(
  route.query.order_by ||
  route.query.orderBy ||
  "latest"
);

// tags state
const availableTags = ref([]);
const selectedTags = ref(
  route.query.tags ? String(route.query.tags).split(",").map(s => s.trim()).filter(Boolean) : []
);

// map selection
const mapLat = ref(route.query.lat ? Number(route.query.lat) : null);
const mapLong = ref(route.query.long ? Number(route.query.long) : null);
const mapRadius = ref(route.query.radius ? Number(route.query.radius) : 1000);

const mapResetKey = ref(0);

// helpers to normalize tag identity/value
function tagValue(t) {
  return (t && t.id !== undefined && t.id !== null) ? String(t.id) : (t && (t.slug || t.nombre || t.name) || String(t));
}
function tagKey(t) { return tagValue(t); }

const totalPages = computed(() => Math.max(1, Math.ceil((meta.value.total || 0) / meta.value.per_page)));
const metaText = computed(() => `${meta.value.total || 0} resultados — página ${meta.value.page || 1}`);

const orderedByLabel = computed(() => {
  const dirLabel = orderBy.value.endsWith("_asc") ? "ascendente" : "descendente";
  if (orderBy.value.startsWith("nombre")) return `Nombre (${dirLabel})`;
  if (orderBy.value.startsWith("rating")) return `Puntaje (${dirLabel})`;
  if (orderBy.value.startsWith("popular")) return `Visitas (${dirLabel})`;
  return `Fecha de registro (${dirLabel})`;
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
      orderBy: orderBy.value,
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
    order_by: orderBy.value
  };
  if (province.value) qp.provincia = province.value; // usar siempre 'provincia'
  if (q.value) qp.name = q.value;
  if (city.value) qp.city = city.value;
  if (selectedTags.value.length) qp.tags = selectedTags.value.join(",");
  if (favorites.value) qp.favorites = "1";
  if (mapLat.value && mapLong.value) {
    qp.lat = String(mapLat.value);
    qp.long = String(mapLong.value);
    qp.radius = String(mapRadius.value || 1000);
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
  orderBy.value = "latest";
  mapLat.value = null;
  mapLong.value = null;
  mapRadius.value = 1000;
  page.value = 1;
  mapResetKey.value++; // NUEVO: fuerza reset del mapa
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
  province.value = nv.provincia || nv.province || "";
  orderBy.value = nv.order_by || nv.orderBy || "latest";
  q.value = nv.name || nv.q || "";
  city.value = nv.city || "";
  selectedTags.value = nv.tags ? String(nv.tags).split(",").map(s => s.trim()).filter(Boolean) : [];
  favorites.value = nv.favorites === "1" || nv.favorites === "true";
  page.value = parseInt(nv.page || "1", 10) || 1;
  perPage.value = parseInt(nv.per_page || "12", 10) || 12;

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