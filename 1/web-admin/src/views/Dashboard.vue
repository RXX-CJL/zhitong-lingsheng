<template>
  <div class="dashboard">
    <!-- 页面头部（2026-11-08 由 DSH 新增：标题 + 副标题 + 刷新，建立版面层次） -->
    <div class="page-header">
      <div class="page-header__main">
        <span class="dashboard-kicker">运行工作台 <i></i> 城市道路态势</span>
        <h1 class="page-title">交通态势总览</h1>
        <p class="page-subtitle">汇总道路监测、违规识别与事件审核数据，掌握当前交通运行态势。</p>
      </div>
      <div class="page-header__actions">
        <div class="page-header__date">
          <el-icon><Calendar /></el-icon>
          <span>{{ currentDateLabel }}</span>
        </div>
        <el-button type="primary" :loading="refreshing" @click="refreshDashboard">
          <el-icon><Refresh /></el-icon>
          刷新数据
        </el-button>
      </div>
    </div>

    <!-- 统计卡片（2026-10-03 由 DSH 重构：主次分明 + 横向布局，消除"6 个相同方块"的默认感） -->
    <el-row :gutter="16" class="stat-row">
      <!-- 主卡：总违规数（占 2 列，视觉权重最高） -->
      <el-col :xs="24" :sm="24" :md="8" :lg="9">
        <div class="zt-kpi zt-kpi--hero">
          <div class="zt-kpi__head">
            <span class="zt-kpi__label">总违规数</span>
            <span class="zt-kpi__icon kpi-icon--primary">
              <el-icon size="18"><Document /></el-icon>
            </span>
          </div>
          <div class="zt-kpi__value zt-kpi-value">{{ statsAvailable ? (stats.total ?? 0) : '—' }}</div>
          <div class="zt-kpi__foot">
            <span class="kpi-dot kpi-dot--success"></span>已确认 {{ statsAvailable ? (stats.confirmed ?? 0) : '—' }}
          </div>
        </div>
      </el-col>

      <!-- 次卡：4 张紧凑横向卡 -->
      <el-col :xs="12" :sm="12" :md="8" :lg="3">
        <div class="zt-kpi">
          <div class="zt-kpi__row">
            <span class="zt-kpi__icon kpi-icon--warning">
              <el-icon size="16"><Plus /></el-icon>
            </span>
            <span class="zt-kpi__label">今日新增</span>
          </div>
          <div class="zt-kpi__value zt-kpi-value">{{ statsAvailable ? (stats.today ?? 0) : '—' }}</div>
        </div>
      </el-col>

      <el-col :xs="12" :sm="12" :md="8" :lg="3">
        <div class="zt-kpi">
          <div class="zt-kpi__row">
            <span class="zt-kpi__icon kpi-icon--info">
              <el-icon size="16"><Calendar /></el-icon>
            </span>
            <span class="zt-kpi__label">本月违规</span>
          </div>
          <div class="zt-kpi__value zt-kpi-value">{{ statsAvailable ? (stats.thisMonth ?? 0) : '—' }}</div>
        </div>
      </el-col>

      <el-col :xs="12" :sm="12" :md="8" :lg="3">
        <div class="zt-kpi">
          <div class="zt-kpi__row">
            <span class="zt-kpi__icon kpi-icon--pending">
              <el-icon size="16"><Clock /></el-icon>
            </span>
            <span class="zt-kpi__label">待审核</span>
          </div>
          <div class="zt-kpi__value zt-kpi-value">{{ statsAvailable ? (stats.pending ?? 0) : '—' }}</div>
        </div>
      </el-col>

      <el-col :xs="12" :sm="12" :md="8" :lg="3">
        <div class="zt-kpi">
          <div class="zt-kpi__row">
            <span class="zt-kpi__icon kpi-icon--success">
              <el-icon size="16"><CircleCheck /></el-icon>
            </span>
            <span class="zt-kpi__label">已确认</span>
          </div>
          <div class="zt-kpi__value zt-kpi-value">{{ statsAvailable ? (stats.confirmed ?? 0) : '—' }}</div>
        </div>
      </el-col>

      <el-col :xs="12" :sm="12" :md="8" :lg="3">
        <div class="zt-kpi">
          <div class="zt-kpi__row">
            <span class="zt-kpi__icon kpi-icon--online">
              <el-icon size="16"><Monitor /></el-icon>
            </span>
            <span class="zt-kpi__label">设备在线</span>
          </div>
          <div class="zt-kpi__value zt-kpi-value">{{ deviceStats.available ? deviceStats.online : '—' }}</div>
        </div>
      </el-col>
    </el-row>
    <!-- 旧版 KPI 卡片已由上方结构替代（2026-10-03 由 DSH 重构） -->
    <section class="command-brief" aria-label="当前处置重点">
      <div class="command-brief__lead">
        <strong>{{ statsAvailable === null ? '正在读取待审核记录' : statsAvailable ? (stats.pending > 0 ? '待审核记录需要关注' : '当前没有待审核记录') : '暂时无法读取审核统计' }}</strong>
        <p v-if="pendingLead">最新待审核记录 #{{ pendingLead.id }} · {{ getTypeName(pendingLead.violation_type) }} · {{ pendingLead.created_at }}</p>
        <p v-else-if="statsAvailable === false">统计服务暂不可用，请进入违规管理核对实时记录。</p>
        <p v-else>待审核记录数量以统计接口返回为准；可进入违规管理查看完整记录。</p>
      </div>
      <div class="command-brief__count">
        <strong>{{ statsAvailable ? (stats.pending || 0) : '—' }}</strong>
        <span>待审核记录</span>
      </div>
      <div class="command-brief__actions">
        <el-button type="primary" @click="$router.push(pendingLead ? `/violations/${pendingLead.id}` : '/violations')">
          {{ pendingLead ? '优先复核此记录' : '打开违规管理' }} <el-icon><ArrowRight /></el-icon>
        </el-button>
        <el-button plain @click="$router.push('/live')"><el-icon><Monitor /></el-icon> 实时监测</el-button>
      </div>
    </section>

    <el-row :gutter="20" class="event-ops-row">
      <el-col :xs="24" :lg="8">
        <el-card shadow="never" class="event-ops-summary">
          <template #header>
            <div class="card-header">
              <span>交通事件处置</span>
              <el-button type="primary" link @click="$router.push('/events')">进入事件中心 <el-icon><ArrowRight /></el-icon></el-button>
            </div>
          </template>
          <div class="event-ops-metrics">
            <div><strong>{{ eventOps.active ?? '—' }}</strong><span>活跃事件</span></div>
            <div><strong>{{ eventOps.pendingAi ?? '—' }}</strong><span>待自动研判</span></div>
            <div class="is-urgent"><strong>{{ eventOps.manualReview ?? '—' }}</strong><span>待人工复核</span></div>
          </div>
          <p class="event-ops-note">事件队列与违规证据记录分开统计，避免混淆两套处置流程。</p>
        </el-card>
      </el-col>
      <el-col :xs="24" :lg="16">
        <el-card shadow="never" class="event-review-card">
          <template #header>
            <div class="card-header">
              <span>待人工复核事件</span>
              <el-tag v-if="eventOps.manualReview !== null" :type="eventOps.manualReview > 0 ? 'warning' : 'success'" effect="plain">{{ eventOps.manualReview }} 条</el-tag>
            </div>
          </template>
          <el-table v-if="eventOps.manualReviewList.length" :data="eventOps.manualReviewList" size="small" style="width:100%">
            <el-table-column prop="event_id" label="事件编号" min-width="170" show-overflow-tooltip />
            <el-table-column label="类型" width="110"><template #default="{ row }"><TypeTag :type="row.event_type" /></template></el-table-column>
            <el-table-column label="车辆" width="90"><template #default="{ row }">{{ row.track_id == null ? '—' : `#${row.track_id}` }}</template></el-table-column>
            <el-table-column prop="camera_id" label="摄像头" width="110" />
            <el-table-column prop="display_time" label="创建时间" min-width="150" />
            <el-table-column label="操作" width="84" fixed="right"><template #default="{ row }"><el-button type="primary" link @click="$router.push(`/events/${encodeURIComponent(row.event_id)}`)">核查</el-button></template></el-table-column>
          </el-table>
          <el-empty v-else :description="eventOps.manualReviewAvailable === null ? '正在读取事件队列…' : eventOps.manualReviewAvailable ? '当前没有待人工复核事件' : '事件服务暂不可用'" :image-size="58" />
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域（2026-10-23 由 DSH 改造）
         类型分布：环形 -> 横向排序条形（7 分类塞进 400x250 的环形是几何必然重叠，调参救不回来）
         状态分布：替换原「设备违规排行 TOP10」空壳卡（后端从未提供该字段） -->
    <el-row :gutter="20" class="chart-row">
      <el-col :xs="24" :sm="12" :lg="8">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <div class="card-header__text">
                <span class="card-title">违规类型分布</span>
                <span class="card-subtitle">按数量降序</span>
              </div>
            </div>
          </template>
          <div ref="typeBarChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="8">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <div class="card-header__text">
                <span class="card-title">违规趋势</span>
                <span class="card-subtitle">按日统计</span>
              </div>
              <el-select v-model="trendDays" size="small" style="width: 92px" @change="loadDailyTrend">
                <el-option label="近7天" :value="7" />
                <el-option label="近30天" :value="30" />
              </el-select>
            </div>
          </template>
          <div ref="lineChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="12" :lg="8">
        <el-card shadow="hover" class="chart-card">
          <template #header>
            <div class="card-header">
              <div class="card-header__text">
                <span class="card-title">审核状态分布</span>
                <span class="card-subtitle">待审核 / 待人工复核 / 已确认 / 已驳回</span>
              </div>
            </div>
          </template>
          <div ref="statusPieChartRef" class="chart-container chart-container--pie"></div>
          <!-- 小切片无法直标（2 起 vs 3 起几何重叠），用固定图例保证每个状态都可读 -->
          <ul class="status-legend">
            <li v-for="item in statusLegend" :key="item.key" class="status-legend__item">
              <span class="status-legend__dot" :style="{ background: item.color }"></span>
              <span class="status-legend__name">{{ item.name }}</span>
              <span class="status-legend__val">{{ item.value }}</span>
            </li>
          </ul>
        </el-card>
      </el-col>
    </el-row>

    <!-- 最新违规滚动列表 -->
    <el-row :gutter="20">
      <el-col :xs="24" :lg="12">
        <el-card shadow="hover" class="pending-card">
          <template #header>
            <div class="card-header">
              <span>最新待审核</span>
              <el-button type="primary" link @click="$router.push('/violations')">
                查看全部 <el-icon><ArrowRight /></el-icon>
              </el-button>
            </div>
          </template>
          <el-table :data="pendingList" stripe style="width: 100%">
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column label="类型" width="120">
              <template #default="{ row }">
                <TypeTag :type="row.violation_type" />
              </template>
            </el-table-column>
            <el-table-column label="置信度" width="150">
              <template #default="{ row }">
                <ConfidenceBar :value="row.confidence" />
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="时间" />
            <el-table-column label="操作" width="100">
              <template #default="{ row }">
                <el-button type="primary" link @click="$router.push(`/violations/${row.id}`)">
                  查看
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :xs="24" :lg="12">
        <el-card shadow="hover" class="recent-card">
          <template #header>
            <div class="card-header">
              <span>实时违规记录</span>
              <el-button type="primary" link @click="$router.push('/violations')">
                查看全部 <el-icon><ArrowRight /></el-icon>
              </el-button>
            </div>
          </template>
          <div class="scroll-list">
            <div
              v-for="item in recentList"
              :key="item.id"
              class="scroll-item"
              @click="$router.push(`/violations/${item.id}`)"
            >
              <el-image
                v-if="getThumbnail(item.image_path)"
                :src="getThumbnail(item.image_path)"
                class="scroll-thumb"
                fit="cover"
              />
              <div class="scroll-info">
                <div class="scroll-top">
                  <TypeTag :type="item.violation_type" :size="small" />
                  <span class="scroll-conf">{{ formatConfidence(item.confidence) }}</span>
                </div>
                <div class="scroll-time">{{ item.created_at }}</div>
              </div>
              <el-tag :type="getStatusTagType(item.status)" size="small">
                {{ getStatusLabel(item.status) }}
              </el-tag>
            </div>
            <div v-if="recentList.length === 0" class="empty-scroll">
              <el-empty description="暂无违规记录" :image-size="40" />
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import { getStats, getList, getDailyStats, getEventList, getActiveEvents, getDeviceList } from '../api'
import { formatDate, getTypeName, TYPE_FALLBACK_COLOR } from '../utils/format'
import { registerZtTheme, ZT_THEME_NAME } from '../utils/echarts-theme'
import TypeTag from '../components/TypeTag.vue'
import ConfidenceBar from '../components/ConfidenceBar.vue'
import {
  VideoCamera,
  DataAnalysis,
  Document,
  PieChart,
  WarningFilled,
  Setting,
  Monitor,
  Bell,
  ArrowRight,
  Refresh,
  Calendar
} from '@element-plus/icons-vue'

