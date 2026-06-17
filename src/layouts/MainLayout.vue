<template>
  <div class="app-shell">
    <AppHeader />
    <main class="page-body">
      <slot />
    </main>
    <footer class="site-footer">
      <span>校园周边美食推荐系统</span>
      <span>智能推荐 · 真实评价 · 校园生活</span>
    </footer>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import AppHeader from '../components/AppHeader.vue'
import { useFavoriteStore } from '../stores/favorite'
import { useUserStore } from '../stores/user'

const favoriteStore = useFavoriteStore()
const userStore = useUserStore()

onMounted(async () => {
  await userStore.refreshUser()
  if (userStore.isLogin) {
    favoriteStore.fetchFavorites()
  }
})
</script>
