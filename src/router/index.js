import { createRouter, createWebHistory } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'

const routes = [
  { path: '/', name: 'home', component: () => import('../views/HomeView.vue'), meta: { title: '首页' } },
  { path: '/foods', name: 'foods', component: () => import('../views/FoodListView.vue'), meta: { title: '美食列表' } },
  { path: '/foods/:id', name: 'food-detail', component: () => import('../views/FoodDetailView.vue'), meta: { title: '美食详情' } },
  { path: '/map', name: 'map', component: () => import('../views/MapView.vue'), meta: { title: '地图探索' } },
  { path: '/ranking', name: 'ranking', component: () => import('../views/RankingView.vue'), meta: { title: '排行榜' } },
  { path: '/profile', name: 'profile', component: () => import('../views/ProfileView.vue'), meta: { title: '个人中心', requiresAuth: true } },
  { path: '/admin', name: 'admin', component: () => import('../views/admin/AdminView.vue'), meta: { title: '管理员后台', requiresAuth: true, requiresAdmin: true } },
  { path: '/login', name: 'login', component: () => import('../views/LoginView.vue'), meta: { title: '登录', blank: true } },
  { path: '/register', name: 'register', component: () => import('../views/RegisterView.vue'), meta: { title: '注册', blank: true } },
  { path: '/:pathMatch(.*)*', redirect: '/' }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 })
})

router.beforeEach(async (to) => {
  document.title = `${to.meta.title || '校园美食'} - 校园周边美食推荐系统`
  const userStore = useUserStore()
  if (to.meta.requiresAuth) {
    await userStore.refreshUser()
  }
  if (to.meta.requiresAuth && !userStore.isLogin) {
    ElMessage.warning('请先登录')
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.meta.requiresAdmin && !userStore.isAdmin) {
    ElMessage.error('需要管理员权限')
    return { name: 'home' }
  }
  if ((to.name === 'login' || to.name === 'register') && userStore.isLogin) return { name: 'home' }
  return true
})

export default router
