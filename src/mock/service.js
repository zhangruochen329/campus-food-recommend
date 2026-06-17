import { categories, mockComments, mockRestaurants, mockUsers, rankingTop10 } from './data'

const wait = (payload, time = 260) => new Promise((resolve) => setTimeout(() => resolve(payload), time))

export const mockService = {
  async login({ username, password }) {
    const user = mockUsers.find((item) => item.username === username && item.password === password)
    if (!user) throw new Error('账号或密码错误')
    const { password: ignored, ...safeUser } = user
    return wait({ token: `mock-token-${user.role}-${user.id}`, user: safeUser })
  },
  async register(payload) {
    return wait({ id: Date.now(), role: 'user', ...payload })
  },
  async restaurants(params = {}) {
    const keyword = (params.keyword || '').trim().toLowerCase()
    let list = [...mockRestaurants]
    if (keyword) {
      list = list.filter((item) => `${item.name}${item.type}${item.address}${item.description}`.toLowerCase().includes(keyword))
    }
    if (params.type) list = list.filter((item) => item.type === params.type)
    if (params.sort === 'price') list.sort((a, b) => a.price - b.price)
    if (params.sort === 'score') list.sort((a, b) => b.score - a.score)
    if (params.sort === 'heat') list.sort((a, b) => b.view_count + b.favorite_count * 10 - (a.view_count + a.favorite_count * 10))
    const page = Number(params.page || 1)
    const pageSize = Number(params.pageSize || 12)
    return wait({
      list: list.slice((page - 1) * pageSize, page * pageSize),
      total: list.length,
      page,
      pageSize
    })
  },
  async restaurant(id) {
    const restaurant = mockRestaurants.find((item) => item.id === Number(id))
    return wait({
      ...restaurant,
      comments: mockComments.filter((item) => item.restaurant_id === Number(id)).slice(0, 12)
    })
  },
  async categories() {
    return wait(categories)
  },
  async comments() {
    return wait(mockComments)
  },
  async users() {
    return wait(mockUsers.map(({ password, ...item }) => item))
  },
  async ranking(type = 'score') {
    const list = [...rankingTop10]
    if (type === 'heat') list.sort((a, b) => b.view_count - a.view_count)
    if (type === 'price') list.sort((a, b) => a.price - b.price)
    return wait(list)
  }
}
