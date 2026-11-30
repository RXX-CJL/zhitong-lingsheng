<!--
  真实路口孪生 · SinD · 2026-11-21

  ★ 和 Twin2D 的区别
    Twin2D 是“事件 sidecar → 单目反投影 → 地面轨迹”，用来复核判罚。
    本页是“SinD 数据集真值轨迹 + 信号时序 + 地面地图 → 俯瞰回放”，
    用来演示真实路口的交通状态和配时建议。
    两者共用同一套管理端，但数据源不同，不要混为一谈。

  ★ 必须一直显示的边界
    1. 轨迹是 SinD 数据集真值，不是本系统 YOLO 检测结果。
    2. 信号灯按同步变化自动聚类，不猜测南北/东西。
    3. 建议是离线规则分析，不控制真实信号机。
-->
<template>
  <div class="sind-page">
    <div class="sind-toolbar">
      <div class="tb-title">
        <el-icon size="18"><Position /></el-icon>
        <span>真实路口孪生</span>
        <el-tag size="small" type="success" effect="plain">SinD 轨迹真值</el-tag>
        <el-tag size="small" type="warning" effect="plain">非商业数据</el-tag>
      </div>

      <div class="tb-controls">
        <el-select v-model="recordingKey" size="small" style="width: 250px"
                   :loading="loadingRecordings" @change="onRecordingChange"
                   placeholder="选择 SinD 记录">
          <el-option v-for="r in recordings" :key="r.key"
                     :label="`${r.city} · ${r.name}`" :value="r.key">
            <span style="float:left">{{ r.city }} · {{ r.name }}</span>
            <span style="float:right;color:#8492a6;font-size:12px">
              {{ fmtDuration(r.duration_s) }}
            </span>
          </el-option>
        </el-select>

        <el-button-group>
          <el-button size="small" :disabled="startS <= 0" @click="prevWindow">上一窗</el-button>
          <el-button size="small" :disabled="!canNext" @click="nextWindow">下一窗</el-button>
        </el-button-group>

        <el-select v-model="windowDuration" size="small" style="width: 96px" @change="reload">
          <el-option :value="30" label="30 秒" />
          <el-option :value="60" label="60 秒" />
          <el-option :value="120" label="120 秒" />
        </el-select>

        <el-select v-model="playFps" size="small" style="width: 86px" @change="reload">
          <el-option :value="2" label="2 fps" />
          <el-option :value="5" label="5 fps" />
          <el-option :value="10" label="10 fps" />
        </el-select>

        <el-button size="small" :disabled="!frames.length" @click="togglePlay">
          {{ playing ? '暂停' : '播放' }}
        </el-button>
        <el-slider v-model="frameIndex" :min="0" :max="Math.max(0, frames.length - 1)"
                   :disabled="!frames.length" style="width: 200px" />
        <span class="tb-frame">{{ frameLabel }}</span>
      </div>
    </div>

    <div class="sind-body">
      <div class="sind-canvas-wrap">
        <canvas ref="canvasRef" class="sind-canvas"></canvas>
        <div v-if="loading" class="canvas-hint">
          <el-icon class="is-loading" size="26"><Loading /></el-icon>
          <p>正在加载真实轨迹…</p>
        </div>
        <div v-else-if="!frames.length" class="canvas-hint">
          <el-empty description="选择一个 SinD 记录与时间窗" :image-size="90" />
        </div>
      </div>

      <div class="sind-side">
        <el-alert v-if="error" :title="error" type="error" show-icon
                  :closable="false" style="margin-bottom:10px" />

        <el-card shadow="never" class="side-card">
          <template #header><span class="card-h">数据来源</span></template>
          <div v-if="recordingInfo" class="kv">
            <div class="kv-row"><span>城市</span><b>{{ recordingInfo.city }}</b></div>
            <div class="kv-row"><span>记录</span><b>{{ recordingInfo.name }}</b></div>
            <div class="kv-row"><span>时长</span><b>{{ fmtDuration(recordingInfo.duration_s) }}</b></div>
            <div class="kv-row"><span>全程车辆</span><b>{{ recordingInfo.vehicle_count ?? '—' }}</b></div>
            <div class="kv-row"><span>窗口</span><b>{{ winInfo.start_s }}–{{ winInfo.end_s }} s</b></div>
            <div class="kv-row"><span>原始帧率</span><b>10 Hz</b></div>
            <el-divider style="margin:8px 0" />
            <div class="kv-note">
              轨迹来自 SinD 数据集（无人机俯拍标注真值），不是本系统 YOLO 检测结果。
            </div>
            <div class="kv-note warn-note">{{ licenseNote }}</div>
          </div>
          <div v-else class="kv-note">尚未加载记录。</div>
        </el-card>

        <el-card shadow="never" class="side-card">
          <template #header><span class="card-h">信号灯（当前帧）</span></template>
          <div v-if="currentSignals.length" class="signals">
            <div v-for="s in currentSignals" :key="s.id" class="signal-row">
              <span class="signal-dot" :style="{ background: signalColor(s.state) }"></span>
              <b>相位 {{ s.id }}</b>
              <el-tag size="small" :type="signalTag(s.state)" effect="dark">
                {{ signalLabel(s.state) }}
              </el-tag>
              <span class="signal-lights">灯 {{ (s.lights || []).join(', ') }}</span>
            </div>
            <div class="kv-note" style="margin-top:8px">
              相位组按“同步变化”自动聚类，未映射到具体进口；不猜测南北/东西。
            </div>
          </div>
          <div v-else class="kv-note">当前窗口没有信号灯数据。</div>
        </el-card>

        <el-card shadow="never" class="side-card">
          <template #header><span class="card-h">交通状态（本窗口）</span></template>
          <div class="kv">
            <div class="kv-row"><span>窗口车辆</span><b>{{ stats.vehicle_count ?? 0 }}</b></div>
            <div v-for="r in regionRows" :key="r.key" class="region-row">
              <span class="region-name">{{ r.label }}</span>
              <div class="region-metrics">
                <el-tag size="small" type="danger" effect="plain">排队 {{ r.queue }}</el-tag>
                <el-tag size="small" type="info" effect="plain">均速 {{ r.speed }}</el-tag>
                <el-tag size="small" type="success" effect="plain">流量 {{ r.flow }}</el-tag>
              </div>
            </div>
            <div class="kv-note" style="margin-top:8px">
              区域按 SinD 地面坐标轴划分（+x / -x / +y / -y），不是人工确认的罗盘方向。
            </div>
          </div>
        </el-card>

        <el-card shadow="never" class="side-card">
          <template #header><span class="card-h">建议（离线规则，不控制信号机）</span></template>
          <div v-if="suggestions.length" class="suggestions">
            <el-alert v-for="(s, i) in suggestions" :key="i" :title="s.text"
                      :type="s.level === 'warning' ? 'warning' : 'info'"
                      :closable="false" show-icon style="margin-bottom:8px">
              <template #default><span class="basis">{{ s.basis }}</span></template>
            </el-alert>
          </div>
          <div v-else class="kv-note">暂无建议。</div>
        </el-card>

        <el-card shadow="never" class="side-card">
          <template #header><span class="card-h">边界</span></template>
          <ul class="limits">
            <li v-for="(t, i) in limitations" :key="i">{{ t }}</li>
          </ul>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, watch, nextTick } from 'vue'
