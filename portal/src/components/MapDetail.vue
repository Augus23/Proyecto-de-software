<template>
  <div class="map-detail-wrapper">
    <BaseMap
      v-if="hasCoordinates"
      mode="detail"
      :lat="sitio.lat"
      :long="sitio.long"
      :zoom="14"
      :marker-title="sitio.name"
      :marker-description="sitio.short_description"
      map-height="350px"
    />
    <div v-else class="no-coords">
      <p>📍 Este sitio no tiene coordenadas cargadas.</p>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue";
import BaseMap from "./BaseMap.vue";

const props = defineProps({
  sitio: {
    type: Object,
    required: true,
  },
});

const hasCoordinates = computed(() => {
  return (
    props.sitio &&
    typeof props.sitio.lat === "number" &&
    typeof props.sitio.long === "number"
  );
});
</script>

<style scoped>
.map-detail-wrapper {
  margin-top: 1rem;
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
