<template>
  <section class="real-map-page">
    <aside class="real-map-panel">
      <SectionTitle eyebrow="Map" title="门店地图" />

      <el-alert
        title="地图优先使用 Excel 表中的经纬度精准标注；缺少坐标时才使用高德辅助解析。"
        type="info"
        show-icon
        :closable="false"
      />

      <div class="map-actions">
        <el-button type="primary" :loading="geocoding" @click="geocodeStores">刷新标注</el-button>
        <el-button plain @click="centerCampus">回到学校</el-button>
      </div>

      <el-card shadow="never" class="campus-card">
        <div class="campus-dot"></div>
        <div>
          <strong>{{ campus.name }}</strong>
          <span>{{ campus.address }}</span>
        </div>
      </el-card>

      <div class="map-summary">
        <el-tag type="success">已标注 {{ locatedStores.length }}</el-tag>
        <el-tag type="warning">未标注 {{ missingStores.length }}</el-tag>
      </div>

      <div class="result-list">
        <button
          v-for="item in locatedStores"
          :key="item.key"
          class="map-result"
          :class="{ active: selected?.key === item.key }"
          @click="focusItem(item)"
        >
          <img :src="item.image || '/static/images/default.jpg'" :alt="item.name" />
          <span>
            <strong>{{ item.name }}</strong>
            <small>{{ item.resolvedAddress || item.address }}</small>
          </span>
          <em>{{ item.distanceText }}</em>
        </button>
      </div>

      <el-collapse v-if="missingStores.length" class="missing-collapse">
        <el-collapse-item title="未标注门店" name="missing">
          <p v-for="item in missingStores" :key="item.id">{{ item.name }}：{{ item.address || '缺少地址' }}</p>
        </el-collapse-item>
      </el-collapse>
    </aside>

    <div class="real-map-board">
      <div class="map-toolbar">
        <strong>Excel 经纬度标注</strong>
        <span>{{ mapStatus }}</span>
      </div>
      <div ref="mapRef" class="amap-container">
        <div v-if="mapLoading && !locatedStores.length" class="map-loading">
          <el-icon class="is-loading"><Loading /></el-icon>
          <span>地图加载中...</span>
        </div>
        <div v-if="showFallbackMap" class="fallback-coordinate-map">
          <div class="fallback-campus" :style="fallbackPointStyle({ latitude: campus.lat, longitude: campus.lng })">
            <span>校</span>
          </div>
          <button
            v-for="(item, index) in locatedStores"
            :key="item.key"
            class="fallback-store-dot"
            :class="{ active: selected?.key === item.key }"
            :style="fallbackPointStyle(item)"
            :title="`${item.name} ${item.distanceText}`"
            @click="focusItem(item, false)"
          >
            {{ index + 1 }}
          </button>
        </div>
      </div>

      <el-card v-if="selected" shadow="never" class="map-detail">
        <div class="map-detail-main">
          <img :src="selected.image || '/static/images/default.jpg'" :alt="selected.name" />
          <div>
            <el-tag>{{ selected.type }}</el-tag>
            <h2>{{ selected.name }}</h2>
            <p>{{ selected.address }}</p>
            <p v-if="selected.resolvedAddress && selected.resolvedAddress !== selected.address">
              高德匹配：{{ selected.resolvedAddress }}
            </p>
            <div class="map-meta">
              <span v-if="selected.score">评分 {{ selected.score }}</span>
              <span v-if="selected.price">人均 ￥{{ selected.price }}</span>
              <span>{{ sourceLabel(selected.locationSource) }}</span>
              <span>{{ selected.distanceText }}</span>
            </div>
          </div>
        </div>
        <div class="map-detail-actions">
          <el-button type="primary" @click="$router.push(`/foods/${selected.id}`)">查看详情</el-button>
        </div>
      </el-card>

      <el-card v-if="mapError || geocodeError" shadow="never" class="map-fallback">
        <template #header>{{ mapError ? '地图暂不可用' : '门店暂未标注' }}</template>
        <el-alert :title="mapError || geocodeError" type="warning" show-icon :closable="false" />
      </el-card>
    </div>
  </section>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { getMapConfig, getMapRestaurants } from '../api/food'
import SectionTitle from '../components/SectionTitle.vue'

const mapRef = ref(null)
const amapApi = ref(null)
const map = ref(null)
const infoWindow = ref(null)
const markers = ref([])
const allStores = ref([])
const locatedStores = ref([])
const missingStores = ref([])
const selected = ref(null)
const mapLoading = ref(true)
const geocoding = ref(false)
const mapError = ref('')
const geocodeError = ref('')

