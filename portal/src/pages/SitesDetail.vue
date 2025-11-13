<template>
  <div class="max-w-5xl mx-auto p-6" v-if="!loading && site">
    <!-- Encabezado -->
    <header class="mb-6">
      <h1 class="text-3xl font-bold">{{ site.nombre }}</h1>
      <p class="text-gray-600">{{ site.ciudad }}, {{ site.provincia }}</p>
      <span class="inline-block mt-2 px-3 py-1 bg-blue-100 text-blue-800 text-sm rounded-full">
        Estado: {{ site.estado_conservacion }}
      </span>
    </header>

    <!-- Imágenes -->
    <section class="mb-8">
      <div class="w-full h-64 bg-gray-200 rounded-xl flex items-center justify-center mb-4">
        <span class="text-gray-500">Imagen de portada (espacio reservado)</span>
      </div>
      <div class="flex space-x-2 overflow-x-auto">
        <div
          v-for="i in 4"
          :key="i"
          class="w-32 h-32 bg-gray-100 rounded-lg flex items-center justify-center text-gray-400"
        >
          Imagen {{ i }}
        </div>
      </div>
    </section>

    <!-- Descripción -->
    <section class="mb-6">
      <h2 class="text-xl font-semibold mb-2">Descripción</h2>
      <p>{{ showFull ? site.descripcion_completa : site.descripcion_breve }}</p>
      <button
        class="text-blue-600 mt-2"
        @click="showFull = !showFull"
      >
        {{ showFull ? "Ver menos" : "Ver más" }}
      </button>
    </section>

    <!-- Tags -->
    <section class="mb-6" v-if="site.tags?.length">
      <h2 class="text-xl font-semibold mb-2">Tags</h2>
      <div class="flex flex-wrap gap-2">
        <span
          v-for="tag in site.tags"
          :key="tag.id"
          class="px-3 py-1 bg-gray-200 rounded-full hover:bg-gray-300 text-sm cursor-pointer"
        >
          #{{ tag.nombre }}
        </span>
      </div>
    </section>

    <!-- Mapa -->
    <section class="mb-8">
      <h2 class="text-xl font-semibold mb-2">Ubicación</h2>
      <div class="w-full h-64 bg-gray-200 flex items-center justify-center rounded-xl">
        <span class="text-gray-500">
          Mapa con marcador en ({{ site.latitud }}, {{ site.longitud }})
        </span>
      </div>
    </section>

    <!-- Calificación -->
    <section class="mb-8">
      <h2 class="text-xl font-semibold mb-2">Calificación promedio</h2>
      <div class="flex items-center space-x-2">
        <div>
          <span v-for="n in 5" :key="n" class="text-yellow-400">
            {{ n <= Math.round(site.puntaje_promedio) ? "★" : "☆" }}
          </span>
        </div>
        <span class="text-gray-600">
          {{ site.puntaje_promedio?.toFixed(1) || '0.0' }}
        </span>
      </div>
    </section>

    <!-- Botón favorito -->
    <section>
      <button
        class="px-4 py-2 bg-gray-800 text-white rounded-lg hover:bg-black transition"
      >
        ❤️ Marcar como favorito
      </button>
    </section>
  </div>

  <!-- Loading / Error -->
  <div v-else class="text-center py-12">
    <p v-if="loading">Cargando sitio...</p>
    <p v-else class="text-red-600">{{ error }}</p>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { fetchSiteById } from '@/services/sitesDetailService.js'


const route = useRoute()
const router = useRouter()

const site = ref(null)
const loading = ref(true)
const error = ref(null)
const showFull = ref(false)

onMounted(async () => {
  try {
    const id = route.params.id
    site.value = await fetchSiteById(id)
  } catch (err) {
    console.error("Error al obtener el sitio:", err)
    error.value = "No se pudo cargar el sitio."
  } finally {
    loading.value = false
  }
})
</script>

