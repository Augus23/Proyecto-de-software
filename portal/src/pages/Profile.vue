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
        
        <!-- Nota informativa -->
        <div class="info-banner">
          <p>ℹ️ Este perfil es de solo lectura. La información se sincroniza automáticamente con tu cuenta de Google.</p>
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
}
</style>