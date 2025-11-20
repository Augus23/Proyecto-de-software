<template>
  <div class="carousel-wrapper" v-if="images?.length">
    <div class="carousel-header" v-if="title || showViewAll">
      <h3 v-if="title" class="carousel-title">{{ title }}</h3>

      <div class="header-right">
        <button v-if="showViewAll" class="btn-view-all" @click="$emit('view-all')">
          Ver todo
        </button>
      </div>
    </div>

    <div class="carousel-container">
      <!-- Botón izquierdo -->
      <button 
        v-if="canSlide" 
        class="nav-btn nav-left" 
        @click="scrollPrev" 
        :aria-label="`Anterior ${title}`"
      >‹</button>

      <div
        class="carousel"
        ref="track"
        @scroll="onScroll"
        @mouseenter="stopAuto"
        @mouseleave="startAuto"
      >
        <div class="carousel-track">
          <div
            v-for="img in images"
            :key="img.id || img.url"
            class="carousel-item"
          >
            <div class="slide">
              <img :src="img.url" :alt="img.alt" loading="lazy" />
            </div>
          </div>
        </div>
      </div>

      <!-- Botón derecho -->
      <button 
        v-if="canSlide" 
        class="nav-btn nav-right" 
        @click="scrollNext" 
        :aria-label="`Siguiente ${title}`"
      >›</button>
    </div>

    <div class="dots" v-if="canSlide && pages > 1">
      <button
        v-for="i in pages"
        :key="i-1"
        :class="['dot', { active: (i-1) === currentPage }]"
        @click="goToPage(i-1)"
        :aria-label="`Ir a página ${i}`"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from "vue";

const props = defineProps({
  images: { type: Array, default: () => [] },
  autoPlay: { type: Boolean, default: true },
  interval: { type: Number, default: 4000 },
  title: { type: String, default: "" },
  showViewAll: { type: Boolean, default: false }
});
const emit = defineEmits(["view-all"]);

const track = ref(null);
const currentPage = ref(0);
const vw = ref(window.innerWidth || 1024);
let timer = null;

const canSlide = computed(() => Array.isArray(props.images) && props.images.length > 4);
const visibleCount = computed(() => (vw.value >= 640 ? 4 : 2));
const pages = computed(() => {
  const items = Array.isArray(props.images) ? props.images.length : 0;
  return Math.max(1, Math.ceil(items / visibleCount.value));
});

function scrollNext() {
  if (!track.value || !canSlide.value) return;
  const w = track.value.clientWidth || 1;
  track.value.scrollBy({ left: w, behavior: "smooth" });
}
function scrollPrev() {
  if (!track.value || !canSlide.value) return;
  const w = track.value.clientWidth || 1;
  track.value.scrollBy({ left: -w, behavior: "smooth" });
}

function onScroll() {
  if (!track.value) return;
  const w = track.value.clientWidth || 1;
  const page = Math.round((track.value.scrollLeft || 0) / w);
  currentPage.value = Math.max(0, Math.min(page, pages.value - 1));
}

function goToPage(i) {
  if (!track.value || !canSlide.value) return;
  const w = track.value.clientWidth || 1;
  track.value.scrollTo({ left: i * w, behavior: "smooth" });
  currentPage.value = i;
}

function startAuto() {
  stopAuto();
  if (props.autoPlay && canSlide.value) {
    timer = setInterval(() => {
      const nextPage = (currentPage.value + 1) % pages.value;
      goToPage(nextPage);
    }, props.interval);
  }
}
function stopAuto() {
  if (timer) {
    clearInterval(timer);
    timer = null;
  }
}

watch(
  () => props.images,
  async () => {
    currentPage.value = 0;
    await nextTick();
    setTimeout(() => {
      onScroll();
      stopAuto();
      startAuto();
    }, 60);
  },
  { immediate: true }
);

function onResize() {
  vw.value = window.innerWidth || 1024;
  onScroll();
}

onMounted(() => {
  onResize();
  setTimeout(() => onScroll(), 50);
  window.addEventListener("resize", onResize, { passive: true });
  startAuto();
});

onBeforeUnmount(() => {
  window.removeEventListener("resize", onResize);
  stopAuto();
});
</script>

<style scoped>
.carousel-wrapper { width: 100%; }

.carousel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.6rem;
}
.carousel-title { font-size: 1.1rem; font-weight: 600; margin: 0; color: #0f172a; }
.header-right { display:flex; align-items:center; gap:0.5rem; }

.btn-view-all {
  background: transparent;
  border: none;
  color: #2563eb;
  cursor: pointer;
  font-weight: 600;
  padding: 0.25rem 0.5rem;
  border-radius: 6px;
}
.btn-view-all:hover { background: rgba(37,99,235,0.06); }

/* Contenedor del carrusel con botones */
.carousel-container {
  position: relative;
  width: 100%;
}

/* Botones de navegación laterales */
.nav-btn {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.95);
  border: 1px solid #e5e7eb;
  color: #111827;
  font-size: 24px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  transition: all 0.2s;
}

.nav-btn:hover {
  background: #fff;
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  transform: translateY(-50%) scale(1.05);
}

.nav-left {
  left: -20px;
}

.nav-right {
  right: -20px;
}

.carousel {
  overflow-x: auto;
  overflow-y: hidden;
  width: 100%;
  -webkit-overflow-scrolling: touch;
  touch-action: auto;
  scroll-snap-type: x mandatory;
  -ms-overflow-style: none;
  scrollbar-width: none;
}
.carousel::-webkit-scrollbar { display: none; }

.carousel-track {
  display: flex;
  gap: 0.75rem;
  padding: 0.25rem 0;
  will-change: transform;
}

.carousel-item {
  flex: 0 0 calc(50% - 0.375rem);
  max-width: calc(50% - 0.375rem);
  scroll-snap-align: start;
}

@media (min-width: 640px) {
  .carousel-item {
    flex: 0 0 calc(25% - 0.5625rem);
    max-width: calc(25% - 0.5625rem);
    scroll-snap-align: start;
  }
}

.slide {
  width: 100%;
  height: 140px;
  border-radius: 8px;
  background: #f3f4f6;
  overflow: hidden;
  display:flex;
  align-items:center;
  justify-content:center;
}
.slide img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display:block;
}

.dots {
  display:flex;
  gap:0.5rem;
  justify-content:center;
  margin-top:0.6rem;
}
.dot {
  width:8px;
  height:8px;
  border-radius:50%;
  background:#d1d5db;
  border:none;
  cursor:pointer;
}
.dot.active { background:#2563eb; }

/* Responsive: ocultar botones en mobile */
@media (max-width: 640px) {
  .nav-btn {
    display: none;
  }
}
</style>
