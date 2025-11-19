import { user } from '@/services/authService'
import { useRouter, useRoute } from 'vue-router'

export function useAuth() {
  const router = useRouter()
  const route = useRoute()

  /**
   * Verifica si el usuario está autenticado
   */
  const isAuthenticated = () => {
    return user.value !== null
  }

  /**
   * Requiere autenticación. Si no está logueado, redirige a login.
   * @param {string} redirectTo - Ruta a la que volver después del login
   */
  const requireAuth = (redirectTo = null) => {
    if (!isAuthenticated()) {
      // Guardar la ruta actual o la especificada
      const redirect = redirectTo || route.fullPath
      
      // Redirigir a login con Google, guardando dónde volver
      const params = new URLSearchParams({ redirect })
      window.location.href = `https://admin-grupo07.proyecto2025.linti.unlp.edu.ar/api/auth/google?${params}`
      
      return false
    }
    return true
  }

  return {
    user,
    isAuthenticated,
    requireAuth
  }
}