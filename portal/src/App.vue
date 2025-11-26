<template>
  <div id="app">
    <!-- Banner de error -->
    <Transition name="slide-down">
      <div v-if="showError" class="error-banner">
        <div class="error-content">
          <span class="error-icon">⚠️</span>
          <p>{{ errorMessage }}</p>
        </div>
        <button @click="dismissError" class="error-close" aria-label="Cerrar">✕</button>
      </div>
    </Transition>

    <!-- Navbar -->
    <nav class="navbar">
      <div class="navbar-container">
        <!-- Logo/Brand -->
        <div class="navbar-brand">
          <RouterLink to="/" class="brand-link">
            <span class="brand-icon">🏛️</span>
            <span class="brand-text">Portal Histórico</span>
          </RouterLink>
        </div>

        <!-- Navigation Links (Centrados) -->
        <div class="navbar-center">
          <div class="navbar-links">
            <!-- ✅ FIX: Ruta correcta -->
            <RouterLink 
              to="/" 
              @click="closeMobileMenu" 
              class="nav-link"
              :class="{ active: isHomeActive }"
            >
              <span class="nav-icon">🏠</span>
              <span>Inicio</span>
            </RouterLink>
            <RouterLink 
              to="/sitios" 
              @click="closeMobileMenu" 
              class="nav-link"
              :class="{ active: isExplorarActive }"
            >
              <span class="nav-icon">📍</span>
              <span>Explorar</span>
            </RouterLink>
            <RouterLink 
              to="/contacto" 
              @click="closeMobileMenu" 
              class="nav-link"
              :class="{ active: isContactoActive }"
            >
              <span class="nav-icon">💬</span>
              <span>Contacto</span>
            </RouterLink>
          </div>
        </div>

        <!-- User Menu (Derecha) -->
        <div class="navbar-actions">
          <!-- Usuario logueado -->
          <div v-if="user" class="user-menu">
            <button 
              class="user-trigger" 
              @click="toggleUserMenu"
              :aria-expanded="showUserMenu.toString()"
            >
              <img 
                :src="user.avatar" 
                :alt="user.name" 
                class="user-avatar" 
              />
              <span class="user-name">{{ user.name }}</span>
              <svg class="dropdown-arrow" :class="{ rotated: showUserMenu }" width="12" height="12" viewBox="0 0 12 12">
                <path d="M2 4l4 4 4-4" stroke="currentColor" stroke-width="2" fill="none"/>
              </svg>
            </button>

            <!-- Dropdown Menu -->
            <Transition name="fade-scale">
              <div v-if="showUserMenu" class="dropdown-menu">
                <div class="dropdown-header">
                  <img :src="user.avatar" :alt="user.name" class="dropdown-avatar" />
                  <div class="user-info">
                    <strong>{{ user.name }}</strong>
                    <small>{{ user.email }}</small>
                  </div>
                </div>

                <div class="dropdown-divider"></div>

                <nav class="dropdown-links">
                  <RouterLink to="/perfil" @click="closeAllMenus" class="dropdown-item">
                    <span class="item-icon">👤</span>
                    <span>Mi perfil</span>
                  </RouterLink>
                  <RouterLink to="/mis-resenas" @click="closeAllMenus" class="dropdown-item">
                    <span class="item-icon">⭐</span>
                    <span>Mis reseñas</span>
                  </RouterLink>
                  <RouterLink to="/favoritos" @click="closeAllMenus" class="dropdown-item">
                    <span class="item-icon">❤️</span>
                    <span>Favoritos</span>
                  </RouterLink>
                </nav>

                <div class="dropdown-divider"></div>

                <button @click="handleLogout" class="dropdown-logout">
                  <span class="item-icon">🚪</span>
                  <span>Cerrar sesión</span>
                </button>
              </div>
            </Transition>
          </div>

          <!-- No logueado -->
          <button v-else @click="loginWithGoogle" class="btn-login">
            <svg class="google-icon" width="18" height="18" viewBox="0 0 18 18">
              <path fill="#4285F4" d="M17.64 9.2c0-.637-.057-1.251-.164-1.84H9v3.481h4.844c-.209 1.125-.843 2.078-1.796 2.717v2.258h2.908c1.702-1.567 2.684-3.875 2.684-6.615z"/>
              <path fill="#34A853" d="M9 18c2.43 0 4.467-.806 5.956-2.184l-2.908-2.258c-.806.54-1.837.86-3.048.86-2.344 0-4.328-1.584-5.036-3.711H.957v2.332C2.438 15.983 5.482 18 9 18z"/>
              <path fill="#FBBC05" d="M3.964 10.707c-.18-.54-.282-1.117-.282-1.707 0-.593.102-1.17.282-1.709V4.958H.957C.347 6.173 0 7.548 0 9c0 1.452.348 2.827.957 4.042l3.007-2.335z"/>
              <path fill="#EA4335" d="M9 3.58c1.321 0 2.508.454 3.44 1.345l2.582-2.58C13.463.891 11.426 0 9 0 5.482 0 2.438 2.017.957 4.958L3.964 7.29C4.672 5.163 6.656 3.58 9 3.58z"/>
            </svg>
            Iniciar sesión
          </button>
        </div>

        <!-- Hamburger Menu (Mobile) -->
        <button 
          class="navbar-toggle" 
          @click="toggleMobileMenu"
          :aria-expanded="showMobileMenu.toString()"
          aria-label="Toggle navigation"
        >
          <span class="hamburger-line" :class="{ active: showMobileMenu }"></span>
          <span class="hamburger-line" :class="{ active: showMobileMenu }"></span>
          <span class="hamburger-line" :class="{ active: showMobileMenu }"></span>
        </button>
      </div>

      <!-- Mobile Menu Overlay -->
      <Transition name="slide-left">
        <div v-if="showMobileMenu" class="mobile-menu-overlay" @click="closeMobileMenu">
          <div class="mobile-menu" @click.stop>
            <div class="mobile-header">
              <span class="mobile-brand">🏛️ Portal Histórico</span>
              <button @click="closeMobileMenu" class="mobile-close">✕</button>
            </div>

            <nav class="mobile-links">
              <!-- ✅ FIX: Ruta correcta en mobile también -->
              <RouterLink 
                to="/" 
                @click="closeMobileMenu" 
                class="mobile-link"
                :class="{ active: isHomeActive }"
              >
                <span class="nav-icon">🏠</span>
                <span>Inicio</span>
              </RouterLink>
              <RouterLink 
                to="/sitios" 
                @click="closeMobileMenu" 
                class="mobile-link"
                :class="{ active: isExplorarActive }"
              >
                <span class="nav-icon">📍</span>
                <span>Explorar</span>
              </RouterLink>
              <RouterLink 
                to="/contacto" 
                @click="closeMobileMenu" 
                class="mobile-link"
                :class="{ active: isContactoActive }"
              >
                <span class="nav-icon">💬</span>
                <span>Contacto</span>
              </RouterLink>
            </nav>

            <div class="mobile-divider"></div>

            <div class="mobile-user">
              <div v-if="user" class="mobile-user-info">
                <img :src="user.avatar" :alt="user.name" class="mobile-avatar" />
                <div class="mobile-user-details">
                  <strong>{{ user.name }}</strong>
                  <small>{{ user.email }}</small>
                </div>
              </div>

              <nav v-if="user" class="mobile-user-links">
                <RouterLink to="/perfil" @click="closeMobileMenu" class="mobile-link">
                  <span class="nav-icon">👤</span>
                  <span>Mi perfil</span>
                </RouterLink>
                <RouterLink to="/mis-resenas" @click="closeMobileMenu" class="mobile-link">
                  <span class="nav-icon">⭐</span>
                  <span>Mis reseñas</span>
                </RouterLink>
                <RouterLink to="/favoritos" @click="closeMobileMenu" class="mobile-link">
                  <span class="nav-icon">❤️</span>
                  <span>Favoritos</span>
                </RouterLink>
                <button @click="handleLogout" class="mobile-logout">
                  <span class="nav-icon">🚪</span>
                  <span>Cerrar sesión</span>
                </button>
              </nav>

              <button v-else @click="loginWithGoogle" class="mobile-login">
                <svg class="google-icon" width="18" height="18" viewBox="0 0 18 18">
                  <path fill="#4285F4" d="M17.64 9.2c0-.637-.057-1.251-.164-1.84H9v3.481h4.844c-.209 1.125-.843 2.078-1.796 2.717v2.258h2.908c1.702-1.567 2.684-3.875 2.684-6.615z"/>
                  <path fill="#34A853" d="M9 18c2.43 0 4.467-.806 5.956-2.184l-2.908-2.258c-.806.54-1.837.86-3.048.86-2.344 0-4.328-1.584-5.036-3.711H.957v2.332C2.438 15.983 5.482 18 9 18z"/>
                  <path fill="#FBBC05" d="M3.964 10.707c-.18-.54-.282-1.117-.282-1.707 0-.593.102-1.17.282-1.709V4.958H.957C.347 6.173 0 7.548 0 9c0 1.452.348 2.827.957 4.042l3.007-2.335z"/>
                  <path fill="#EA4335" d="M9 3.58c1.321 0 2.508.454 3.44 1.345l2.582-2.58C13.463.891 11.426 0 9 0 5.482 0 2.438 2.017.957 4.958L3.964 7.29C4.672 5.163 6.656 3.58 9 3.58z"/>
                </svg>
                Iniciar sesión con Google
              </button>
            </div>
          </div>
        </div>
      </Transition>
    </nav>

    <!-- Main Content -->
    <main class="main-content">
      <RouterView />
    </main>

    <!-- Footer -->
    <footer class="footer">
      <div class="footer-container">
        <div class="footer-content">
          <div class="footer-brand">
            <span class="footer-icon">🏛️</span>
            <span class="footer-title">Portal Histórico</span>
          </div>
          <p class="footer-text">Descubrí y explorá sitios históricos de Argentina</p>
          <p class="footer-copy">&copy; 2025 Todos los derechos reservados</p>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { RouterView, RouterLink, useRoute, useRouter } from "vue-router";
