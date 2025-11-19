import { ref } from 'vue'

const API_URL = "https://admin-grupo07.proyecto2025.linti.unlp.edu.ar"

export const user = ref(null)
export const loading = ref(true)

export async function init() {
  loading.value = true
  try {
    const response = await fetch(`${API_URL}/api/auth/me`, {
      credentials: 'include'
    })
    
    if (response.ok) {
      const data = await response.json()
      user.value = data  // ✅ CAMBIO: Asignar directo, no data.user
      console.log('✅ Usuario cargado:', user.value)
    } else {
      console.log('❌ No autenticado')
      user.value = null
    }
  } catch (error) {
    console.error('❌ Error al verificar sesión:', error)
    user.value = null
  } finally {
    loading.value = false
  }
}

export function loginWithGoogle(redirectTo = '/') {
  const params = new URLSearchParams({ redirect: redirectTo })
  window.location.href = `${API_URL}/api/auth/google?${params}`
}

export async function logout() {
  try {
    await fetch(`${API_URL}/api/auth/logout`, {
      method: 'POST',
      credentials: 'include'
    })
    user.value = null
    window.location.href = '/'
  } catch (error) {
    console.error('Error al cerrar sesión:', error)
  }
}

export default {
  user,
  loading,
  init,
  loginWithGoogle,
  logout
}