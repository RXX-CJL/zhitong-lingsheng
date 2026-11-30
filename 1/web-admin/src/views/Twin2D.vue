<!--
  零硬件俯视数字孪生 · Twin2D · 2026-11-08 由 DSH 新建

  ★ 这页要解决什么
    现有单目摄像头的检测框 → 反投影成地面米制坐标 → 画成 2D 俯视图。
    判罚不再只看一张截图，而是能在**地面坐标系**上复核车辆真实走过的轨迹。

  ★ 为什么是 Canvas 而不是 THREE
    verdict §3.3 定的是「轻量 2D」：路口几何用标定点反投影得到，车辆画成方块。
    不用 NeRF/3DGS（77~282 秒/场景，要扫一圈，与「复用现有摄像头」冲突）。
    所以这里一行 THREE 都没有——**别看到「孪生」就以为是 3D 页面**。

  ★ 三条视觉判据（用户直接看这个）
    1. 车辆位置随帧真实移动（不是原地跳）
    2. 有 10m / 15m 距离圈，超出圈的车辆视觉上淡化
    3. 页面显示 valid_radius_m，不让人误以为整幅画面都准

  ★ 坐标系约定（画的时候必须一致，否则镜像/旋转错）
    后端返回 (x, y) = (沿相机朝向的距离, 相机右向的距离)，单位米。
    俯视图：把 x 画成「向上」（车远离相机 = 画布上方），y 画成「向右」。
    这是一个**从相机往下看**的视角，和司机视角左右一致。