import { user, init, logout } from "@/services/authService";
import { onMounted, ref, watch, onUnmounted, computed } from "vue";

const route = useRoute();
const router = useRouter();

const showUserMenu = ref(false);
const showMobileMenu = ref(false);
const showError = ref(false);
const errorMessage = ref('');

// ✅ FIX: Computed properties con la ruta correcta /sitios
const isHomeActive = computed(() => {
  return route.path === '/';
});

const isExplorarActive = computed(() => {
  return route.path === '/sitios' || route.path.startsWith('/sitios/');
});

const isContactoActive = computed(() => {
  return route.path === '/contacto' || route.path.startsWith('/contacto/');
});

watch(() => route.query.error, (error) => {
  const errorMessages = {
    'not_found': '❌ La página solicitada no existe.',
    'server_error': '❌ Error del servidor. Intentá nuevamente.',
    'auth_failed': '❌ Error al autenticar con Google. Intentá de nuevo.',
    'login_failed': '❌ No se pudo iniciar sesión. Intentá de nuevo.',
  };
  
  if (error && errorMessages[error]) {
    showError.value = true;
    errorMessage.value = errorMessages[error];
    
    setTimeout(() => {
      dismissError();
    }, 5000);
  }
}, { immediate: true });

watch(() => route.path, () => {
  closeAllMenus();
});

