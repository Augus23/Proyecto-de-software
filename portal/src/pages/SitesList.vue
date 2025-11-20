<template>
  <div class="sites-list-page">
    <header class="topbar">
      <h1>Buscar sitios</h1>

      <div class="search-row">
        <input
          class="input"
           v-model="q"
           @keydown.enter="applySearch"
           placeholder="Buscar por nombre o descripción"
         />
        <button class="btn btn-primary" @click="applySearch">Buscar</button>
        <button class="btn btn-ghost" @click="resetFilters">Limpiar</button>

        <div class="sort-control" title="Ordenar resultados">
          <label for="order-by" class="sr">Ordenar</label>
          <select id="order-by" class="select" v-model="orderBy" @change="onSortChange">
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

      <div class="toolbar">
        <button class="btn btn-ghost filters-toggle" @click="showFilters = !showFilters">
          {{ showFilters ? "Ocultar filtros" : "Ver filtros" }}
        </button>
        <button class="btn btn-ghost" @click="showMap = !showMap">
          {{ showMap ? "Ocultar mapa" : "Ver mapa" }}
        </button>
      </div>
    </header>

    <div class="page-grid">
      <aside class="sidebar" v-if="showFiltersPanel">
        <div class="filters-card">
          <label>Ciudad
            <input class="input" v-model="city" placeholder="Ej: La Plata" />
          </label>

          <label>Provincia
            <select class="select" v-model="province">
              <option value="">(Todas)</option>
              <option v-for="p in provincesList" :key="p" :value="p">{{ p }}</option>
            </select>
          </label>

          <fieldset class="tags-filter" v-if="availableTags.length">
            <legend>Tags</legend>
            <div class="tags-list">
              <label class="tag" v-for="t in availableTags" :key="tagKey(t)">
                <input class="tag-input" type="checkbox" :value="tagValue(t)" v-model="selectedTags" />
                <span class="tag-text">{{ t.nombre || t.name || t.slug || tagValue(t) }}</span>
              </label>
            </div>
          </fieldset>

          <!-- Favoritos mejorado -->
          <div class="favorite-toggle">
            <button
              type="button"
              class="fav-btn"
              :class="{ active: favorites }"
              @click="toggleFavoritesBtn"
              :aria-pressed="favorites.toString()"
              aria-label="Filtrar por favoritos"
            >
              <span class="icon" aria-hidden="true">
                {{ favorites ? "❤️" : "🤍" }}
              </span>
              <span class="text">
                {{ favorites ? "Solo favoritos" : "Favoritos" }}
              </span>
            </button>
          </div>

          <div class="filters-actions">
            <button class="btn btn-outline" @click="resetFilters" type="button">Limpiar</button>
            <button class="btn btn-primary" @click="applyFilters" type="button">Aplicar</button>
          </div>
        </div>
      </aside>

      <section class="content">
        <div class="map-wrapper" v-show="showMap">
          <MapSearch
            :initialLat="mapLat"
            :initialLong="mapLong"
            :initialRadius="mapRadius"
            :sites="items"
            :resetKey="mapResetKey"
            :visible="showMap"
            @update-location="onMapUpdate"
          />
          <div v-if="mapLat && mapLong" class="map-hint">
            Buscando alrededor de {{ mapLat.toFixed(5) }}, {{ mapLong.toFixed(5) }} — radio {{ mapRadius }} m
          </div>
        </div>

        <!-- Ocultar meta si no hay resultados -->
        <div class="results-meta" v-if="hasResults">
          <div>{{ metaText }}</div>
          <div class="ordered-by">Ordenado por:
            <strong>{{ orderedByLabel }}</strong>
          </div>
        </div>

        <!-- Mostrar grid solo si hay resultados -->
        <div class="grid" v-if="hasResults">
          <SiteCard v-for="s in items" :key="s.id" :site="s" />
        </div>
        <div v-else-if="!loading" class="empty">
          No se encontraron resultados.
        </div>

        <!-- Ocultar paginación si no hay resultados -->
        <div class="pagination" v-if="hasResults">
          <button class="btn" :disabled="page <= 1" @click="goToPage(page - 1)">
            Anterior
          </button>
          <span>Página {{ page }} / {{ totalPages }}</span>
          <button class="btn" :disabled="page >= totalPages" @click="goToPage(page + 1)">
            Siguiente
          </button>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount } from "vue";
