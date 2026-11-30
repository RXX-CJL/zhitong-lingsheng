import axios from 'axios'
import { ElMessage } from 'element-plus'
import logger from '../utils/logger'

// 统一的 axios 拦截器：记录日志 + 记录耗时 + 失败自动打 warn/error
function installLoggingInterceptors(instance, tagName, baseURL) {
  instance.interceptors.request.use(config => {
    config.__zt_startedAt = Date.now()
    logger.tag(tagName).debug(
      `REQ  ${config.method?.toUpperCase() || 'GET'} ${config.url}`,
      { baseURL: baseURL || config.baseURL || '' }
    )
    return config
  })
  instance.interceptors.response.use(
    res => {
      const started = res.config && res.config.__zt_startedAt
      const ms = started ? Date.now() - started : -1
      const status = res.status
      const body = res.data
      // body 里的 success=false 视为业务失败，打 warn
      const businessOk = !(body && typeof body === 'object' && 'success' in body && body.success === false)
      const data = body && typeof body === 'object'
        ? { success: body.success, code: body.code, message: (body.message || '').slice(0, 200) }
        : { rawType: typeof body }
      if (businessOk) {
        logger.tag(tagName).debug(
          `RESP ${status} ${res.config.method?.toUpperCase() || 'GET'} ${res.config.url} cost=${ms}ms`,
          data
        )
      } else {
        logger.tag(tagName).warn(
          `RESP business-fail ${status} ${res.config.url} cost=${ms}ms`,
          data
        )
      }
      return res.data
    },
    err => {
      const cfg = err && err.config
      const started = cfg && cfg.__zt_startedAt
      const ms = started ? Date.now() - started : -1
      const status = err && err.response ? err.response.status : 'NO_RESP'
      const method = cfg ? (cfg.method || 'GET').toUpperCase() : 'GET'
      const url = cfg ? cfg.url : '(unknown)'
      logger.tag(tagName).error(
        `HTTP FAIL ${status} ${method} ${url} cost=${ms}ms`,
        { message: err?.message || '', code: err?.code || '' }
      )
      ElMessage.error(err.message || '请求失败')
      return Promise.reject(err)
    }
  )
}

// 给 axios 实例挂鉴权拦截器：请求带 JWT，401 时清登录态并跳登录页
function attachAuthInterceptors(instance) {
  instance.interceptors.request.use(config => {
    const token = localStorage.getItem('zhitong_token')
    if (token) config.headers.Authorization = `Bearer ${token}`
    return config
  })
  instance.interceptors.response.use(
    res => res,
    err => {
      const status = err?.response?.status
      const url = err?.config?.url || ''
      // 401 = token 失效/缺失，且不是登录接口本身报的错
      if (status === 401 && !url.includes('/auth/login')) {
        localStorage.removeItem('zhitong_token')
        localStorage.removeItem('zhitong_user')
        if (window.location.pathname !== '/login') {
          window.location.href = '/login'
        }
      }
      return Promise.reject(err)
    }
  )
}

const request = axios.create({
  baseURL: '/api',
  timeout: 15000
})
installLoggingInterceptors(request, 'axios', '/api')
// 鉴权：带上 JWT；401 自动清登录态跳登录页
attachAuthInterceptors(request)

// 实时检测专用实例：直连后端，绕过 Vite 代理
// 原因：Vite 代理在转发 MJPEG 流时会阻塞后续请求
//
// 2026-11-26（Task-01）：导出该基址，供视频流 <img> 等非 axios 场景复用，
// 避免各页面各自拼一遍 hostname:8001（LiveMonitor 与 AIDetect 此前就各写了一份）。
// 生产/反向代理部署可用 VITE_API_DIRECT_BASE 覆盖（如 https://api.example.com）；
// 未配置时保持原行为：同主机 + 8001。
export const BACKEND_DIRECT_URL = (
  (import.meta.env.VITE_API_DIRECT_BASE || '').replace(/\/+$/, '')
  || window.location.protocol + '//' + window.location.hostname + ':8001'
)
const realtimeRequest = axios.create({
  baseURL: BACKEND_DIRECT_URL + '/api',
  timeout: 15000
})
installLoggingInterceptors(realtimeRequest, 'axios-rt', BACKEND_DIRECT_URL + '/api')
attachAuthInterceptors(realtimeRequest)

// ============== 违规管理 ==============
export const getList = (params) => {
  return request.get('/violations/list', { params })
}

export const getDetail = (id) => {
  return request.get(`/violations/${id}`)
}

// M04: 按车牌号查询历史违规
export const getByPlate = (plateNumber, params = {}) => {
  return request.get(`/violations/plate/${encodeURIComponent(plateNumber)}`, { params })
}