function loginWithGoogle() {
  // Ir directo al backend para OAuth
  window.location.href = 'https://admin-grupo07.proyecto2025.linti.unlp.edu.ar/api/auth/google';
}

function toggleUserMenu(event) {
  event.stopPropagation();
  showUserMenu.value = !showUserMenu.value;
}

function toggleMobileMenu() {
  showMobileMenu.value = !showMobileMenu.value;
  document.body.style.overflow = showMobileMenu.value ? 'hidden' : '';
}

function closeMobileMenu() {
  showMobileMenu.value = false;
  document.body.style.overflow = '';
}

function closeAllMenus() {
  showUserMenu.value = false;
  closeMobileMenu();
}

function handleLogout() {
  closeAllMenus();
  logout();
}

function dismissError() {
  showError.value = false;
  router.replace({ query: {} });
}

function handleClickOutside(event) {
  if (!event.target.closest('.user-menu')) {
    showUserMenu.value = false;
  }
}

onMounted(() => {
  init();
  document.addEventListener('click', handleClickOutside);
});

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside);
  document.body.style.overflow = '';
});
</script>

<style scoped>
/* === Variables === */
:root {
  --primary: #6366f1;
  --primary-dark: #4f46e5;
  --primary-light: #818cf8;
  --secondary: #ec4899;
  --success: #10b981;
  --danger: #ef4444;
  --warning: #f59e0b;
  --bg-light: #f8fafc;
  --bg-white: #ffffff;
  --text-dark: #0f172a;
  --text-gray: #64748b;
  --border: #e2e8f0;
  --navbar-bg: #f1f5f9;
}