const stats = ref({})
const pendingList = ref([])
const recentList = ref([])
const eventOps = ref({ active: null, pendingAi: null, manualReview: null, manualReviewList: [], manualReviewAvailable: null })
const deviceStats = ref({ online: null, total: null, available: false })
const trendDays = ref(7)
const refreshing = ref(false)
const statsAvailable = ref(null)
const currentDateLabel = new Intl.DateTimeFormat('zh-CN', { month: 'long', day: 'numeric', weekday: 'long' }).format(new Date())
const typeBarChartRef = ref(null)
const lineChartRef = ref(null)
const statusPieChartRef = ref(null)
let typeBarChart = null
let lineChart = null
let statusPieChart = null
let refreshTimer = null

// 状态分布配色：语义固定，不随主题色板漂移
const STATUS_COLOR = {
  pending: '#F2C14E',
  pending_review: '#D14343',
  confirmed: '#16A34A',
  rejected: '#98A2B3'
}
const STATUS_LABEL = {
  pending: '待审核',
  pending_review: '待人工复核',
  confirmed: '已确认',
  rejected: '已驳回'
}
const STATUS_ORDER = ['pending', 'pending_review', 'confirmed', 'rejected']

// 环形卡下方的固定图例（与环形同序同色）
const statusLegend = computed(() => {
  const m = stats.value.by_status || {}
  return STATUS_ORDER
    .filter(s => (m[s] || 0) > 0)
    .map(s => ({ key: s, name: STATUS_LABEL[s], value: m[s], color: STATUS_COLOR[s] }))
})
const pendingLead = computed(() => pendingList.value[0] || null)
onMounted(async () => {
  await nextTick()
  initCharts()
  await Promise.all([
    loadStats(), loadDailyTrend(), loadPendingList(), loadRecentList(), loadEventOps(), loadDeviceStats()
  ])

  refreshTimer = setInterval(() => {
    loadRecentList()
    loadEventOps()
    loadDeviceStats()
  }, 30000)
})