-->
<template>
  <div class="twin-page">
    <div class="twin-toolbar">
      <div class="tb-title">
        <el-icon size="18"><Position /></el-icon>
        <span>俯视数字孪生</span>
        <el-tag size="small" type="info" effect="plain">零硬件 · 单目反投影</el-tag>
        <!-- ★ T3：判罚定位条。从事件详情页跳进来时，这里直接显示「这是哪一次判罚」，
             截图本身就是复核凭据（验收要求 event_id 在页面标题上能看见）。 -->
        <template v-if="violation">
          <el-divider direction="vertical" />
          <el-tag size="small" :type="typeTagColor(violation.violation_type)" effect="dark">
            {{ typeLabel(violation.violation_type) }}
          </el-tag>
          <span class="tb-event-id" :title="violation.event_id">{{ violation.event_id }}</span>
          <span class="tb-event-time">{{ fmtTime(violation.trigger_time) }}</span>
          <el-tag v-if="violation.track_id != null" size="small" effect="plain">
            车辆 #{{ violation.track_id }}
          </el-tag>
        </template>
      </div>

      <div class="tb-controls">
        <!-- ★ T3：判罚筛选（先选判罚类型/时间，再看轨迹）。
             取值来自 /events?from_db=true，主表是 traffic_events 而不是 6034 个 sidecar。 -->
        <el-select v-model="violationType" placeholder="判罚类型" size="small" clearable
                   style="width: 130px" @change="onFilterChange">
          <el-option v-for="t in VIOLATION_TYPES" :key="t.value" :label="t.label" :value="t.value" />
        </el-select>

        <el-date-picker v-model="dateRange" type="daterange" size="small"
                        value-format="YYYY-MM-DD" start-placeholder="起" end-placeholder="止"
                        style="width: 210px" @change="onFilterChange" />

        <el-select v-model="sceneKey" placeholder="选择场景" size="small"
                   style="width: 210px" @change="onSceneChange" :loading="loadingScenes">
          <el-option v-for="s in usableScenes" :key="s.key" :label="s.key" :value="s.key">
            <span style="float:left">{{ s.key }}</span>
            <span style="float:right;font-size:12px" :style="{ color: effColor(s) }">
              {{ effLabel(s) }}
            </span>
          </el-option>
        </el-select>

        <el-select v-model="eventId" placeholder="选择事件" size="small"
                   style="width: 300px" @change="loadTracks" :loading="loadingEvents"
                   filterable :disabled="!sceneKey && !fromDb">
          <el-option v-for="e in events" :key="e.event_id" :label="e.event_id" :value="e.event_id">
            <span style="float:left">{{ e.event_id }}</span>
            <span style="float:right;color:#8492a6;font-size:12px">
              {{ e.violation_type ? typeLabel(e.violation_type) : e.date }}
            </span>
          </el-option>
        </el-select>

        <el-button size="small" :disabled="!framesReady" @click="togglePlay">
          {{ playing ? '暂停' : '播放' }}
        </el-button>
        <el-input-number v-model="frameIndex" :min="0" :max="maxFrame" size="small"
                         :disabled="!framesReady" style="width: 120px"
                         controls-position="right" />
        <span class="tb-frame-total" v-if="framesReady">/ {{ maxFrame }}</span>
      </div>
    </div>

    <div class="twin-body">
      <div class="twin-canvas-wrap">
        <canvas ref="canvasRef" class="twin-canvas"></canvas>

        <div v-if="!framesReady && !loadingTracks" class="canvas-hint">
          <el-empty description="选择一个场景与事件，即可回放地面坐标轨迹" :image-size="90" />
        </div>
        <div v-if="loadingTracks" class="canvas-hint">
          <el-icon class="is-loading" size="26"><Loading /></el-icon>
          <p>正在反投影…</p>
        </div>
      </div>

      <div class="twin-side">
        <el-alert v-if="errorMsg" :title="errorMsg" type="error" show-icon :closable="false"
                  style="margin-bottom:10px" />

        <el-card shadow="never" class="side-card">
          <template #header><span class="card-h">标定与精度边界</span></template>
          <div v-if="calib" class="kv">
            <div class="kv-row"><span>场景</span><b>{{ sceneKeyUsed }}</b></div>
            <div class="kv-row"><span>相机高度</span><b>{{ calib.h }} m</b></div>
            <div class="kv-row"><span>俯仰角</span><b>{{ calib.pitch }}°</b></div>
            <div class="kv-row"><span>水平视场</span><b>{{ calib.fov }}°</b></div>
            <div class="kv-row"><span>朝向</span><b>{{ calib.yaw }}°</b></div>
            <div class="kv-row"><span>分辨率</span><b>{{ calib.w }}×{{ calib.h_px }}</b></div>
            <el-divider style="margin:8px 0" />
            <div class="kv-row">
              <span>有效半径</span>
              <b class="warn">{{ validRadius }} m</b>
            </div>
            <div class="kv-note">
              超出此半径仍显示位置，但精度随距离快速衰减（15m 处约 5cm/像素，23m 处约 12cm/像素）。
              淡化的车辆＝不可用于判罚复核。
            </div>
            <el-alert v-if="allOutOfRange" type="warning" :closable="false" show-icon
                      style="margin-top:8px">
              <template #title>
                本事件所有车辆都在 {{ validRadius }}m 之外
              </template>
              轨迹位置是真的（随帧移动），但精度不足以复核判罚。请换一个能看到近处车辆的场景/事件。
            </el-alert>
          </div>
          <div v-else class="kv-note">尚无标定数据</div>
        </el-card>

        <el-card shadow="never" class="side-card">
          <template #header><span class="card-h">本帧车辆</span></template>
          <el-table :data="currentVehicles" size="small" :show-header="true" empty-text="本帧无车辆">
            <el-table-column prop="track_id" label="ID" width="54" />
            <el-table-column label="位置(m)" width="118">
              <template #default="{ row }">
                {{ row.x.toFixed(1) }}, {{ row.y.toFixed(1) }}
              </template>
            </el-table-column>
            <el-table-column label="状态" width="76">
              <template #default="{ row }">
                <el-tag v-if="row.out_of_range" size="small" type="info">超范围</el-tag>
                <el-tag v-else size="small" type="success">有效</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>

        <el-card shadow="never" class="side-card">
          <template #header><span class="card-h">反投影质量</span></template>
          <div class="kv">
            <div class="kv-row"><span>帧数</span><b>{{ quality.frames_seen }}</b></div>
            <div class="kv-row"><span>车辆观测</span><b>{{ quality.vehicle_observations }}</b></div>
            <div class="kv-row">
              <span>反投影失败</span>
              <b :class="{ bad: quality.dropped > 0 }">{{ quality.dropped }}</b>
            </div>
            <div class="kv-row"><span>轨迹数</span><b>{{ tracks.length }}</b></div>
          </div>
          <div class="kv-note" v-if="quality.dropped > 0">
            失败帧通常是射线朝上或落在画面外——不是 bug，是几何边界。
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, watch, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Position, Loading } from '@element-plus/icons-vue'
import axios from 'axios'

