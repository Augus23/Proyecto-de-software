import { ref } from 'vue'

const API_URL = "https://admin-grupo07.proyecto2025.linti.unlp.edu.ar"  // ← Vacío = usa el mismo origen (proxy)

export const user = ref(null)
export const loading = ref(true)

export async function init() {
  loading.value = true
  try {
    const response = await fetch(`/api/auth/me`, {  // ← Sin API_URL
      credentials: 'include'
    })
    
    if (response.ok) {
      user.value = await response.json()
    }
  } catch (error) {
    console.error('Error al verificar sesión:', error)
  } finally {
    loading.value = false
  }
}

export function loginWithGoogle(redirectTo = '/') {
  const params = new URLSearchParams({ redirect: redirectTo })
  window.location.href = `/api/auth/google?${params}`  // ← Sin API_URL
}

export async function logout() {
  try {
    await fetch(`/api/auth/logout`, {  // ← Sin API_URL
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