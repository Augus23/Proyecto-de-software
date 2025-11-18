<template>
  <div class="page">
    <h1>Mis favoritos</h1>
    <p class="subtitle">Sitios turísticos que marcaste como favoritos</p>
    
    <div v-if="loading" class="loading">
      <p>Cargando tus favoritos...</p>
    </div>
    
    <div v-else-if="favorites.length === 0" class="empty-state">
      <p>No has marcado ningún sitio como favorito todavía.</p>
      <RouterLink to="/sitios" class="btn-primary">
        Explorar sitios
      </RouterLink>
    </div>
    
    <div v-else>
      <div class="favorites-grid">
        <div v-for="fav in favorites" :key="fav.id" class="favorite-card">
          <img 
            v-if="fav.imagen" 
            :src="buildImageUrl(fav.imagen)" 
            :alt="fav.nombre" 
            class="card-image"
          />
          <div v-else class="card-image-placeholder">
            Sin imagen
          </div>
          
          <div class="card-content">
            <h3>{{ fav.nombre }}</h3>
            <p class="location">{{ fav.ciudad }}, {{ fav.provincia }}</p>
            
            <div class="card-actions">
              <RouterLink :to="`/sitios/${fav.sitio_id}`" class="btn-view">
                Ver sitio
              </RouterLink>
              <button @click="removeFav(fav.sitio_id)" class="btn-remove">
                Quitar
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Paginación -->
      <div class="pagination">
        <button 
          @click="changePage(meta.page - 1)" 
          :disabled="meta.page === 1"
          class="pagination-btn"
        >
          ← Anterior
        </button>
        
        <div class="pagination-info">
          Página {{ meta.page }} de {{ meta.total_pages || 1 }}
          <span class="total-items">({{ meta.total }} favoritos)</span>
        </div>
        
        <button 
          @click="changePage(meta.page + 1)" 
          :disabled="meta.page >= meta.total_pages || meta.total_pages === 0"
          class="pagination-btn"
        >
          Siguiente →
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { listUserFavorites, removeFavorite } from '@/services/favoritesService';
import { buildPublicImageUrl } from '@/utils/minio';
import { useRouter } from 'vue-router';

const favorites = ref([]);
const loading = ref(true);
const router = useRouter();
const meta = ref({
  page: 1,
  per_page: 12,
  total: 0,
  total_pages: 0
});

onMounted(async () => {
  await loadFavorites();
});

async function loadFavorites(page = 1) {
  loading.value = true;
  try {
    const response = await listUserFavorites(page, meta.value.per_page);
    favorites.value = response.data || [];
    meta.value = response.meta || meta.value;
  } catch (err) {
    console.error('Error cargando favoritos:', err);
    if (err.message.includes('401')) {
      router.push('/?error=auth_failed');
    }
  } finally {
    loading.value = false;
  }
}

function buildImageUrl(path) {
  return buildPublicImageUrl(path);
}

async function removeFav(sitioId) {
  if (!confirm('¿Quitar este sitio de favoritos?')) return;
  
  try {
    await removeFavorite(sitioId);
    // Remover de la lista local
    favorites.value = favorites.value.filter(f => f.sitio_id !== sitioId);
    // Actualizar el contador total
    meta.value.total--;
    
    // Si la página actual queda vacía y no es la primera, ir a la anterior
    if (favorites.value.length === 0 && meta.value.page > 1) {
      await loadFavorites(meta.value.page - 1);
    }
  } catch (err) {
    console.error('Error al quitar favorito:', err);
    alert('No se pudo quitar el favorito. Intenta de nuevo.');
  }
}

async function changePage(newPage) {
  if (newPage < 1 || newPage > meta.value.total_pages) return;
  
  // Scroll suave hacia arriba
  window.scrollTo({ top: 0, behavior: 'smooth' });
  
  await loadFavorites(newPage);
}
</script>

<style scoped>
.page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
}

h1 {
  font-size: 2rem;
  margin-bottom: 0.5rem;
  color: #212121;
}

.subtitle {
  color: #616161;
  margin-bottom: 2rem;
}

.loading {
  text-align: center;
  padding: 4rem 2rem;
  color: #757575;
}

.empty-state {
  text-align: center;
  padding: 4rem 2rem;
  background: white;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.empty-state p {
  color: #757575;
  margin-bottom: 1.5rem;
  font-size: 1.1rem;
}

.btn-primary {
  display: inline-block;
  padding: 0.75rem 1.5rem;
  background: #1976d2;
  color: white;
  text-decoration: none;
  border-radius: 4px;
  font-weight: 500;
  transition: all 0.2s;
}

.btn-primary:hover {
  background: #1565c0;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(25, 118, 210, 0.3);
}

.favorites-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.favorite-card {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  transition: transform 0.2s, box-shadow 0.2s;
}

.favorite-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 16px rgba(0,0,0,0.15);
}

.card-image {
  width: 100%;
  height: 200px;
  object-fit: cover;
}

.card-image-placeholder {
  width: 100%;
  height: 200px;
  background: #e0e0e0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #757575;
  font-size: 0.9rem;
}

.card-content {
  padding: 1rem;
}

.card-content h3 {
  margin: 0 0 0.5rem 0;
  color: #212121;
  font-size: 1.1rem;
}

.location {
  color: #757575;
  margin: 0 0 1rem 0;
  font-size: 0.9rem;
}

.card-actions {
  display: flex;
  gap: 0.5rem;
}

.btn-view, .btn-remove {
  flex: 1;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  text-decoration: none;
  text-align: center;
  font-size: 0.875rem;
  cursor: pointer;
  border: none;
  font-weight: 500;
  transition: all 0.2s;
}

.btn-view {
  background: #1976d2;
  color: white;
}

.btn-view:hover {
  background: #1565c0;
}

.btn-remove {
  background: #f44336;
  color: white;
}

.btn-remove:hover {
  background: #d32f2f;
}

/* Paginación */
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1.5rem;
  margin-top: 2rem;
  padding: 1.5rem;
  background: white;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.pagination-btn {
  padding: 0.75rem 1.5rem;
  background: #1976d2;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.2s;
  min-width: 120px;
}

.pagination-btn:hover:not(:disabled) {
  background: #1565c0;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(25, 118, 210, 0.3);
}

.pagination-btn:disabled {
  background: #e0e0e0;
  color: #9e9e9e;
  cursor: not-allowed;
  transform: none;
}

.pagination-info {
  font-weight: 600;
  color: #212121;
  text-align: center;
}

.total-items {
  display: block;
  font-size: 0.85rem;
  color: #757575;
  font-weight: 400;
  margin-top: 0.25rem;
}

/* Responsive */
@media (max-width: 768px) {
  .page {
    padding: 1rem;
  }
  
  .favorites-grid {
    grid-template-columns: 1fr;
  }

  .pagination {
    flex-direction: column;
    gap: 1rem;
  }

  .pagination-btn {
    width: 100%;
  }
}
</style>