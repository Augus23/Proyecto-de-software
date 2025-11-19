<template>
  <section class="rating-section">
    <div class="rating-info">
      <h2>Calificación promedio</h2>
      <div class="stars">
        <span
          v-for="n in 5"
          :key="n"
          :class="getStarClass(n)"
        >
          {{ getStarSymbol(n) }}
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

// Determina si una estrella debe estar llena, media o vacía
function getStarClass(position) {
  const diff = props.rating - position + 1;
  
  if (diff >= 1) {
    return 'filled'; // Estrella completa
  } else if (diff >= 0.25 && diff < 1) {
    return 'half-filled'; // Media estrella
  } else {
    return 'empty'; // Estrella vacía
  }
}

// Devuelve el símbolo correcto para cada estrella
function getStarSymbol(position) {
  const diff = props.rating - position + 1;
  
  if (diff >= 1) {
    return '★'; // Estrella llena
  } else if (diff >= 0.25 && diff < 1) {
    return '⯨'; // Media estrella (puedes usar también '⭐' o '✬')
  } else {
    return '☆'; // Estrella vacía
  }
}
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

.rating-info h2 { 
  font-size: 1.25rem; 
  margin: 0 0 0.5rem; 
  color: #111827; 
}

.stars { 
  font-size: 1.5rem; 
  letter-spacing: 2px;
  display: flex;
  gap: 2px;
}

.stars span {
  color: #d1d5db;
  transition: color 0.2s;
}

.stars .filled { 
  color: #fbbf24;
}

.stars .half-filled { 
  color: #fbbf24;
  opacity: 0.6;
}

.stars .empty {
  color: #d1d5db;
}

.rating-value {
  font-size: 1rem;
  font-weight: 600;
  color: #374151;
  margin: 0.25rem 0 0;
}

.reviews-count { 
  font-size: 0.95rem; 
  color: #6b7280; 
  margin-top: 0.25rem; 
}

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
  white-space: nowrap;
}

.favorite-btn:hover { 
  background: #fb7185; 
  transform: translateY(-2px); 
}

.favorite-btn.favorited { 
  background: #f87171; 
  color: white; 
}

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

/* RESPONSIVE */
@media (max-width: 768px) {
  .rating-section { 
    flex-direction: column; 
    align-items: flex-start;
    padding: 1rem;
    gap: 0.75rem;
  }
  
  .rating-info h2 {
    font-size: 1.15rem;
  }
  
  .stars {
    font-size: 1.35rem;
  }
  
  .favorite-btn { 
    width: 100%; 
    justify-content: center;
    padding: 0.75rem 1.2rem;
  }
}

@media (max-width: 480px) {
  .rating-section {
    padding: 0.85rem;
  }
  
  .rating-info h2 {
    font-size: 1.05rem;
  }
  
  .stars {
    font-size: 1.25rem;
    letter-spacing: 1px;
  }
  
  .reviews-count {
    font-size: 0.9rem;
  }
}
</style>