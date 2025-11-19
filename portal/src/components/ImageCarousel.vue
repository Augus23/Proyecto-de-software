<template>
  <div class="carousel" v-if="images?.length">
    <button class="nav prev" @click="prev" aria-label="Imagen anterior">‹</button>

    <div class="viewport">
      <div class="track" :style="trackStyle">
        <div v-for="img in images" :key="img.id || img.url" class="slide">
          <img :src="img.url" :alt="img.alt" loading="lazy" />
        </div>
      </div>
    </div>

    <button class="nav next" @click="next" aria-label="Imagen siguiente">›</button>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue';

const props = defineProps({
  images: { type: Array, default: () => [] },
  slideWidth: { type: Number, default: 200 },
  autoPlay: { type: Boolean, default: true },
  interval: { type: Number, default: 5000 }
});

const currentIndex = ref(0);

// Calcular cuántas imágenes caben en el viewport
const maxIndex = computed(() => {
  if (!props.images.length) return 0;
  // Calcular ancho real del viewport (restando padding de 56px cada lado)
  const viewportWidth = window.innerWidth > 768 
    ? window.innerWidth - 200  // desktop: margen generoso
    : window.innerWidth - 150; // móvil
  
  const visibleSlides = Math.floor(viewportWidth / props.slideWidth);
  
  // Si hay menos imágenes que las que caben, maxIndex = 0 (no desplazar)
  if (props.images.length <= visibleSlides) return 0;
  
  return props.images.length - visibleSlides;
});

const trackStyle = computed(() => ({
  transform: `translateX(-${currentIndex.value * props.slideWidth}px)`
}));

function next() {
  if (!props.images.length) return;
  if (currentIndex.value < maxIndex.value) {
    currentIndex.value++;
  } else {
    currentIndex.value = 0; // volver al inicio
  }
}
function prev() {
  if (!props.images.length) return;
  if (currentIndex.value > 0) {
    currentIndex.value--;
  } else {
    currentIndex.value = maxIndex.value; // ir al final
  }
}
function go(i) {
  if (i >= 0 && i <= maxIndex.value) currentIndex.value = i;
}

let timer = null;
function start() {
  // Solo hacer autoplay si hay suficientes imágenes para desplazar
  if (props.autoPlay && maxIndex.value > 0) {
    timer = setInterval(next, props.interval);
  }
}
function stop() {
  if (timer) { clearInterval(timer); timer = null; }
}

onMounted(start);
onBeforeUnmount(stop);
watch(() => props.images.length, () => {
  currentIndex.value = 0;
  stop(); start();
});
</script>

<style scoped>
.carousel {
  position: relative;
  background: #fff;
  border: 1px solid #e5e7eb;
  padding: .75rem .75rem 1.75rem;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0,0,0,.06);
  overflow: visible;
}

.viewport {
  overflow-x: hidden;
  overflow-y: hidden;
  width: 100%;
  padding: 0 56px;    /* espacio para botones */
  box-sizing: border-box;
}

.track {
  display: flex;
  flex-wrap: nowrap;
  transition: transform 0.3s ease;
}

.slide {
  flex: 0 0 auto;
  width: 200px;       /* en sync con prop slideWidth */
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
  display:flex;
  align-items:center;
  justify-content:center;
  backdrop-filter: blur(2px);
  transition: background .2s;
  z-index: 20;
  pointer-events: auto;
}
.nav:hover { background: rgba(0,0,0,.55); }
.nav.prev { left: 12px; }
.nav.next { right: 12px; }

@media (max-width: 720px) {
  .nav { top: calc(50% - 16px); }
  .slide { height: 90px; }
}
</style>