onUnmounted(() => {
  if (refreshTimer) clearInterval(refreshTimer)
  window.removeEventListener('resize', handleChartResize)
  typeBarChart?.dispose()
  lineChart?.dispose()
  statusPieChart?.dispose()
})

async function refreshDashboard() {
  if (refreshing.value) return
  refreshing.value = true
  try {
    await Promise.all([loadStats(), loadDailyTrend(), loadPendingList(), loadRecentList(), loadEventOps(), loadDeviceStats()])
  } finally {
    refreshing.value = false
  }
}

async function loadStats() {
  try {
    const res = await getStats()
    statsAvailable.value = true
    const byType = res.by_type || {}
    const byStatus = res.by_status || {}
    const byDate = res.by_date || {}

    const typeArray = Object.entries(byType).map(([type, count]) => ({
      violation_type: type,
      count
    }))

    const todayStr = new Date().toISOString().slice(0, 10)
    const todayCount = byDate[todayStr] || 0

    const monthStr = todayStr.slice(0, 7)
    const thisMonth = Object.entries(byDate)
      .filter(([date]) => date.startsWith(monthStr))
      .reduce((sum, [, count]) => sum + count, 0)

    stats.value = {
      total: res.total_count || 0,
      today: todayCount,
      thisMonth,
      pending: (byStatus.pending || 0) + (byStatus.pending_review || 0),
      confirmed: byStatus.confirmed || 0,
      rejected: byStatus.rejected || 0,
      by_type: typeArray,
      by_status: byStatus
    }

    updateCharts(typeArray, byStatus)
  } catch (err) {
    console.error('获取统计数据失败', err)
    statsAvailable.value = false
    stats.value = { total: 0, today: 0, thisMonth: 0, pending: 0, confirmed: 0, rejected: 0, by_type: [], by_status: {} }
    updateCharts([], {})
  }
}

