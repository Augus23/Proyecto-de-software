<template>
  <div class="map-search">
    <div class="map-actions">
      <button @click="locateMe" type="button">Usar mi ubicación</button>
      <label class="radius-control">
        Radio (m):
        <input
          type="range"
          min="100"
          max="50000"
          step="100"
          v-model.number="radius"
        />
        <span class="radius-value">{{ radius }} m</span>
      </label>
    </div>
    <div id="map" ref="mapEl" aria-label="Mapa de búsqueda"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, onBeforeUnmount, nextTick } from "vue";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

const props = defineProps({
  initialLat: { type: Number, default: null },
  initialLong: { type: Number, default: null },
  initialRadius: { type: Number, default: 1000 },
  sites: { type: Array, default: () => [] },
  resetKey: { type: Number, default: 0 },
  visible: { type: Boolean, default: true }, // NUEVO: para v-show del padre
});

const emit = defineEmits(["update-location"]);

const mapEl = ref(null);
let map = null;
let marker = null;
let circle = null;
let sitesLayer = null;
let ro = null; // ResizeObserver
const onWindowResize = () => scheduleInvalidate();

function scheduleInvalidate() {
  if (!map) return;
  // doble pasada por transiciones/layout
  requestAnimationFrame(() => {
    map.invalidateSize(false);
    setTimeout(() => map && map.invalidateSize(false), 200);
  });
}

const selLat = ref(props.initialLat);
const selLong = ref(props.initialLong);
const radius = ref(typeof props.initialRadius === "number" ? props.initialRadius : 1000);

function applySelection() {
  emit("update-location", { lat: selLat.value, long: selLong.value, radius: radius.value });
  refreshSitesLayer();
}

function placeMarker(latlng) {
  selLat.value = latlng.lat;
  selLong.value = latlng.lng;
  if (!marker) {
    marker = L.marker(latlng, { draggable: true }).addTo(map);
    marker.on("dragend", (e) => {
      const p = e.target.getLatLng();
      placeMarker(p);
      applySelection();
    });
  } else {
    marker.setLatLng(latlng);
  }
  if (!circle) {
    circle = L.circle(latlng, {
      radius: radius.value,
      color: "#0077cc",
      weight: 1,
    }).addTo(map);
  } else {
    circle.setLatLng(latlng);
    circle.setRadius(radius.value);
  }
}

function clearSelection() {
  selLat.value = null;
  selLong.value = null;
  if (marker) {
    map.removeLayer(marker);
    marker = null;
  }
  if (circle) {
    map.removeLayer(circle);
    circle = null;
  }
  emit("update-location", { lat: null, long: null, radius: null });
}

async function locateMe() {
  if (!navigator.geolocation) return;
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      const latlng = { lat: pos.coords.latitude, lng: pos.coords.longitude };
      map.setView(latlng, 13);
      placeMarker(latlng);
      applySelection();
    },
    () => {}
  );
}

function hasSelection() {
  return typeof selLat.value === "number" && typeof selLong.value === "number";
}

function clearSitesLayer() {
  if (sitesLayer && map) {
    sitesLayer.clearLayers();
    map.removeLayer(sitesLayer);
    sitesLayer = null;
  }
}

function refreshSitesLayer() {
  if (!map) return;
  // No dibujar marcadores si no hay selección: estado inicial sin marcas
  if (!hasSelection()) {
    clearSitesLayer();
    return;
  }
  clearSitesLayer();
  if (!Array.isArray(props.sites) || props.sites.length === 0) return;

  sitesLayer = L.layerGroup();
  for (const s of props.sites) {
    if (typeof s?.latitud === "number" && typeof s?.longitud === "number") {
      const m = L.marker([s.latitud, s.longitud]);
      const tagList = (s.tags || []).slice(0, 5).map(t => t.nombre || t.slug).join(", ");
      m.bindPopup(
        `<strong>${s.nombre || "Sitio"}</strong><br/>${s.ciudad || ""} ${s.provincia || ""}<br/><small>${tagList}</small>`
      );
      sitesLayer.addLayer(m);
    }
  }
  sitesLayer.addTo(map);
}

// Al cambiar la lista de sitios, actualizar capa solo si hay selección
watch(
  () => props.sites,
  () => refreshSitesLayer(),
  { deep: true }
);

// Cuando el padre reinicia (botón Limpiar de la lista), limpiar mapa y marcadores
watch(
  () => props.resetKey,
  () => {
    clearSelection();
    clearSitesLayer();
    radius.value = props.initialRadius ?? 1000;
    if (map) {
      map.setView([-34.6, -58.4], 5);
      scheduleInvalidate();
    }
  }
);

// onMounted: no forzar marcadores; solo se verán si initialLat/initialLong existen
onMounted(() => {
  map = L.map(mapEl.value, { center: [-34.6, -58.4], zoom: 5 });
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19 }).addTo(map);

  map.on("click", (e) => {
    placeMarker(e.latlng);
    applySelection();
  });

  // observar cambios de tamaño del contenedor
  if ("ResizeObserver" in window) {
    ro = new ResizeObserver(() => scheduleInvalidate());
    ro.observe(mapEl.value);
  }
  window.addEventListener("resize", onWindowResize, { passive: true });

  // invalidar tras montar
  scheduleInvalidate();

  if (props.initialLat != null && props.initialLong != null) {
    const p = { lat: props.initialLat, lng: props.initialLong };
    map.setView(p, 12);
    placeMarker(p);
    refreshSitesLayer();
    scheduleInvalidate();
  }
});

watch(() => props.visible, (v) => {
  if (v) {
    // al mostrarse nuevamente (v-show), Leaflet debe recalcular tamaño
    nextTick(() => scheduleInvalidate());
  }
});

watch(
  () => props.resetKey,
  () => {
    clearSelection();
    clearSitesLayer();
    radius.value = props.initialRadius ?? 1000;
    if (map) {
      map.setView([-34.6, -58.4], 5);
      scheduleInvalidate();
    }
  }
);

watch(radius, (r) => {
  if (circle && marker) circle.setRadius(r);
  emit("update-location", {
    lat: selLat.value,
    long: selLong.value,
    radius: r,
  });
});

// opcional: si cambia initialRadius desde el padre, actualizar el círculo
watch(
  () => props.initialRadius,
  (nv) => {
    if (typeof nv === "number") {
      radius.value = nv;
      if (circle) circle.setRadius(nv);
    }
  }
);

onBeforeUnmount(() => {
  if (ro) { try { ro.disconnect(); } catch(_){} ro = null; }
  window.removeEventListener("resize", onWindowResize);
  if (map) {
    map.off();
    map.remove();
    map = null;
  }
});
</script>

<style scoped>
.map-search {
  display:flex;
  flex-direction:column;
  gap:0.5rem;
  /* quitar efecto de estirarse si padre es flex */
}
.map-actions {
  display:flex;
  gap:0.5rem;
  align-items:center;
  flex-wrap:wrap;
  justify-content:space-between;
}
#map {
  width:100%;
  min-height:280px;
  height:320px;
  display:block;            /* asegura cálculo correcto */
  border-radius:8px;
  box-shadow:0 1px 3px rgba(0,0,0,0.08);
}
.radius-control { display:inline-flex; gap:0.4rem; align-items:center; }
.radius-value { min-width:4.5rem; text-align:right; }
</style>