<template>
  <div class="site-card" @click="goToDetail">
    <img
      :src="site.image || '/placeholder.jpg'"
      alt="imagen del sitio"
      class="site-image"
    />
    <div class="site-info">
      <h3 class="site-title">{{ site.nombre }}</h3>
      <p class="site-meta">{{ site.ciudad }} - {{ site.provincia }}</p>
      <p v-if="site.rating" class="site-rating">⭐ {{ site.rating }}</p>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from "vue-router";
const router = useRouter();
const props = defineProps({ site: Object });

function goToDetail() {
  router.push({ name: "Detalle", params: { id: props.site.id } });
}
</script>

<style scoped>
.site-card {
  border: 1px solid #e6eef7;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
  cursor: pointer;
  transition: box-shadow .18s ease, transform .08s ease;
  background: #fff;
}
.site-card:hover {
  box-shadow: 0 6px 18px rgba(0,0,0,0.08);
  transform: translateY(-2px);
}
.site-image {
  width: 100%;
  height: 128px;
  object-fit: cover;
  display: block;
  background: #f3f4f6;
}
.site-info {
  padding: 0.5rem;
}
.site-title {
  font-weight: 600;
  font-size: 0.95rem;
  margin: 0 0 4px 0;
  color: #1f2937;
}
.site-meta {
  font-size: 0.8rem;
  color: #6b7280;
  margin: 0;
}
.site-rating {
  color: #f59e0b;
  margin-top: 6px;
  font-size: 0.9rem;
}
</style>
