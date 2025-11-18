<template>
  <section class="rating-section">
    <div class="rating-info">
      <h2>Calificación promedio</h2>
      <div class="stars">
        <span
          v-for="n in 5"
          :key="n"
          :class="{ filled: n <= roundedRating }"
        >
          {{ n <= roundedRating ? "★" : "☆" }}
        </span>
      </div>
      <p class="reviews-count">
        {{ reviewsCount }} reseña{{ reviewsCount === 1 ? '' : 's' }}
      </p>
    </div>
    <button
      class="favorite-btn"
      :class="{ favorited: isFavorite }"
      @click="$emit('toggle-favorite')"
      :aria-pressed="isFavorite.toString()"
      :aria-label="isFavorite ? 'Quitar de favoritos' : 'Marcar como favorito'"
    >
      <span aria-hidden="true">{{ isFavorite ? '❤️' : '🤍 Favorito' }}</span>
      <span class="sr-only">
        {{ isFavorite ? 'Quitar de favoritos' : 'Marcar como favorito' }}
      </span>
    </button>
  </section>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  rating: { type: Number, default: 0 },
  reviewsCount: { type: Number, default: 0 },
  isFavorite: { type: Boolean, default: false }
});

defineEmits(['toggle-favorite']);

const roundedRating = computed(() => Math.round(props.rating));
</script>

<style scoped>
.rating-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  background: #fff;
  padding: 1.25rem;
  border-radius: 0.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}
.rating-info h2 { font-size: 1.25rem; margin: 0 0 0.5rem; color: #111827; }
.stars { font-size: 1.5rem; color: #d1d5db; }
.stars .filled { color: #fbbf24; }
.favorite-btn {
  padding: 0.65rem 1.4rem;
  background: #fda4af;
  color: #7f1d1d;
  border: none;
  border-radius: 9999px;
  cursor: pointer;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
  transition: background 0.2s, transform 0.2s;
}
.favorite-btn:hover { background: #fb7185; transform: translateY(-2px); }
.favorite-btn.favorited { background: #f87171; color: white; }
.reviews-count { font-size: 0.95rem; color: #6b7280; margin-top: 0.25rem; }
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

@media (max-width: 720px) {
  .rating-section { flex-direction: column; align-items: flex-start; }
  .favorite-btn { width: 100%; justify-content: center; }
}
</style>