<template>
  <div class="page">
    <div class="page-header">
      <h1>Mis favoritos</h1>
      <p class="subtitle">Sitios turísticos que marcaste como favoritos</p>
    </div>

    <div v-if="loading" class="loading">
      <p>Cargando tus favoritos...</p>
    </div>

    <div v-else-if="favorites.length === 0" class="empty-state">
      <p>No has marcado ningún sitio como favorito todavía.</p>
      <RouterLink to="/sitios" class="btn-primary">
        Explorar sitios
      </RouterLink>
    </div>

    <div v-else class="favorites-content">
      <!-- Grid de favoritos usando SiteCard -->
      <div class="favorites-grid">
        <SiteCard 
          v-for="fav in favorites" 
          :key="fav.id" 
          :site="fav"
          @favorite-changed="handleFavoriteChanged"
        />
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
import { listUserFavorites } from '@/services/favoritesService';
import { useRouter } from 'vue-router';
import SiteCard from '@/components/SiteCard.vue';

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
    console.log('DEBUG Response:', response);
    
    favorites.value = response.data || [];
    meta.value = response.meta || meta.value;
    
    console.log('DEBUG favorites:', favorites.value);
  } catch (err) {
    console.error('Error cargando favoritos:', err);
    if (err.message.includes('401')) {
      router.push('/?error=auth_failed');
    }
  } finally {
    loading.value = false;
  }
}

async function changePage(newPage) {
  if (newPage < 1 || newPage > meta.value.total_pages) return;
  
  window.scrollTo({ top: 0, behavior: 'smooth' });
  await loadFavorites(newPage);
}

// 🗑️ Remover de la lista cuando se quita de favoritos
function handleFavoriteChanged({ id, isFavorite }) {
  console.log('📡 Favorito cambiado en Favorites:', { id, isFavorite });
  if (!isFavorite) {
    favorites.value = favorites.value.filter(site => site.id !== id);
    meta.value.total = Math.max(0, meta.value.total - 1);
  }
}
</script>

<style scoped>
.page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
}

.page-header {
  margin-bottom: 2rem;
}

h1 {
  font-size: 2rem;
  margin-bottom: 0.5rem;
  color: #212121;
}

.subtitle {
  color: #616161;
  margin: 0;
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

.favorites-content {
  margin-top: 1.5rem;
}

.favorites-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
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