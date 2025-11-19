<template>
  <header class="site-header">
    <h1>{{ title }}</h1>
    <p class="location">{{ location }}</p>
    <span class="chip" :class="chipClass">{{ conservation }}</span>
  </header>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  title: { type: String, required: true },
  city: { type: String, required: true },
  province: { type: String, required: true },
  conservation: { type: String, required: true }
});

const location = computed(() => `${props.city}, ${props.province}`);
const chipClass = computed(() => `chip-${props.conservation?.toLowerCase() || ''}`);
</script>

<style scoped>
.site-header {
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 1.25rem;
  box-shadow: 0 1px 3px rgba(0,0,0,0.06);
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  align-items: flex-start;
}
.site-header h1 {
  font-size: 2rem;
  margin: 0 0 0.5rem;
  color: #111827;
}
.location {
  color: #6b7280;
  font-size: 1.1rem;
  margin: 0 0 0.5rem;
}
.chip {
  display: inline-block;
  padding: 0.4rem 0.8rem;
  border-radius: 1rem;
  font-size: 0.85rem;
  font-weight: 600;
  text-transform: capitalize;
}
.chip-bueno { background: #d1fae5; color: #065f46; }
.chip-regular { background: #fef3c7; color: #92400e; }
.chip-malo { background: #fee2e2; color: #991b1b; }

@media (max-width: 720px) {
  .site-header h1 { font-size: 1.5rem; }
}
</style>