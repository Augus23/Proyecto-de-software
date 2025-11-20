<template>
  <div class="carousel" v-if="images?.length">
    <button 
      class="nav prev" 
      @click="prev" 
      aria-label="Imagen anterior"
      :disabled="currentIndex === 0 && !loop"
    >‹</button>

    <div class="viewport">
      <div class="track" :style="trackStyle">
        <div v-for="(img, idx) in images" :key="img.id || img.url || idx" class="slide">
          <img :src="getImageUrl(img)" :alt="img.title || img.alt || 'Imagen'" loading="lazy" />
        </div>
      </div>
    </div>

    <button 
      class="nav next" 
      @click="next" 
      aria-label="Imagen siguiente"
      :disabled="currentIndex >= maxIndex && !loop"
    >›</button>

    <!-- Indicadores (opcional) -->
    <div class="dots" v-if="images.length > 1">
      <button 
        v-for="(_, idx) in images" 
        :key="idx"
        class="dot"
        :class="{ active: idx === currentIndex }"
        @click="go(idx)"
        :aria-label="`Ir a imagen ${idx + 1}`"
      ></button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue';

const props = defineProps({
  images: { type: Array, default: () => [] },
  slideWidth: { type: Number, default: 200 },
  autoPlay: { type: Boolean, default: true },
  interval: { type: Number, default: 5000 },
  loop: { type: Boolean, default: true }
});

const currentIndex = ref(0);
const viewportWidth = ref(0);

// Función para obtener URL completa de la imagen
function getImageUrl(img) {
  if (!img) return '/placeholder.jpg';
  
  const url = typeof img === 'string' ? img : (img.url || '');
  
  if (!url) return '/placeholder.jpg';
  if (/^https?:\/\//i.test(url)) return url;
  
  // Construir URL de MinIO si es ruta relativa
  return `https://minio.proyecto2025.linti.unlp.edu.ar/grupo07/${url.replace(/^\/+/, '')}`;
}

// Actualizar ancho del viewport
function updateViewportWidth() {
  viewportWidth.value = window.innerWidth;
}

// Calcular índice máximo basado en el ancho del viewport
const maxIndex = computed(() => {
  if (!props.images.length) return 0;
  
  const padding = viewportWidth.value > 768 ? 112 : 96;
  const availableWidth = viewportWidth.value - padding;
  const gap = 8;
  
  const visibleSlides = Math.floor((availableWidth + gap) / (props.slideWidth + gap));
  
  // Si todas las imágenes caben, no permitir scroll
  if (props.images.length <= visibleSlides) return 0;
  
  return props.images.length - visibleSlides;
});

const trackStyle = computed(() => ({
  transform: `translateX(-${currentIndex.value * (props.slideWidth + 8)}px)`,
  transition: 'transform 0.3s ease'
}));

function next() {
  if (!props.images.length) return;
  
  if (currentIndex.value < maxIndex.value) {
    currentIndex.value++;
  } else if (props.loop) {
    currentIndex.value = 0;
  }
}

function prev() {
  if (!props.images.length) return;
  
  if (currentIndex.value > 0) {
    currentIndex.value--;
  } else if (props.loop) {
    currentIndex.value = maxIndex.value;
  }
}

function go(i) {
  if (i >= 0 && i < props.images.length) {
    currentIndex.value = Math.min(i, maxIndex.value);
  }
}

let timer = null;

function start() {
  stop();
  if (props.autoPlay && maxIndex.value > 0) {
    timer = setInterval(next, props.interval);
  }
}

function stop() {
  if (timer) {
    clearInterval(timer);
    timer = null;
  }
}

onMounted(() => {
  updateViewportWidth();
  window.addEventListener('resize', updateViewportWidth);
  start();
});

onBeforeUnmount(() => {
  window.removeEventListener('resize', updateViewportWidth);
  stop();
});

watch(() => props.images.length, () => {
  currentIndex.value = 0;
  stop();
  start();
});

// Pausar autoplay al hacer hover
function handleMouseEnter() {
  if (props.autoPlay) stop();
}

function handleMouseLeave() {
  if (props.autoPlay) start();
}
</script>

<style scoped>
.carousel {
  position: relative;
  background: #fff;
  border: 1px solid #e5e7eb;
  padding: .75rem .75rem 1rem;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0,0,0,.06);
  overflow: visible;
}

.viewport {
  overflow: hidden;
  width: 100%;
  padding: 0 56px;
  box-sizing: border-box;
}

.track {
  display: flex;
  flex-wrap: nowrap;
  gap: 8px;
}

.slide {
  flex: 0 0 auto;
  width: 200px;
  height: 140px;
  border-radius: 8px;
  background: #f3f4f6;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
}

.slide img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.nav {
  position: absolute;
  top: calc(50% - 18px);
  width: 36px;
  height: 36px;
  border: none;
  background: rgba(0,0,0,.35);
  color: #fff;
  font-size: 20px;
  border-radius: 50%;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  backdrop-filter: blur(2px);
  transition: background .2s;
  z-index: 20;
}

.nav:hover:not(:disabled) {
  background: rgba(0,0,0,.55);
}

.nav:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

.nav.prev { left: 12px; }
.nav.next { right: 12px; }

/* Indicadores */
.dots {
  display: flex;
  justify-content: center;
  gap: 8px;
  margin-top: 12px;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  border: none;
  background: #d1d5db;
  cursor: pointer;
  padding: 0;
  transition: background 0.2s;
}

.dot:hover {
  background: #9ca3af;
}

.dot.active {
  background: #1976d2;
}

/* RESPONSIVE */
@media (max-width: 768px) {
  .carousel {
    padding: 0.5rem 0.5rem 0.75rem;
    border-radius: 8px;
  }
  
  .viewport {
    padding: 0 48px;
  }
  
  .slide {
    width: 150px;
    height: 100px;
  }
  
  .nav {
    width: 32px;
    height: 32px;
    top: calc(50% - 16px);
    font-size: 18px;
  }
  
  .nav.prev { left: 8px; }
  .nav.next { right: 8px; }
}

@media (max-width: 480px) {
  .viewport {
    padding: 0 40px;
  }
  
  .slide {
    width: 120px;
    height: 80px;
    border-radius: 6px;
  }
  
  .track {
    gap: 6px;
  }
  
  .nav {
    width: 28px;
    height: 28px;
    font-size: 16px;
  }
  
  .nav.prev { left: 6px; }
  .nav.next { right: 6px; }
  
  .dots {
    gap: 6px;
    margin-top: 8px;
  }
  
  .dot {
    width: 6px;
    height: 6px;
  }
}
</style>