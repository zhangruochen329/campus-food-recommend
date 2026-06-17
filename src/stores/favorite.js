import { defineStore } from 'pinia'
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { addFavorite, getFavorites, removeFavorite } from '../api/food'

export const useFavoriteStore = defineStore('favorite', () => {
  const ids = ref([])
  const favorites = ref([])

  function sync(list) {
    favorites.value = (list || []).map((item) => item.restaurant || item)
    ids.value = favorites.value.map((item) => Number(item.id))
  }

  async function fetchFavorites() {
    const list = await getFavorites()
    sync(list)
  }

  async function toggle(id) {
    const foodId = Number(id)
    if (ids.value.includes(foodId)) {
      await removeFavorite(foodId)
      ids.value = ids.value.filter((item) => item !== foodId)
      favorites.value = favorites.value.filter((item) => Number(item.id) !== foodId)
      ElMessage.success('已取消收藏')
    } else {
      await addFavorite(foodId)
      ids.value = [...ids.value, foodId]
      ElMessage.success('收藏成功')
    }
  }

  function has(id) {
    return ids.value.includes(Number(id))
  }

  return { ids, favorites, fetchFavorites, toggle, has, sync }
})
