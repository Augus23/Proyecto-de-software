<template>
  <section class="hero">
    <h1 class="hero-title">Descubrí los Sitios Destacados</h1>
    <input
      type="text"
      v-model="term"
      placeholder="Buscar..."
      class="search-input"
      @keyup.enter="emitSearch"
    />
  </section>
</template>

<script setup>
import { ref } from "vue";
const emit = defineEmits(["search"]);
const term = ref("");

function emitSearch() {
  emit("search", term.value);
}
</script>

<style scoped>
.hero {
  text-align: center;
  padding: 1.5rem 0.75rem;
  background: #f8fafc;
  border-radius: 8px;
}
.hero-title {
  font-size: 1.6rem;
  font-weight: 700;
  margin: 0 0 0.75rem 0;
  color: #0f172a;
}
.search-input {
  border: 1px solid #d1d5db;
  padding: 0.5rem 0.75rem;
  border-radius: 8px;
  width: 75%;
  max-width: 420px;
  font-size: 0.95rem;
  outline: none;
  transition: box-shadow .15s ease, border-color .15s ease;
  background: #ffffff;
}
.search-input:focus {
  border-color: #3b82f6;
  box-shadow: 0 0 6px rgba(59,130,246,0.12);
}
@media (max-width: 600px) {
  .hero-title { font-size: 1.25rem; }
  .search-input { width: 90%; }
}
</style>
