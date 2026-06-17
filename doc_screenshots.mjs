import { chromium } from 'playwright'

const OUT = 'doc_shots'
const browser = await chromium.launch()
const ctx = await browser.newContext({ viewport: { width: 1366, height: 900 }, deviceScaleFactor: 1.5 })
const page = await ctx.newPage()

const shots = []
async function shot(name, url, { wait = 2500, full = false, before } = {}) {
  await page.goto(`http://localhost:5173${url}`, { waitUntil: 'networkidle', timeout: 30000 }).catch(() => {})
  await page.waitForTimeout(wait)
  if (before) await before()
  const path = `${OUT}/${name}.png`
  await page.screenshot({ path, fullPage: full })
  shots.push(name)
  console.log('shot:', name)
}

// 公共页面
await shot('01-home', '/', { wait: 2800 })
await shot('02-foods', '/foods', { wait: 2800 })

// 详情页：取列表第一个卡片的 id
await page.goto('http://localhost:5173/foods', { waitUntil: 'networkidle' })
await page.waitForTimeout(2500)
const detailHref = await page.evaluate(() => {
  const a = document.querySelector('a[href*="/foods/"]')
  return a ? a.getAttribute('href') : '/foods/1'
})
await shot('03-detail', detailHref, { wait: 2800 })

await shot('04-ranking', '/ranking', { wait: 2800 })
await shot('05-map', '/map', { wait: 6000 })
await shot('06-login', '/login', { wait: 1800 })
await shot('07-register', '/register', { wait: 1800 })

// 登录管理员
await page.goto('http://localhost:5173/login', { waitUntil: 'networkidle' })
await page.waitForTimeout(1500)
await page.fill('input[type="text"], input:not([type])', 'admin').catch(() => {})
const inputs = await page.$$('input')
for (const inp of inputs) {
  const type = await inp.getAttribute('type')
  if (type === 'password') { await inp.fill('123456') }
  else { await inp.fill('admin') }
}
await page.click('button:has-text("登录"), button:has-text("登 录")').catch(() => {})
await page.waitForTimeout(2500)

await shot('08-profile', '/profile', { wait: 2500 })
await shot('09-admin', '/admin', { wait: 3000 })

console.log('\nDONE:', shots.length, 'shots')
await browser.close()