/* === Reset === */
* {
  box-sizing: border-box;
}

#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--bg-light);
}

.main-content {
  flex: 1;
  padding-top: 80px;
}

/* === Error Banner === */
.error-banner {
  position: fixed;
  top: 100px;
  left: 50%;
  transform: translateX(-50%);
  background: linear-gradient(135deg, var(--danger) 0%, #dc2626 100%);
  color: white;
  padding: 1rem 1.5rem;
  border-radius: 16px;
  box-shadow: 0 10px 40px rgba(239, 68, 68, 0.3);
  z-index: 10000;
  display: flex;
  align-items: center;
  gap: 1rem;
  min-width: 320px;
  max-width: 90%;
  backdrop-filter: blur(10px);
}

.error-content {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.error-icon {
  font-size: 1.5rem;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.15); }
}

.error-banner p {
  margin: 0;
  font-weight: 500;
}

.error-close {
  background: rgba(255, 255, 255, 0.2);
  border: none;
  color: white;
  font-size: 1.25rem;
  cursor: pointer;
  padding: 0.25rem 0.5rem;
  border-radius: 8px;
  transition: all 0.2s;
  line-height: 1;
}

.error-close:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: scale(1.1);
}

/* === Navbar === */
.navbar {
  background: linear-gradient(135deg, #6366f1 0%, #4f46e5 40%, #3b82f6 100%);
  box-shadow: 0 4px 14px rgba(79, 70, 229, 0.25);
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  border-bottom: 1px solid rgba(255,255,255,0.15);
}

.navbar-container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 2rem;
  display: grid;
  grid-template-columns: 200px 1fr 200px;
  align-items: center;
  height: 80px;
  gap: 2rem;
}

/* Brand */
.navbar-brand {
  justify-self: start;
}

.brand-link {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  text-decoration: none;
  font-size: 1.25rem;
  font-weight: 700;
  transition: all 0.2s;
}

.brand-text { color:#ffffff; }

.brand-link:hover {
  color: var(--primary);
  transform: translateY(-2px);
}

.brand-icon {
  font-size: 1.75rem;
}

/* Center Navigation */
.navbar-center {
  justify-self: center;
}

.navbar-links {
  display: flex;
  gap: 0.5rem;
  background: rgba(255,255,255,0.15);
  padding: 0.5rem;
  border-radius: 50px;
  backdrop-filter: blur(6px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.12);
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: #ffffff;
  text-decoration: none;
  font-weight: 500;
  font-size: 0.95rem;
  padding: 0.65rem 1.25rem;
  border-radius: 50px;
  transition: all 0.2s;
  position: relative;
}

.nav-link:hover {
  color: #ffffff;
  background: rgba(255,255,255,0.22);
  transform: translateY(-1px);
}

/* ✅ FIX: Mantener color oscuro en el estado activo */
.nav-link.active {
  color: #ffffff !important;
  background: linear-gradient(135deg, rgba(255,255,255,0.28) 0%, rgba(255,255,255,0.18) 100%);
  box-shadow: 0 6px 16px rgba(0,0,0,0.25);
  font-weight: 600;
  border: 1px solid rgba(255,255,255,0.35);
}

.nav-icon {
  font-size: 1.1rem;
}

/* User Actions */
.navbar-actions {
  justify-self: end;
  display: flex;
  align-items: center;
}

.user-menu {
  position: relative;
}

.user-trigger {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  background: rgba(255,255,255,0.18);
  border: 1px solid rgba(255,255,255,0.35);
  color: #fff;
  padding: 0.5rem 1rem;
  border-radius: 50px;
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 2px 6px rgba(0,0,0,0.15);
  backdrop-filter: blur(4px);
}

.user-trigger:hover {
  border-color: #ffffff;
  box-shadow: 0 4px 12px rgba(0,0,0,0.25);
  transform: translateY(-2px);
}

.user-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: 2px solid var(--primary);
  object-fit: cover;
}

.user-name {
  font-weight: 500;
  max-width: 120px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: var(--text-dark);
}

.dropdown-arrow {
  transition: transform 0.2s;
  color: var(--text-gray);
}

.dropdown-arrow.rotated {
  transform: rotate(180deg);
}

