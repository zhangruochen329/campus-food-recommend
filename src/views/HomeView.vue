<template>
  <div>
    <section class="hero">
      <div class="hero-copy">
        <el-tag size="large" effect="dark">校园周边美食推荐</el-tag>
        <h1>下一顿吃什么，这里给你答案</h1>
        <p>按口味、距离、人均和热度快速发现校门口值得去的店。</p>
        <div class="hero-search">
          <el-input v-model="keyword" size="large" placeholder="输入店名、菜系或关键词" @keyup.enter="search">
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
          <el-button size="large" type="primary" @click="search">搜索</el-button>
        </div>
      </div>
      <div class="hero-panel">
        <img src="/static/images/home-cover.svg" alt="校园周边美食推荐" />
      </div>
    </section>

    <section class="content-section">
      <SectionTitle eyebrow="Category" title="分类导航">
        <el-button text @click="$router.push('/foods')">查看全部</el-button>
      </SectionTitle>
      <div class="category-grid">
        <button v-for="item in foodStore.categories" :key="item.id" @click="$router.push({ path: '/foods', query: { type: item.name } })">
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.name }}</span>
        </button>
      </div>
    </section>

    <section class="content-section">
      <SectionTitle eyebrow="Recommend" title="今日推荐">
        <el-button type="primary" plain @click="$router.push('/ranking')">排行榜</el-button>
      </SectionTitle>
      <div v-if="foodStore.loading" class="food-grid">
        <el-skeleton v-for="item in 8" :key="item" animated class="skeleton-card" />
      </div>
      <div v-else class="food-grid">
        <FoodCard v-for="item in foodStore.foods.slice(0, 8)" :key="item.id" :food="item" />
      </div>
    </section>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import FoodCard from '../components/FoodCard.vue'
import SectionTitle from '../components/SectionTitle.vue'
import { useFoodStore } from '../stores/food'

const router = useRouter()
const foodStore = useFoodStore()
const keyword = ref('')

function search() {
  router.push({ path: '/foods', query: { keyword: keyword.value } })
}

onMounted(async () => {
  await Promise.all([foodStore.fetchCategories(), foodStore.fetchFoods({ sort: 'heat', pageSize: 8 })])
})
</script>
