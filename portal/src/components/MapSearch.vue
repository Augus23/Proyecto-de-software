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
  visible: { type: Boolean, default: true },
});

const emit = defineEmits(["update-location"]);

const mapEl = ref(null);
let map = null;
let marker = null;
let circle = null;
let sitesLayer = null;
let ro = null;

const selLat = ref(null);
const selLong = ref(null);
const radius = ref(typeof props.initialRadius === "number" ? props.initialRadius : 1000);

// NUEVO: controla si se deben mostrar los marcadores de sitios
const showSitesMarkers = ref(false);

// Icono rojo para el marcador seleccionado
const selectionIcon = L.divIcon({
  className: 'custom-selection-icon',
  html: '<div class="selection-pin"></div>',
  iconSize: [24, 30],
  iconAnchor: [12, 28]
});

function scheduleInvalidate() {
  if (!map) return;
  requestAnimationFrame(() => {
    map.invalidateSize(false);
    setTimeout(() => map && map.invalidateSize(false), 180);
  });
}

function hasSelection() {
  return typeof selLat.value === "number" && typeof selLong.value === "number";
}

function placeMarker(latlng) {
  selLat.value = latlng.lat;
  selLong.value = latlng.lng;
  if (!marker) {
    marker = L.marker(latlng, { draggable: true, icon: selectionIcon }).addTo(map);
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
      color: "#dc2626",
      weight: 1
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

function distanceMeters(aLat, aLon, bLat, bLon) {
  const R = 6371000;
  const dLat = (bLat - aLat) * Math.PI / 180;
  const dLon = (bLon - aLon) * Math.PI / 180;
  const lat1 = aLat * Math.PI / 180;
  const lat2 = bLat * Math.PI / 180;
  const sinDLat = Math.sin(dLat / 2);
  const sinDLon = Math.sin(dLon / 2);
  const h = sinDLat * sinDLat + Math.cos(lat1) * Math.cos(lat2) * sinDLon * sinDLon;
  return 2 * R * Math.atan2(Math.sqrt(h), Math.sqrt(1 - h));
}

function applySelection() {
  emit("update-location", { lat: selLat.value, long: selLong.value, radius: radius.value });
  // Activar marcadores pero NO dibujar aún (evita el flash)
  showSitesMarkers.value = true;
}

function buildPopup(s) {
  const tags = Array.isArray(s.tags) ? s.tags.slice(0, 5).join(", ") : "";
  const name = s.name || s.nombre || "Sitio";
  const city = s.city || s.ciudad || "";
  const prov = s.province || s.provincia || "";
  const rating = s.puntaje_promedio != null ? `★ ${Number(s.puntaje_promedio).toFixed(1)}` : "";
  return `<strong>${name}</strong><br/>${[city, prov].filter(Boolean).join(" ")}<br/><small>${tags}</small><br/><small>${rating}</small>`;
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
  clearSitesLayer();
  if (!showSitesMarkers.value) return;
  if (!Array.isArray(props.sites) || props.sites.length === 0) return;

  const hasSel = hasSelection();
  const r = radius.value;

  sitesLayer = L.layerGroup();
  for (const s of props.sites) {
    const latlng = getSiteLatLng(s);
    if (!latlng) continue;
    // Si hay selección, descartar sitios fuera de radio
    if (hasSel) {
      const d = distanceMeters(selLat.value, selLong.value, latlng[0], latlng[1]);
      if (d > r) continue;
    }
    const m = L.marker(latlng);
    m.bindPopup(buildPopup(s));
    sitesLayer.addLayer(m);
  }

  sitesLayer.addTo(map);

  // Ajustar vista solo si no hay selección (mostrar área general)
  if (!hasSel && sitesLayer.getLayers().length) {
    const bounds = L.latLngBounds([]);
    sitesLayer.eachLayer(l => bounds.extend(l.getLatLng()));
    if (bounds.isValid()) {
      map.fitBounds(bounds.pad(0.15));
      scheduleInvalidate();
    }
  }
}

function getSiteLatLng(s) {
  // Acepta lat / long (nuevos), latitud / longitud (viejos) y string numérico
  const rawLat = s.lat ?? s.latitud ?? s.latitude;
  const rawLong = s.long ?? s.longitud ?? s.lng ?? s.longitude;
  if (rawLat == null || rawLong == null) return null;
  const la = typeof rawLat === "string" ? Number(rawLat) : rawLat;
  const lo = typeof rawLong === "string" ? Number(rawLong) : rawLong;
  if (!Number.isFinite(la) || !Number.isFinite(lo)) return null;
  return [la, lo];
}

function locateMe() {
  if (!("geolocation" in navigator)) {
    console.warn("Geolocation no soportada por el navegador");
    return;
  }
  // Nota: requiere HTTPS (o localhost) para funcionar
  const isLocal =
    ["localhost", "127.0.0.1", "::1"].includes(location.hostname);
  if (!window.isSecureContext && !isLocal) {
    console.warn("Geolocation requiere HTTPS o localhost");
  }

  navigator.geolocation.getCurrentPosition(
    (pos) => {
      const latlng = { lat: pos.coords.latitude, lng: pos.coords.longitude };
      if (map) {
        map.setView(latlng, 13);
        scheduleInvalidate();
      }
      placeMarker(latlng);
      applySelection();
      refreshSitesLayer(); // dibuja solo dentro del radio
    },
    (err) => {
      console.warn("No se pudo obtener ubicación:", err?.message || err);
    },
    { enableHighAccuracy: true, timeout: 10000, maximumAge: 30000 }
  );
}

onMounted(() => {
  map = L.map(mapEl.value, { center: [-34.6, -58.4], zoom: 5 });
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19 }).addTo(map);

  // Click en el mapa: colocar marcador y aplicar selección (sin dibujar todos de golpe)
  map.on("click", (e) => {
    placeMarker(e.latlng);
    applySelection();
    // Redibujar filtrado inmediato (ahora sí con distancia)
    refreshSitesLayer();
  });

  if ("ResizeObserver" in window) {
    ro = new ResizeObserver(() => scheduleInvalidate());
    ro.observe(mapEl.value);
  }
  window.addEventListener("resize", scheduleInvalidate, { passive: true });

  // Solo centrar si vienen coords, sin crear marcador
  if (props.initialLat != null && props.initialLong != null) {
    map.setView({ lat: props.initialLat, lng: props.initialLong }, 12);
  }

  scheduleInvalidate();
});

