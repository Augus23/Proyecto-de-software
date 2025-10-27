<template>
  <section class="section">
    <div class="section-header">
      <h2 class="section-title">{{ title }}</h2>
      <button class="view-all" @click="$emit('view-all')">Ver todos</button>
    </div>

    <div v-if="loading" class="loading">Cargando...</div>
    <div v-else-if="sites.length === 0" class="empty">No hay sitios disponibles.</div>
    <div v-else class="grid-container">
      <SiteCard v-for="s in sites" :key="s.id" :site="s" />
    </div>
  </section>
</template>

<script setup>
import SiteCard from "@/components/SiteCard.vue";
defineProps({
  title: String,
  sites: Array,
  loading: Boolean,
});
</script>

<style scoped>
.section {
  margin: 1rem 0;
}
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.6rem;
}
.section-title {
  font-size: 1.1rem;
  font-weight: 600;
  margin: 0;
  color: #0f172a;
}
.view-all {
  background: transparent;
  border: none;
  color: #2563eb;
  font-weight: 600;
  cursor: pointer;
  padding: 0.25rem 0.5rem;
}
.view-all:hover {
  text-decoration: underline;
}
.loading, .empty {
  color: #374151;
  padding: 0.75rem 0;
}
.grid-container {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 0.75rem;
}
@media (min-width: 640px) {
  .grid-container { grid-template-columns: repeat(3, 1fr); }
}
@media (min-width: 1024px) {
  .grid-container { grid-template-columns: repeat(4, 1fr); }
}
</style>
