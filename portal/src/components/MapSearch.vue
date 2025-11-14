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
      <button @click="clearSelection" type="button">Limpiar</button>
    </div>
    <div id="map" ref="mapEl" aria-label="Mapa de búsqueda"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, onBeforeUnmount } from "vue";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

const props = defineProps({
  initialLat: { type: Number, default: null },
  initialLong: { type: Number, default: null },
  initialRadius: { type: Number, default: 1000 },
  sites: { type: Array, default: () => [] },
});

const emit = defineEmits(["update-location"]);

const mapEl = ref(null);
let map = null;
let marker = null;
let circle = null;
let sitesLayer = null; // capa para markers de sitios

const radius = ref(props.initialRadius);
const selLat = ref(props.initialLat);
const selLong = ref(props.initialLong);

function applySelection() {
  emit("update-location", {
    lat: selLat.value,
    long: selLong.value,
    radius: radius.value,
  });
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

function refreshSitesLayer() {
  if (!map) return;
  if (sitesLayer) {
    sitesLayer.clearLayers();
    map.removeLayer(sitesLayer);
  }
  sitesLayer = L.layerGroup();
  for (const s of props.sites) {
    if (
      s &&
      typeof s.latitud === "number" &&
      typeof s.longitud === "number"
    ) {
      const m = L.marker([s.latitud, s.longitud]);
      const tagList = (s.tags || [])
        .slice(0, 5)
        .map((t) => t.nombre || t.slug)
        .join(", ");
      m.bindPopup(
        `<strong>${s.nombre || "Sitio"}</strong><br/>${s.ciudad || ""} ${
          s.provincia || ""
        }<br/><small>${tagList}</small>`
      );
      sitesLayer.addLayer(m);
    }
  }
  sitesLayer.addTo(map);
}

onMounted(() => {
  map = L.map(mapEl.value, { center: [-34.6, -58.4], zoom: 5 });

  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: "&copy; OpenStreetMap contributors",
  }).addTo(map);

  map.on("click", (e) => {
    placeMarker(e.latlng);
    applySelection();
  });

  if (props.initialLat != null && props.initialLong != null) {
    const p = { lat: props.initialLat, lng: props.initialLong };
    map.setView(p, 12);
    placeMarker(p);
  }

  refreshSitesLayer();
});

watch(radius, (r) => {
  if (circle && marker) circle.setRadius(r);
  emit("update-location", {
    lat: selLat.value,
    long: selLong.value,
    radius: r,
  });
});

watch(
  () => props.sites,
  () => {
    refreshSitesLayer();
  },
  { deep: true }
);

onBeforeUnmount(() => {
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
  height:320px;
  border-radius:8px;
  box-shadow:0 1px 3px rgba(0,0,0,0.08);
}
.radius-control { display:inline-flex; gap:0.4rem; align-items:center; }
.radius-value { min-width:4.5rem; text-align:right; }
</style>