const campus = reactive({
  name: '烟台科技学院',
  address: '中国山东省烟台市蓬莱区海滨西路1001号',
  lat: 37.8176,
  lng: 120.7424,
  radius: 3000,
  amapKey: ''
})

const mapStatus = computed(() => {
  if (mapError.value) return '地图加载异常，已显示备用坐标图'
  if (mapLoading.value) return '正在加载地图'
  if (geocoding.value) return '正在按 Excel 经纬度标注'
  return `已标注 ${locatedStores.value.length} / ${allStores.value.length}`
})

const isUnsupportedAmapHost = ['localhost', '::1'].includes(window.location.hostname)
const showFallbackMap = computed(() => (isUnsupportedAmapHost || mapError.value || !map.value) && locatedStores.value.length)

function redirectLocalhostToWhitelistedHost() {
  if (window.location.hostname !== 'localhost') return false
  const target = new URL(window.location.href)
  target.hostname = '127.0.0.1'
  window.location.replace(target.toString())
  return true
}

const fallbackBounds = computed(() => {
  const points = [
    { latitude: campus.lat, longitude: campus.lng },
    ...locatedStores.value
  ].filter(hasValidCoordinates)
  const lats = points.map((item) => Number(item.latitude))
  const lngs = points.map((item) => Number(item.longitude))
  return {
    minLat: Math.min(...lats),
    maxLat: Math.max(...lats),
    minLng: Math.min(...lngs),
    maxLng: Math.max(...lngs)
  }
})

function loadAmapScript(key) {
  if (window.AMap) return Promise.resolve(window.AMap)
  return new Promise((resolve, reject) => {
    let done = false
    const finish = (fn, value) => {
      if (done) return
      done = true
      window.clearTimeout(timer)
      fn(value)
    }
    const timer = window.setTimeout(() => finish(reject, new Error('高德地图 SDK 加载超时，请检查网络、Web JS API Key 或安全密钥配置。')), 12000)
    const script = document.createElement('script')
    script.dataset.amapSdk = 'true'
    script.src = `https://webapi.amap.com/maps?v=2.0&key=${key}&plugin=AMap.Scale,AMap.ToolBar,AMap.Geocoder,AMap.PlaceSearch`
    script.onload = () => finish(resolve, window.AMap)
    script.onerror = () => finish(reject, new Error('高德地图 SDK 加载失败，请检查网络、Web JS API Key 或安全密钥配置。'))
    document.head.appendChild(script)
  })
}

function distanceKm(lat, lng) {
  const rad = Math.PI / 180
  const dLat = (Number(lat) - campus.lat) * rad
  const dLng = (Number(lng) - campus.lng) * rad
  const a = Math.sin(dLat / 2) ** 2 + Math.cos(campus.lat * rad) * Math.cos(Number(lat) * rad) * Math.sin(dLng / 2) ** 2
  return 6371 * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a))
}

function sourceLabel(source) {
  if (source === 'excel') return 'Excel 坐标'
  if (source === 'poi') return '门店 POI'
  return '地址解析'
}

function hasValidCoordinates(store) {
  const lat = Number(store.latitude)
  const lng = Number(store.longitude)
  return Number.isFinite(lat) && Number.isFinite(lng) && Math.abs(lat) > 0.000001 && Math.abs(lng) > 0.000001
}

function excelStoreLocation(store) {
  if (!hasValidCoordinates(store)) return null
  const distance = distanceKm(store.latitude, store.longitude)
  if (distance > 10) return null
  return {
    lat: Number(store.latitude),
    lng: Number(store.longitude),
    formattedAddress: store.address,
    source: 'excel'
  }
}

function fallbackPointStyle(item) {
  const bounds = fallbackBounds.value
  const lngSpan = Math.max(bounds.maxLng - bounds.minLng, 0.0001)
  const latSpan = Math.max(bounds.maxLat - bounds.minLat, 0.0001)
  const left = 8 + ((Number(item.longitude) - bounds.minLng) / lngSpan) * 84
  const top = 8 + ((bounds.maxLat - Number(item.latitude)) / latSpan) * 84
  return {
    left: `${Math.min(94, Math.max(6, left))}%`,
    top: `${Math.min(94, Math.max(6, top))}%`
  }
}

function buildExcelLocatedStores() {
  locatedStores.value = []
  missingStores.value = []
  allStores.value.forEach((store) => {
    const result = excelStoreLocation(store)
    if (!result) {
      missingStores.value.push(store)
      return
    }
    const distance = distanceKm(result.lat, result.lng)
    if (distance > 10) {
      missingStores.value.push(store)
      return
    }
    locatedStores.value.push({
      ...store,
      latitude: result.lat,
      longitude: result.lng,
      resolvedAddress: result.formattedAddress || store.address,
      locationSource: result.source,
      distance,
      distanceText: `${distance.toFixed(2)}km`,
      key: `store-${store.id}`
    })
  })
  selected.value = locatedStores.value[0] || null
}

