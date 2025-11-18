<!-- filepath: c:\Users\pedro\code\portal\src\pages\Profile.vue -->
<template>
  <div class="profile-page">
    <div class="profile-container">
      <h1>Mi Perfil</h1>
      
      <div v-if="user" class="profile-content">
        <!-- Avatar -->
        <div class="profile-avatar">
          <img :src="user.avatar" :alt="user.name" />
        </div>
        
        <!-- Información -->
        <div class="profile-info">
          <div class="info-item">
            <label>Nombre</label>
            <p>{{ user.name }}</p>
          </div>
          
          <div class="info-item">
            <label>Email</label>
            <p>{{ user.email }}</p>
          </div>
        </div>

        <!-- Botones de navegación -->
        <div class="profile-actions">
          <RouterLink to="/favoritos" class="action-btn btn-favorites">
            <span class="icon">⭐</span>
            <span class="text">
              <strong>Mis Favoritos</strong>
              <small>Ver sitios guardados</small>
            </span>
          </RouterLink>

          <RouterLink to="/mis-resenas" class="action-btn btn-reviews">
            <span class="icon">💬</span>
            <span class="text">
              <strong>Mis Reseñas</strong>
              <small>Ver mis comentarios</small>
            </span>
          </RouterLink>
        </div>
      </div>
      
      <div v-else class="no-user">
        <p>No hay sesión activa</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useAuth } from '@/composables/useAuth'
import { useRouter } from 'vue-router'
import { onMounted } from 'vue'

const { user, isAuthenticated } = useAuth()
const router = useRouter()

onMounted(() => {
  // Si no está autenticado, redirigir al home
  if (!isAuthenticated()) {
    router.push('/')
  }
})
</script>

<style scoped>
.profile-page {
  min-height: calc(100vh - 80px);
  background: #f5f5f5;
  padding: 2rem 1rem;
}

.profile-container {
  max-width: 600px;
  margin: 0 auto;
  background: white;
  border-radius: 12px;
  padding: 2rem;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

h1 {
  color: #333;
  margin-bottom: 2rem;
  text-align: center;
}

.profile-content {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.profile-avatar {
  display: flex;
  justify-content: center;
}

.profile-avatar img {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  border: 4px solid #1976d2;
  object-fit: cover;
}

.profile-info {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.info-item label {
  font-weight: 600;
  color: #666;
  font-size: 0.9rem;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.info-item p {
  font-size: 1.1rem;
  color: #333;
  padding: 0.75rem;
  background: #f5f5f5;
  border-radius: 8px;
  margin: 0;
}

/* Botones de acción */
.profile-actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
  margin-top: 0.5rem;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1.25rem;
  border-radius: 12px;
  text-decoration: none;
  transition: all 0.2s;
  border: 2px solid transparent;
}

.action-btn:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(0,0,0,0.15);
}

.btn-favorites {
  background: linear-gradient(135deg, #ffd700 0%, #ffed4e 100%);
  color: #333;
}

.btn-favorites:hover {
  border-color: #ffd700;
}

.btn-reviews {
  background: linear-gradient(135deg, #1976d2 0%, #42a5f5 100%);
  color: white;
}

.btn-reviews:hover {
  border-color: #1976d2;
}

.action-btn .icon {
  font-size: 2rem;
  flex-shrink: 0;
}

.action-btn .text {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  text-align: left;
}

.action-btn strong {
  font-size: 1rem;
  font-weight: 600;
}

.action-btn small {
  font-size: 0.8rem;
  opacity: 0.9;
}

.info-banner {
  background: #e3f2fd;
  border-left: 4px solid #1976d2;
  padding: 1rem;
  border-radius: 4px;
  margin-top: 1rem;
}

.info-banner p {
  margin: 0;
  color: #1565c0;
  font-size: 0.9rem;
}

.no-user {
  text-align: center;
  padding: 2rem;
  color: #666;
}

@media (max-width: 640px) {
  .profile-container {
    padding: 1.5rem;
  }
  
  .profile-avatar img {
    width: 100px;
    height: 100px;
  }

  .profile-actions {
    grid-template-columns: 1fr;
  }

  .action-btn {
    padding: 1rem;
  }

  .action-btn .icon {
    font-size: 1.5rem;
  }

  .action-btn strong {
    font-size: 0.95rem;
  }

  .action-btn small {
    font-size: 0.75rem;
  }
}
</style>