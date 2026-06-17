<template>
  <section class="content-section">
    <SectionTitle eyebrow="Top 10" title="校园美食排行榜">
      <el-segmented v-model="type" :options="options" @change="foodStore.fetchRanking(type)" />
    </SectionTitle>
    <div class="ranking-list">
      <article v-for="(item, index) in foodStore.ranking" :key="item.id" class="rank-row" @click="$router.push(`/foods/${item.id}`)">
        <div class="rank-no" :class="{ hot: index < 3 }">{{ index + 1 }}</div>
        <img :src="item.image" :alt="item.name" />
        <div>
          <h3>{{ item.name }}</h3>
          <p>{{ item.type }} · {{ item.address }}</p>
        </div>
        <strong>{{ item.score }}</strong>
      </article>
    </div>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import SectionTitle from '../components/SectionTitle.vue'
import { useFoodStore } from '../stores/food'

const foodStore = useFoodStore()
const type = ref('score')
const options = [
  { label: '评分榜', value: 'score' },
  { label: '热度榜', value: 'heat' },
  { label: '平价榜', value: 'price' }
]

onMounted(() => foodStore.fetchRanking(type.value))
</script>