import { useRoute, useRouter } from "vue-router";
import SiteCard from "@/components/SiteCard.vue";
import MapSearch from "@/components/MapSearch.vue";
import { fetchSites } from "@/services/sitesService.js";
import { useAuth } from "@/composables/useAuth.js";

const route = useRoute();
const router = useRouter();
const { requireAuth, user } = useAuth();

const provincesList = [
  "Buenos Aires","Catamarca","Chaco","Chubut","Córdoba","Corrientes",
  "Entre Ríos","Formosa","Jujuy","La Pampa","La Rioja","Mendoza",
  "Misiones","Neuquén","Río Negro","Salta","San Juan","San Luis",
  "Santa Cruz","Santa Fe","Santiago del Estero","Tierra del Fuego","Tucumán"
];

const items = ref([]);
const meta = ref({ page: 1, per_page: 12, total: 0 });
const loading = ref(false);

// estados locales
const q = ref(route.query.name || route.query.q || "");
const city = ref(route.query.city || "");
const province = ref(route.query.provincia || route.query.province || "");
const favorites = ref(route.query.favorites === "1" || route.query.favorites === "true");
const page = ref(parseInt(route.query.page || "1", 10) || 1);
const perPage = ref(parseInt(route.query.per_page || "12", 10) || 12);

const showFilters = ref(false);
const showMap = ref(true);

// detectar desktop para mostrar filtros siempre
const isDesktop = ref(false);
let mq;
onMounted(() => {
  mq = window.matchMedia("(min-width: 1024px)");
  const update = () => (isDesktop.value = mq.matches);
  if (mq.addEventListener) mq.addEventListener("change", update);
  else mq.addListener(update);
  update();
});
onBeforeUnmount(() => {
  if (!mq) return;
  const update = () => (isDesktop.value = mq.matches);
  if (mq.removeEventListener) mq.removeEventListener("change", update);
  else mq.removeListener(update);
});

const showFiltersPanel = computed(() => isDesktop.value || showFilters.value);

// sorting
const orderBy = ref(route.query.order_by || route.query.orderBy || "latest");

// tags
const availableTags = ref([]);
const selectedTags = ref(
  route.query.tags ? String(route.query.tags).split(",").map(s => s.trim()).filter(Boolean) : []
);

// mapa
const mapLat = ref(route.query.lat ? Number(route.query.lat) : null);
const mapLong = ref(route.query.long ? Number(route.query.long) : null);
const mapRadius = ref(route.query.radius ? Number(route.query.radius) : 1000);
const mapResetKey = ref(0);

// utils tags
function tagValue(t) {
  return (t && t.id !== undefined && t.id !== null) ? String(t.id) : (t && (t.slug || t.nombre || t.name) || String(t));
}
function tagKey(t) { return tagValue(t); }

const totalPages = computed(() => Math.max(1, Math.ceil((meta.value.total || 0) / meta.value.per_page)));
const metaText = computed(() => `${meta.value.total || 0} resultados — página ${meta.value.page || 1}`);