async function loadDailyTrend() {
  try {
    const res = await getDailyStats(trendDays.value)
    const daily = res?.data?.daily || []
    if (lineChart) lineChart.setOption({ xAxis: { data: daily.map(item => item.date) }, series: [{ data: daily.map(item => item.count) }] })
  } catch (err) {
    console.error('获取每日趋势失败', err)
    if (lineChart) lineChart.setOption({ xAxis: { data: [] }, series: [{ data: [] }] })
  }
}

async function loadEventOps() {
  const [activeResult, pendingResult, reviewResult] = await Promise.allSettled([
    getActiveEvents(),
    getEventList({ page: 1, size: 1, state: 'pending_ai' }),
    getEventList({ page: 1, size: 5, state: 'manual_review' })
  ])
  const active = activeResult.status === 'fulfilled' && activeResult.value?.success !== false
    ? (activeResult.value?.data || []).length : null
  const pendingAi = pendingResult.status === 'fulfilled' && pendingResult.value?.success !== false
    ? Number(pendingResult.value?.total ?? 0) : null
  const reviewOk = reviewResult.status === 'fulfilled' && reviewResult.value?.success !== false
  const manualReview = reviewOk ? Number(reviewResult.value?.total ?? 0) : null
  const manualReviewList = reviewOk ? (reviewResult.value?.data || []).map(item => ({ ...item, display_time: formatDate(item.created_at) })) : []
  eventOps.value = { active, pendingAi, manualReview, manualReviewList, manualReviewAvailable: reviewOk }
}

async function loadDeviceStats() {
  try {
    const res = await getDeviceList()
    if (res?.success === false) throw new Error(res.message || '设备列表不可用')
    const devices = res?.data?.devices || []
    deviceStats.value = { online: devices.filter(device => device.status === 'online').length, total: devices.length, available: true }
  } catch (err) {
    console.error('获取设备统计失败', err)
    deviceStats.value = { online: null, total: null, available: false }
  }
}

async function loadPendingList() {
  try {
    const [pendingRes, reviewRes] = await Promise.all([
      getList({ page: 1, page_size: 5, status: 'pending' }),
      getList({ page: 1, page_size: 5, status: 'pending_review' })
    ])
    const rows = [...(pendingRes.items || []), ...(reviewRes.items || [])]
      .sort((a, b) => new Date(b.created_at || 0).getTime() - new Date(a.created_at || 0).getTime()).slice(0, 5)
    pendingList.value = rows.map(item => ({ ...item, created_at: formatDate(item.created_at) }))
  } catch (err) {
    console.error('获取待审核列表失败', err)
  }
}

async function loadRecentList() {
  try {
    const res = await getList({ page: 1, page_size: 10 })
    recentList.value = (res.items || []).map(item => ({
      ...item,
      created_at: formatDate(item.created_at)
    }))
  } catch (err) {
    console.error('获取最新列表失败', err)
  }
}

// 类型条形图取前 N 类，其余合并「其他」——
// 卡片只有 260px，7 行最舒服；后端将来涨到 11 类也不会撑破版式
const TYPE_TOP_N = 7

// 条形图百分比标签的分母：数据刷新时更新，formatter 闭包读取
let typeTotal = 0

// 占比格式化：有量但四舍五入为 0 时写 <0.1%，不让 1 起显示成 0%
function formatShare(value, total) {
  if (!total || total <= 0) return ''
  const pct = Math.round((value / total) * 1000) / 10
  if (pct === 0 && value > 0) return '<0.1%'
  return pct + '%'
}

