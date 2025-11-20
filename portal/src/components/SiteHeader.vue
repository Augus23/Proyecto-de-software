<template>
  <header class="site-header">
    <div class="header-content">
      <div class="header-info">
        <h1>{{ title }}</h1>
        <p class="location">{{ location }}</p>
        <span class="chip" :class="chipClass">{{ conservation }}</span>
      </div>
      
      <button
        class="favorite-btn"
        :class="{ favorited: isFavorite }"
        @click="$emit('toggle-favorite')"
        :aria-pressed="isFavorite.toString()"
        :aria-label="isFavorite ? 'Quitar de favoritos' : 'Marcar como favorito'"
      >
        <span aria-hidden="true">{{ isFavorite ? '❤️' : '🤍' }}</span>
        <span class="sr-only">
          {{ isFavorite ? 'Quitar de favoritos' : 'Marcar como favorito' }}
        </span>
      </button>
    </div>
  </header>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  title: { type: String, required: true },
  city: { type: String, required: true },
  province: { type: String, required: true },
  conservation: { type: String, required: true },
  isFavorite: { type: Boolean, default: false }
});

defineEmits(['toggle-favorite']);

const location = computed(() => `${props.city}, ${props.province}`);
const chipClass = computed(() => `chip-${props.conservation?.toLowerCase() || ''}`);
</script>

<style scoped>
.site-header {
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 1.25rem;
  box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
}

.header-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.site-header h1 {
  font-size: 2rem;
  margin: 0;
  color: #111827;
}

.location {
  color: #6b7280;
  font-size: 1.1rem;
  margin: 0;
}

.chip {
  display: inline-block;
  padding: 0.4rem 0.8rem;
  border-radius: 1rem;
  font-size: 0.85rem;
  font-weight: 600;
  text-transform: capitalize;
  width: fit-content;
}

.chip-bueno { background: #d1fae5; color: #065f46; }
.chip-regular { background: #fef3c7; color: #92400e; }
.chip-malo { background: #fee2e2; color: #991b1b; }

.favorite-btn {
  padding: 0.75rem 1rem;
  background: #fda4af;
  color: #7f1d1d;
  border: none;
  border-radius: 9999px;
  cursor: pointer;
  font-weight: 600;
  font-size: 1.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.15);
  transition: all 0.3s ease;
  min-width: 50px;
  height: 50px;
}

.favorite-btn:hover { 
  background: #fb7185; 
  transform: scale(1.1);
}

.favorite-btn.favorited { 
  background: #f87171; 
  color: white;
  animation: heartBeat 0.3s ease;
}

@keyframes heartBeat {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.2); }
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
  .site-header h1 { 
    font-size: 1.5rem; 
  }
  
  .header-content {
    align-items: center;
  }
  
  .favorite-btn {
    min-width: 45px;
    height: 45px;
    font-size: 1.3rem;
  }
}

@media (max-width: 480px) {
  .site-header {
    padding: 1rem;
  }
  
  .site-header h1 { 
    font-size: 1.3rem; 
  }
  
  .location {
    font-size: 1rem;
  }
  
  .favorite-btn {
    min-width: 40px;
    height: 40px;
    font-size: 1.2rem;
  }
}
</style>