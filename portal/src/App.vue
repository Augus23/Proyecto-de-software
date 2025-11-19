<!-- filepath: c:\Users\pedro\code\portal\src\App.vue -->
<template>
  <div id="app">
    <!-- Banner de error -->
    <div v-if="showError" class="error-banner">
      <p>{{ errorMessage }}</p>
      <button @click="showError = false">✕</button>
    </div>

    <nav class="navbar">
      <div class="navbar-brand">
        <RouterLink to="/">Portal de Sitios</RouterLink>
      </div>
      
      <div class="navbar-center">
        <RouterLink to="/">Inicio</RouterLink>
        <RouterLink to="/listado">Listado</RouterLink>
        <RouterLink to="/contacto">Contacto</RouterLink>
      </div>

      <div class="navbar-right">
        <!-- Usuario logueado -->
        <div v-if="user" class="user-menu">
          <img 
            :src="user.avatar" 
            :alt="user.name" 
            class="user-avatar" 
            @click="toggleMenu"
          />
          
          <!-- Dropdown menu -->
          <div v-if="showMenu" class="dropdown-menu">
            <div class="user-info">
              <strong>{{ user.name }}</strong>
              <small>{{ user.email }}</small>
            </div>
            
            <div class="menu-options">
              <RouterLink to="/perfil" @click="showMenu = false" class="menu-item">
                👤 Perfil
              </RouterLink>
              <RouterLink to="/mis-resenas" @click="showMenu = false" class="menu-item">
                ⭐ Mis reseñas
              </RouterLink>
              <RouterLink to="/favoritos" @click="showMenu = false" class="menu-item">
                ❤️ Sitios favoritos
              </RouterLink>
            </div>
            
            <button @click="handleLogout" class="btn-logout">
              Cerrar sesión
            </button>
          </div>
        </div>

        <!-- No logueado -->
        <button v-else @click="loginWithGoogle" class="btn-login">
          Continuar con Google
        </button>
      </div>
    </nav>

    <RouterView />
  </div>
</template>

<script setup>
import { RouterView, RouterLink } from "vue-router";
import { user, init, logout } from "@/services/authService";
import { onMounted, ref, watch } from "vue"; // ← Agregar watch
import { useRoute, useRouter } from 'vue-router';

const showMenu = ref(false);
const showError = ref(false);
const errorMessage = ref('');

const route = useRoute();
const router = useRouter();

// ← CAMBIAR: Usar watch en vez de onMounted para detectar query params
watch(() => route.query.error, (error) => {
  console.log('🟢 Query param "error" cambió:', error);
  
  const errorMessages = {
    'not_found': '❌ La página solicitada no existe.',
    'server_error': '❌ Error del servidor. Intentá nuevamente.',
    'auth_failed': '❌ Error al autenticar con Google. Intentá de nuevo.',
    'login_failed': '❌ No se pudo iniciar sesión. Intentá de nuevo.',
  };
  
  if (error && errorMessages[error]) {
    console.log('🔴 Mostrando error:', error);
    showError.value = true;
    errorMessage.value = errorMessages[error];
    
    setTimeout(() => {
      showError.value = false;
      router.replace({ query: {} });
    }, 5000);
  }
}, { immediate: true }); // ← immediate: true para que se ejecute al montar

onMounted(() => {
  init();
  
  // Click fuera del menú para cerrarlo
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.user-menu')) {
      showMenu.value = false;
    }
  });
});

function dismissError() {
  showError.value = false;
  // Limpiar el parámetro de error de la URL
  router.replace({ query: {} });
}

function loginWithGoogle() {
  // Ir directo al backend para OAuth
  window.location.href = 'https://admin-grupo07.proyecto2025.linti.unlp.edu.ar/api/auth/google';
}

function toggleMenu() {
  showMenu.value = !showMenu.value;
}

function handleLogout() {
  showMenu.value = false;
  logout();
}

// Cerrar menú al hacer click fuera
onMounted(() => {
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.user-menu')) {
      showMenu.value = false;
    }
  });
});
</script>

<style scoped>
.error-banner {
  position: fixed;
  top: 80px;
  left: 50%;
  transform: translateX(-50%);
  background: #f44336;
  color: white;
  padding: 1rem 2rem;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.3);
  z-index: 10000;
  display: flex;
  align-items: center;
  gap: 1rem;
  animation: slideDown 0.3s ease;
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateX(-50%) translateY(-20px);
  }
  to {
    opacity: 1;
    transform: translateX(-50%) translateY(0);
  }
}

.error-banner p {
  margin: 0;
  font-weight: 500;
}

.error-banner button {
  background: transparent;
  border: none;
  color: white;
  font-size: 1.5rem;
  cursor: pointer;
  padding: 0;
  line-height: 1;
}

.error-banner button:hover {
  opacity: 0.8;
}

.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 2rem;
  background: #1976d2;
  color: white;
  position: relative;
}

.navbar-brand {
  flex: 1;
}

.navbar-brand a {
  font-size: 1.5rem;
  font-weight: bold;
  color: white;
  text-decoration: none;
}

.navbar-center {
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  gap: 2rem;
  align-items: center;
}

.navbar-center a {
  color: white;
  text-decoration: none;
}

.navbar-right {
  flex: 1;
  display: flex;
  justify-content: flex-end;
}

.user-menu {
  position: relative;
}

.user-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  cursor: pointer;
  border: 2px solid white;
  transition: transform 0.2s;
}

.user-avatar:hover {
  transform: scale(1.1);
}

.dropdown-menu {
  position: absolute;
  top: 50px;
  right: 0;
  background: white;
  border-radius: 8px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  padding: 1rem;
  min-width: 200px;
  z-index: 1000;
}

.user-info {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  padding-bottom: 0.75rem;
  border-bottom: 1px solid #e0e0e0;
  margin-bottom: 0.75rem;
}

.user-info strong {
  color: #333;
  font-size: 0.95rem;
}

.user-info small {
  color: #666;
  font-size: 0.85rem;
}

.menu-options {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin-bottom: 0.75rem;
}

.menu-item {
  color: #1976d2;
  text-decoration: none;
  font-weight: 500;
  transition: color 0.2s;
}

.menu-item:hover {
  color: #155a8a;
}

.btn-login {
  background: white;
  color: #1976d2;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
}

.btn-logout {
  width: 100%;
  background: #f44336;
  color: white;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
}

.btn-logout:hover {
  background: #d32f2f;
}
</style>