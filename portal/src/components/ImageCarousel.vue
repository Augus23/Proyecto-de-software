<template>
  <div class="carousel-wrapper" v-if="images?.length">
    <div class="carousel-header" v-if="title || showViewAll || canSlide">
      <h3 v-if="title" class="carousel-title">{{ title }}</h3>

      <div class="header-right">
        <button v-if="showViewAll" class="btn-view-all" @click="$emit('view-all')">
          Ver todo
        </button>

        <!-- controles prev/next solo si puede deslizar -->
        <div class="actions" v-if="canSlide">
          <button class="btn-icon" @click="scrollPrev" :aria-label="`Anterior ${title}`">‹</button>
          <button class="btn-icon" @click="scrollNext" :aria-label="`Siguiente ${title}`">›</button>
        </div>
      </div>
    </div>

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
          <!-- replico la estructura de tu slide original -->
          <div class="slide">
            <img :src="img.url" :alt="img.alt" loading="lazy" />
          </div>
        </div>
      </div>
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

// requisito: solo permitir deslizar si hay más de 4 imágenes
const canSlide = computed(() => Array.isArray(props.images) && props.images.length > 4);

// calcula cuántos items visibles por "página" dependiendo del ancho (coherente con CSS)
const visibleCount = computed(() => (vw.value >= 640 ? 4 : 2));

// cantidad de páginas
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
  // clamp entre 0 y pages-1
  currentPage.value = Math.max(0, Math.min(page, pages.value - 1));
}

function goToPage(i) {
  if (!track.value || !canSlide.value) return;
  const w = track.value.clientWidth || 1;
  track.value.scrollTo({ left: i * w, behavior: "smooth" });
  currentPage.value = i;
}

// Autoplay: solo si canSlide y prop autoPlay
function startAuto() {
  stopAuto();
  if (props.autoPlay && canSlide.value) {
    timer = setInterval(() => {
      // si estamos en la última página, vamos a la 0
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

// reaccionar a cambios en images (reiniciar página y autoplay)
watch(
  () => props.images,
  async () => {
    currentPage.value = 0;
    await nextTick();
    // pequeña espera para que el DOM actualice el tamaño del track
    setTimeout(() => {
      onScroll();
      stopAuto();
      startAuto();
    }, 60);
  },
  { immediate: true }
);

// reaccionar a resize para recalcular visible count y página
function onResize() {
  vw.value = window.innerWidth || 1024;
  // after viewport change, recalc page based on new width
  onScroll();
}

onMounted(() => {
  // inicializar vw y scroll
  onResize();
  // give browser a tick to render
  setTimeout(() => onScroll(), 50);
  window.addEventListener("resize", onResize, { passive: true });

  // iniciar autoplay si corresponde
  startAuto();
});

onBeforeUnmount(() => {
  window.removeEventListener("resize", onResize);
  stopAuto();
});
</script>

<style scoped>
/* Reaprovecho estilos y los adapto al layout de scroll */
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

.actions { display:flex; gap:0.4rem; }
.btn-icon {
  background: #fff;
  border: 1px solid #e5e7eb;
  color: #111827;
  width: 34px;
  height: 34px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 18px;
  line-height: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
.btn-icon:hover { background:#f3f4f6; }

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

/* items: por defecto 2 por vista en mobile */
.carousel-item {
  flex: 0 0 calc(50% - 0.375rem);
  max-width: calc(50% - 0.375rem);
  scroll-snap-align: start;
}

/* a partir de 640px -> 4 por vista */
@media (min-width: 640px) {
  .carousel-item {
    flex: 0 0 calc(25% - 0.5625rem);
    max-width: calc(25% - 0.5625rem);
    scroll-snap-align: start;
  }
}

/* slide interno similar a tu diseño original */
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

/* dots */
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
</style>
