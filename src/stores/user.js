import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { getUserInfo, login as loginApi, logout as logoutApi, register as registerApi } from '../api/auth'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('campus_food_token') || '')
  const user = ref(JSON.parse(localStorage.getItem('campus_food_user') || 'null'))

  const isLogin = computed(() => Boolean(token.value && user.value))
  const isAdmin = computed(() => user.value?.role === 'admin')

  function setSession(result) {
    token.value = result.token
    user.value = result.user
    localStorage.setItem('campus_food_token', token.value)
    localStorage.setItem('campus_food_user', JSON.stringify(user.value))
  }

  async function login(payload) {
    setSession(await loginApi(payload))
  }

  async function register(payload) {
    setSession(await registerApi(payload))
  }

  async function refreshUser() {
    if (!token.value) return
    try {
      user.value = await getUserInfo()
      localStorage.setItem('campus_food_user', JSON.stringify(user.value))
    } catch {
      logout(false)
    }
  }

  async function logout(callApi = true) {
    if (callApi) {
      try {
        await logoutApi()
      } catch {
        // local cleanup still matters if the server session is already gone
      }
    }
    token.value = ''
    user.value = null
    localStorage.removeItem('campus_food_token')
    localStorage.removeItem('campus_food_user')
  }

  return { token, user, isLogin, isAdmin, login, register, refreshUser, logout }
})