/* Dropdown */
.dropdown-menu {
  position: absolute;
  top: calc(100% + 12px);
  right: 0;
  background: white;
  border-radius: 16px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
  padding: 0.75rem;
  min-width: 280px;
  z-index: 1100;
  border: 1px solid var(--border);
}

.dropdown-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem;
  background: var(--bg-light);
  border-radius: 12px;
  margin-bottom: 0.5rem;
}

.dropdown-avatar {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  object-fit: cover;
  border: 2px solid var(--primary);
}

.user-info {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  flex: 1;
  min-width: 0;
}

.user-info strong {
  color: var(--text-dark);
  font-size: 0.95rem;
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.user-info small {
  color: var(--text-gray);
  font-size: 0.8rem;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.dropdown-divider {
  height: 1px;
  background: var(--border);
  margin: 0.5rem 0;
}

.dropdown-links {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.dropdown-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem;
  border-radius: 10px;
  color: var(--text-dark);
  text-decoration: none;
  font-weight: 500;
  transition: all 0.2s;
}

.dropdown-item:hover {
  background: var(--bg-light);
  color: var(--primary);
  transform: translateX(4px);
}

.item-icon {
  font-size: 1.25rem;
}

.dropdown-logout {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.75rem;
  background: var(--bg-light);
  color: var(--danger);
  border: 1px solid var(--border);
  border-radius: 10px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.2s;
}

.dropdown-logout:hover {
  background: #fee2e2;
  border-color: var(--danger);
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(239, 68, 68, 0.15);
}

.btn-login {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  background: rgba(255,255,255,0.18);
  color: #ffffff;
  border: 2px solid rgba(255,255,255,0.6);
  padding: 0.75rem 1.5rem;
  border-radius: 50px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.2s;
  box-shadow: 0 2px 8px rgba(0,0,0,0.2);
  backdrop-filter: blur(6px);
}

.btn-login:hover {
  background: rgba(255,255,255,0.28);
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0,0,0,0.25);
}

/* Mobile Toggle */
.navbar-toggle {
  display: none;
}

/* Mobile Menu */
.mobile-menu-overlay {
  display: none;
}

/* Footer */
.footer {
  background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
  color: white;
  padding: 3rem 2rem;
  margin-top: 4rem;
}

.footer-container {
  max-width: 1400px;
  margin: 0 auto;
}

.footer-content {
  text-align: center;
}

.footer-brand {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.footer-icon {
  font-size: 2rem;
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.3));
}

