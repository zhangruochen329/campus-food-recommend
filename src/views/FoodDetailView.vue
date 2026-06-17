<template>
  <section v-if="food" class="detail-page">
    <div class="detail-hero">
      <img :src="food.image" :alt="food.name" />
      <div class="detail-info">
        <el-tag>{{ food.type }}</el-tag>
        <h1>{{ food.name }}</h1>
        <p>{{ food.description }}</p>
        <div class="detail-stats">
          <div class="detail-stat-item">
            <strong>{{ food.score }}</strong>
            <span>评分</span>
          </div>
          <div class="detail-stat-item">
            <strong>¥{{ food.price }}</strong>
            <span>人均</span>
          </div>
          <div class="detail-stat-item">
            <strong>{{ food.favorite_count }}</strong>
            <span>收藏</span>
          </div>
        </div>
        <div class="detail-actions">
          <el-button type="primary" round :icon="StarFilled" :loading="favoriteLoading" @click="toggleFavorite">
            {{ favoriteStore.has(food.id) ? '已收藏' : '收藏' }}
          </el-button>
          <el-button round :icon="Phone">{{ food.phone || '暂无电话' }}</el-button>
        </div>
      </div>
    </div>

    <div class="detail-grid">
      <el-card shadow="never">
        <template #header>店铺信息</template>
        <el-descriptions :column="1" border>
          <el-descriptions-item label="地址">{{ food.address }}</el-descriptions-item>
          <el-descriptions-item label="营业时间">{{ food.business_hours }}</el-descriptions-item>
          <el-descriptions-item label="标签">
            <el-tag v-for="tag in food.tags" :key="tag" class="mr">{{ tag }}</el-tag>
          </el-descriptions-item>
        </el-descriptions>
      </el-card>
      <el-card shadow="never">
        <template #header>评分评论</template>
        <div class="comment-box">
          <el-rate v-model="score" />
          <el-input v-model="comment" type="textarea" :rows="3" placeholder="分享你的用餐体验" />
          <el-button type="primary" :loading="commentLoading" @click="submitComment">发布评论</el-button>
        </div>
        <div class="comment-list">
          <div v-for="item in food.comments" :key="item.id" class="comment-item">
            <div><strong>{{ item.username }}</strong><el-rate :model-value="item.score" disabled size="small" /></div>
            <p>{{ item.content || '这位同学只留下了评分。' }}</p>
            <span>{{ item.created_at }}</span>
          </div>
        </div>
      </el-card>
    </div>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Phone, StarFilled } from '@element-plus/icons-vue'
import { addComment } from '../api/food'
import { useFavoriteStore } from '../stores/favorite'
import { useFoodStore } from '../stores/food'
import { useUserStore } from '../stores/user'

const route = useRoute()
const router = useRouter()
const foodStore = useFoodStore()
const favoriteStore = useFavoriteStore()
const userStore = useUserStore()
const food = ref(null)
const score = ref(5)
const comment = ref('')
const commentLoading = ref(false)
const favoriteLoading = ref(false)

async function reloadDetail() {
  food.value = await foodStore.fetchDetail(route.params.id)
  if (food.value?.is_favorited && !favoriteStore.has(food.value.id)) {
    favoriteStore.ids.push(Number(food.value.id))
  }
}

async function submitComment() {
  if (!userStore.isLogin) {
    ElMessage.warning('请先登录后再评论')
    router.push({ name: 'login', query: { redirect: route.fullPath } })
    return
  }
  if (!comment.value.trim()) return ElMessage.warning('请输入评论内容')
  commentLoading.value = true
  try {
    await addComment({ restaurant_id: food.value.id, content: comment.value, score: score.value })
    comment.value = ''
    ElMessage.success('评论发布成功')
    await reloadDetail()
  } finally {
    commentLoading.value = false
  }
}

async function toggleFavorite() {
  if (!userStore.isLogin) {
    ElMessage.warning('请先登录后再收藏')
    router.push({ name: 'login', query: { redirect: route.fullPath } })
    return
  }
  favoriteLoading.value = true
  try {
    await favoriteStore.toggle(food.value.id)
    await reloadDetail()
  } finally {
    favoriteLoading.value = false
  }
}

onMounted(async () => {
  if (userStore.isLogin) {
    await favoriteStore.fetchFavorites()
  }
  await reloadDetail()
})
</script>
