import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getCategories, getRanking, getRestaurantDetail, getRestaurants } from '../api/food'

export const useFoodStore = defineStore('food', () => {
  const foods = ref([])
  const total = ref(0)
  const categories = ref([])
  const ranking = ref([])
  const loading = ref(false)

  async function fetchFoods(params = {}) {
    loading.value = true
    try {
      const result = await getRestaurants(params)
      foods.value = result.list
      total.value = result.total
      return result
    } finally {
      loading.value = false
    }
  }

  async function fetchCategories() {
    categories.value = await getCategories()
  }

  async function fetchRanking(type = 'score') {
    ranking.value = await getRanking(type)
  }

  const fetchDetail = (id) => getRestaurantDetail(id)

  return { foods, total, categories, ranking, loading, fetchFoods, fetchCategories, fetchRanking, fetchDetail }
})
