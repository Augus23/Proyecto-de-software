<template>
  <div class="review-form">
    <h3 class="title">
      {{ isApproved ? 'Tu reseña fue aprobada' : (hasExisting && !isRejected ? 'Esperando aprobación' : (isRejected ? 'Tu reseña fue rechazada' : 'Nueva reseña')) }}
    </h3>
    <div v-if="isApproved" class="info">Ya publicaste una reseña. Elimina la actual si deseas crear otra.</div>
    <form v-else @submit.prevent="handleSubmit">
      <label class="field">
        <span>Puntuación</span>
        <select v-model.number="score">
          <option v-for="n in [1,2,3,4,5]" :key="n" :value="n">{{ n }}</option>
        </select>
      </label>
      <label class="field">
        <span>Texto</span>
        <textarea v-model.trim="text" rows="5" placeholder="Escribe tu reseña (20–1000 caracteres)"></textarea>
      </label>
      <p v-if="error" class="error">{{ error }}</p>
      <p v-if="pendingInfo" class="info">{{ pendingInfo }}</p>
      <p v-if="isPending" class="info">Su reseña está pendiente de ser aprobada.</p>
      <p v-if="isRejected" class="info">Motivo de rechazo: {{ props.existingReview?.motivo_rechazo }}</p>
      <p v-if="isRejected" class="notice">Para publicar otra reseña primero debes eliminar la reseña rechazada.</p>
      <div class="actions">
        <button
          v-if="!hasExisting"
          type="submit"
          :disabled="submitting"
        >
          {{ submitting ? 'Guardando…' : 'Publicar' }}
        </button>
        <button
          v-if="hasExisting"
          type="button"
          class="secondary danger"
          :disabled="submitting"
          @click="confirmDelete"
        >Eliminar</button>
      </div>
    </form>
    <p v-if="hasExisting && pendingInfo" class="notice">{{ pendingInfo }}</p>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue';
import { createReview, deleteReview, validateReviewFields } from '@/services/reviewsService.js';

// Props: el padre provee siteId y la reseña existente (si la obtuvo del API) y usuario.
const props = defineProps({
  siteId: { type: [String, Number], required: true },
  existingReview: { type: Object, default: null },
  currentUser: { type: Object, default: null }, // null si no autenticado
});
const emit = defineEmits(['saved', 'deleted']);

const score = ref( props.existingReview?.score ?? props.existingReview?.puntuacion ?? 5 );
const text = ref( props.existingReview?.text ?? props.existingReview?.texto ?? '' );
const submitting = ref(false);
const error = ref('');
const pendingInfo = ref('');

const hasExisting = computed(() => !!props.existingReview && (props.existingReview.id));
const isRejected = computed(() => !!props.existingReview && (String(props.existingReview?.estado || '').toLowerCase() === 'rechazada'));
const isApproved = computed(() => !!props.existingReview && ['aprobada','approved'].includes(String(props.existingReview?.estado || '').toLowerCase()));
const isPending = computed(() => !!props.existingReview && ['pendiente','pending'].includes(String(props.existingReview?.estado || '').toLowerCase()));

watch(() => props.existingReview, (nv) => {
  score.value = nv?.score ?? nv?.puntuacion ?? 5;
  text.value = nv?.text ?? nv?.texto ?? '';
  error.value = '';
  pendingInfo.value = '';
});

function handleError(msg){ error.value = msg; }

async function handleSubmit() {
  if (!props.currentUser) { handleError('Debes iniciar sesión para publicar.'); return; }
  error.value = '';
  pendingInfo.value = '';
  const validationMsg = validateReviewFields({ score: score.value, text: text.value });
  if (validationMsg) { handleError(validationMsg); return; }

  // No está permitido editar reseñas. Si existe cualquier reseña previa
  // (pendiente, aprobada o rechazada) el usuario debe eliminarla primero
  // para poder publicar una nueva.
  if (hasExisting.value) {
    handleError('Primero elimina la reseña existente para poder publicar otra.');
    return;
  }

  submitting.value = true;
  try {
    // Si no hay reseña previa, o la previa fue rechazada, creamos una nueva
    const resp = await createReview(props.siteId, { score: score.value, text: text.value });
    const st = (resp?.status || resp?.estado || '').toLowerCase();
    if (st && st !== 'approved' && st !== 'aprobada') {
      pendingInfo.value = 'Tu reseña está pendiente de aprobación.';
    }
    emit('saved', resp);
    alert('Reseña guardada correctamente');
  } catch (e) {
    handleError(e?.message || 'Error guardando la reseña');
  } finally {
    submitting.value = false;
  }
}

async function confirmDelete() {
  if (!hasExisting.value) return;
  if (!confirm('¿Eliminar tu reseña? Esta acción es permanente.')) return;
  submitting.value = true;
  error.value = '';
  try {
    await deleteReview(props.siteId, props.existingReview.id);
    emit('deleted', props.existingReview.id);
    alert('Reseña eliminada');
  } catch (e) {
    handleError(e?.message || 'Error eliminando la reseña');
  } finally {
    submitting.value = false;
  }
}
</script>

<style scoped>
.review-form { border:1px solid #e5e7eb; border-radius:8px; padding:1rem; background:#fff; }
.title { margin:0 0 .75rem; font-size:1.05rem; font-weight:600; }
.field { display:flex; flex-direction:column; gap:.4rem; margin-bottom:.75rem; }
select, textarea { border:1px solid #d1d5db; border-radius:6px; padding:.5rem; font:inherit; }
.actions { display:flex; gap:.5rem; margin-top:.5rem; }
button { cursor:pointer; background:#1f2937; color:#fff; border:none; border-radius:6px; padding:.45rem .9rem; font-size:.9rem; }
button.secondary { background:#6b7280; }
button.danger { background:#b91c1c; }
.error { color:#b91c1c; font-size:.85rem; margin:.25rem 0; }
.info { color:#1d4ed8; font-size:.8rem; margin:.25rem 0; }
.notice { font-size:.7rem; color:#64748b; margin-top:.5rem; }
</style>
