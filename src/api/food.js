import request from '../utils/request'

const categoryIcons = ['Bowl', 'Burger', 'Dish', 'HotWater', 'Food', 'Chicken', 'IceTea', 'KnifeFork']

function normalizeListParams(params = {}) {
  return {
    keyword: params.keyword || '',
    type: params.type || '',
    sort_by: params.sort || params.sort_by || 'score',
    page: params.page || 1,
    per_page: params.pageSize || params.per_page || 12
  }
}

function normalizeRestaurant(item) {
  if (!item) return item
  return {
    ...item,
    image: item.image || `/static/images/restaurant${((item.id || 1) % 10) + 1}.jpg`,
    tags: item.tags || [item.type, '校园周边', Number(item.price) <= 30 ? '平价' : '人气']
  }
}

export const getRestaurants = async (params) => {
  const result = await request.get('/restaurants', { params: normalizeListParams(params) })
  return {
    ...result,
    list: (result.list || []).map(normalizeRestaurant),
    pageSize: result.per_page
  }
}

export const getRestaurantDetail = async (id) => normalizeRestaurant(await request.get(`/restaurant/${id}`))

export const getCategories = async () => {
  const categories = await request.get('/restaurants/food_types')
  return (categories || []).map((name, index) => ({
    id: index + 1,
    name,
    icon: categoryIcons[index % categoryIcons.length]
  }))
}

export const getRanking = async (type) => {
  const list = await request.get('/ranking', { params: { type, limit: 10 } })
  return (list || []).map(normalizeRestaurant)
}

export const addComment = (payload) => request.post('/comment', payload)
export const getRestaurantComments = (id) => request.get(`/restaurant/${id}/comments`)
export const addFavorite = (restaurantId) => request.post('/favorite/add', { restaurant_id: restaurantId })
export const removeFavorite = (restaurantId) => request.post('/favorite/remove', { restaurant_id: restaurantId })
export const getFavorites = () => request.get('/favorites')
export const getHistory = () => request.get('/history')
export const getHotRecommendations = (limit = 8) => request.get('/recommend/hot', { params: { limit } })
export const getPersonalizedRecommendations = (limit = 8) => request.get('/recommend/personalized', { params: { limit } })
export const getCollaborativeRecommendations = (limit = 8) => request.get('/recommend/collaborative', { params: { limit } })

export const getAdminRestaurants = async () => (await request.get('/admin/restaurants')).map(normalizeRestaurant)
export const createRestaurant = (payload) => request.post('/admin/restaurants', payload)
export const updateRestaurant = (id, payload) => request.put(`/admin/restaurants/${id}`, payload)
export const deleteRestaurant = (id) => request.delete(`/admin/restaurants/${id}`)
export const getComments = () => request.get('/admin/comments')
export const getUsers = () => request.get('/admin/users')

export const getMapConfig = () => request.get('/map/config')
export const getMapRestaurants = async () => {
  const list = await request.get('/map/restaurants_nearby')
  return (list || []).map(normalizeRestaurant)
}
export const searchNearbyPoi = (params) => request.get('/map/poi_search', { params })
export const geocodeAddress = (address) => request.get('/map/geocode', { params: { address } })
export const reverseGeocode = (lat, lng) => request.get('/map/reverse_geocode', { params: { lat, lng } })
export const getDirection = (params) => request.get('/map/direction', { params })
