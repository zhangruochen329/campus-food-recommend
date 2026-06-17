<template>
  <section class="content-section profile-page">
    <SectionTitle eyebrow="Profile" title="个人中心" />
    <div class="profile-grid">
      <el-card shadow="never" class="profile-card">
        <el-avatar :size="72">{{ userStore.user.username?.slice(0, 1).toUpperCase() }}</el-avatar>
        <h2>{{ userStore.user.username }}</h2>
        <p>{{ userStore.user.role === 'admin' ? '管理员' : '普通用户' }} · {{ userStore.user.phone || '未填写手机号' }}</p>
        <el-button type="primary" plain @click="$router.push('/foods')">继续发现美食</el-button>
      </el-card>
      <el-card shadow="never">
        <template #header>我的收藏</template>
        <div class="mini-food-list">
          <div v-for="item in favoriteStore.favorites" :key="item.id" class="mini-food" @click="$router.push(`/foods/${item.id}`)">
            <img :src="item.image || `/static/images/restaurant${(item.id % 10) + 1}.jpg`" :alt="item.name" />
            <div><strong>{{ item.name }}</strong><span>{{ item.type }} · ¥{{ item.price }}</span></div>
            <el-button text type="danger" @click.stop="favoriteStore.toggle(item.id)">取消</el-button>
          </div>
        </div>
        <el-empty v-if="!favoriteStore.favorites.length" description="还没有收藏" />
      </el-card>
    </div>

    <el-card shadow="never" class="history-card">
      <template #header>最近浏览</template>
      <div class="mini-food-list">
        <div v-for="item in history" :key="item.id" class="mini-food" @click="$router.push(`/foods/${item.restaurant_id}`)">
          <img :src="item.restaurant?.image || `/static/images/restaurant${(item.restaurant_id % 10) + 1}.jpg`" :alt="item.restaurant?.name" />
          <div><strong>{{ item.restaurant?.name }}</strong><span>{{ item.view_time }}</span></div>
        </div>
      </div>
      <el-empty v-if="!history.length" description="暂无浏览历史" />
    </el-card>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getHistory } from '../api/food'
import SectionTitle from '../components/SectionTitle.vue'
import { useFavoriteStore } from '../stores/favorite'
import { useUserStore } from '../stores/user'

const router = useRouter()
const favoriteStore = useFavoriteStore()
const userStore = useUserStore()
const history = ref([])

onMounted(async () => {
  try {
    await Promise.all([
      favoriteStore.fetchFavorites(),
      getHistory().then((list) => {
        history.value = list || []
      })
    ])
  } catch (error) {
    if (error.response?.status === 401) {
      await userStore.logout(false)
      ElMessage.warning('登录已过期，请重新登录')
      router.push({ name: 'login', query: { redirect: '/profile' } })
    }
  }
})
</script>
