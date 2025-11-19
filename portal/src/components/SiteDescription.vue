<template>
  <section class="description-section">
    <h2>Descripción</h2>
    <p>{{ displayText }}</p>
    <button
      class="toggle-btn"
      @click="toggleFull"
      :aria-expanded="showFull.toString()"
    >
      {{ showFull ? "Ver menos ▲" : "Ver más ▼" }}
    </button>
  </section>
</template>

<script setup>
import { ref, computed } from 'vue';

const props = defineProps({
  shortDescription: { type: String, default: '' },
  fullDescription: { type: String, default: '' }
});

const showFull = ref(false);
const displayText = computed(() =>
  showFull.value ? props.fullDescription : props.shortDescription
);
const toggleFull = () => { showFull.value = !showFull.value; };
</script>

<style scoped>
.description-section {
  background: #fff;
  padding: 1.25rem;
  border-radius: 0.5rem;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}
.description-section h2 {
  margin: 0 0 0.75rem;
  font-size: 1.5rem;
  color: #111827;
}
.description-section p {
  line-height: 1.6;
  color: #374151;
  margin: 0 0 0.75rem;
}
.toggle-btn {
  padding: 0.6rem 1.2rem;
  background: linear-gradient(135deg, #3B82F6 0%, #06B6D4 100%);
  color: white;
  border: none;
  border-radius: 10px;
  cursor: pointer;
  font-weight: 600;
  font-size: 0.95rem;
  box-shadow: 0 2px 8px rgba(59, 130, 246, 0.3);
  transition: all 0.3s ease;
}
.toggle-btn:hover {
  background: linear-gradient(135deg, #2563EB 0%, #0891B2 100%);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
}

/* RESPONSIVE */
@media (max-width: 768px) {
  .description-section {
    padding: 1rem;
  }
  
  .description-section h2 {
    font-size: 1.25rem;
  }
  
  .description-section p {
    font-size: 0.95rem;
  }
  
  .toggle-btn {
    width: 100%;
    justify-content: center;
  }
}

@media (max-width: 480px) {
  .description-section {
    padding: 0.85rem;
  }
  
  .description-section h2 {
    font-size: 1.15rem;
  }
  
  .toggle-btn {
    font-size: 0.9rem;
    padding: 0.55rem 1rem;
  }
}
</style>