const API = '/api/twin'

const route = useRoute()
const router = useRouter()

// ── T3：判罚类型映射（与 EventCenter 的 event_type 取值一致）──────────────
const VIOLATION_TYPES = [
  { value: 'red_light', label: '闯红灯' },
  { value: 'running_yellow', label: '闯黄灯' },
  { value: 'wrong_way', label: '逆行' },
  { value: 'illegal_parking', label: '违停' },
  { value: 'lane_departure', label: '压线行驶' },
  { value: 'speeding', label: '超速' },
]
const TYPE_LABEL = Object.fromEntries(VIOLATION_TYPES.map((t) => [t.value, t.label]))
// 兜底：库里有 illegal_park / no_helmet 这类历史拼写
const TYPE_ALIAS = { illegal_park: '违停', no_helmet: '未戴头盔' }
const TYPE_TAG = {
  red_light: 'danger', running_yellow: 'warning', wrong_way: 'danger',
  illegal_parking: 'warning', lane_departure: 'primary', speeding: 'success',
}
function typeLabel(t) {
  if (!t) return ''
  return TYPE_LABEL[t] || TYPE_ALIAS[t] || t
}
function typeTagColor(t) {
  return TYPE_TAG[t] || 'info'
}
function fmtTime(t) {
  if (!t) return ''
  return String(t).slice(0, 19)
}

const canvasRef = ref(null)
const scenes = ref([])
const events = ref([])
const sceneKey = ref('')
const sceneKeyUsed = ref('')
const eventId = ref('')
const loadingScenes = ref(false)
const loadingEvents = ref(false)
const loadingTracks = ref(false)
const errorMsg = ref('')

// T3：判罚筛选状态
const fromDb = ref(true)
const violationType = ref('')
const dateRange = ref(null)
// T3：当前事件的判罚元信息（来自 /tracks 的 violation 字段）
const violation = ref(null)

const tracks = ref([])
const calib = ref(null)
const validRadius = ref(15)
const quality = ref({ frames_seen: 0, vehicle_observations: 0, dropped: 0 })
const geometry = ref(null)

const frameIndex = ref(0)
const maxFrame = ref(0)
const playing = ref(false)
let timer = null

const framesReady = computed(() => tracks.value.length > 0 && maxFrame.value > 0)

const usableScenes = computed(() => scenes.value.filter((s) => s.usable))
const unusableScenes = computed(() => scenes.value.filter((s) => !s.usable))

// ★ 场景下拉里显示「有效数据占比」而不是「replay 有多少条」。
//   理由：2026-11-08 实测，960x432 那个场景 1420 条 replay 全都车在 39~52m，
//   一条都进不了 15m 有效圈。只显示条数会让人以为页面坏了。
function effLabel(s) {
  const e = s.effective
  if (!e) return `${s.replay_count} 条`
  if (!e.observations) return '无车辆观测'
  const pct = Math.round((e.ratio || 0) * 100)
  return pct > 0 ? `${pct}% 在15m内` : '全部超15m'
}
function effColor(s) {
  const e = s.effective
  if (!e) return '#8492a6'
  return (e.ratio || 0) > 0 ? '#3f9c5a' : '#d98515'
}

// 每帧时间轴：把所有 track 的 t 取并集（去重排序）
const timeline = computed(() => {
  const set = new Set()
  for (const tr of tracks.value) {
    for (const p of tr.points) set.add(p.t)
  }
  return Array.from(set).sort((a, b) => a - b)
})

// 当前帧各车位置：取 t <= 当前时间的最后一个点
const currentVehicles = computed(() => {
  if (!timeline.value.length) return []
  const t = timeline.value[Math.min(frameIndex.value, timeline.value.length - 1)]
  const out = []
  for (const tr of tracks.value) {
    let last = null
    for (const p of tr.points) {
      if (p.t <= t + 1e-9) last = p
      else break
    }
    if (last) {
      out.push({
        track_id: tr.track_id,
        class_name: tr.class_name,
        x: last.x,
        y: last.y,
        out_of_range: last.out_of_range,
        t: last.t,
      })
    }
  }
  return out
})

