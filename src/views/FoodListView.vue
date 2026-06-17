<template>
  <section class="content-section list-page">
    <SectionTitle eyebrow="Explore" title="美食列表" />
    <el-card shadow="never" class="filter-card">
      <el-form :inline="true" :model="query">
        <el-form-item label="关键词">
          <el-input v-model="query.keyword" clearable placeholder="店名/地址/描述" />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="query.type" clearable placeholder="全部分类">
            <el-option v-for="item in foodStore.categories" :key="item.id" :label="item.name" :value="item.name" />
          </el-select>
        </el-form-item>
        <el-form-item label="排序">
          <el-segmented v-model="query.sort" :options="sortOptions" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="Search" @click="load">筛选</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <div v-loading="foodStore.loading" class="food-grid">
      <FoodCard v-for="item in foodStore.foods" :key="item.id" :food="item" />
    </div>
    <el-empty v-if="!foodStore.loading && !foodStore.foods.length" description="暂无匹配美食" />
    <div class="pagination-wrap">
      <el-pagination v-model:current-page="query.page" :page-size="query.pageSize" :total="foodStore.total" layout="prev, pager, next, total" @current-change="load" />
    </div>
  </section>
</template>

<script setup>
import { reactive, watchEffect } from 'vue'
import { useRoute } from 'vue-router'
import { Search } from '@element-plus/icons-vue'
import FoodCard from '../components/FoodCard.vue'
import SectionTitle from '../components/SectionTitle.vue'
import { useFoodStore } from '../stores/food'

const route = useRoute()
const foodStore = useFoodStore()
const sortOptions = [
  { label: '评分', value: 'score' },
  { label: '热度', value: 'heat' },
  { label: '价格', value: 'price' }
]
const query = reactive({ keyword: '', type: '', sort: 'score', page: 1, pageSize: 12 })

async function load() {
  await foodStore.fetchFoods(query)
}

watchEffect(async () => {
  query.keyword = route.query.keyword || ''
  query.type = route.query.type || ''
  await foodStore.fetchCategories()
  await load()
})
</script>