function getLocation(location) {
  if (!location) return null
  const lng = Number(location.lng ?? location.getLng?.())
  const lat = Number(location.lat ?? location.getLat?.())
  if (!Number.isFinite(lat) || !Number.isFinite(lng)) return null
  return { lat, lng }
}

function scorePoi(poi, store) {
  const text = `${poi.name || ''} ${poi.address || ''}`.toLowerCase()
  const name = String(store.name || '').toLowerCase()
  const address = String(store.address || '').toLowerCase()
  let score = 0
  if (name && (text.includes(name) || name.includes(String(poi.name || '').toLowerCase()))) score += 80
  if (address && poi.address && address.includes(String(poi.address).toLowerCase())) score += 20
  if (text.includes('烟台科技学院')) score += 12
  if (text.includes('蓬莱')) score += 8
  if (text.includes('学府') || text.includes('海滨西路') || text.includes('仙境西路')) score += 5
  return score
}

function searchStorePoi(store) {
  return new Promise((resolve) => {
    const AMap = amapApi.value || window.AMap
    if (!AMap?.PlaceSearch || !store.name) {
      resolve(null)
      return
    }
    let done = false
    const finish = (value) => {
      if (done) return
      done = true
      window.clearTimeout(timer)
      resolve(value)
    }
    const timer = window.setTimeout(() => finish(null), 6000)
    const placeSearch = new AMap.PlaceSearch({
      city: '烟台',
      citylimit: false,
      pageSize: 10,
      extensions: 'all'
    })
    placeSearch.searchNearBy(store.name, [campus.lng, campus.lat], campus.radius || 3000, (status, result) => {
      const pois = result?.poiList?.pois || []
      const candidates = pois
        .map((poi) => ({ poi, location: getLocation(poi.location) }))
        .filter((item) => item.location)
        .map((item) => ({
          ...item,
          score: scorePoi(item.poi, store),
          distance: distanceKm(item.location.lat, item.location.lng)
        }))
        .filter((item) => item.distance <= 3)
        .sort((a, b) => b.score - a.score || a.distance - b.distance)
      const best = candidates[0]
      if (status === 'complete' && best && best.score >= 8) {
        finish({
          lat: best.location.lat,
          lng: best.location.lng,
          formattedAddress: best.poi.address || store.address,
          source: 'poi',
          poiName: best.poi.name
        })
      } else {
        finish(null)
      }
    })
  })
}

function geocodeAddress(address) {
  return new Promise((resolve) => {
    const AMap = amapApi.value || window.AMap
    if (!AMap || !address || address.includes('缺少准确地址')) {
      resolve(null)
      return
    }
    let done = false
    const finish = (value) => {
      if (done) return
      done = true
      window.clearTimeout(timer)
      resolve(value)
    }
    const timer = window.setTimeout(() => finish(null), 5000)
    const geocoder = new AMap.Geocoder({ city: '烟台' })
    geocoder.getLocation(address, (status, result) => {
      const location = result?.geocodes?.[0]?.location
      if (status === 'complete' && location) {
        finish({ lat: Number(location.lat), lng: Number(location.lng), formattedAddress: result.geocodes[0].formattedAddress })
      } else {
        finish(null)
      }
    })
  })
}

async function resolveStoreLocation(store) {
  const excelResult = excelStoreLocation(store)
  if (excelResult) return excelResult
  const poiResult = await searchStorePoi(store)
  if (poiResult) return poiResult
  return geocodeAddress(store.address)
}

function clearMarkers() {
  if (map.value && markers.value.length) map.value.remove(markers.value)
  markers.value = []
}

function markerContent(index) {
  return `<div class="amap-pin" style="background:#ff8a3d"><span>${index + 1}</span></div>`
}

function renderMarkers() {
  const AMap = amapApi.value || window.AMap
  if (!map.value || !AMap) return
  clearMarkers()
  markers.value = locatedStores.value.map((item, index) => {
    const marker = new AMap.Marker({
      position: [item.longitude, item.latitude],
      title: item.name,
      content: markerContent(index),
      offset: new AMap.Pixel(-16, -32)
    })
    marker.on('click', () => focusItem(item, false))
    return marker
  })
  map.value.add(markers.value)
  if (markers.value.length) map.value.setFitView(markers.value, false, [80, 80, 80, 420], 16)
}

