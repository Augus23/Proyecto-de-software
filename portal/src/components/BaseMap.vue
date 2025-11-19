<template>
  <div class="base-map-container">
    <div ref="mapEl" class="map-element" :style="{ height: mapHeight }"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, onBeforeUnmount, computed } from "vue";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

const props = defineProps({
  mode: {
    type: String,
    default: 'detail',
    validator: (v) => ['detail', 'search'].includes(v)
  },
  lat: { type: Number, default: null },
  long: { type: Number, default: null },
  zoom: { type: Number, default: 14 },
  sites: { type: Array, default: () => [] },
  radius: { type: Number, default: 1000 },
  resetKey: { type: Number, default: 0 },
  markerTitle: { type: String, default: '' },
  markerDescription: { type: String, default: '' },
  mapHeight: { type: String, default: '350px' },
  clickable: { type: Boolean, default: false },
  draggableMarker: { type: Boolean, default: false },
});

const emit = defineEmits(['update-location', 'marker-placed']);

const mapEl = ref(null);
let map = null;
let marker = null;
let circle = null;
let sitesLayer = null;
let ro = null;

const hasCoordinates = computed(() => {
  return typeof props.lat === 'number' && typeof props.long === 'number';
});

// Iconos
const detailIcon = L.icon({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41]
});

const searchIcon = L.divIcon({
  className: 'custom-selection-icon',
  html: '<div class="selection-pin"></div>',
  iconSize: [24, 30],
  iconAnchor: [12, 28]
});

function scheduleInvalidate() {
  if (!map) return;
  requestAnimationFrame(() => {
    map.invalidateSize(false);
    setTimeout(() => map?.invalidateSize(false), 180);
  });
}

function initMap() {
  const center = hasCoordinates.value ? [props.lat, props.long] : [-34.6, -58.4];
  const initialZoom = hasCoordinates.value ? props.zoom : 5;

  map = L.map(mapEl.value, { center, zoom: initialZoom });
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: "&copy; OpenStreetMap contributors"
  }).addTo(map);

  if (props.mode === 'detail') {
    initDetailMode();
  } else if (props.mode === 'search') {
    initSearchMode();
  }

  if ("ResizeObserver" in window) {
    ro = new ResizeObserver(() => scheduleInvalidate());
    ro.observe(mapEl.value);
  }
  window.addEventListener("resize", scheduleInvalidate, { passive: true });

  scheduleInvalidate();
}

function initDetailMode() {
  if (!hasCoordinates.value) return;
  
  marker = L.marker([props.lat, props.long], { icon: detailIcon }).addTo(map);
  
  if (props.markerTitle || props.markerDescription) {
    marker.bindPopup(`
      <strong>${props.markerTitle}</strong><br/>
      ${props.markerDescription}
    `);
  }
}

function initSearchMode() {
  if (props.clickable) {
    map.on("click", (e) => {
      placeSearchMarker(e.latlng);
      emit("marker-placed", { lat: e.latlng.lat, long: e.latlng.lng });
      emit("update-location", {
        lat: e.latlng.lat,
        long: e.latlng.lng,
        radius: props.radius
      });
      refreshSitesLayer();
    });
  }

  if (hasCoordinates.value) {
    placeSearchMarker({ lat: props.lat, lng: props.long });
    refreshSitesLayer();
  }
}

function placeSearchMarker(latlng) {
  if (marker) {
    marker.setLatLng(latlng);
  } else {
    marker = L.marker(latlng, {
      draggable: props.draggableMarker,
      icon: searchIcon
    }).addTo(map);

    if (props.draggableMarker) {
      marker.on("dragend", (e) => {
        const p = e.target.getLatLng();
        emit("update-location", {
          lat: p.lat,
          long: p.lng,
          radius: props.radius
        });
        refreshSitesLayer();
      });
    }
  }

  if (circle) {
    circle.setLatLng(latlng);
    circle.setRadius(props.radius);
  } else {
    circle = L.circle(latlng, {
      radius: props.radius,
      color: "#dc2626",
      weight: 1,
      fillOpacity: 0.1
    }).addTo(map);
  }
}

