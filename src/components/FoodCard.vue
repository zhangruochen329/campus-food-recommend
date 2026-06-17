<template>
  <article class="food-card" @click="$router.push(`/foods/${food.id}`)">
    <div class="cover">
      <img :src="food.image || '/static/images/default.jpg'" :alt="food.name" />
      <button class="favorite-btn" :class="{ active: favoriteStore.has(food.id) }" @click.stop="toggleFavorite">
        <el-icon><StarFilled /></el-icon>
      </button>
    </div>
    <div class="card-main">
      <div class="card-title">
        <h3>{{ food.name }}</h3>
        <el-tag effect="plain" size="small">{{ food.type }}</el-tag>
      </div>
      <p>{{ food.description }}</p>
      <div class="meta">
        <span><el-icon><Star /></el-icon>{{ food.score }}</span>
        <span><el-icon><Money /></el-icon>人均 ¥{{ food.price }}</span>
        <span><el-icon><Location /></el-icon>{{ distanceText }}</span>
      </div>
    </div>
  </article>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useFavoriteStore } from '../stores/favorite'
import { useUserStore } from '../stores/user'

const props = defineProps({
  food: {
    type: Object,
    required: true
  }
})

const router = useRouter()
const favoriteStore = useFavoriteStore()
const userStore = useUserStore()
const distanceText = computed(() => props.food.distance ? `${props.food.distance}km` : props.food.address?.match(/\d+米/)?.[0] || '近校园')

function toggleFavorite() {
  if (!userStore.isLogin) {
    ElMessage.warning('请先登录后再收藏')
    router.push({ name: 'login', query: { redirect: router.currentRoute.value.fullPath } })
    return
  }
  favoriteStore.toggle(props.food.id)
}
</script>
