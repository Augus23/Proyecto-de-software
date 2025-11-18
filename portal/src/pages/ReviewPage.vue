<template>
  <section class="review-page">
    <header class="header">
      <h2>Reseñas del Sitio #{{ siteId }}</h2>
      <p class="subtitle">Comparte tu experiencia (puntuación 1–5 y texto 20–1000).</p>
    </header>

    <div class="grid">
      <ReviewList :site-id="siteId" ref="listRef" @loaded="onListLoaded" />
      <div class="form-wrapper">
        <ReviewForm
          :site-id="siteId"
          :existing-review="myReview"
          :current-user="currentUser"
          @saved="handleSaved"
          @deleted="handleDeleted"
        />
      </div>
    </div>
  </section>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import ReviewList from '@/components/ReviewList.vue';
import ReviewForm from '@/components/ReviewForm.vue';
import { getMyReview } from '@/services/reviewsService.js';
// No hay endpoint /me: el estado de la reseña del usuario se maneja localmente tras creación.

// Props vía router (usamos props: true en la definición de ruta)
const props = defineProps({ siteId: { type: [String, Number], required: true } });

const listRef = ref(null);
const myReview = ref(null);
const currentUser = ref({ id: 'session-user' }); // marcador simbólico; si backend responde 401 el formulario muestra error.

function onListLoaded() {
  // Hook disponible si necesitamos métricas o acciones futuras
}

function handleSaved(reviewObj) {
  myReview.value = reviewObj; // Guardar id para permitir eliminación
  listRef.value?.reload?.();
}

function handleDeleted() {
  myReview.value = null;
  listRef.value?.reload?.();
}

onMounted(async () => {
  try {
    const mine = await getMyReview(props.siteId);
    if (mine) myReview.value = mine;
  } catch (e) {
    // Silenciar errores de auth (401) para no romper la página
    console.warn('[ReviewPage] getMyReview fallo:', e.message);
  }
});
</script>

<style scoped>
.review-page { max-width: 980px; margin: 1.5rem auto; padding: 0 1rem 2rem; }
.header { margin-bottom: 1rem; }
.header h2 { margin: 0 0 .35rem; font-size: 1.4rem; font-weight: 600; }
.subtitle { margin: 0; font-size: .85rem; color: #475569; }
.grid { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fit,minmax(300px,1fr)); align-items: start; }
.form-wrapper { min-height: 220px; }
.auth-hint { border:1px dashed #94a3b8; border-radius:8px; padding:.9rem; font-size:.85rem; background:#f8fafc; color:#334155; }
.loading { font-size: .85rem; color: #64748b; }
@media (min-width: 960px) {
  .grid { grid-template-columns: 1fr 1fr; }
}
</style>
