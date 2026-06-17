import fs from 'node:fs'
import http from 'node:http'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const root = path.resolve(__dirname, '..')
const distDir = path.join(root, 'dist')
const indexFile = path.join(distDir, 'index.html')
const backendHost = '127.0.0.1'
const backendPort = 5000
const port = Number(process.env.PUBLIC_PROXY_PORT || 8088)

const mimeTypes = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.ico': 'image/x-icon'
}

function sendFile(res, filePath) {
  fs.readFile(filePath, (error, data) => {
    if (error) {
      res.writeHead(404, { 'content-type': 'text/plain; charset=utf-8' })
      res.end('Not found')
      return
    }
    const ext = path.extname(filePath).toLowerCase()
    res.writeHead(200, { 'content-type': mimeTypes[ext] || 'application/octet-stream' })
    res.end(data)
  })
}

function setSafeHeaders(res) {
  res.setHeader('access-control-allow-origin', '*')
  res.setHeader('access-control-allow-methods', 'GET,POST,PUT,DELETE,OPTIONS')
  res.setHeader('access-control-allow-headers', 'content-type,authorization,bypass-tunnel-reminder')
  res.setHeader('cache-control', 'no-store')
}

function proxyToBackend(req, res) {
  const options = {
    hostname: backendHost,
    port: backendPort,
    path: req.url,
    method: req.method,
    headers: {
      ...req.headers,
      host: `${backendHost}:${backendPort}`
    }
  }
  req.setTimeout(25000)
  const proxyReq = http.request(options, (proxyRes) => {
    setSafeHeaders(res)
    res.writeHead(proxyRes.statusCode || 500, proxyRes.headers)
    proxyRes.pipe(res)
  })
  proxyReq.setTimeout(25000, () => {
    proxyReq.destroy()
    if (!res.headersSent) {
      setSafeHeaders(res)
      res.writeHead(504, { 'content-type': 'application/json; charset=utf-8' })
      res.end(JSON.stringify({ code: 504, message: '后端请求超时', data: null }))
    }
  })
  proxyReq.on('error', () => {
    setSafeHeaders(res)
    res.writeHead(502, { 'content-type': 'text/plain; charset=utf-8' })
    res.end('Backend service is not available')
  })
  req.pipe(proxyReq)
}

const server = http.createServer((req, res) => {
  setSafeHeaders(res)
  if (req.method === 'OPTIONS') {
    res.writeHead(204)
    res.end()
    return
  }

  let urlPath = '/'
  try {
    urlPath = decodeURIComponent((req.url || '/').split('?')[0])
  } catch {
    urlPath = '/'
  }

  if (urlPath.startsWith('/api/') || urlPath.startsWith('/static/')) {
    proxyToBackend(req, res)
    return
  }

  const candidate = path.normalize(path.join(distDir, urlPath))
  if (candidate.startsWith(distDir) && fs.existsSync(candidate) && fs.statSync(candidate).isFile()) {
    sendFile(res, candidate)
    return
  }

  sendFile(res, indexFile)
})

server.listen(port, '0.0.0.0', () => {
  console.log(`Temporary public server: http://127.0.0.1:${port}`)
})
