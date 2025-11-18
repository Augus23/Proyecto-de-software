<template>
  <div class="site-detail-page">
    <div v-if="loading" class="loading">Cargando sitio...</div>
    <div v-else-if="error" class="error">{{ error }}</div>

    <DetailCard
      v-else
      :site="site"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { fetchSiteById } from '@/services/sitesDetailService.js'
import DetailCard from '@/components/DetailCard.vue'

const route = useRoute()
const site = ref(null)
const loading = ref(true)
const error = ref(null)

onMounted(async () => {
  try {
    const id = route.params.id
    site.value = await fetchSiteById(id)
  } catch (err) {
    error.value = "No se pudo cargar el sitio."
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
  .site-detail-page {
    padding: 1rem;
    max-width: 1100px;
    margin: 0 auto;  
  }
  .loading, .error {
    text-align: center;
    padding: 2rem;
}
</style>