// 整段轨迹是否全部在有效半径外——用于给「有位置但不可复核」一个明确交代，
// 而不是让人看着一屏灰块猜是页面坏了还是数据就这样。
const allOutOfRange = computed(() => {
  if (!tracks.value.length) return false
  let any = false
  for (const tr of tracks.value) {
    for (const p of tr.points) {
      any = true
      if (!p.out_of_range) return false
    }
  }
  return any
})

// ── 加载 ────────────────────────────────────────────────────────────
async function loadScenes() {
  loadingScenes.value = true
  errorMsg.value = ''
  try {
    const { data } = await axios.get(`${API}/scenes`)
    scenes.value = data.scenes || []
    if (data.scenes && data.scenes.length) {
      // ★ 默认选「有效占比最高」的场景，而不是列表第一个。
      //   列表顺序是按 replay 数量降序，第一个很可能全是远处车辆（实测 1280x720@60 有效 0%）。
      const withRatio = data.scenes
        .filter((s) => s.usable && s.effective)
        .sort((a, b) => (b.effective.ratio || 0) - (a.effective.ratio || 0))
      const first = withRatio[0] || data.scenes.find((s) => s.usable)
      if (first) {
        sceneKey.value = first.key
      }
    }
  } catch (e) {
    errorMsg.value = `场景加载失败：${e.message}`
  } finally {
    loadingScenes.value = false
  }
}

// T3：从 URL 直接定位某个事件（EventDetail 跳过来时带 ?event_id=XXX）
// ★ 这里不依赖 sceneKey 先选好：/tracks 会自己按 sidecar 尺寸匹配标定，
//   返回的 scene_key 再回填下拉框。这样从事件详情跳进来时不需要用户先选场景。
async function loadByRouteEvent(eid) {
  eventId.value = eid
  await loadTracks()
  // loadTracks 成功后把 sceneKey 同步成实际用的那个场景，
  // 否则下拉框显示的场景和画面对不上（用户会以为选错了）。
  if (sceneKeyUsed.value) sceneKey.value = sceneKeyUsed.value
}

async function onFilterChange() {
  violation.value = null
  eventId.value = ''
  tracks.value = []
  calib.value = null
  await loadEvents()
}

async function onSceneChange() {
  violation.value = null
  eventId.value = ''
  events.value = []
  tracks.value = []
  calib.value = null
  if (!sceneKey.value) return
  await loadEvents()
}

async function loadEvents() {
  loadingEvents.value = true
  errorMsg.value = ''
  try {
    const params = { limit: 100 }
    if (sceneKey.value) params.scene = sceneKey.value
    if (fromDb.value) {
      params.from_db = true
      if (violationType.value) params.violation_type = violationType.value
      if (dateRange.value && dateRange.value.length === 2) {
        params.date_from = dateRange.value[0]
        params.date_to = dateRange.value[1]
      }
    }
    const { data } = await axios.get(`${API}/events`, { params })
    events.value = data.items || []
    if (events.value.length) {
      eventId.value = events.value[0].event_id
      await loadTracks()
      if (sceneKeyUsed.value) sceneKey.value = sceneKeyUsed.value
    }
  } catch (e) {
    const d = e?.response?.data?.detail
    errorMsg.value = typeof d === 'string' ? d : `事件列表加载失败：${e.message}`
  } finally {
    loadingEvents.value = false
  }
}

async function loadTracks() {
  if (!eventId.value) return
  loadingTracks.value = true
  errorMsg.value = ''
  stopPlay()
  try {
    const { data } = await axios.get(`${API}/tracks`, { params: { event_id: eventId.value } })
    tracks.value = (data.geometry && data.geometry.tracks) || []
    calib.value = data.calib || null
    sceneKeyUsed.value = data.scene_key || ''
    validRadius.value = data.valid_radius_m ?? 15
    geometry.value = data.geometry || null
    // ★ T3：把「这是哪一次判罚」写进页面标题（截图即凭据）。
    //   violation 为 null 说明该 sidecar 在判罚库里没有记录——如实留空，不编造。
    const v = data.violation
    violation.value = v ? { ...v, event_id: data.event_id } : { event_id: data.event_id }
    quality.value = {
      frames_seen: (data.geometry && data.geometry.frames_seen) || 0,
      vehicle_observations: (data.geometry && data.geometry.vehicle_observations) || 0,
      dropped: (data.geometry && data.geometry.dropped) || 0,
    }
    maxFrame.value = Math.max(0, timeline.value.length - 1)
    frameIndex.value = 0
    await nextTick()
    draw()
  } catch (e) {
    const d = e?.response?.data?.detail
    errorMsg.value = typeof d === 'string' ? d : `轨迹加载失败：${e.message}`
    tracks.value = []
    violation.value = null
    draw()
  } finally {
    loadingTracks.value = false
  }
}

