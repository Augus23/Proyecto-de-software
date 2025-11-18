<template>
  <section class="review-page">
    <header class="header">
      <h2>Reseñas del Sitio #{{ siteId }}</h2>
      <p class="subtitle">Comparte tu experiencia (puntuación 1–5 y texto 20–1000).</p>
    </header>

    <div class="grid">
      <ReviewList :site-id="siteId" ref="listRef" @loaded="onListLoaded" />
      <div class="form-wrapper">
        <div v-if="!currentUser" class="auth-hint">
          <p>Para escribir una reseña, iniciá sesión.</p>
          <a class="btn-login-google" :href="loginUrl">Continuar con Google</a>
        </div>
        <ReviewForm
          v-else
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
import { ref, onMounted, watch } from 'vue';
import { useRoute } from 'vue-router';
import ReviewList from '@/components/ReviewList.vue';
import ReviewForm from '@/components/ReviewForm.vue';
import { user } from '@/services/authService';
import { getMyReview } from '@/services/reviewsService.js';

// Props vía router (usamos props: true en la definición de ruta)
const props = defineProps({ siteId: { type: [String, Number], required: true } });

const listRef = ref(null);
const myReview = ref(null);
// Tomamos el ref `user` del servicio de auth (viene de /api/auth/me)
const currentUser = user;

// Construimos la URL de login con redirect a la página actual
const route = useRoute();
const apiBase = (import.meta.env.VITE_API_URL || '').replace(/\/+$/, '');
const params = new URLSearchParams({ redirect: route.fullPath });
const loginUrl = `${apiBase}/api/auth/google?${params.toString()}`;

function onListLoaded() {
  // Hook disponible si necesitamos métricas o acciones futuras
}

async function loadMyReview() {
  myReview.value = null;
  if (!currentUser.value) return;
  try {
    const resp = await getMyReview(props.siteId);
    // resp: { review: {...} } o { review: null }
    myReview.value = resp?.review ?? null;
  } catch (e) {
    console.error('Error cargando mi reseña:', e);
  }
}

onMounted(() => {
  // si ya estamos autenticados, cargarla al montar
  if (currentUser.value) loadMyReview();
});

watch(currentUser, (nv) => {
  if (nv) loadMyReview();
  else myReview.value = null;
});

function handleSaved(reviewObj) {
  myReview.value = reviewObj; // Guardar id para permitir eliminación
  listRef.value?.reload?.();
}

function handleDeleted() {
  myReview.value = null;
  listRef.value?.reload?.();
}
</script>

<style scoped>
.review-page { max-width: 980px; margin: 1.5rem auto; padding: 0 1rem 2rem; }
.header { margin-bottom: 1rem; }
.header h2 { margin: 0 0 .35rem; font-size: 1.4rem; font-weight: 600; }
.subtitle { margin: 0; font-size: .85rem; color: #475569; }
.grid { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fit,minmax(300px,1fr)); align-items: start; }
.form-wrapper { min-height: 220px; }
.auth-hint { border:1px dashed #94a3b8; border-radius:8px; padding:.9rem; font-size:.85rem; background:#f8fafc; color:#334155; }
.btn-login-google { display:inline-block; margin-top:.6rem; background:#fff; border:1px solid #d1d5db; color:#111827; padding:.45rem .9rem; border-radius:6px; text-decoration:none; font-weight:500; }
.btn-login-google:hover { background:#f3f4f6; }
.loading { font-size: .85rem; color: #64748b; }
@media (min-width: 960px) {
  .grid { grid-template-columns: 1fr 1fr; }
}
</style>
