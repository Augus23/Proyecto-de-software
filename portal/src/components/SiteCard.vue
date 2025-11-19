<template>
  <div class="site-card" @click="goToDetail" role="button" tabindex="0">
    <img v-if="imageUrl" :src="imageUrl" :alt="site.name" class="site-image" />
    <div v-else class="no-image">Sin imagen</div>
    <div class="site-info">
      <h3 class="site-title">{{ site.name }}</h3>

      <p class="site-meta" v-if="site.city || site.province">
        {{ [site.city, site.province].filter(Boolean).join(" — ") }}
      </p>

      <p v-if="ratingValue !== null" class="site-rating">★ {{ ratingValue }}</p>

      <p v-if="site.state_of_conservation" class="site-estado">
        Estado: {{ site.state_of_conservation }}
      </p>

      <div class="tags" v-if="tagsList.length">
        <span class="tag" v-for="(t,i) in tagsList.slice(0,5)" :key="i">{{ t }}</span>
        <span v-if="tagsList.length > 5" class="tag more">+{{ tagsList.length - 5 }}</span>
      </div>

      <p class="site-date" v-if="site.inserted_at">
        Agregado: {{ formattedInserted }}
      </p>

    </div>
  </div>
</template>

<script setup>
import { computed } from "vue";
import { useRouter } from "vue-router";
import { buildPublicImageUrl } from "@/utils/minio.js";

const props = defineProps({ site: { type: Object, required: true } });
const router = useRouter();
function goToDetail() {
  if (props.site.id) {
    router.push({
      name: "SitesDetail",
      params: { id: props.site.id },
      query: router.currentRoute.value.query
    }).catch(() => {});
  }
}

// Obtener portada desde site.images (portrait true)
const cover = computed(() => {
  if (props.site.cover) return props.site.cover; // por compatibilidad si existiera
  const imgs = Array.isArray(props.site.images) ? props.site.images : [];
  const portraitImg = imgs.find(i => i && i.portrait);
  const url = portraitImg?.url || null;
  return buildPublicImageUrl(url) || "/placeholder.jpg";
});

const ratingValue = computed(() => {
  const v = props.site?.puntaje_promedio;
  if (v == null) return null;
  const n = Number(v);
  if (Number.isNaN(n)) return null;
  return (Math.round(n * 100) / 100).toFixed(2).replace(/\.00$/, "");
});

const tagsList = computed(() =>
  Array.isArray(props.site.tags) ? props.site.tags.map(String).filter(Boolean) : []
);

const formattedInserted = computed(() => {
  const d = props.site.inserted_at;
  if (!d) return "";
  try { return new Date(d).toLocaleDateString(); } catch { return d; }
});

// ✅ Construir URL completa de la primera imagen
const imageUrl = computed(() => {
  const firstImage = props.site.images?.[0]
  if (!firstImage?.url) return null
  
  const url = firstImage.url
  
  // Si ya es URL completa, devolverla
  if (url.startsWith('http://') || url.startsWith('https://')) {
    return url
  }
  
  // Si es ruta relativa, construir URL de MinIO
  return `https://minio.proyecto2025.linti.unlp.edu.ar/grupo07/${url}`
})
</script>

<style scoped>
.site-card { border:1px solid #e6eef7; border-radius:8px; overflow:hidden; box-shadow:0 1px 3px rgba(0,0,0,.06); cursor:pointer; transition:.18s; background:#fff; display:grid; grid-template-rows:auto 1fr; }
.site-card:hover { box-shadow:0 6px 18px rgba(0,0,0,.08); transform:translateY(-2px); }
.site-image { width:100%; height:140px; object-fit:cover; background:#f3f4f6; display:block; }
.site-info { padding:.6rem; display:flex; flex-direction:column; gap:.4rem; }
.site-title { margin:0; font-size:1rem; font-weight:700; color:#111827; }
.site-meta { margin:0; font-size:.85rem; color:#6b7280; }
.site-rating { margin:0; font-size:.9rem; color:#f59e0b; font-weight:700; }
.site-estado { margin:0; font-size:.8rem; color:#374151; }
.tags { display:flex; gap:.35rem; flex-wrap:wrap; margin-top:.25rem; }
.tag { background:#eef2ff; color:#1e293b; padding:.18rem .4rem; font-size:.72rem; border-radius:999px; }
.tag.more { background:#e5e7eb; color:#374151; }
.site-date { margin:0; font-size:.7rem; color:#64748b; }

.detail-btn {
  margin-top: 0.4rem;
  padding: 0.4rem 0.9rem;
  font-size: 0.82rem;
  font-weight: 600;

  background: var(--c-primary);
  color: #fff;

  border: none;
  border-radius: 6px;
  cursor: pointer;

  transition: background 0.2s, transform 0.1s;
}

.detail-btn:hover {
  background: var(--c-primary-600);
  transform: translateY(-1px);
}

.detail-btn:active {
  transform: translateY(0);
}

</style>