// ── 播放 ────────────────────────────────────────────────────────────
function togglePlay() {
  if (playing.value) stopPlay()
  else startPlay()
}
function startPlay() {
  if (!framesReady.value) return
  playing.value = true
  const fps = 10
  timer = setInterval(() => {
    if (frameIndex.value >= maxFrame.value) {
      frameIndex.value = 0
    } else {
      frameIndex.value += 1
    }
  }, 1000 / fps)
}
function stopPlay() {
  playing.value = false
  if (timer) {
    clearInterval(timer)
    timer = null
  }
}

// ── 绘制 ────────────────────────────────────────────────────────────
// 世界坐标范围：沿 x 从 0 到 max(validRadius*1.6, 数据最大 x)，y 对称
function worldBounds() {
  let maxX = validRadius.value * 1.6
  let maxY = validRadius.value * 1.1
  for (const tr of tracks.value) {
    for (const p of tr.points) {
      if (p.x > maxX) maxX = p.x
      if (Math.abs(p.y) > maxY) maxY = Math.abs(p.y)
    }
  }
  return { maxX: maxX * 1.05, maxY: maxY * 1.15 }
}

function draw() {
  const cv = canvasRef.value
  if (!cv) return
  const wrap = cv.parentElement
  const dpr = window.devicePixelRatio || 1
  const W = wrap.clientWidth
  const Ht = wrap.clientHeight
  cv.width = W * dpr
  cv.height = Ht * dpr
  cv.style.width = W + 'px'
  cv.style.height = Ht + 'px'
  const ctx = cv.getContext('2d')
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  ctx.clearRect(0, 0, W, Ht)

  const pad = 46
  const { maxX, maxY } = worldBounds()
  // 等比缩放：取 x、y 两个方向里更受限的那个
  const sx = (W - pad * 2) / Math.max(maxX, 0.001)
  const sy = (Ht - pad * 2) / Math.max(maxY * 2, 0.001)
  const s = Math.min(sx, sy)

  // 原点（相机正下方在 x=0）放底部中央
  const originX = W / 2
  const originY = Ht - pad

  const tx = (x, y) => [originX + y * s, originY - x * s]

  // 背景网格（每 5m 一条，每 10m 加深）
  ctx.lineWidth = 1
  for (let d = 0; d <= maxX; d += 5) {
    const [, py] = tx(d, 0)
    if (py < pad * 0.5) continue
    const major = d % 10 === 0
    ctx.strokeStyle = major ? 'rgba(120,140,170,0.28)' : 'rgba(120,140,170,0.13)'
    ctx.beginPath()
    ctx.moveTo(pad * 0.5, py)
    ctx.lineTo(W - pad * 0.5, py)
    ctx.stroke()
    if (major && d > 0) {
      ctx.fillStyle = 'rgba(140,160,190,0.75)'
      ctx.font = '11px ui-monospace, monospace'
      ctx.fillText(`${d}m`, pad * 0.5 + 2, py - 4)
    }
  }
  for (let yy = -Math.ceil(maxY / 5) * 5; yy <= maxY; yy += 5) {
    const [px] = tx(0, yy)
    if (px < pad * 0.5 || px > W - pad * 0.5) continue
    const major = yy % 10 === 0
    ctx.strokeStyle = major ? 'rgba(120,140,170,0.22)' : 'rgba(120,140,170,0.10)'
    ctx.beginPath()
    ctx.moveTo(px, pad * 0.5)
    ctx.lineTo(px, Ht - pad * 0.5)
    ctx.stroke()
    if (major && yy !== 0) {
      ctx.fillStyle = 'rgba(140,160,190,0.6)'
      ctx.font = '11px ui-monospace, monospace'
      ctx.fillText(`${yy > 0 ? '+' : ''}${yy}`, px + 2, Ht - pad * 0.5 - 3)
    }
  }

  // ── 路口几何（地面米制多边形）──────────────────────────────────
  // ★ 先画几何，再画轨迹和车——这样车辆一定压在路上，不会被路面盖住。
  //   这些多边形是 crosswalk_zones / road_zones 的像素点**逐顶点反投影**的结果，
  //   形状是真的（透视对多边形是非线性的，取包围盒会把梯形压成矩形）。
  const g = geometry.value && geometry.value.ground
  if (g) {
    const drawPoly = (poly, fill, stroke) => {
      if (!poly || poly.length < 3) return
      ctx.beginPath()
      poly.forEach(([px, py], i) => {
        const [cx, cy] = tx(px, py)
        if (i === 0) ctx.moveTo(cx, cy)
        else ctx.lineTo(cx, cy)
      })
      ctx.closePath()
      ctx.fillStyle = fill
      ctx.fill()
      ctx.strokeStyle = stroke
      ctx.lineWidth = 1.2
      ctx.stroke()
    }
    for (const poly of (g.roads || [])) {
      drawPoly(poly, 'rgba(90,120,160,0.13)', 'rgba(120,155,200,0.42)')
    }
    for (const poly of (g.crosswalks || [])) {
      drawPoly(poly, 'rgba(230,220,140,0.13)', 'rgba(235,225,150,0.55)')
    }
    if (g.stop_line && g.stop_line.length === 2) {
      const [a, b] = g.stop_line
      const [ax, ay] = tx(a[0], a[1])
      const [bx, by] = tx(b[0], b[1])
      ctx.beginPath()
      ctx.moveTo(ax, ay)
      ctx.lineTo(bx, by)
      ctx.strokeStyle = 'rgba(255,255,255,0.5)'
      ctx.lineWidth = 2
      ctx.setLineDash([7, 5])
      ctx.stroke()
      ctx.setLineDash([])
    }
  }

  // 距离圈：10m / validRadius
  const rings = [10, validRadius.value]
  for (const r of rings) {
    if (r <= 0) continue
    const [, py] = tx(r, 0)
    const rad = Math.abs(originY - py)
    ctx.beginPath()
    ctx.arc(originX, originY, rad, Math.PI, 0)
    ctx.strokeStyle = r === validRadius.value
      ? 'rgba(230,162,60,0.55)'
      : 'rgba(90,180,255,0.35)'
    ctx.setLineDash(r === validRadius.value ? [6, 4] : [3, 4])
    ctx.lineWidth = 1.4
    ctx.stroke()
    ctx.setLineDash([])
    ctx.fillStyle = r === validRadius.value
      ? 'rgba(230,162,60,0.9)'
      : 'rgba(90,180,255,0.75)'
    ctx.font = '11px ui-monospace, monospace'
    ctx.fillText(`${r}m`, originX + rad * 0.72, originY - rad * 0.72)
  }

  // 相机位置（原点）
  ctx.beginPath()
  ctx.arc(originX, originY, 4, 0, Math.PI * 2)
  ctx.fillStyle = 'rgba(220,230,245,0.9)'
  ctx.fill()
  ctx.fillStyle = 'rgba(180,195,215,0.85)'
  ctx.font = '11px ui-monospace, monospace'
  ctx.fillText('相机', originX + 7, originY + 13)

  if (!tracks.value.length) return

  // 有效半径外整体压暗的遮罩感：先画超范围轨迹（暗），再画有效（亮）
  const cur = currentVehicles.value
  const curMap = new Map(cur.map((v) => [v.track_id, v]))

  const PALETTE = ['#5ad1ff', '#7ee787', '#ffd166', '#ff8fa3', '#b392f0', '#6ee7d7', '#f0a868', '#9ecbff']
  tracks.value.forEach((tr, i) => {
    const color = PALETTE[i % PALETTE.length]
    const pts = tr.points
    // 轨迹线：逐段判断是否超范围，分开画
    let prev = null
    for (const p of pts) {
      if (prev) {
        const [x1, y1] = tx(prev.x, prev.y)
        const [x2, y2] = tx(p.x, p.y)
        const out = prev.out_of_range || p.out_of_range
        ctx.strokeStyle = out ? 'rgba(140,150,165,0.22)' : color
        ctx.globalAlpha = out ? 1 : 0.55
        ctx.lineWidth = out ? 1 : 2
        ctx.beginPath()
        ctx.moveTo(x1, y1)
        ctx.lineTo(x2, y2)
        ctx.stroke()
      }
      prev = p
    }
    ctx.globalAlpha = 1

    // 当前帧方块
    const v = curMap.get(tr.track_id)
    if (!v) return
    const [cx, cy] = tx(v.x, v.y)
    const size = 13
    ctx.save()
    ctx.translate(cx, cy)
    if (v.out_of_range) {
      ctx.globalAlpha = 0.28
      ctx.fillStyle = '#8c96a5'
      ctx.strokeStyle = '#8c96a5'
    } else {
      ctx.fillStyle = color
      ctx.strokeStyle = 'rgba(255,255,255,0.85)'
    }
    ctx.fillRect(-size / 2, -size / 2, size, size)
    ctx.lineWidth = 1.2
    ctx.strokeRect(-size / 2, -size / 2, size, size)
    ctx.globalAlpha = 1
    ctx.fillStyle = v.out_of_range ? 'rgba(160,170,185,0.8)' : 'rgba(235,242,255,0.95)'
    ctx.font = '11px ui-monospace, monospace'
    ctx.fillText(`#${v.track_id}`, size / 2 + 3, -size / 2 + 9)
    ctx.restore()
  })

  // 图例
  ctx.fillStyle = 'rgba(150,165,185,0.8)'
  ctx.font = '11px system-ui, sans-serif'
  ctx.fillText('↑ 远离相机方向（x）    → 相机右向（y）', pad * 0.5, pad * 0.5 + 10)
}