import axios from 'axios'
import { Position, Loading } from '@element-plus/icons-vue'

const API = '/api/twin/sind'

const recordings = ref([])
const recordingKey = ref('')
const recordingInfo = ref(null)
const winInfo = ref({ start_s: 0, end_s: 0, fps: 5, frame_count: 0 })
const windowDuration = ref(60)
const playFps = ref(5)
const startS = ref(0)
const frames = ref([])
const bounds = ref({ min_x: -50, max_x: 50, min_y: -50, max_y: 50 })
const mapData = ref({ drivable_area: [], road_divider: [], pedestrian_area: [] })
const stats = ref({})
const suggestions = ref([])
const limitations = ref([])
const licenseNote = ref('')
const loading = ref(false)
const loadingRecordings = ref(false)
const error = ref('')
const frameIndex = ref(0)
const playing = ref(false)
let timer = null
let ro = null
const canvasRef = ref(null)

const REGIONS = [
  { key: '+x', label: '东侧（+x）' },
  { key: '-x', label: '西侧（-x）' },
  { key: '+y', label: '北侧（+y）' },
  { key: '-y', label: '南侧（-y）' },
]

const currentFrame = computed(() => frames.value[frameIndex.value] || null)
const currentSignals = computed(() => currentFrame.value?.signals || [])
const frameLabel = computed(() => {
  if (!currentFrame.value) return '—'
  return `${currentFrame.value.t.toFixed(1)}s / ${Number(winInfo.value.end_s || 0).toFixed(0)}s`
})
const canNext = computed(() => {
  const d = Number(recordingInfo.value?.duration_s || 0)
  return d > 0 && startS.value + windowDuration.value < d
})
const regionRows = computed(() => REGIONS.map((r) => ({
  ...r,
  queue: stats.value.queue_by_region?.[r.key] ?? 0,
  speed: Number(stats.value.avg_speed_by_region?.[r.key] ?? 0).toFixed(1),
  flow: stats.value.flow_by_region?.[r.key] ?? 0,
})))

