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
      <p class="views-count">
        {{ siteViews }} visita{{ siteViews === 1 ? '' : 's' }}
      </p>
      <p class="reviews-count">
        {{ reviewsCount }} reseña{{ reviewsCount === 1 ? '' : 's' }}
      </p>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  rating: { type: Number, default: 0 },
  reviewsCount: { type: Number, default: 0 },
  siteViews: { type: Number, default: 0 }
});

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
  margin-bottom: 0.5rem;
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

.views-count {
  font-size: 0.95rem; 
  color: #6b7280; 
  margin: 0 0 0.25rem 0;
  display: flex;
  align-items: center;
  gap: 0.25rem;
}

.reviews-count { 
  font-size: 0.95rem; 
  color: #6b7280; 
  margin: 0;
}

/* RESPONSIVE */
@media (max-width: 768px) {
  .rating-section {
    padding: 1rem;
  }
  
  .rating-info h2 {
    font-size: 1.15rem;
  }
  
  .stars {
    font-size: 1.35rem;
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
  
  .views-count,
  .reviews-count {
    font-size: 0.9rem;
  }
}
</style>