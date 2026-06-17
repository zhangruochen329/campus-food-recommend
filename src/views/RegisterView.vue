<template>
  <section class="auth-page">
    <div class="auth-card">
      <router-link class="brand auth-brand" to="/"><el-icon><Bowl /></el-icon>校园食光</router-link>
      <h1>创建账号</h1>
      <p>收藏喜欢的餐厅，管理你的美食清单。</p>
      <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
        <el-form-item label="用户名" prop="username"><el-input v-model="form.username" size="large" /></el-form-item>
        <el-form-item label="手机号" prop="phone"><el-input v-model="form.phone" size="large" /></el-form-item>
        <el-form-item label="密码" prop="password"><el-input v-model="form.password" size="large" type="password" show-password /></el-form-item>
        <el-button type="primary" size="large" class="full-btn" :loading="loading" @click="submit">注册并登录</el-button>
      </el-form>
      <router-link to="/login">已有账号？去登录</router-link>
    </div>
  </section>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()
const formRef = ref()
const loading = ref(false)
const form = reactive({ username: '', phone: '', password: '' })
const rules = {
  username: [{ required: true, min: 2, message: '用户名至少 2 位', trigger: 'blur' }],
  phone: [{ required: true, message: '请输入手机号', trigger: 'blur' }],
  password: [{ required: true, min: 6, message: '密码至少 6 位', trigger: 'blur' }]
}

async function submit() {
  await formRef.value.validate()
  loading.value = true
  try {
    await userStore.register(form)
    ElMessage.success('注册成功')
    router.push('/')
  } finally {
    loading.value = false
  }
}
</script>