function fmtDuration(s) {
  const n = Number(s || 0)
  if (!n) return '—'
  const m = Math.floor(n / 60)
  const ss = Math.round(n % 60)
  return m > 0 ? `${m} 分 ${ss} 秒` : `${ss} 秒`
}
function signalLabel(state) {
  return { red: '红灯', green: '绿灯', yellow: '黄灯' }[state] || '未知'
}
function signalTag(state) {
  return { red: 'danger', green: 'success', yellow: 'warning' }[state] || 'info'
}
function signalColor(state) {
  return { red: '#f56c6c', green: '#67c23a', yellow: '#e6a23c' }[state] || '#909399'
}

async function loadRecordings() {
  loadingRecordings.value = true
  error.value = ''
  try {
    const { data } = await axios.get(`${API}/recordings`)
    recordings.value = data.recordings || []
    licenseNote.value = data.license_note || ''
    if (recordings.value.length) {
      const preferred = recordings.value.find((r) => r.key === 'tj_8_2_1')
        || recordings.value[0]
      recordingKey.value = preferred.key
      await loadWindow()
    }
  } catch (e) {
    const d = e?.response?.data?.detail
    error.value = typeof d === 'string' ? d : `SinD 记录加载失败：${e.message}`
  } finally {
    loadingRecordings.value = false
  }
}

async function loadWindow() {
  if (!recordingKey.value) return
  loading.value = true
  error.value = ''
  stopPlay()
  try {
    const { data } = await axios.get(`${API}/tracks`, {
      params: {
        recording: recordingKey.value,
        start_s: startS.value,
        duration_s: windowDuration.value,
        fps: playFps.value,
      },
    })
    recordings.value = recordings.value.map((r) =>
      r.key === data.recording.key ? { ...r, ...data.recording } : r)
    recordingInfo.value = data.recording
    winInfo.value = data.window || {}
    frames.value = data.frames || []
    bounds.value = data.bounds || bounds.value
    mapData.value = data.map || { drivable_area: [], road_divider: [], pedestrian_area: [] }
    stats.value = data.stats || {}
    suggestions.value = data.suggestions || []
    limitations.value = data.limitations || []
    frameIndex.value = 0
    await nextTick()
    draw()
  } catch (e) {
    const d = e?.response?.data?.detail
    error.value = typeof d === 'string' ? d : `轨迹加载失败：${e.message}`
    frames.value = []
    draw()
  } finally {
    loading.value = false
  }
}

function onRecordingChange() {
  startS.value = 0
  recordingInfo.value = null
  frames.value = []
  loadWindow()
}
function reload() {
  loadWindow()
}
function prevWindow() {
  startS.value = Math.max(0, startS.value - windowDuration.value)
  loadWindow()
}
function nextWindow() {
  startS.value += windowDuration.value
  loadWindow()
}

function togglePlay() {
  if (playing.value) stopPlay()
  else startPlay()
}
function startPlay() {
  if (!frames.value.length) return
  playing.value = true
  timer = setInterval(() => {
    if (frameIndex.value >= frames.value.length - 1) frameIndex.value = 0
    else frameIndex.value += 1
  }, 1000 / Math.max(1, playFps.value))
}
function stopPlay() {
  playing.value = false
  if (timer) {
    clearInterval(timer)
    timer = null
  }
}