function openInfo(item) {
  const AMap = amapApi.value || window.AMap
  if (!map.value || !AMap) return
  const content = `
    <div class="amap-info">
      <strong>${item.name}</strong>
      <span>${item.type}</span>
      <p>${item.resolvedAddress || item.address}</p>
      <em>${item.distanceText}</em>
    </div>
  `
  if (!infoWindow.value) infoWindow.value = new AMap.InfoWindow({ offset: new AMap.Pixel(0, -30) })
  infoWindow.value.setContent(content)
  infoWindow.value.open(map.value, [item.longitude, item.latitude])
}

function focusItem(item, move = true) {
  selected.value = item
  if (move && map.value) map.value.setZoomAndCenter(17, [item.longitude, item.latitude])
  openInfo(item)
}

function centerCampus() {
  if (map.value) map.value.setZoomAndCenter(15, [campus.lng, campus.lat])
}

async function geocodeCampus() {
  const result = await geocodeAddress(campus.address)
  if (result) {
    campus.lat = result.lat
    campus.lng = result.lng
  }
}

async function geocodeStores() {
  if (!map.value) return
  geocoding.value = true
  geocodeError.value = ''
  locatedStores.value = []
  missingStores.value = []
  selected.value = null
  try {
    const batchSize = 8
    for (let start = 0; start < allStores.value.length; start += batchSize) {
      const batch = allStores.value.slice(start, start + batchSize)
      const results = await Promise.all(batch.map(async (store) => ({
        store,
        result: await resolveStoreLocation(store)
      })))
      results.forEach(({ store, result }) => {
        if (!result) {
          missingStores.value.push(store)
          return
        }
        const distance = distanceKm(result.lat, result.lng)
        locatedStores.value.push({
          ...store,
          latitude: result.lat,
          longitude: result.lng,
          address: store.address,
          resolvedAddress: result.formattedAddress || store.address,
          locationSource: result.source || 'address',
          distance,
          distanceText: `${distance.toFixed(2)}km`,
          key: `store-${store.id}`
        })
      })
    }
    renderMarkers()
    if (locatedStores.value[0]) focusItem(locatedStores.value[0])
    if (allStores.value.length && !locatedStores.value.length) {
      geocodeError.value = '门店地址已读取，但高德地理编码没有返回坐标。请检查高德 Web JS API Key、安全密钥，或直接使用 Excel 经纬度。'
      ElMessage.error('门店地址解析失败，请检查高德 Key 和安全密钥配置。')
    } else if (missingStores.value.length) {
      ElMessage.warning(`${missingStores.value.length} 家门店地址无法解析，已列入未标注门店。`)
    }
  } finally {
    geocoding.value = false
  }
}

async function initMap() {
  if (redirectLocalhostToWhitelistedHost()) return
  try {
    const config = await getMapConfig()
    campus.name = config.campus_name || campus.name
    campus.address = config.campus_address || campus.address
    campus.lat = Number(config.campus_lat || campus.lat)
    campus.lng = Number(config.campus_lng || campus.lng)
    campus.radius = Number(config.campus_radius || campus.radius)
    campus.amapKey = config.amap_key
    if (config.amap_security_js_code) window._AMapSecurityConfig = { securityJsCode: config.amap_security_js_code }

    allStores.value = await getMapRestaurants()
    buildExcelLocatedStores()
    await nextTick()
    if (isUnsupportedAmapHost) {
      mapError.value = '当前 localhost 不在高德白名单，请使用 http://127.0.0.1:5173/map 或公网域名访问；已临时显示 Excel 经纬度坐标图。'
      return
    }
    const AMap = await loadAmapScript(campus.amapKey)
    amapApi.value = AMap
    await geocodeCampus()
    map.value = new AMap.Map(mapRef.value, {
      zoom: 15,
      center: [campus.lng, campus.lat],
      resizeEnable: true,
      mapStyle: 'amap://styles/normal'
    })
    map.value.addControl(new AMap.Scale())
    map.value.addControl(new AMap.ToolBar({ position: { right: '16px', top: '16px' } }))
    new AMap.Marker({ map: map.value, position: [campus.lng, campus.lat], title: campus.name, label: { content: campus.name, direction: 'top' } })
    mapLoading.value = false
    geocodeStores()
  } catch (error) {
    mapError.value = error.message || '地图初始化失败'
    buildExcelLocatedStores()
  } finally {
    mapLoading.value = false
  }
}

onMounted(initMap)
onBeforeUnmount(() => {
  if (map.value) map.value.destroy()
})
</script>

