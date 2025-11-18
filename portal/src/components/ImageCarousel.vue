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

    <div class="dots">
      <button
        v-for="(img, i) in images"
        :key="img.id || img.url || i"
        :class="['dot', { active: i === currentIndex }]"
        @click="go(i)"
        :aria-label="`Ir a imagen ${i + 1} de ${images.length}`"
      >
        <span aria-hidden="true"></span>
      </button>
    </div>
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
const trackStyle = computed(() => ({
  transform: `translateX(-${currentIndex.value * props.slideWidth}px)`
}));

function next() {
  if (!props.images.length) return;
  currentIndex.value = (currentIndex.value + 1) % props.images.length;
}
function prev() {
  if (!props.images.length) return;
  currentIndex.value = (currentIndex.value - 1 + props.images.length) % props.images.length;
}
function go(i) {
  if (i >= 0 && i < props.images.length) currentIndex.value = i;
}

let timer = null;
function start() {
  if (props.autoPlay && props.images.length > 1) {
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

.dots {
  position: absolute;
  left: 0;
  bottom: .4rem;
  width: 100%;
  display:flex;
  justify-content:center;
  gap:.4rem;
}
.dot {
  width:10px;
  height:10px;
  border-radius:50%;
  background:#d1d5db;
  border:none;
  cursor:pointer;
  transition: background .25s, transform .25s;
}
.dot.active {
  background:#0EA5E9;
  transform: scale(1.25);
}
.dots button span { display: none; }

@media (max-width: 720px) {
  .nav { top: calc(50% - 16px); }
  .slide { height: 90px; }
}
</style>