// ── 绘制 ────────────────────────────────────────────────────────────
function draw() {
  const cv = canvasRef.value
  if (!cv) return
  const wrap = cv.parentElement
  const dpr = window.devicePixelRatio || 1
  const W = wrap.clientWidth
  const H = wrap.clientHeight
  cv.width = W * dpr
  cv.height = H * dpr
  cv.style.width = W + 'px'
  cv.style.height = H + 'px'
  const ctx = cv.getContext('2d')
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  ctx.fillStyle = '#0b1220'
  ctx.fillRect(0, 0, W, H)

  const pad = 46
  const b = bounds.value
  const worldW = Math.max(1, b.max_x - b.min_x)
  const worldH = Math.max(1, b.max_y - b.min_y)
  const s = Math.min((W - pad * 2) / worldW, (H - pad * 2) / worldH)
  const cx = (b.min_x + b.max_x) / 2
  const cy = (b.min_y + b.max_y) / 2
  const tx = (x, y) => [W / 2 + (x - cx) * s, H / 2 - (y - cy) * s]

  // 10m 网格
  const x0 = Math.ceil(b.min_x / 10) * 10
  const x1 = Math.floor(b.max_x / 10) * 10
  const y0 = Math.ceil(b.min_y / 10) * 10
  const y1 = Math.floor(b.max_y / 10) * 10
  ctx.lineWidth = 1
  for (let x = x0; x <= x1; x += 10) {
    const [px] = tx(x, 0)
    ctx.strokeStyle = x % 50 === 0 ? 'rgba(120,140,170,0.18)' : 'rgba(120,140,170,0.08)'
    ctx.beginPath(); ctx.moveTo(px, pad * 0.5); ctx.lineTo(px, H - pad * 0.5); ctx.stroke()
  }
  for (let y = y0; y <= y1; y += 10) {
    const [, py] = tx(0, y)
    ctx.strokeStyle = y % 50 === 0 ? 'rgba(120,140,170,0.18)' : 'rgba(120,140,170,0.08)'
    ctx.beginPath(); ctx.moveTo(pad * 0.5, py); ctx.lineTo(W - pad * 0.5, py); ctx.stroke()
  }

  // 路口地面几何
  const drawPoly = (poly, fill, stroke, width = 1.5) => {
    if (!poly || poly.length < 2) return
    ctx.beginPath()
    poly.forEach(([x, y], i) => {
      const [px, py] = tx(x, y)
      if (i === 0) ctx.moveTo(px, py)
      else ctx.lineTo(px, py)
    })
    const closed = Math.hypot(poly[0][0] - poly[poly.length - 1][0],
                              poly[0][1] - poly[poly.length - 1][1]) < 2
    if (closed && fill) {
      ctx.closePath()
      ctx.fillStyle = fill
      ctx.fill()
    }
    ctx.strokeStyle = stroke
    ctx.lineWidth = width
    ctx.stroke()
  }
  for (const poly of (mapData.value.drivable_area || [])) {
    drawPoly(poly, 'rgba(70,110,160,0.16)', 'rgba(120,165,220,0.48)', 3.2)
  }
  for (const poly of (mapData.value.pedestrian_area || [])) {
    drawPoly(poly, 'rgba(230,220,140,0.10)', 'rgba(235,225,150,0.45)', 1.4)
  }
  ctx.setLineDash([5, 4])
  for (const poly of (mapData.value.road_divider || [])) {
    drawPoly(poly, null, 'rgba(230,210,140,0.38)', 1.2)
  }
  ctx.setLineDash([])

  // 路口中心
  const [ox, oy] = tx(0, 0)
  ctx.beginPath()
  ctx.arc(ox, oy, 4, 0, Math.PI * 2)
  ctx.fillStyle = 'rgba(230,240,255,0.85)'
  ctx.fill()
  ctx.fillStyle = 'rgba(170,190,215,0.8)'
  ctx.font = '11px ui-monospace, monospace'
  ctx.fillText('路口中心', ox + 7, oy + 14)

  // 车辆
  const vehicles = currentFrame.value?.vehicles || []
  for (const v of vehicles) {
    const [px, py] = tx(v.x, v.y)
    const color = v.speed < 0.5 ? '#f56c6c' : v.speed < 3 ? '#e6a23c' : '#5ad1ff'
    const len = Math.max(5, (v.length || 4.5) * s)
    const wid = Math.max(3, (v.width || 1.8) * s)
    ctx.save()
    ctx.translate(px, py)
    ctx.rotate(-(v.yaw || 0))
    ctx.fillStyle = color
    ctx.strokeStyle = 'rgba(255,255,255,0.75)'
    ctx.lineWidth = 1
    ctx.beginPath()
    ctx.rect(-len / 2, -wid / 2, len, wid)
    ctx.fill()
    ctx.stroke()
    // 车头方向短线
    ctx.beginPath()
    ctx.moveTo(len / 2, 0)
    ctx.lineTo(len / 2 + Math.max(3, len * 0.18), 0)
    ctx.strokeStyle = 'rgba(255,255,255,0.55)'
    ctx.stroke()
    ctx.restore()
  }

  // 信号灯图例（不知道灯在画面上的真实位置，只做状态图例，不伪造位置）
  const sigs = currentSignals.value
  ctx.font = '12px system-ui, sans-serif'
  let ly = pad * 0.5 + 12
  ctx.fillStyle = 'rgba(150,170,195,0.9)'
  ctx.fillText('信号相位', pad * 0.5 + 2, ly)
  ly += 20
  for (const sig of sigs) {
    ctx.beginPath()
    ctx.arc(pad * 0.5 + 8, ly - 4, 5, 0, Math.PI * 2)
    ctx.fillStyle = signalColor(sig.state)
    ctx.fill()
    ctx.fillStyle = 'rgba(220,232,245,0.9)'
    ctx.fillText(`相位 ${sig.id} · ${signalLabel(sig.state)}`, pad * 0.5 + 20, ly)
    ly += 20
  }

  // 比例尺
  const scaleM = 20
  const scalePx = scaleM * s
  ctx.strokeStyle = 'rgba(200,215,235,0.7)'
  ctx.lineWidth = 2
  ctx.beginPath()
  ctx.moveTo(W - pad - scalePx, H - pad * 0.6)
  ctx.lineTo(W - pad, H - pad * 0.6)
  ctx.stroke()
  ctx.fillStyle = 'rgba(200,215,235,0.8)'
  ctx.font = '11px ui-monospace, monospace'
  ctx.fillText(`${scaleM}m`, W - pad - scalePx / 2 - 8, H - pad * 0.6 - 6)

  // 右下角数据边界
  ctx.fillStyle = 'rgba(150,165,185,0.7)'
  ctx.font = '11px system-ui, sans-serif'
  ctx.fillText('SinD 轨迹真值 · 非 YOLO 检测 · 建议不控制信号机', pad * 0.5, H - pad * 0.35)
}

