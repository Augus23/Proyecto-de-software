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

    <BaseMap
      ref="baseMapRef"
      mode="search"
      :lat="selLat"
      :long="selLong"
      :radius="radius"
      :sites="sites"
      :reset-key="resetKey"
      :clickable="true"
      :draggable-marker="true"
      map-height="320px"
      @update-location="handleLocationUpdate"
      @marker-placed="handleMarkerPlaced"
    />
  </div>
</template>

<script setup>
import { ref } from "vue";
import BaseMap from "./BaseMap.vue";

const props = defineProps({
  initialLat: { type: Number, default: null },
  initialLong: { type: Number, default: null },
  initialRadius: { type: Number, default: 1000 },
  sites: { type: Array, default: () => [] },
  resetKey: { type: Number, default: 0 },
});

const emit = defineEmits(["update-location"]);

const baseMapRef = ref(null);
const selLat = ref(props.initialLat);
const selLong = ref(props.initialLong);
const radius = ref(props.initialRadius);

function handleLocationUpdate(data) {
  selLat.value = data.lat;
  selLong.value = data.long;
  emit("update-location", data);
}

function handleMarkerPlaced(data) {
  selLat.value = data.lat;
  selLong.value = data.long;
}

function locateMe() {
  if (!("geolocation" in navigator)) {
    console.warn("Geolocation no soportada");
    return;
  }

  navigator.geolocation.getCurrentPosition(
    (pos) => {
      const lat = pos.coords.latitude;
      const lng = pos.coords.longitude;
      
      selLat.value = lat;
      selLong.value = lng;
      
      if (baseMapRef.value) {
        baseMapRef.value.updateView(lat, lng, 13);
        baseMapRef.value.placeSearchMarker({ lat, lng });
      }
      
      emit("update-location", { lat, long: lng, radius: radius.value });
    },
    (err) => console.warn("Error obteniendo ubicación:", err)
  );
}
</script>

<style scoped>
.map-search {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.map-actions {
  display: flex;
  gap: 0.5rem;
  align-items: center;
  flex-wrap: wrap;
  justify-content: space-between;
}

.radius-control {
  display: inline-flex;
  gap: 0.4rem;
  align-items: center;
}

.radius-value {
  min-width: 4.5rem;
  text-align: right;
}

button {
  padding: 0.5rem 1rem;
  background: #3b82f6;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
}

button:hover {
  background: #2563eb;
}
</style>