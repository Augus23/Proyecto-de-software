import { reactive } from 'vue'

const favoritesState = reactive({
  updates: 0,
  timestamp: Date.now()
})

export function useFavorites() {
  function notifyFavoriteChange() {
    favoritesState.updates++
    favoritesState.timestamp = Date.now()
    console.log('🔔 Favorito actualizado:', favoritesState.updates)
  }

  return {
    favoritesState,
    notifyFavoriteChange
  }
}