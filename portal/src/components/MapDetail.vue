<template>
  <div class="map-container">
    <LMap
      v-if="hasCoordinates"
      :zoom="14"
      :center="[sitio.lat, sitio.long]"
      style="height: 350px; width: 100%; border-radius: 12px; overflow: hidden;"
    >
      <LTileLayer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution="&copy; OpenStreetMap contributors"
      />

      <!-- Marcador -->
      <LMarker :lat-lng="[sitio.lat, sitio.long]">
        <LPopup>
          <strong>{{ sitio.name }}</strong><br />
          {{ sitio.short_description }}
        </LPopup>
      </LMarker>
    </LMap>

    <div v-else class="no-coords">
      <p>📍 Este sitio no tiene coordenadas cargadas.</p>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue";
import { LMap, LTileLayer, LMarker, LPopup } from "@vue-leaflet/vue-leaflet";
import "leaflet/dist/leaflet.css";
import L from "leaflet";

// Fix para íconos Leaflet
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
});

const props = defineProps({
  sitio: {
    type: Object,
    required: true,
  },
});

// Verificar coordenadas usando lat/long nuevos
const hasCoordinates = computed(() => {
  return (
    props.sitio &&
    typeof props.sitio.lat === "number" &&
    typeof props.sitio.long === "number"
  );
});
</script>

<style scoped>
.map-container {
  margin-top: 1rem;
  height: 400px;
  width: 100%;
}

.no-coords {
  background: #f3f4f6;
  padding: 1rem;
  border-radius: 8px;
  text-align: center;
  color: #555;
}
</style>
