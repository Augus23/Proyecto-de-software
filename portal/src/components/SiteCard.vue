<template>
  <div class="site-card" role="button" tabindex="0">
    <div class="card-header">
      <img :src="cover" alt="Site image" class="site-image" @click="goToDetail" />
      <button
        class="favorite-btn"
        :class="{ favorited: isFavorite }"
        @click.stop="toggleFavorite"
        :aria-pressed="isFavorite.toString()"
        :aria-label="isFavorite ? 'Quitar de favoritos' : 'Marcar como favorito'"
      >
        <span aria-hidden="true">{{ isFavorite ? '❤️' : '🤍' }}</span>
      </button>
    </div>
    
    <div class="site-info" @click="goToDetail">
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
import { ref, computed, onMounted, watch } from "vue";
import { useRouter } from "vue-router";
import { useAuth } from "@/composables/useAuth";
import { user } from "@/services/authService";
import { buildPublicImageUrl } from "@/utils/minio.js";
import { checkFavorite, addFavorite, removeFavorite } from "@/services/favoritesService";
import { useFavorites } from '@/composables/useFavorites';

const props = defineProps({ site: { type: Object, required: true } });
const emit = defineEmits(['favorite-changed']);
const router = useRouter();

const isFavorite = ref(false);
const isLoadingFavorite = ref(false);
const { requireAuth } = useAuth();
const { favoritesState, notifyFavoriteChange } = useFavorites();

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
  if (props.site.cover) return props.site.cover;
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

/* Función para verificar favorito */
async function checkFavoriteStatus() {
  if (!user.value) {
    isFavorite.value = false;
    return;
  }
  
  try {
    const result = await checkFavorite(props.site.id);
    isFavorite.value = result.is_favorite;
  } catch (error) {
    console.error("Error verificando favorito:", error);
    isFavorite.value = false;
  }
}

/* Verificar estado de favorito al montar */
onMounted(() => {
  checkFavoriteStatus();
});

/* Vigilar cambios en el usuario */
watch(() => user.value, (newValue) => {
  if (newValue) {
    checkFavoriteStatus();
  } else {
    isFavorite.value = false;
  }
});

/* Vigilar cambios en el ID del sitio */
watch(() => props.site.id, () => {
  checkFavoriteStatus();
});

/* 👀 Escuchar cambios globales de favoritos - CLAVE PARA SINCRONIZAR */
watch(() => favoritesState.updates, async () => {
  console.log('🔔 Cambio global detectado en SiteCard, rechequeando favorito para sitio:', props.site.id);
  await checkFavoriteStatus();
});

/* Favoritos */
async function toggleFavorite() {
  if (!requireAuth()) return;
  
  if (isLoadingFavorite.value) return;
  
  isLoadingFavorite.value = true;
  const previousState = isFavorite.value;
  
  try {
    if (isFavorite.value) {
      await removeFavorite(props.site.id);
      isFavorite.value = false;
      console.log('❌ Favorito removido:', props.site.id);
    } else {
      await addFavorite(props.site.id);
      isFavorite.value = true;
      console.log('✅ Favorito agregado:', props.site.id);
    }

    // 🔔 Notificar cambio globalmente
    notifyFavoriteChange();
    
    // 📡 Emitir evento para el componente padre
    emit('favorite-changed', { id: props.site.id, isFavorite: isFavorite.value });
    console.log('📤 Evento emitido:', { id: props.site.id, isFavorite: isFavorite.value });

  } catch (error) {
    console.error("Error al actualizar favorito:", error);
    isFavorite.value = previousState;
    alert("Error al actualizar favorito. Por favor, intenta de nuevo.");
  } finally {
    isLoadingFavorite.value = false;
  }
}
</script>

<style scoped>
.site-card { 
  border:1px solid #e6eef7; 
  border-radius:8px; 
  overflow:hidden; 
  box-shadow:0 1px 3px rgba(0,0,0,.06); 
  transition:.18s; 
  background:#fff; 
  display:grid; 
  grid-template-rows:auto 1fr; 
}

.site-card:hover { 
  box-shadow:0 6px 18px rgba(0,0,0,.08); 
  transform:translateY(-2px); 
}

.card-header {
  position: relative;
  width: 100%;
  height: 140px;
  background: #f3f4f6;
}

.site-image { 
  width:100%; 
  height:100%; 
  object-fit:cover; 
  display:block;
  cursor: pointer;
}

.favorite-btn {
  position: absolute;
  top: 8px;
  right: 8px;
  padding: 0.5rem;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(4px);
  border: none;
  border-radius: 50%;
  cursor: pointer;
  font-size: 1.25rem;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
  transition: all 0.3s ease;
  min-width: 38px;
  height: 38px;
  z-index: 10;
}

.favorite-btn:hover { 
  background: rgba(251, 113, 133, 0.95);
  transform: scale(1.1);
}

.favorite-btn.favorited { 
  background: rgba(248, 113, 113, 0.95);
  animation: heartBeat 0.3s ease;
}

@keyframes heartBeat {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.2); }
}

.site-info { 
  padding:.6rem; 
  display:flex; 
  flex-direction:column; 
  gap:.4rem;
  cursor: pointer;
}

.site-title { margin:0; font-size:1rem; font-weight:700; color:#111827; }
.site-meta { margin:0; font-size:.85rem; color:#6b7280; }
.site-rating { margin:0; font-size:.9rem; color:#f59e0b; font-weight:700; }
.site-estado { margin:0; font-size:.8rem; color:#374151; }
.tags { display:flex; gap:.35rem; flex-wrap:wrap; margin-top:.25rem; }
.tag { background:#eef2ff; color:#1e293b; padding:.18rem .4rem; font-size:.72rem; border-radius:999px; }
.tag.more { background:#e5e7eb; color:#374151; }
.site-date { margin:0; font-size:.7rem; color:#64748b; }

/* RESPONSIVE */
@media (max-width: 480px) {
  .favorite-btn {
    min-width: 35px;
    height: 35px;
    font-size: 1.15rem;
    padding: 0.4rem;
  }
}
</style>