const orderedByLabel = computed(() => {
  switch (orderBy.value) {
    case "latest": return "Más recientes";
    case "oldest": return "Más antiguos";
    case "nombre_asc": return "Nombre (A→Z)";
    case "nombre_desc": return "Nombre (Z→A)";
    case "rating-5-1": return "Mejor puntaje";
    case "rating-1-5": return "Peor puntaje";
    case "popular_desc": return "Más visitados";
    case "popular": return "Menos visitados";
    default: return orderBy.value;
  }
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
      lat: mapLat.value || undefined,
      long: mapLong.value || undefined,
      radius: mapRadius.value || undefined,
      favorites: favorites.value || undefined,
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


function onFavoritesToggle() {
  if (favorites.value) {
    if (!requireAuth(router.currentRoute.value.fullPath)) {
      favorites.value = false;
      return;
    }
  }
  page.value = 1;
  pushQuery();
  load();
}

function toggleFavoritesBtn() {
  favorites.value = !favorites.value;
  onFavoritesToggle();
}

function pushQuery() {
  const qp = {
    page: page.value,
    per_page: perPage.value,
    order_by: orderBy.value
  };
  if (province.value) qp.provincia = province.value;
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

function applySearch() { page.value = 1; pushQuery(); load(); }
function applyFilters() { page.value = 1; pushQuery(); load(); }
function resetFilters() {
  q.value = ""; city.value = ""; province.value = "";
  selectedTags.value = []; favorites.value = false;
  orderBy.value = "latest";
  mapLat.value = null; mapLong.value = null; mapRadius.value = 1000;
  page.value = 1; mapResetKey.value++;
  pushQuery(); load();
}
function goToPage(p) { page.value = p; pushQuery(); load(); }
function onSortChange() { page.value = 1; pushQuery(); load(); }
function onMapUpdate(payload) {
  mapLat.value = payload.lat; mapLong.value = payload.long;
  mapRadius.value = payload.radius || mapRadius.value;
  page.value = 1; pushQuery(); load();
}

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

// Indica si hay resultados (usa meta.total o, si no hay, el length local)
const hasResults = computed(() => {
  const total = Number(meta.value?.total ?? 0);
  return total > 0;
});
</script>

<style scoped>
/* Design tokens */
.sites-list-page {
  --c-bg: #f8fafc;
  --c-card: #ffffff;
  --c-text: #0f172a;
  --c-muted: #64748b;
  --c-border: #e5e7eb;
  --c-ring: #93c5fd;
  --c-primary: #0ea5e9;
  --c-primary-600: #0284c7;

  padding: 1rem;
  background: var(--c-bg);
}

/* Tipografía y contenedores */
.topbar { display:flex; flex-direction:column; gap:0.75rem; margin-bottom:0.5rem; }
h1 { font-size:1.35rem; font-weight:600; color:var(--c-text); }

/* Controles base */
.input, .select {
  width:100%;
  padding:0.6rem 0.7rem;
  border:1px solid var(--c-border);
  border-radius:10px;
  background:#fff;
  transition: box-shadow .15s ease, border-color .15s ease;
}
.input:focus, .select:focus {
  outline:none;
  border-color: var(--c-primary);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--c-ring) 45%, transparent);
}

/* Botones */
.btn {
  padding:0.55rem 0.9rem;
  border-radius:10px;
  border:1px solid #cbd5e1;
  background:#fff;
  color:var(--c-text);
  transition: background .15s ease, border-color .15s ease, box-shadow .15s ease, transform .02s ease;
}
.btn:hover { background:#f1f5f9; }
.btn:active { transform: translateY(1px); }
.btn-primary {
  background:var(--c-primary);
  border-color:var(--c-primary);
  color:#fff;
}
.btn-primary:hover { background:var(--c-primary-600); border-color:var(--c-primary-600); }
.btn-ghost {
  background:transparent;
  border-color: var(--c-border);
}
.btn-outline {
  background:transparent;
  border-color: var(--c-primary);
  color: var(--c-primary);
}
.btn-outline:hover {
  background: color-mix(in srgb, var(--c-primary) 8%, white);
}

/* Barra de búsqueda y orden */
.search-row { display:flex; gap:0.5rem; align-items:center; flex-wrap:wrap; }
.search-row .input { flex:1; min-width:220px; }
.sort-control { display:inline-flex; gap:0.45rem; align-items:center; margin-left:auto; }
.sort-control .select { min-width:200px; }

/* Toolbar secundaria */
.toolbar { display:flex; gap:0.5rem; flex-wrap:wrap; }

/* Layout principal */
.page-grid { display:flex; flex-direction:column; gap:1rem; }

/* Sidebar filtros */
.filters-card {
  display:flex; flex-direction:column; gap:0.85rem;
  padding:1rem;
  border:1px solid var(--c-border);
  border-radius:14px;
  background:var(--c-card);
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
}
.filters-card label { color: var(--c-text); font-weight: 500; display:grid; gap:0.35rem; }
.tags-filter { border:0; padding:0; margin:0; }
.tags-filter > legend { font-weight:600; color:var(--c-text); margin-bottom:0.35rem; }

/* Chips de tags */
.tags-list { display:flex; gap:0.5rem; flex-wrap:wrap; }
.tag {
  display:inline-flex; align-items:center; gap:0.45rem;
  padding:0.35rem 0.55rem; border-radius:999px;
  border:1px solid var(--c-border);
  background:#fff;
  cursor:pointer;
  user-select:none;
  transition: background .15s ease, border-color .15s ease, color .15s ease;
}
.tag-input {
  appearance:none; inline-size:14px; block-size:14px; border-radius:4px;
  border:1px solid var(--c-border); background:#fff; position:relative;
}
.tag-input:checked { border-color: var(--c-primary); background: var(--c-primary); }
.tag-input:checked::after {
  content:""; position:absolute; inset:3px; background:#fff; border-radius:2px;
}
.tag-text { font-size:0.92rem; color:#111827; }
.tag-input:checked + .tag-text { color:#0b3954; }
.tag:hover { border-color:#cbd5e1; background:#fafafa; }

/* Acciones de filtros */
.filters-actions { display:flex; gap:0.5rem; }

/* Contenido derecha */
.content { display:flex; flex-direction:column; gap:1rem; }

/* Mapa compacto */
.map-wrapper { display:flex; flex-direction:column; align-items:center; }
.map-search { width:100%; max-width:640px; }
.map-hint { color:var(--c-muted); font-size:0.92rem; margin-top:0.25rem; }

/* Resultados */
.results-meta { display:flex; gap:1rem; align-items:center; color:#334155; margin-top:0.25rem; }
.ordered-by { color:#475569; font-size:0.95rem; }

/* Grid tarjetas */
.grid { display:grid; grid-template-columns: 1fr; gap:1rem; margin-top:0.25rem; }
@media(min-width:768px){ .grid { grid-template-columns: repeat(2, 1fr); } }
@media(min-width:1024px){ .grid { grid-template-columns: repeat(3, 1fr); } }
@media(min-width:1280px){ .grid { grid-template-columns: repeat(4, 1fr); } }

/* Paginación */
.pagination { display:flex; justify-content:center; gap:1rem; margin:1rem 0; align-items:center; }
.sr { position:absolute; left:-9999px; top:auto; width:1px; height:1px; overflow:hidden; }

/* Desktop: sidebar fijo y tarjetas a la derecha */
@media(min-width:1024px){
  .filters-toggle { display:none; }
  .page-grid {
    display:grid;
    grid-template-columns: 300px minmax(0,1fr);
    align-items:start;
    gap:1.25rem;
  }
  .sidebar {
    position: sticky;
    top: 0.75rem;
    height: calc(100vh - 1.5rem);
    overflow:auto;
    padding-bottom: .5rem;
  }
}

/* Nueva clase para estado vacío */
.empty {
  color: var(--c-muted);
  padding: 1rem 0;
  text-align: center;
}

.favorite-toggle {
  display: flex;
  margin-top: 0.25rem;
}
.fav-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.55rem;
  padding: 0.55rem 0.9rem;
  border-radius: 999px;
  font-size: 0.9rem;
  font-weight: 600;
  border: 1px solid var(--c-border);
  background: #fff;
  cursor: pointer;
  transition: background .25s ease, border-color .25s ease, box-shadow .25s ease, transform .15s ease;
  position: relative;
}
.fav-btn .icon {
  font-size: 1.15rem;
  line-height: 1;
  transition: transform .35s ease;
}
.fav-btn.active .icon {
  transform: scale(1.25);
}
.fav-btn:hover {
  background: #f1f5f9;
  border-color: #cbd5e1;
}
.fav-btn.active {
  background: linear-gradient(135deg,#f43f5e,#fb7185);
  color: #fff;
  border-color: #f43f5e;
  box-shadow: 0 4px 14px rgba(244,63,94,.35);
}
.fav-btn.active:hover {
  background: linear-gradient(135deg,#e11d48,#f43f5e);
}
.fav-btn:active { transform: translateY(1px); }
.fav-btn:focus-visible {
  outline: 2px solid var(--c-primary);
  outline-offset: 2px;
}
@media (prefers-reduced-motion: reduce) {
  .fav-btn .icon,
  .fav-btn.active .icon {
    transition: none;
    transform: none;
  }
}
</style>