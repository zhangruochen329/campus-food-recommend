const types = ['川湘菜', '快餐简餐', '面食', '火锅', '日料韩餐', '烧烤夜宵', '甜品饮品', '西餐披萨']
const names = [
  '蜀香冒菜馆', '樱花日料', '麦香汉堡屋', '潮粤茶餐厅', '兰州拉面大王', '云上火锅',
  '韩味石锅拌饭', '阿香米线', '校园披萨站', '老北京炸酱面', '湘味人家', '西域烧烤',
  '味千拉面', '川味小吃', '星辰咖啡', '鲜芋甜品社', '青柠轻食', '椒麻鸡饭',
  '牛肉粉小馆', '椰香咖喱饭', '渔火烤鱼', '煎饼研究所', '冒椒火辣', '饭团便利屋',
  '一碗馄饨', '禾谷便当', '芝士焗饭铺', '冰城烤冷面', '豆花米线', '东门小笼包',
  '南门麻辣烫', '北街烘焙坊'
]
const comments = [
  '离教学楼很近，下课过来刚刚好。',
  '出餐速度快，午高峰也不用等太久。',
  '分量很足，学生党友好。',
  '环境干净，适合和同学一起吃。',
  '口味稳定，已经回购很多次。',
  '价格略高，但食材新鲜。',
  '夜宵时段很方便，热乎乎的很治愈。',
  '服务态度不错，推荐招牌套餐。'
]

export const mockRestaurants = names.map((name, index) => {
  const type = types[index % types.length]
  const id = index + 1
  const score = Number((3.8 + (index % 10) * 0.12).toFixed(1))
  return {
    id,
    name,
    type,
    address: `大学城美食街${id}号，距校园${120 + index * 35}米`,
    latitude: 39.9905 + index * 0.00035,
    longitude: 116.309 + index * 0.00042,
    score: Math.min(score, 4.9),
    price: 15 + (index % 9) * 8,
    image: `/static/images/restaurant${(index % 10) + 1}.jpg`,
    description: `${name}主打${type}，适合课间简餐、社团聚餐和晚自习后的轻松补给。`,
    phone: `010-6275${String(1000 + id).slice(1)}`,
    business_hours: index % 3 === 0 ? '10:00-02:00' : '09:30-22:30',
    view_count: 520 + index * 86,
    favorite_count: 20 + index * 3,
    comment_count: 10 + (index % 12),
    tags: [type, index % 2 ? '人气店' : '近校园', index % 3 ? '可外带' : '夜宵']
  }
})

export const mockUsers = Array.from({ length: 12 }, (_, index) => ({
  id: index + 1,
  username: index === 0 ? 'admin' : `student${index}`,
  password: '123456',
  role: index === 0 ? 'admin' : 'user',
  phone: `13800138${String(index).padStart(3, '0')}`,
  avatar: `https://api.dicebear.com/9.x/initials/svg?seed=student${index}`
}))

export const mockComments = Array.from({ length: 64 }, (_, index) => {
  const restaurant = mockRestaurants[index % mockRestaurants.length]
  const user = mockUsers[(index % (mockUsers.length - 1)) + 1]
  return {
    id: index + 1,
    restaurant_id: restaurant.id,
    restaurantName: restaurant.name,
    user_id: user.id,
    username: user.username,
    score: 3.5 + (index % 4) * 0.5,
    content: comments[index % comments.length],
    created_at: `2026-06-${String((index % 14) + 1).padStart(2, '0')} ${String(10 + (index % 10)).padStart(2, '0')}:20`
  }
})

export const rankingTop10 = [...mockRestaurants]
  .sort((a, b) => b.score * 20 + b.favorite_count - (a.score * 20 + a.favorite_count))
  .slice(0, 10)

export const categories = types.map((name, index) => ({
  id: index + 1,
  name,
  icon: ['Bowl', 'Burger', 'Dish', 'HotWater', 'Food', 'Chicken', 'IceTea', 'KnifeFork'][index]
}))