// M04: 拼接车牌小图访问 URL
export const getPlateImageUrl = (plateImagePath) => {
  if (!plateImagePath) return ''
  return `/api/violations/plate-image/file?path=${encodeURIComponent(plateImagePath)}`
}

export const update = (id, data) => {
  return request.put(`/violations/${id}`, data)
}

export const remove = (id) => {
  return request.delete(`/violations/${id}`)
}

export const getStats = () => {
  return request.get('/violations/statistics/summary')
}

export const submitViolation = (data) => {
  return request.post('/violations/submit', data)
}

export const batchSubmit = (data) => {
  return request.post('/violations/batch', data)
}

export const reanalyze = (id) => {
  return request.put(`/violations/${id}/reanalyze`)
}

export const uploadFileForAi = (formData, onProgress) => {
  return axios.post('/api/violations/upload-multipart', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 120000,
    onUploadProgress: (e) => {
      if (onProgress && e.total) {
        onProgress(Math.round(e.loaded * 100 / e.total))
      }
    }
  }).then(res => res.data)
}

// ============== 统计分析 ==============
export const getStatisticsOverview = () => {
  return request.get('/statistics/overview')
}

export const getDailyStats = (days = 7) => {
  return request.get('/statistics/daily', { params: { days } })
}

export const getTypeDistribution = (period = 'all') => {
  return request.get('/statistics/type-distribution', { params: { period } })
}

export const getHourlyDistribution = () => {
  return request.get('/statistics/hourly')
}

// ============== 设备管理 ==============
export const getDeviceList = (params) => {
  return request.get('/devices/list', { params })
}

export const getDeviceDetail = (deviceId) => {
  return request.get(`/devices/${deviceId}`)
}

export const registerDevice = (data) => {
  return request.post('/devices/register', data)
}

export const updateDevice = (deviceId, data) => {
  return request.put(`/devices/${deviceId}`, data)
}

export const deleteDevice = (deviceId) => {
  return request.delete(`/devices/${deviceId}`)
}

export const deviceHeartbeat = (data) => {
  return request.post('/devices/heartbeat', data)
}

export const getDeviceViolations = (deviceId, limit = 50) => {
  return request.get(`/devices/${deviceId}/violations`, { params: { limit } })
}

// ============== 申诉管理 ==============
export const submitAppeal = (data) => {
  return request.post('/appeals/submit', data)
}

export const getAppealList = (params) => {
  return request.get('/appeals/list', { params })
}

export const getAppealDetail = (violationId) => {
  return request.get(`/appeals/${violationId}`)
}

export const processAppeal = (violationId, data) => {
  return request.put(`/appeals/${violationId}/process`, data)
}

export const getAppealStats = () => {
  return request.get('/appeals/statistics/summary')
}

// ============== 用户与权限 ==============
// 2026-11-26：系统设置页原先用前端硬编码数组假装用户管理，
// 这里接上后端已有的 /api/auth/users 增删改查，刷新后仍以数据库为准。
export const getUsers = () => {
  return request.get('/auth/users')
}

export const createUser = (data) => {
  return request.post('/auth/register', data)
}

export const updateUser = (userId, data) => {
  return request.put(`/auth/users/${userId}`, data)
}

export const removeUser = (userId) => {
  return request.delete(`/auth/users/${userId}`)
}

// ============== 系统管理 ==============
export const getQuota = () => {
  return request.get('/system/quota')
}

export const setKey = (provider, data) => {
  return request.put(`/system/quota/${provider}`, data)
}

export const heartbeat = (provider) => {
  return request.post(`/system/quota/${provider}/heartbeat`)
}

// ============== 模型管理 ==============
export const getModels = () => {
  return request.get('/system/models')
}

export const switchModel = (modelKey) => {
  return request.post('/system/models/switch', { model_key: modelKey })
}

export const unloadModel = (modelKey) => {
  return request.delete(`/system/models/${modelKey}`)
}

export const initModels = () => {
  return request.post('/system/models/init')
}

export const getPerformance = () => {
  return request.get('/system/performance')
}

export const resetPerformance = () => {
  return request.post('/system/performance/reset')
}

// ============== 实时检测 ==============
// 使用直连后端的 realtimeRequest，避免 Vite 代理阻塞问题
export const getRealtimeCameraList = () => {
  return realtimeRequest.get('/realtime/camera/list')
}

export const startRealtimeDetection = (cameraIndex) => {
  return realtimeRequest.post('/realtime/start', { camera_index: cameraIndex })
}

export const stopRealtimeDetection = () => {
  return realtimeRequest.post('/realtime/stop')
}

export const getRealtimeStatus = () => {
  return realtimeRequest.get('/realtime/status')
}

