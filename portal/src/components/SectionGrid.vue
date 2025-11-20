<template>
  <section class="section">
    <div class="section-header">
      <h2 class="section-title">{{ title }}</h2>

      <div class="header-right">
        <button v-if="showViewAll" class="btn-view-all" @click="$emit('view-all')">Ver todo</button>
        <div class="actions">
          <button class="btn-icon" @click="scrollPrev" :aria-label="`Anterior ${title}`">‹</button>
          <button class="btn-icon" @click="scrollNext" :aria-label="`Siguiente ${title}`">›</button>
        </div>
      </div>
    </div>

    <div v-if="loading" class="loading">Cargando...</div>
    <div v-else-if="!sites || sites.length === 0" class="empty">No hay sitios disponibles.</div>

    <div v-else class="carousel" ref="track" @scroll="onScroll">
      <div class="carousel-track">
        <SiteCard
          v-for="s in sites"
          :key="s.id ?? s._id"
          :site="s"
          class="carousel-item"
        />
      </div>
    </div>

    <div class="dots" v-if="sites && sites.length > 0">
      <button
        v-for="(dot, i) in pages"
        :key="i"
        :class="['dot', { active: i === currentPage }]"
        @click="goToPage(i)"
        :aria-label="`Ir a página ${i + 1} de ${title}`"
      />
    </div>
  </section>
</template>

<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from "vue";
import SiteCard from "@/components/SiteCard.vue";

const props = defineProps({
  title: { type: String, default: "" },
  sites: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  showViewAll: { type: Boolean, default: true }
});
defineEmits(["view-all"]);

const track = ref(null);
const currentPage = ref(0);
const vw = ref(1024);

// Scroll helpers
function scrollNext() {
  if (!track.value) return;
  const w = track.value.clientWidth || 1;
  track.value.scrollBy({ left: w, behavior: "smooth" });
}
function scrollPrev() {
  if (!track.value) return;
  const w = track.value.clientWidth || 1;
  track.value.scrollBy({ left: -w, behavior: "smooth" });
}

function onScroll() {
  if (!track.value) return;
  const w = track.value.clientWidth || 1;
  const page = Math.round((track.value.scrollLeft || 0) / w);
  currentPage.value = page;
}

const pages = computed(() => {
  const items = Array.isArray(props.sites) ? props.sites.length : 0;
  const visible = vw.value >= 640 ? 4 : 2; // antes 3 -> ahora 4
  return Math.max(1, Math.ceil(items / visible));
});

function goToPage(i) {
  if (!track.value) return;
  const w = track.value.clientWidth || 1;
  track.value.scrollTo({ left: i * w, behavior: "smooth" });
  currentPage.value = i;
}

// reaccionar a cambios de lista
watch(
  () => props.sites,
  async () => {
    await nextTick();
    setTimeout(() => onScroll(), 50);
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
});

onBeforeUnmount(() => {
  window.removeEventListener("resize", onResize);
});
</script>

<style scoped>
.section {
  margin: 1rem 0;
}
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.6rem;
}
.section-title {
  font-size: 1.1rem;
  font-weight: 600;
  margin: 0;
  color: #0f172a;
}
.header-right {
  display:flex;
  align-items:center;
  gap:0.5rem;
}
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

.actions {
  display: flex;
  gap: 0.4rem;
}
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

.loading, .empty {
  color: #374151;
  padding: 0.75rem 0;
}

/* Carousel */
.carousel {
  /* Allow horizontal touch scrolling on mobile */
  overflow-x: auto;
  overflow-y: hidden;
  width: 100%;
    -webkit-overflow-scrolling: touch;
    /* Allow the browser to decide axis handling so vertical page scroll still works
      when starting a touch on a carousel item. If we force `pan-x`, vertical
      scrolling is blocked when the gesture starts on the carousel. */
    touch-action: auto;
  scroll-snap-type: x mandatory;
  -ms-overflow-style: none; /* hide scrollbar IE/Edge */
  scrollbar-width: none; /* hide scrollbar Firefox */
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
    flex: 0 0 calc(25% - 0.5625rem);  /* 4 por vista */
    max-width: calc(25% - 0.5625rem);
    scroll-snap-align: start;
  }
}

/* Puntos / Dots */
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