function buildTypeRankData(typeArray) {
  const sorted = [...typeArray].sort((a, b) => b.count - a.count)
  const top = sorted.slice(0, TYPE_TOP_N)
  const rest = sorted.slice(TYPE_TOP_N)
  const restCount = rest.reduce((sum, item) => sum + (item.count || 0), 0)

  const rows = top.map(item => ({
    type: item.violation_type,
    name: getTypeName(item.violation_type),
    value: item.count || 0,
    count: item.count || 0
  }))

  if (restCount > 0) {
    rows.push({
      type: '__other__',
      name: '其他',
      value: restCount,
      count: restCount
    })
  }
  return rows
}

// 排名渐变：第 1 名最深、末位最浅，颜色表达"量级次序"而非"类目身份"
// 依据 _ui_optimization_verdict.md §2.3 裁决：条形已编码大小，再上 7 彩会造成颜色竞争注意力
const RANK_GRADIENT = ['#1D4ED8', '#3B6BE0', '#5B8DB8', '#7FA3C6', '#A3B9D4', '#C2D1E3', '#DCE4EF']
const HIGHLIGHT_COLOR = { red_light: '#D14343' }   // 闯红灯唯一高亮

// 名次即数组下标（rows 已降序），高亮类目原样覆盖颜色，不影响其他行的名次取色
function rankColor(row, index) {
  if (HIGHLIGHT_COLOR[row.type]) return HIGHLIGHT_COLOR[row.type]
  if (row.type === '__other__') return TYPE_FALLBACK_COLOR
  return RANK_GRADIENT[Math.min(index, RANK_GRADIENT.length - 1)]
}

function updateCharts(typeArray, byStatus) {
  if (typeBarChart) {
    const rows = buildTypeRankData(typeArray)
    typeTotal = rows.reduce((s, r) => s + r.value, 0)
    // yAxis 是 category，必须给数据；inverse:true 让首项（最大值）置顶
    typeBarChart.setOption({
      yAxis: { data: rows.map(r => r.name) },
      series: [{
        data: rows.map((r, i) => ({
          value: r.value,
          count: r.count,
          itemStyle: { color: rankColor(r, i) }
        }))
      }]
    })
  }

  if (statusPieChart) {
    const statusMap = byStatus || {}
    const all = STATUS_ORDER
      .filter(s => (statusMap[s] || 0) > 0)
      .map(s => ({ key: s, name: STATUS_LABEL[s], value: statusMap[s], color: STATUS_COLOR[s] }))
    // 兜底：后端若给出未知状态，也不让环形整体空白
    Object.keys(statusMap).forEach(s => {
      if (!STATUS_ORDER.includes(s) && statusMap[s] > 0) {
        all.push({ key: s, name: getStatusLabel(s), value: statusMap[s], color: TYPE_FALLBACK_COLOR })
      }
    })
    const statusTotal = all.reduce((s, d) => s + d.value, 0)

    // 数值统一由卡片下方固定图例承载（顺序/配色与环形一致），
    // 环内不再直标 —— 3 个状态里两个只有个位数，直标必然叠字
    const pieData = all.map(d => ({
      name: d.name,
      value: d.value,
      itemStyle: { color: d.color }
    }))

    statusPieChart.setOption({
      title: { text: String(statusTotal) },
      series: [{ data: pieData }]
    })
  }
}

function handleChartResize() {
  typeBarChart?.resize()
  lineChart?.resize()
  statusPieChart?.resize()
}

function initCharts() {
  // 注册亮色主题（决策 3 选 A）；主题对象幂等注册，重复调用安全
  registerZtTheme(echarts)

  // ① 违规类型分布：横向排序条形图（参数见 _ui_optimization_verdict.md §2.5）
  if (typeBarChartRef.value) {
    typeBarChart = echarts.init(typeBarChartRef.value, ZT_THEME_NAME)
    typeBarChart.setOption({
      tooltip: {
        trigger: 'item',
        formatter: (p) => `${p.name}<br/>${p.data.count} 起（${p.percent ?? ''}）`
      },
      grid: { left: 70, right: 55, top: 8, bottom: 8, containLabel: true },
      xAxis: { type: 'value', show: false },
      yAxis: {
        type: 'category',
        inverse: true,                 // 最大值置顶：ECharts y 类目轴默认自下而上
        axisLine: { show: false },
        axisTick: { show: false },
        axisLabel: { fontSize: 12, color: '#606266', margin: 8 },
        data: []
      },
      series: [{
        type: 'bar',
        barWidth: 16,
        itemStyle: { borderRadius: [0, 3, 3, 0] },
        label: {
          show: true,
          position: 'right',
          distance: 6,
          fontSize: 12,
          color: '#606266',
          // 分母是全部类型的总数（含被并入「其他」的部分），由 updateCharts 更新
          formatter: (p) => formatShare(p.value, typeTotal)
        },
        data: []
      }]
    })
  }

  if (lineChartRef.value) {
    lineChart = echarts.init(lineChartRef.value, ZT_THEME_NAME)
    lineChart.setOption({
      tooltip: { trigger: 'axis' },
      grid: { left: 4, right: 12, top: 16, bottom: 4, containLabel: true },
      xAxis: { type: 'category', data: [], boundaryGap: false, axisLabel: { fontSize: 11, hideOverlap: true } },
      yAxis: { type: 'value', axisLabel: { fontSize: 11 } },
      series: [{
        type: 'line',
        smooth: true,
        symbolSize: 5,
        areaStyle: { opacity: 0.16 },
        data: [],
        itemStyle: { color: '#1D4ED8' }
      }]
    })
  }

  // ② 审核状态分布：环形图（3 分类落在设计库"≤5 分类"合规区）
  if (statusPieChartRef.value) {
    statusPieChart = echarts.init(statusPieChartRef.value, ZT_THEME_NAME)
    statusPieChart.setOption({
      // 环心总数：3 个切片加起来要心算，直接把总量放中心
      title: {
        text: '0',
        subtext: '总计',
        left: 'center',
        top: '38%',
        textAlign: 'center',
        textStyle: { fontSize: 22, fontWeight: 600, color: '#101828' },
        subtextStyle: { fontSize: 12, color: '#98A2B3' }
      },
      tooltip: { trigger: 'item', formatter: (p) => `${p.name}　${p.value} 起` },
      // 不设 ECharts legend：数值改由卡片下方 HTML 图例承载（见 template .status-legend）
      series: [{
        type: 'pie',
        radius: ['44%', '64%'],
        center: ['50%', '52%'],
        avoidLabelOverlap: true,
        // by_status 极度倾斜（2695 / 2 / 3）：minAngle 把两个极小片撑到可见角度，
        // 代价是环形不再严格等比 —— 但直接标了数值，读数是准的
        minAngle: 10,
        itemStyle: { borderColor: '#FFFFFF', borderWidth: 2, borderRadius: 3 },
        label: { show: false },
        labelLine: { show: false },
        data: []
      }]
    })
  }

  window.addEventListener('resize', handleChartResize)
}