export const setRealtimeSource = (source) => realtimeRequest.post('/realtime/source', source)

// CARLA 连接状态与显式连接操作；连接由后端 session coordinator 持有。
export const getCarlaStatus = () => realtimeRequest.get('/realtime/carla/status')
export const connectCarla = () => realtimeRequest.post('/realtime/carla/connect')

// 车辆左右分流列表（2026-11-26 Task-01 新增）
// LiveMonitor 以 800ms 高频轮询它；与 /status 同走直连，避免挤 Vite 代理通道。
export const getRealtimeVehicles = () => {
  return realtimeRequest.get('/realtime/vehicles')
}

export const getRealtimeTrafficState = () => realtimeRequest.get('/realtime/traffic/state')

export const forceCloudConsult = () => {
  return realtimeRequest.post('/realtime/consult')
}

// 单帧快照接口（用于前端轮询渲染，兼容所有浏览器）
// Chrome/Edge 对 multipart/x-mixed-replace MJPEG 流支持不完整，
// 改用 snapshot 轮询（每 100ms 请求一帧 base64 JPEG）确保画面正常显示
export const getRealtimeSnapshot = () => {
  return realtimeRequest.get('/realtime/snapshot')
}

export const detectFrame = (frameBase64) => {
  return realtimeRequest.post('/realtime/detect-frame', { frame: frameBase64 })
}

// ============== M07: 规则引擎插件管理 ==============
// 获取所有已加载插件及启用状态
export const getPlugins = () => {
  return realtimeRequest.get('/realtime/plugins')
}

// 启用/禁用单个插件
export const switchPlugin = (scenarioName, enabled) => {
  return realtimeRequest.post('/realtime/plugins/switch', { scenario_name: scenarioName, enabled })
}

// 按预设场景模式批量切换（traffic / urban_management / public_security / all）
export const setSceneMode = (sceneMode) => {
  return realtimeRequest.post('/realtime/plugins/scene-mode', { scene_mode: sceneMode })
}

// 获取可用场景模式列表（供下拉框使用）
export const getSceneModes = () => {
  return realtimeRequest.get('/realtime/plugins/scene-modes')
}

// ============== M09/M10: 软件虚拟追踪 ==============
export const startTracking = (trackId) => {
  return realtimeRequest.post(`/realtime/tracking/start?track_id=${trackId}`)
}

export const stopTracking = () => {
  return realtimeRequest.post('/realtime/tracking/stop')
}

export const getTrackingStatus = () => {
  return realtimeRequest.get('/realtime/tracking/status')
}

// ============== M08: 交通事件中心 ==============
// 事件列表（分页+状态筛选）
export const getEventList = (params) => {
  return realtimeRequest.get('/realtime/events', { params })
}

// 当前活跃事件列表（state 不是 confirmed/rejected）
export const getActiveEvents = () => {
  return realtimeRequest.get('/realtime/events/active')
}

// 事件详情（含完整证据链）
export const getEventDetail = (eventId) => {
  return realtimeRequest.get(`/realtime/events/${encodeURIComponent(eventId)}`)
}

// 事件关键帧列表
export const getEventFrames = (eventId) => {
  return realtimeRequest.get(`/realtime/events/${encodeURIComponent(eventId)}/frames`)
}

// 事件逐帧回放数据（TASK-COORD-007）
// 新事件：success=true + data（本地 YOLO/Tracking 的逐帧 bbox/track_id）
// 历史事件：success=false + code=no_frame_replay_data（前端诚实降级为事件级标注）
export const getEventReplay = (eventId) => {
  return realtimeRequest.get(`/realtime/events/${encodeURIComponent(eventId)}/replay`)
}

// 人工复核事件（confirmed=true 确认违法 / false 排除事件）
export const reviewEvent = (eventId, data) => {
  return realtimeRequest.post(
    `/realtime/events/${encodeURIComponent(eventId)}/review`,
    data
  )
}

// 事件视频可播放 URL（直连后端，<video> 标签 src 直接使用）
export const getEventVideoUrl = (eventId) => {
  return `${BACKEND_DIRECT_URL}/api/realtime/events/${encodeURIComponent(eventId)}/video`
}

// 事件关键帧图片 URL（关键帧路径在服务端 event-videos 静态目录下时可直接拼接）
export const getEventFrameUrl = (framePath) => {
  if (!framePath) return ''
  const normalized = String(framePath).replace(/\\/g, '/')
  // 已经是完整 URL，直接返回
  if (/^https?:\/\//i.test(normalized)) return normalized
  // 绝对路径或带前导斜杠 → 拼到后端根
  const clean = normalized.replace(/^\/+/, '')
  return `${BACKEND_DIRECT_URL}/${clean}`
}

export default request
