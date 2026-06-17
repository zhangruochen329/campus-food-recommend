<template>
  <section class="content-section admin-page">
    <SectionTitle eyebrow="Admin" title="管理员后台">
      <el-button type="primary" :icon="Plus" @click="openCreate">新增美食</el-button>
    </SectionTitle>

    <div class="admin-metrics">
      <el-card v-for="item in metrics" :key="item.label" shadow="never">
        <span>{{ item.label }}</span>
        <strong>{{ item.value }}</strong>
      </el-card>
    </div>

    <el-tabs v-model="active">
      <el-tab-pane label="美食管理" name="foods">
        <el-table v-loading="loading" :data="foods" border>
          <el-table-column prop="name" label="店铺" min-width="150" />
          <el-table-column prop="type" label="分类" width="120" />
          <el-table-column prop="score" label="评分" width="90" />
          <el-table-column prop="price" label="人均" width="90" />
          <el-table-column prop="address" label="地址" min-width="220" />
          <el-table-column label="操作" width="160" fixed="right">
            <template #default="{ row }">
              <el-button text @click="openEdit(row)">编辑</el-button>
              <el-button text type="danger" @click="remove(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="分类管理" name="categories">
        <el-table :data="categoryRows" border>
          <el-table-column prop="name" label="分类名称" />
          <el-table-column prop="count" label="关联美食数" />
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="用户管理" name="users">
        <el-table :data="users" border>
          <el-table-column prop="username" label="用户名" />
          <el-table-column prop="role" label="角色" />
          <el-table-column prop="phone" label="手机号" />
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="评论管理" name="comments">
        <el-table :data="comments" border>
          <el-table-column prop="restaurantName" label="店铺" width="150" />
          <el-table-column prop="username" label="用户" width="120" />
          <el-table-column prop="score" label="评分" width="90" />
          <el-table-column prop="content" label="评论内容" />
          <el-table-column prop="created_at" label="时间" width="150" />
        </el-table>
      </el-tab-pane>
    </el-tabs>

    <el-dialog v-model="dialogVisible" :title="editingId ? '编辑美食' : '新增美食'" width="680px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="96px">
        <el-form-item label="店铺名称" prop="name"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="分类" prop="type"><el-input v-model="form.type" placeholder="如 川菜、快餐、火锅" /></el-form-item>
        <el-form-item label="地址" prop="address"><el-input v-model="form.address" /></el-form-item>
        <el-form-item label="图片路径"><el-input v-model="form.image" placeholder="/static/images/restaurant1.jpg" /></el-form-item>
        <div class="form-grid">
          <el-form-item label="评分" prop="score"><el-input-number v-model="form.score" :min="0" :max="5" :step="0.1" /></el-form-item>
          <el-form-item label="人均" prop="price"><el-input-number v-model="form.price" :min="0" :max="999" /></el-form-item>
          <el-form-item label="纬度"><el-input-number v-model="form.latitude" :precision="6" /></el-form-item>
          <el-form-item label="经度"><el-input-number v-model="form.longitude" :precision="6" /></el-form-item>
        </div>
        <el-form-item label="电话"><el-input v-model="form.phone" /></el-form-item>
        <el-form-item label="营业时间"><el-input v-model="form.business_hours" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" :rows="4" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import {
  createRestaurant,
  deleteRestaurant,
  getAdminRestaurants,
  getCategories,
  getComments,
  getUsers,
  updateRestaurant
} from '../../api/food'
import SectionTitle from '../../components/SectionTitle.vue'

const active = ref('foods')
const loading = ref(false)
const saving = ref(false)
const dialogVisible = ref(false)
const editingId = ref(null)
const formRef = ref()
const foods = ref([])
const categories = ref([])
const users = ref([])
const comments = ref([])

const emptyForm = () => ({
  name: '',
  type: '',
  address: '',
  latitude: 39.993,
  longitude: 116.3119,
  score: 4.5,
  price: 25,
  image: '/static/images/restaurant1.jpg',
  description: '',
  phone: '',
  business_hours: '09:00-22:00',
  view_count: 0
})

const form = reactive(emptyForm())
const rules = {
  name: [{ required: true, message: '请输入店铺名称', trigger: 'blur' }],
  type: [{ required: true, message: '请输入分类', trigger: 'blur' }],
  address: [{ required: true, message: '请输入地址', trigger: 'blur' }],
  score: [{ required: true, message: '请输入评分', trigger: 'change' }],
  price: [{ required: true, message: '请输入人均价格', trigger: 'change' }]
}

const metrics = computed(() => [
  { label: '美食数据', value: foods.value.length },
  { label: '分类数量', value: categories.value.length },
  { label: '注册用户', value: users.value.length },
  { label: '评论总量', value: comments.value.length }
])

const categoryRows = computed(() => categories.value.map((item) => ({
  name: item.name,
  count: foods.value.filter((food) => food.type === item.name).length
})))

function resetForm(row = emptyForm()) {
  Object.assign(form, emptyForm(), row)
}

function openCreate() {
  editingId.value = null
  resetForm()
  dialogVisible.value = true
}

function openEdit(row) {
  editingId.value = row.id
  resetForm(row)
  dialogVisible.value = true
}

async function load() {
  loading.value = true
  try {
    const [foodList, categoryList, userList, commentList] = await Promise.all([
      getAdminRestaurants(),
      getCategories(),
      getUsers(),
      getComments()
    ])
    foods.value = foodList
    categories.value = categoryList
    users.value = userList
    comments.value = commentList
  } finally {
    loading.value = false
  }
}

async function submit() {
  await formRef.value.validate()
  saving.value = true
  try {
    if (editingId.value) {
      await updateRestaurant(editingId.value, form)
      ElMessage.success('修改成功')
    } else {
      await createRestaurant(form)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    await load()
  } finally {
    saving.value = false
  }
}

async function remove(row) {
  await ElMessageBox.confirm(`确定删除「${row.name}」吗？相关评论、收藏和浏览历史也会删除。`, '删除确认', {
    type: 'warning'
  })
  await deleteRestaurant(row.id)
  ElMessage.success('删除成功')
  await load()
}

onMounted(load)
</script>