.footer-title {
  font-size: 1.5rem;
  font-weight: 700;
  color: white;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.footer-text {
  color: #cbd5e1;
  margin: 0.5rem 0;
  font-size: 0.95rem;
}

.footer-copy {
  color: #94a3b8;
  margin: 1rem 0 0;
  font-size: 0.85rem;
}

/* Animations */
.slide-down-enter-active,
.slide-down-leave-active {
  transition: all 0.3s ease;
}

.slide-down-enter-from {
  opacity: 0;
  transform: translateX(-50%) translateY(-20px);
}

.slide-down-leave-to {
  opacity: 0;
  transform: translateX(-50%) translateY(-20px);
}

.fade-scale-enter-active,
.fade-scale-leave-active {
  transition: all 0.2s ease;
}

.fade-scale-enter-from,
.fade-scale-leave-to {
  opacity: 0;
  transform: scale(0.95);
}

.slide-left-enter-active,
.slide-left-leave-active {
  transition: all 0.3s ease;
}

.slide-left-enter-from,
.slide-left-leave-to {
  opacity: 0;
  transform: translateX(100%);
}

/* === Responsive === */
@media (max-width: 1024px) {
  .navbar-container {
    grid-template-columns: 1fr auto;
    padding: 0 1.5rem;
    height: 70px;
  }

  .navbar-center {
    display: none;
  }

  .navbar-actions {
    display: none;
  }

  /* ✅ FIX: Botón hamburguesa con líneas OSCURAS y bien visibles */
  .navbar-toggle {
    display: flex;
    flex-direction: column;
    gap: 5px;
    background: white;
    border: 1px solid var(--border);
    cursor: pointer;
    padding: 0.65rem 0.75rem;
    border-radius: 10px;
    transition: all 0.2s;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  }

  .navbar-toggle:hover {
    background: var(--bg-light);
    border-color: var(--primary);
    box-shadow: 0 4px 8px rgba(99, 102, 241, 0.15);
    transform: translateY(-1px);
  }

  /* ✅ LÍNEAS OSCURAS - Ahora sí bien visibles */
  .hamburger-line {
    width: 26px;
    height: 3px;
    background: #1e293b;
    border-radius: 2px;
    transition: all 0.3s ease;
  }

  .hamburger-line.active:nth-child(1) {
    transform: rotate(45deg) translate(7px, 7px);
  }

  .hamburger-line.active:nth-child(2) {
    opacity: 0;
    transform: translateX(10px);
  }

  .hamburger-line.active:nth-child(3) {
    transform: rotate(-45deg) translate(7px, -7px);
  }

  .mobile-menu-overlay {
    display: block;
    position: fixed;
    top: 70px;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    z-index: 999;
    backdrop-filter: blur(4px);
  }

  .mobile-menu {
    position: absolute;
    right: 0;
    top: 0;
    bottom: 0;
    width: 320px;
    max-width: 85vw;
    background: white;
    box-shadow: -4px 0 20px rgba(0, 0, 0, 0.1);
    overflow-y: auto;
    display: flex;
    flex-direction: column;
  }

  .mobile-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 1.5rem;
    border-bottom: 1px solid var(--border);
  }

  .mobile-brand {
    font-size: 1.25rem;
    font-weight: 700;
    color: var(--text-dark);
  }

  .mobile-close {
    background: var(--bg-light);
    border: none;
    color: var(--text-dark);
    font-size: 1.5rem;
    cursor: pointer;
    width: 36px;
    height: 36px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.2s;
  }

  .mobile-close:hover {
    background: var(--border);
  }

  .mobile-links {
    display: flex;
    flex-direction: column;
    padding: 1rem;
    gap: 0.5rem;
  }

  .mobile-link {
    display: flex;
    align-items: center;
    gap: 1rem;
    padding: 1rem;
    border-radius: 12px;
    color: var(--text-dark);
    text-decoration: none;
    font-weight: 500;
    transition: all 0.2s;
  }

  .mobile-link:hover {
    background: var(--bg-light);
    color: var(--primary);
  }

  /* ✅ FIX: Color oscuro también en mobile */
  .mobile-link.active {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.15) 0%, rgba(139, 92, 246, 0.15) 100%);
    color: var(--text-dark) !important;
    box-shadow: 0 4px 12px rgba(99, 102, 241, 0.25);
    font-weight: 600;
    border: 1px solid rgba(99, 102, 241, 0.3);
  }

  .mobile-divider {
    height: 1px;
    background: var(--border);
    margin: 1rem 0;
  }

  .mobile-user {
    padding: 1rem;
    margin-top: auto;
  }

  .mobile-user-info {
    display: flex;
    align-items: center;
    gap: 1rem;
    padding: 1rem;
    background: var(--bg-light);
    border-radius: 12px;
    margin-bottom: 1rem;
  }

  .mobile-avatar {
    width: 48px;
    height: 48px;
    border-radius: 50%;
    border: 2px solid var(--primary);
  }

  .mobile-user-details {
    display: flex;
    flex-direction: column;
    gap: 0.25rem;
    flex: 1;
    min-width: 0;
  }

  .mobile-user-details strong {
    color: var(--text-dark);
    font-size: 0.95rem;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .mobile-user-details small {
    color: var(--text-gray);
    font-size: 0.8rem;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .mobile-user-links {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    margin-bottom: 1rem;
  }

  .mobile-logout {
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.75rem;
    padding: 1rem;
    background: var(--bg-light);
    color: var(--danger);
    border: 1px solid var(--border);
    border-radius: 12px;
    cursor: pointer;
    font-weight: 600;
    transition: all 0.2s;
  }

  .mobile-logout:hover {
    background: #fee2e2;
    border-color: var(--danger);
  }

  .mobile-logout:active {
    transform: scale(0.98);
  }

  .mobile-login {
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.75rem;
    padding: 1rem;
    background: white;
    color: var(--primary);
    border: 2px solid var(--primary);
    border-radius: 12px;
    cursor: pointer;
    font-weight: 600;
    transition: all 0.2s;
    box-shadow: 0 2px 8px rgba(99, 102, 241, 0.15);
  }

  .mobile-login:hover {
    background: var(--bg-light);
  }

  .mobile-login:active {
    transform: scale(0.98);
  }

  .main-content {
    padding-top: 70px;
  }

  .error-banner {
    top: 80px;
  }
}
</style>