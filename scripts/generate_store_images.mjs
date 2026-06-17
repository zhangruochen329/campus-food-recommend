import fs from 'node:fs/promises'
import path from 'node:path'

const outDir = path.resolve('static/images/stores')

const palettes = [
  ['#f97316', '#fff7ed', '#7c2d12'],
  ['#dc2626', '#fff1f2', '#7f1d1d'],
  ['#16a34a', '#f0fdf4', '#14532d'],
  ['#2563eb', '#eff6ff', '#1e3a8a'],
  ['#9333ea', '#faf5ff', '#581c87'],
  ['#0891b2', '#ecfeff', '#164e63'],
  ['#ca8a04', '#fefce8', '#713f12'],
  ['#db2777', '#fdf2f8', '#831843']
]

const icons = {
  '咖啡饮品': ['☕', '咖啡饮品'],
  '茶饮甜品': ['🥤', '茶饮甜品'],
  '轻食': ['🥗', '轻食'],
  '日料寿司': ['🍣', '寿司'],
  '韩式料理': ['🍱', '韩式料理'],
  '炸鸡烧烤': ['🍗', '炸鸡烧烤'],
  '汉堡快餐': ['🍔', '汉堡快餐'],
  '麻辣烫冒菜': ['🍲', '麻辣烫冒菜'],
  '面食粉面': ['🍜', '粉面'],
  '饺子馄饨': ['🥟', '饺子馄饨'],
  '粥铺早餐': ['🥣', '早餐粥铺'],
  '特色小吃': ['🍢', '特色小吃'],
  '新疆风味': ['🌶️', '新疆风味'],
  '东北菜': ['🍛', '东北菜'],
  '快餐便当': ['🍱', '快餐便当'],
  '校园美食': ['🍽️', '校园美食']
}

function escapeXml(value) {
  return String(value ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
}

function slugify(value) {
  return String(value)
    .normalize('NFKD')
    .replace(/[^\p{Letter}\p{Number}]+/gu, '-')
    .replace(/^-+|-+$/g, '')
    .toLowerCase()
}

function svgFor(store, index) {
  const [primary, light, dark] = palettes[index % palettes.length]
  const [emoji, label] = icons[store.type] || icons['校园美食']
  const name = escapeXml(store.name)
  const type = escapeXml(label)
  const price = store.price ? `人均 ¥${store.price}` : '校园周边'

  return `<svg xmlns="http://www.w3.org/2000/svg" width="960" height="640" viewBox="0 0 960 640">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="${light}"/>
      <stop offset="58%" stop-color="#ffffff"/>
      <stop offset="100%" stop-color="${primary}" stop-opacity="0.22"/>
    </linearGradient>
    <filter id="shadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="18" stdDeviation="18" flood-color="${dark}" flood-opacity="0.2"/>
    </filter>
  </defs>
  <rect width="960" height="640" rx="0" fill="url(#bg)"/>
  <circle cx="790" cy="92" r="150" fill="${primary}" opacity="0.13"/>
  <circle cx="120" cy="540" r="170" fill="${primary}" opacity="0.10"/>
  <g filter="url(#shadow)">
    <rect x="92" y="82" width="776" height="476" rx="34" fill="#ffffff" opacity="0.92"/>
    <rect x="92" y="82" width="776" height="16" fill="${primary}"/>
  </g>
  <text x="480" y="250" font-size="132" text-anchor="middle" dominant-baseline="middle">${emoji}</text>
  <text x="480" y="354" font-family="Microsoft YaHei, PingFang SC, Arial, sans-serif" font-size="52" font-weight="800" fill="${dark}" text-anchor="middle">${name}</text>
  <text x="480" y="414" font-family="Microsoft YaHei, PingFang SC, Arial, sans-serif" font-size="28" font-weight="700" fill="${primary}" text-anchor="middle">${type}</text>
  <text x="480" y="468" font-family="Microsoft YaHei, PingFang SC, Arial, sans-serif" font-size="24" fill="#64748b" text-anchor="middle">${escapeXml(price)} · 烟台科技学院周边</text>
  <g transform="translate(312 500)">
    <rect width="336" height="44" rx="22" fill="${primary}" opacity="0.12"/>
    <text x="168" y="29" font-family="Microsoft YaHei, PingFang SC, Arial, sans-serif" font-size="20" font-weight="700" fill="${dark}" text-anchor="middle">校园食光推荐</text>
  </g>
</svg>`
}

await fs.mkdir(outDir, { recursive: true })
const restaurants = JSON.parse(await fs.readFile('yantai_restaurants.json', 'utf8'))
const updates = []

for (const [index, store] of restaurants.entries()) {
  if (store.name === '塔斯汀' || store.name === '蜜雪冰城') continue
  const filename = `${String(index + 1).padStart(2, '0')}-${slugify(store.name) || `store-${index + 1}`}.svg`
  const relativePath = `/static/images/stores/${filename}`
  await fs.writeFile(path.join(outDir, filename), svgFor(store, index), 'utf8')
  updates.push({ name: store.name, image: relativePath })
}

await fs.writeFile(path.join(outDir, 'image-updates.json'), JSON.stringify(updates, null, 2), 'utf8')
console.log(`Generated ${updates.length} store images in ${outDir}`)
