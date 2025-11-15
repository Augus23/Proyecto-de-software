<template>
  <div class="site-card" role="button" tabindex="0">
    <img
      :src="cover"
      alt="imagen del sitio"
      class="site-image"
    />
    <div class="site-info">
      <h3 class="site-title">{{ site.nombre || site.name }}</h3>

      <p class="site-meta">
        <span v-if="site.ciudad">{{ site.ciudad }}</span>
        <span v-if="site.ciudad && (site.provincia || site.province)"> — </span>
        <span v-if="site.provincia">{{ site.provincia }}</span>
        <span v-else-if="site.province">{{ site.province }}</span>
      </p>

      <p v-if="estado" class="site-estado">Estado: {{ estado }}</p>

      <div class="tags" v-if="tagsList.length">
        <span class="tag" v-for="(t, i) in tagsList.slice(0,5)" :key="i">{{ t }}</span>
        <span v-if="tagsList.length > 5" class="tag more">+{{ tagsList.length - 5 }}</span>
      </div>

      <p v-if="ratingValue !== null" class="site-rating">⭐ {{ ratingValue }}</p>

      <button @click="goToDetail" class="btn-detail">
        Ver Detalle →
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed } from "vue";
import { useRouter } from "vue-router";

const props = defineProps({
  site: { type: Object, required: true }
});

const router = useRouter();

function goToDetail() {
  const id = props.site.id ?? props.site._id;
  if (!id) return;

  router.push({
    name: "SitesDetail",
    params: { id },
    query: router.currentRoute.value.query
  }).catch(() => {});
}

// cover image fallback: cover | image | imagen | placeholder
const cover = computed(() => {
  return props.site.cover || props.site.image || props.site.imagen || "/placeholder.jpg";
});

// estado (campo en español o en inglés)
const estado = computed(() => {
  return props.site.estado_conservacion || props.site.state_of_conservation || null;
});

// tags: aceptar [{nombre, name, slug}] o ["tag1","tag2"]
const tagsList = computed(() => {
  const t = props.site.tags;
  if (!t) return [];
  if (Array.isArray(t)) {
    return t.map(item => {
      if (typeof item === "string") return item;
      return item.nombre || item.name || item.slug || "";
    }).filter(Boolean);
  }
  return [];
});

// rating: prefer puntaje_promedio (es), then avg_rating, then rating
const ratingValue = computed(() => {
  const v = props.site.puntaje_promedio ?? props.site.avg_rating ?? props.site.rating ?? null;
  if (v === null || typeof v === "undefined") return null;
  return Number(v).toFixed(2).replace(/\.00$/, "");
});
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
  display: grid;
  grid-template-rows: auto 1fr;
}
.site-card:hover {
  box-shadow: 0 6px 18px rgba(0,0,0,0.08);
  transform: translateY(-2px);
}
.site-image {
  width: 100%;
  height: 140px;
  object-fit: cover;
  display: block;
  background: #f3f4f6;
}
.site-info {
  padding: 0.6rem;
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}
.site-title {
  font-weight: 700;
  font-size: 1rem;
  margin: 0;
  color: #111827;
}
.site-meta {
  font-size: 0.85rem;
  color: #6b7280;
  margin: 0;
}
.site-estado {
  font-size: 0.8rem;
  color: #374151;
  margin: 0;
}
.tags {
  display:flex;
  gap:0.35rem;
  flex-wrap:wrap;
  margin-top: 0.25rem;
}
.tag {
  background:#eef2ff;
  color:#1e293b;
  padding:0.18rem 0.4rem;
  font-size:0.72rem;
  border-radius:999px;
}
.tag.more {
  background:#e5e7eb;
  color:#374151;
}
.site-rating {
  color: #f59e0b;
  margin-top: 6px;
  font-size: 0.9rem;
  font-weight:600;
}
.btn-detail {
  margin-top: 0.5rem;
  padding: 0.5rem 1rem;
  background: linear-gradient(135deg, #0EA5E9 0%, #06B6D4 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  font-size: 0.9rem;
  cursor: pointer;
  box-shadow: 0 2px 6px rgba(14, 165, 233, 0.3);
  transition: all 0.3s ease;
}
.btn-detail:hover {
  background: linear-gradient(135deg, #0284C7 0%, #0891B2 100%);
  transform: translateY(-2px);
  box-shadow: 0 4px 10px rgba(14, 165, 233, 0.4);
}
.btn-detail:active {
  transform: translateY(0);
}
</style>
