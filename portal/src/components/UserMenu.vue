<template>
  <div class="user-menu">
    <a :href="`https://admin-grupo07.proyecto2025.linti.unlp.edu.ar/api/auth/google`">
      Continuar con Google
    </a>
  </div>
</template>

<script setup>
// Comentá esta línea si te da error:
// import { getCurrentUser, logout } from '@/services/authService'
</script>

<style scoped>
.user-menu {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.loading {
  color: #757575;
  font-size: 0.875rem;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  object-fit: cover;
  border: 2px solid #e0e0e0;
}

.user-name {
  font-weight: 500;
  color: #424242;
  max-width: 150px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.user-nav {
  display: flex;
  gap: 0.5rem;
}

.nav-link {
  text-decoration: none;
  color: #616161;
  font-weight: 500;
  padding: 0.5rem 0.75rem;
  border-radius: 4px;
  transition: all 0.2s;
}

.nav-link:hover {
  color: #1976d2;
  background: #e3f2fd;
}

.nav-link.router-link-active {
  color: #1976d2;
  background: #e3f2fd;
}

.btn-login,
.btn-logout {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.2s;
  font-size: 0.875rem;
}

.btn-login {
  background: #1976d2;
  color: white;
}

.btn-login:hover {
  background: #1565c0;
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(25, 118, 210, 0.3);
}

.btn-logout {
  background: transparent;
  color: #d32f2f;
}

.btn-logout:hover {
  background: #ffebee;
}

.google-login-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  background: white;
  border: 1px solid #ddd;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
}

.google-login-btn:hover {
  background: #f8f8f8;
}

.google-login-btn img {
  width: 18px;
  height: 18px;
}

/* Mobile */
@media (max-width: 768px) {
  .user-menu {
    gap: 0.5rem;
    flex-wrap: wrap;
  }
  
  .user-name {
    display: none;
  }
  
  .user-nav {
    gap: 0.25rem;
  }
  
  .nav-link {
    font-size: 0.875rem;
    padding: 0.4rem 0.6rem;
  }
  
  .btn-login,
  .btn-logout {
    padding: 0.4rem 0.75rem;
    font-size: 0.8125rem;
  }
}

@media (max-width: 480px) {
  .user-info {
    gap: 0.25rem;
  }
  
  .avatar {
    width: 28px;
    height: 28px;
  }
}
</style>