function getThumbnail(imagePath) {
  if (!imagePath) return ''
  const normalized = imagePath.replace(/\\/g, '/')
  const clean = normalized.replace(/^\/+/, '').replace(/^uploads\//, '')
  return '/uploads/' + clean
}

function formatConfidence(confidence) {
  if (confidence === null || confidence === undefined) return '-'
  return (confidence * 100).toFixed(1) + '%'
}

function getStatusTagType(status) {
  const map = { pending: 'warning', pending_review: 'danger', confirmed: 'success', rejected: 'info' }
  return map[status] || 'info'
}

function getStatusLabel(status) {
  const map = { pending: '待审核', pending_review: '待人工复核', confirmed: '已确认', rejected: '已驳回' }
  return map[status] || status
}
</script>

<style scoped lang="scss">
.dashboard {
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: var(--zt-space-6);
    padding-bottom: var(--zt-space-4);
    border-bottom: 1px solid var(--zt-border);
    animation: ztPageFadeIn var(--zt-dur-slow) var(--zt-ease) both;

    &__main {
      flex: 1;
      min-width: 0;
    }

    .page-title {
      font-size: var(--zt-fs-xl);
      font-weight: 700;
      color: var(--zt-text);
      margin: 0 0 var(--zt-space-1) 0;
      letter-spacing: -0.01em;
    }

    .page-subtitle {
      font-size: var(--zt-fs-sm);
      color: var(--zt-text-muted);
      margin: 0;
      line-height: var(--zt-lh-base);
    }

    &__actions {
      flex-shrink: 0;
      display: flex;
      gap: var(--zt-space-2);
    }
  }

  .stat-row {
    margin-bottom: var(--zt-space-5);
  }

  /* 旧版 .stat-card 样式已随模板一起删除（2026-10-23）*/

  .command-brief {
    display: flex; align-items: center; gap: 22px; margin: 0 0 var(--zt-space-5);
    padding: 17px 20px; border: 1px solid #e4eaf2; border-left: 3px solid #d58a35;
    border-radius: 12px; background: radial-gradient(circle at 88% 0%, rgba(29,78,216,.045), transparent 30%), linear-gradient(110deg,#fff,#fbfcfe);
    box-shadow: 0 3px 12px rgba(16,24,40,.035);
    &__lead { flex: 1; min-width: 0; }
    &__lead > strong { display:block; color:#25364b; font-size:14px; font-weight:750; }
    &__lead p { margin:5px 0 0; color:#7b8797; font-size:11px; line-height:1.5; }
    &__count { display:flex; flex-direction:column; align-items:flex-end; min-width:74px; padding:0 18px; border-left:1px solid #e9edf2; border-right:1px solid #e9edf2; }
    &__count strong { color:#c47b2c; font-family:var(--zt-font-mono); font-size:27px; line-height:1.1; font-weight:750; }
    &__count span { margin-top:4px; color:#8793a4; font-size:10px; white-space:nowrap; }
    &__actions { display:flex; gap:8px; flex:none; }
  }

  .chart-row {
    margin-bottom: var(--zt-space-5);
  }

  /* F6：250 -> 260，给 7 行 × 28-30px 留余量 */
  .chart-container {
    height: 260px;
    width: 100%;
  }

  /* 环形卡要腾出图例高度，否则三张卡不等高 */
  .chart-container--pie {
    height: 196px;
  }

  .status-legend {
    list-style: none;
    margin: 0;
    padding: 0 6px;
    display: flex;
    justify-content: center;
    gap: 18px;
    border-top: 1px solid var(--zt-border);
    padding-top: 10px;

    &__item {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 12px;
      color: var(--zt-text-secondary);
    }

    &__dot {
      width: 8px;
      height: 8px;
      border-radius: 2px;
      flex: none;
    }

    &__val {
      font-family: var(--zt-font-mono);
      font-variant-numeric: tabular-nums;
      font-weight: 600;
      color: var(--zt-text);
    }
  }

  /* 卡片标题区：主标题 + 辅助说明，建立字号层级 */
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
  }

  .card-header__text {
    display: flex;
    flex-direction: column;
    gap: 2px;
    min-width: 0;
  }

  .card-title {
    font-size: 15px;
    font-weight: 600;
    color: var(--zt-text);
    line-height: 1.3;
  }

  .card-subtitle {
    font-size: 12px;
    color: var(--zt-text-muted);
    line-height: 1.3;
  }

  /* 图表卡：与 KPI 卡统一圆角/描边/阴影语言 */
  :deep(.chart-card) {
    border-radius: 12px;
    border-color: var(--zt-border);
    transition: box-shadow var(--zt-dur) var(--zt-ease),
                border-color var(--zt-dur) var(--zt-ease);

    &:hover {
      border-color: var(--zt-primary-border);
    }

    .el-card__header {
      padding: 14px 18px;
      border-bottom: 1px solid var(--zt-border);
    }

    .el-card__body {
      padding: 8px 12px 10px;
    }
  }

  .pending-card {
    :deep(.el-card__header) {
      padding: 16px 20px;
    }
  }

  .recent-card {
    :deep(.el-card__header) {
      padding: 16px 20px;
    }

    .scroll-list {
      max-height: 350px;
      overflow-y: auto;
      padding-right: 8px;

      &::-webkit-scrollbar {
        width: 4px;
      }

      &::-webkit-scrollbar-track {
        background: var(--zt-bg);
        border-radius: 2px;
      }

      &::-webkit-scrollbar-thumb {
        background: var(--zt-border-strong);
        border-radius: 2px;
      }
    }

    .scroll-item {
      display: flex;
      align-items: center;
      padding: 12px 0;
      border-bottom: 1px solid var(--zt-border);
      cursor: pointer;
      transition: background var(--zt-dur-fast) var(--zt-ease);

      &:hover {
        background: var(--zt-surface-2);
      }

      &:last-child {
        border-bottom: none;
      }
    }

    .scroll-thumb {
      width: 50px;
      height: 50px;
      border-radius: var(--zt-radius-sm);
      margin-right: 12px;
    }

    .scroll-info {
      flex: 1;
      min-width: 0;

      .scroll-top {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 4px;
      }

      .scroll-conf {
        font-size: 12px;
        color: var(--zt-text-muted);
      }

      .scroll-time {
        font-size: 12px;
        color: var(--zt-text-muted);
      }
    }

    .empty-scroll {
      padding: 40px 0;
    }
  }
}

/* 页面入场微动画：标题先出，卡片错位跟进，制造"眼前一亮"的首屏感 */
@keyframes ztPageFadeIn {
  from {
    opacity: 0;
    transform: translateY(6px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes ztCardRiseIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* 卡片入场错位动画 */
.zt-kpi,
.chart-card,
.pending-card,
.recent-card {
  animation: ztCardRiseIn var(--zt-dur) var(--zt-ease) both;
}

.stat-row .zt-kpi:nth-of-type(1) { animation-delay: 60ms; }
.stat-row .zt-kpi:nth-of-type(2) { animation-delay: 120ms; }
.stat-row .zt-kpi:nth-of-type(3) { animation-delay: 180ms; }
.stat-row .zt-kpi:nth-of-type(4) { animation-delay: 240ms; }
.stat-row .zt-kpi:nth-of-type(5) { animation-delay: 300ms; }
.stat-row .zt-kpi:nth-of-type(6) { animation-delay: 360ms; }
.chart-card { animation-delay: 420ms; }
.pending-card { animation-delay: 500ms; }
.recent-card { animation-delay: 580ms; }

/* 尊重用户降低动效偏好（无障碍要求） */
@media (prefers-reduced-motion: reduce) {
  .page-header,
  .zt-kpi,
  .chart-card,
  .pending-card,
  .recent-card {
    animation: none !important;
  }
}

  .page-eyebrow {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
    color: #8190a4;
    font-size: 9px;
    font-weight: 750;
    letter-spacing: 0.16em;

    &__line {
      width: 18px;
      height: 2px;
      border-radius: 2px;
      background: var(--zt-primary);
    }
  }

  .page-header__actions {
    align-items: center;
    gap: 14px;
  }

  .page-header__date {
    display: flex;
    align-items: center;
    gap: 7px;
    color: var(--zt-text-muted);
    font-size: 11px;
    white-space: nowrap;
  }

  .stat-row {
    align-items: stretch;
  }

  :deep(.el-card) {
    overflow: hidden;
  }

  @media (max-width: 900px) {
    .command-brief { flex-wrap:wrap; gap:12px; }
    .command-brief__lead { flex-basis:calc(100% - 96px); }
    .command-brief__count { margin-left:auto; border-right:0; }
    .command-brief__actions { width:100%; }
  }

  @media (max-width: 900px) {
    .page-header {
      flex-wrap: wrap;
      gap: 16px;
    }

    .page-header__actions {
      width: 100%;
      justify-content: space-between;
    }
  }

  @media (max-width: 600px) {
    .page-header__date {
      display: none;
    }

    .page-header__actions {
      justify-content: flex-end;
    }
  }
.event-ops-row { margin-bottom: 20px; }
.event-ops-summary,
.event-review-card { height: 100%; border: 1px solid var(--zt-border); box-shadow: none; }
.event-ops-summary :deep(.el-card__header),
.event-review-card :deep(.el-card__header) { padding: 14px 18px; }
.event-ops-metrics { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; }
.event-ops-metrics > div { display: flex; min-width: 0; flex-direction: column; gap: 5px; padding: 12px 10px; border-radius: 8px; background: #f5f8fc; }
.event-ops-metrics strong { color: #26384d; font-size: 25px; line-height: 1.1; font-variant-numeric: tabular-nums; }
.event-ops-metrics span { color: #748398; font-size: 11px; white-space: nowrap; }
.event-ops-metrics .is-urgent strong { color: #b54747; }
.event-ops-note { margin: 12px 0 0; color: var(--zt-text-muted); font-size: 11px; line-height: 1.6; }
.event-review-card :deep(.el-table th.el-table__cell) { background: #f5f7fa; }
.event-review-card :deep(.el-card__body) { padding: 0 14px 10px; }
@media (max-width: 600px) { .event-ops-metrics { gap: 6px; } .event-ops-metrics > div { padding: 10px 7px; } .event-ops-metrics strong { font-size: 21px; } }

/* Operations overview: strong command hierarchy instead of evenly weighted admin cards */
.dashboard {
  .page-header { position:relative; align-items:center; min-height:142px; margin-bottom:18px; padding:25px 28px; overflow:hidden; border:1px solid #dbe5f0; border-radius:18px; background:linear-gradient(112deg,#fff 0%,#f6f9fd 58%,#eaf2fb 100%); box-shadow:0 8px 24px rgba(31,58,89,.045); }
  .page-header::after { position:absolute; right:-46px; top:-92px; width:290px; height:290px; content:''; border:1px solid rgba(63,111,164,.1); border-radius:50%; box-shadow:0 0 0 28px rgba(63,111,164,.035),0 0 0 58px rgba(63,111,164,.025); pointer-events:none; }
  .page-header__main, .page-header__actions { position:relative; z-index:1; }
  .dashboard-kicker { display:flex; align-items:center; gap:8px; margin-bottom:9px; color:#64809e; font-size:10px; font-weight:750; letter-spacing:.08em; }
  .dashboard-kicker i { width:4px; height:4px; border-radius:50%; background:#4d83bd; }
  .page-header .page-title { margin-bottom:7px; color:#172d47; font-size:25px; letter-spacing:-.035em; }
  .page-header .page-subtitle { color:#74859a; font-size:12px; }
  .page-header__date { display:flex; align-items:center; gap:7px; padding:8px 11px; color:#60748b; border:1px solid #e0e8f1; border-radius:8px; background:rgba(255,255,255,.72); font-size:11px; }
  .stat-row { margin-bottom:18px; }
  .zt-kpi { border-color:#e2e9f1; border-radius:13px; box-shadow:0 3px 10px rgba(26,47,73,.025); }
  .zt-kpi--hero { border-color:#d8e4f1; background:linear-gradient(135deg,#fff 0%,#f0f6fd 100%); }
  .command-brief { min-height:104px; padding:20px 22px; border:1px solid #263d59; border-left:4px solid #e1a04e; border-radius:15px; color:#e9f0f8; background:linear-gradient(112deg,#142840 0%,#1d3858 72%,#24476d 100%); box-shadow:0 10px 24px rgba(20,40,64,.13); }
  .command-brief__lead > strong { color:#fff; font-size:15px; }
  .command-brief__lead p { color:#b8c9dc; }
  .command-brief__count { border-color:rgba(219,232,247,.16); }
  .command-brief__count strong { color:#ffc477; }
  .command-brief__count span { color:#b5c6d9; }
  .command-brief :deep(.el-button--primary) { color:#18324e; border-color:#f1bd79; background:#f1bd79; }
  .command-brief :deep(.el-button--primary:hover) { border-color:#ffd49b; background:#ffd49b; }
  .command-brief :deep(.el-button.is-plain) { color:#e6eef8; border-color:rgba(225,238,251,.28); background:rgba(255,255,255,.06); }
  .event-ops-row { margin-bottom:18px; }
  :deep(.event-ops-summary), :deep(.event-review-card), :deep(.chart-card), .pending-card, .recent-card { border-radius:14px; border-color:#e1e8f0; box-shadow:0 3px 12px rgba(26,47,73,.025); }
  :deep(.event-ops-summary .el-card__header), :deep(.event-review-card .el-card__header) { padding:14px 17px; background:#fbfcfe; }
  .chart-row { margin-bottom:18px; }
  @media (max-width:900px) { .page-header { align-items:flex-start; flex-direction:column; gap:14px; } .page-header__actions { width:100%; justify-content:space-between; } .command-brief { align-items:flex-start; flex-wrap:wrap; } .command-brief__actions { width:100%; } }
}
</style>