function refreshSitesLayer() {
  if (!map || props.mode !== 'search') return;
  clearSitesLayer();

  if (!Array.isArray(props.sites) || !props.sites.length) return;

  sitesLayer = L.layerGroup();
  const markerLatLng = marker?.getLatLng();

  for (const site of props.sites) {
    const latlng = getSiteLatLng(site);
    if (!latlng) continue;

    if (markerLatLng) {
      const distance = map.distance(markerLatLng, latlng);
      if (distance > props.radius) continue;
    }

    const m = L.marker(latlng);
    m.bindPopup(buildSitePopup(site));
    sitesLayer.addLayer(m);
  }

  sitesLayer.addTo(map);
}

function getSiteLatLng(site) {
  const rawLat = site.lat ?? site.latitud ?? site.latitude;
  const rawLong = site.long ?? site.longitud ?? site.lng ?? site.longitude;
  if (rawLat == null || rawLong == null) return null;

  const lat = typeof rawLat === "string" ? Number(rawLat) : rawLat;
  const lng = typeof rawLong === "string" ? Number(rawLong) : rawLong;

  return Number.isFinite(lat) && Number.isFinite(lng) ? [lat, lng] : null;
}

function buildSitePopup(site) {
  const name = site.name || site.nombre || "Sitio";
  const city = site.city || site.ciudad || "";
  const prov = site.province || site.provincia || "";
  const rating = site.puntaje_promedio != null
    ? `★ ${Number(site.puntaje_promedio).toFixed(1)}`
    : "";
  const tags = Array.isArray(site.tags)
    ? site.tags.slice(0, 3).join(", ")
    : "";

  return `
    <strong>${name}</strong><br/>
    ${[city, prov].filter(Boolean).join(", ")}<br/>
    <small>${tags}</small><br/>
    <small>${rating}</small>
  `;
}

function clearSitesLayer() {
  if (sitesLayer && map) {
    sitesLayer.clearLayers();
    map.removeLayer(sitesLayer);
    sitesLayer = null;
  }
}

function clearMarker() {
  if (marker && map) {
    map.removeLayer(marker);
    marker = null;
  }
  if (circle && map) {
    map.removeLayer(circle);
    circle = null;
  }
}

function updateView(lat, lng, zoom) {
  if (map && typeof lat === 'number' && typeof lng === 'number') {
    map.setView([lat, lng], zoom || props.zoom);
    scheduleInvalidate();
  }
}

defineExpose({
  updateView,
  clearMarker,
  placeSearchMarker
});

onMounted(() => {
  initMap();
});

watch(() => props.sites, refreshSitesLayer, { deep: true });

watch(() => props.radius, () => {
  if (circle) circle.setRadius(props.radius);
  refreshSitesLayer();
});

watch(() => [props.lat, props.long], ([newLat, newLong]) => {
  if (props.mode === 'search' && typeof newLat === 'number' && typeof newLong === 'number') {
    placeSearchMarker({ lat: newLat, lng: newLong });
    refreshSitesLayer();
  }
});

watch(() => props.resetKey, () => {
  clearMarker();
  clearSitesLayer();
  if (map) {
    map.setView([-34.6, -58.4], 5);
    scheduleInvalidate();
  }
});

onBeforeUnmount(() => {
  if (ro) { try { ro.disconnect(); } catch {} }
  window.removeEventListener("resize", scheduleInvalidate);
  if (map) {
    map.off();
    map.remove();
    map = null;
  }
});
</script>

<style>
/* Estilos globales para el icono personalizado de búsqueda */
.custom-selection-icon {
  background: transparent !important;
  border: none !important;
}

.custom-selection-icon .selection-pin {
  width: 20px;
  height: 20px;
  background: #dc2626;
  border-radius: 50%;
  position: relative;
  box-shadow: 0 0 0 4px rgba(220, 38, 38, 0.35), 0 2px 6px rgba(0, 0, 0, 0.25);
  border: 2px solid #fff;
}

.custom-selection-icon .selection-pin:after {
  content: '';
  position: absolute;
  left: 50%;
  bottom: -6px;
  transform: translateX(-50%);
  width: 8px;
  height: 8px;
  background: #dc2626;
  border-radius: 50%;
  box-shadow: 0 0 0 2px #fff;
}
</style>

<style scoped>
.base-map-container {
  width: 100%;
}

.map-element {
  width: 100%;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}
</style>