watch(
  () => props.sites,
  () => {
    // Redibuja solo si ya se activó mostrar marcadores
    if (showSitesMarkers.value) refreshSitesLayer();
  },
  { deep: true }
);

watch(
  () => props.resetKey,
  () => {
    clearSelection();
    clearSitesLayer();
    showSitesMarkers.value = false;
    radius.value = typeof props.initialRadius === "number" ? props.initialRadius : 1000;
    if (map) {
      map.setView([-34.6, -58.4], 5);
      scheduleInvalidate();
    }
  }
);

watch(radius, (r) => {
  if (circle && marker) circle.setRadius(r);
  emit("update-location", { lat: selLat.value, long: selLong.value, radius: r });
  // Refiltrar por nuevo radio
  if (showSitesMarkers.value) refreshSitesLayer();
});

watch(
  () => props.visible,
  (v) => {
    if (v) nextTick(() => scheduleInvalidate());
  }
);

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
.custom-selection-icon .selection-pin {
  width:20px;
  height:20px;
  background:#dc2626;              /* rojo */
  border-radius:50%;
  position:relative;
  box-shadow:0 0 0 4px rgba(220,38,38,0.35), 0 2px 6px rgba(0,0,0,0.25);
  border:2px solid #fff;
}
.custom-selection-icon .selection-pin:after {
  content:'';
  position:absolute;
  left:50%;
  bottom:-6px;
  transform:translateX(-50%);
  width:8px;
  height:8px;
  background:#dc2626;
  border-radius:50%;
  box-shadow:0 0 0 2px #fff;
}
</style>