watch([frameIndex, currentVehicles], () => draw())

// 尺寸变化重绘
let ro = null
onMounted(async () => {
  const routeEventId = route.query.event_id
  await loadScenes()
  if (routeEventId) {
    // ★ T3 主链路：从事件详情页跳进来，直接定位到那一次判罚
    await loadByRouteEvent(String(routeEventId))
  } else if (sceneKey.value) {
    await onSceneChange()
  }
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
.twin-page {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 96px);
  gap: 10px;
}
.twin-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 10px 14px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.06);
  flex-wrap: wrap;
}
.tb-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  color: #1f2d3d;
}
.tb-controls {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.tb-frame-total {
  font-size: 12px;
  color: #8492a6;
}
/* T3：判罚定位条——event_id 要在截图里看得清（验收要求） */
.tb-event-id {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 12px;
  color: #1f2d3d;
  background: #f0f4f8;
  border-radius: 4px;
  padding: 1px 6px;
}
.tb-event-time {
  font-size: 12px;
  color: #8492a6;
}
.twin-body {
  flex: 1;
  display: flex;
  gap: 10px;
  min-height: 0;
}
.twin-canvas-wrap {
  flex: 1;
  position: relative;
  background: radial-gradient(circle at 50% 100%, #16202e 0%, #0d141d 70%);
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
  min-height: 320px;
}
.twin-canvas {
  display: block;
  width: 100%;
  height: 100%;
}
.canvas-hint {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #b6c2d2;
  pointer-events: none;
}
.canvas-hint p {
  margin: 8px 0 0;
  font-size: 13px;
}
.twin-side {
  width: 306px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  overflow-y: auto;
}
.side-card :deep(.el-card__header) {
  padding: 9px 12px;
}
.side-card :deep(.el-card__body) {
  padding: 10px 12px;
}
.card-h {
  font-size: 13px;
  font-weight: 600;
  color: #25324a;
}
.kv-row {
  display: flex;
  justify-content: space-between;
  font-size: 12.5px;
  line-height: 1.9;
  color: #5a6a80;
}
.kv-row b {
  color: #1f2d3d;
  font-weight: 600;
}
.kv-row b.warn {
  color: #d98515;
}
.kv-row b.bad {
  color: #d64545;
}
.kv-note {
  font-size: 11.5px;
  line-height: 1.65;
  color: #8593a6;
  margin-top: 6px;
}
</style>