watch([frameIndex, frames], () => draw())

onMounted(async () => {
  await loadRecordings()
  await nextTick()
  draw()
  if (canvasRef.value && window.ResizeObserver) {
    ro = new ResizeObserver(() => draw())
    ro.observe(canvasRef.value.parentElement)
  }
})

onBeforeUnmount(() => {
  stopPlay()
  if (ro) ro.disconnect()
})
</script>

<style scoped>
.sind-page {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 96px);
  gap: 10px;
}
.sind-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 10px 14px;
  background: linear-gradient(90deg, rgba(18, 28, 46, 0.96), rgba(12, 20, 34, 0.96));
  border: 1px solid rgba(90, 130, 180, 0.22);
  border-radius: 12px;
}
.tb-title {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #e6eefc;
  font-weight: 600;
  white-space: nowrap;
}
.tb-controls {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.tb-frame {
  color: #93a6c0;
  font-size: 12px;
  font-family: ui-monospace, monospace;
  min-width: 92px;
}
.sind-body {
  flex: 1;
  display: flex;
  gap: 12px;
  min-height: 0;
}
.sind-canvas-wrap {
  flex: 1;
  position: relative;
  background: #0b1220;
  border: 1px solid rgba(90, 130, 180, 0.2);
  border-radius: 12px;
  overflow: hidden;
  min-width: 0;
}
.sind-canvas {
  width: 100%;
  height: 100%;
  display: block;
}
.canvas-hint {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #8ea1bb;
  gap: 8px;
  pointer-events: none;
}
.sind-side {
  width: 380px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding-right: 2px;
}
.side-card {
  background: rgba(15, 24, 40, 0.92);
  border: 1px solid rgba(90, 130, 180, 0.2);
  border-radius: 10px;
  color: #dbe6f5;
}
.card-h {
  color: #e6eefc;
  font-weight: 600;
  font-size: 13px;
}
.kv {
  display: flex;
  flex-direction: column;
  gap: 7px;
  font-size: 13px;
}
.kv-row {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  color: #a9b9cf;
}
.kv-row b {
  color: #eef5ff;
  font-weight: 600;
}
.kv-note {
  color: #8ea1bb;
  font-size: 12px;
  line-height: 1.6;
}
.warn-note {
  color: #d9a441;
  margin-top: 6px;
}
.signals {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.signal-row {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #c9d7ea;
}
.signal-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  box-shadow: 0 0 8px currentColor;
}
.signal-lights {
  margin-left: auto;
  color: #7f93ad;
  font-size: 12px;
}
.region-row {
  display: flex;
  flex-direction: column;
  gap: 5px;
  padding: 6px 0;
  border-top: 1px dashed rgba(90, 130, 180, 0.18);
}
.region-name {
  color: #c9d7ea;
  font-size: 13px;
}
.region-metrics {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}
.basis {
  color: #8ea1bb;
  font-size: 11px;
  font-family: ui-monospace, monospace;
}
.limits {
  margin: 0;
  padding-left: 18px;
  color: #8ea1bb;
  font-size: 12px;
  line-height: 1.7;
}
</style>
