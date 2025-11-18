<template>
  <div class="review-list">
    <h3 class="title">Reseñas</h3>
    <div v-if="error" class="error">{{ error }}</div>
    <div v-if="loading" class="loading">Cargando reseñas…</div>
    <div v-else>
      <p v-if="!reviews.length" class="empty">No hay reseñas aprobadas aún.</p>
      <ul v-else class="items">
        <li v-for="r in reviews" :key="r.id || r._id" class="item">
          <div class="header">
            <span class="score">⭐ {{ r.score ?? r.puntuacion ?? r.rating }}</span>
            <button
              v-if="r.is_owner"
              class="btn-link danger"
              @click="onDelete(r)"
              title="Eliminar mi reseña"
            >Eliminar</button>
          </div>
          <p class="text">{{ r.comment ?? r.text ?? r.texto }}</p>
        </li>
      </ul>
      <div v-if="meta.total > meta.per_page" class="pager">
        <button :disabled="page<=1" @click="changePage(page-1)">Anterior</button>
        <span>Página {{ page }} / {{ totalPages }}</span>
        <button :disabled="page>=totalPages" @click="changePage(page+1)">Siguiente</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue';
import { listApprovedReviews, deleteReview } from '@/services/reviewsService.js';

const props = defineProps({
  siteId: { type: [String, Number], required: true },
});
const emit = defineEmits(['loaded']);

const reviews = ref([]);
const meta = ref({ page:1, per_page:10, total:0 });
const page = ref(1);
const loading = ref(false);
const error = ref('');

const totalPages = computed(() => Math.max(1, Math.ceil((meta.value.total || 0)/meta.value.per_page)));

async function load(){
  loading.value = true; error.value='';
  try {
    const resp = await listApprovedReviews(props.siteId, { page: page.value, perPage: meta.value.per_page });
    reviews.value = resp.items;
    meta.value = resp.meta;
    emit('loaded');
  } catch(e){
    error.value = e?.message || 'Error cargando reseñas';
    reviews.value = [];
  } finally { loading.value = false; }
}

function changePage(p){ page.value = p; load(); }

async function onDelete(r){
  try {
    if (!r?.id) return;
    if (!confirm('¿Eliminar tu reseña?')) return;
    await deleteReview(props.siteId, r.id);
    await load();
    alert('Reseña eliminada');
  } catch(e){
    error.value = e?.message || 'Error eliminando la reseña';
  }
}

watch(() => props.siteId, () => { page.value = 1; load(); });
onMounted(load);

// API pública del componente (por si el padre quiere forzar reload)
defineExpose({ reload: load });
</script>

<style scoped>
.review-list { border:1px solid #e5e7eb; border-radius:8px; padding:1rem; background:#fff; }
.title { margin:0 0 .75rem; font-size:1.05rem; font-weight:600; }
.loading { font-size:.85rem; color:#4b5563; }
.empty { font-size:.85rem; color:#6b7280; margin:0; }
.items { list-style:none; margin:0; padding:0; display:flex; flex-direction:column; gap:.75rem; }
.item { padding:.5rem .6rem; border:1px solid #f1f5f9; border-radius:6px; background:#fafafa; }
.header { font-size:.8rem; color:#374151; display:flex; align-items:center; gap:.25rem; margin-bottom:.35rem; }
.score { font-weight:600; color:#f59e0b; }
.text { margin:0; font-size:.85rem; line-height:1.25; white-space:pre-wrap; }
.pager { display:flex; gap:.75rem; justify-content:center; align-items:center; margin-top:.75rem; }
button { cursor:pointer; background:#1f2937; color:#fff; border:none; border-radius:6px; padding:.35rem .75rem; font-size:.75rem; }
button:disabled { opacity:.45; cursor:not-allowed; }
.error { color:#b91c1c; font-size:.8rem; margin-bottom:.5rem; }
</style>
