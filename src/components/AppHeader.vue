<template>
  <header class="app-header">
    <router-link class="brand" to="/">
      <el-icon><Bowl /></el-icon>
      <span>校园食光</span>
    </router-link>
    <nav class="nav-links">
      <router-link to="/">首页</router-link>
      <router-link to="/foods">美食</router-link>
      <router-link to="/map">地图</router-link>
      <router-link to="/ranking">排行榜</router-link>
      <router-link v-if="userStore.isLogin" to="/profile">个人中心</router-link>
      <router-link v-if="userStore.isAdmin" to="/admin">后台</router-link>
    </nav>
    <div class="header-actions">
      <el-input v-model="keyword" class="quick-search" placeholder="搜索美食" clearable @keyup.enter="goSearch">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <template v-if="userStore.isLogin">
        <el-dropdown>
          <el-button round>
            <el-icon><User /></el-icon>
            {{ userStore.user.username }}
          </el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="$router.push('/profile')">我的收藏</el-dropdown-item>
              <el-dropdown-item divided @click="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </template>
      <template v-else>
        <el-button text @click="$router.push('/login')">登录</el-button>
        <el-button type="primary" round @click="$router.push('/register')">注册</el-button>
      </template>
    </div>
  </header>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()
const keyword = ref('')

function goSearch() {
  router.push({ path: '/foods', query: { keyword: keyword.value } })
}

async function logout() {
  await userStore.logout()
  router.push('/')
}
</script>
