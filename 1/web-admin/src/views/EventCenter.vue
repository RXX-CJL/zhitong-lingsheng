<template>
  <div class="event-center">
    <header class="event-page-head">
      <div>
        <span class="event-page-kicker">事件处置工作区 <i></i> 交通事件队列</span>
        <h1>交通事件</h1>
        <p>集中查看道路监测产生的事件，跟进识别、取证与人工审核状态。</p>
      </div>
      <div class="event-page-actions">
        <span v-if="lastSyncAt" class="sync-label">更新于 {{ lastSyncAt }}</span>
        <el-button @click="$router.push('/live')">实时监测</el-button>
        <el-button type="primary" :loading="loading" @click="loadData"><el-icon><RefreshRight /></el-icon> 刷新列表</el-button>
      </div>
    </header>
    <!-- 顶部统计卡片：当前活跃事件数 -->
    <el-row :gutter="16" class="stats-row">
      <el-col :xs="12" :sm="12" :md="6" :lg="6">
        <el-card shadow="never" class="stat-card stat-active">
          <div class="stat-value">{{ activeCount ?? '—' }}</div>
          <div class="stat-label">活跃事件</div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="12" :md="6" :lg="6">
        <el-card shadow="never" class="stat-card stat-pending">
          <div class="stat-value">{{ pendingAiCount ?? '—' }}</div>
          <div class="stat-label">待自动研判</div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="12" :md="6" :lg="6">
        <el-card shadow="never" class="stat-card stat-review">
          <div class="stat-value">{{ manualReviewCount ?? '—' }}</div>
          <div class="stat-label">待人工复核（当前页）</div>
        </el-card>
      </el-col>
      <el-col :xs="12" :sm="12" :md="6" :lg="6">
        <el-card shadow="never" class="stat-card stat-confirmed">
          <div class="stat-value">{{ confirmedCount ?? '—' }}</div>
          <div class="stat-label">已确认违法（当前页）</div>
        </el-card>
      </el-col>
    </el-row>
    <!-- 快速状态筛选 -->
    <div class="quick-filter">
      <el-button-group>
        <el-button
          v-for="opt in stateOptions"
          :key="opt.value"
          :type="searchForm.state === opt.value ? 'primary' : ''"
          @click="handleQuickState(opt.value)"
        >
          {{ opt.label }}
        </el-button>
      </el-button-group>
    </div>

    <!-- 搜索筛选区 -->
    <el-card shadow="hover" class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="事件类型">
          <el-select v-model="searchForm.event_type" placeholder="全部类型" clearable style="width: 160px">
            <el-option label="闯红灯" value="red_light" />
            <el-option label="未戴头盔" value="no_helmet" />
            <el-option label="逆行" value="wrong_way" />
            <el-option label="违规停车" value="illegal_park" />
            <el-option label="压线行驶" value="lane_departure" />
            <el-option label="超速" value="speeding" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.state" placeholder="全部状态" clearable style="width: 140px">
            <el-option
              v-for="opt in stateOptions.filter(o => o.value !== 'all')"
              :key="opt.value"
              :label="opt.label"
              :value="opt.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="摄像头">
          <el-input v-model="searchForm.camera_id" placeholder="如 default" clearable style="width: 140px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon> 查询
          </el-button>
          <el-button @click="handleReset">
            <el-icon><Refresh /></el-icon> 重置
          </el-button>
          <el-button type="success" @click="loadData">
            <el-icon><RefreshRight /></el-icon> 刷新
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 事件列表表格 -->
    <el-card shadow="hover" class="table-card">
      <template #header>
        <div class="toolbar">
          <div class="toolbar-title">
            <strong>事件记录</strong>
            <span>共 {{ pagination.total }} 条记录</span>
          </div>
          <span v-if="lastSyncAt" class="sync-label">最近同步 {{ lastSyncAt }}</span>
        </div>
      </template>
      <el-table
        v-loading="loading"
        :data="tableData"
        stripe
        style="width: 100%"
        :row-class-name="getRowClassName"
        @row-click="handleView"
        highlight-current-row
      >
        <el-table-column prop="event_id" label="事件 ID" width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <span class="event-id">{{ row.event_id || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="类型" width="120">
          <template #default="{ row }">
            <TypeTag :type="row.event_type" />
          </template>
        </el-table-column>
        <el-table-column label="车辆 ID" width="100">
          <template #default="{ row }">
            <span class="track-id">#{{ row.track_id ?? '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="车牌号" width="160">
          <template #default="{ row }">
            <span v-if="getPlateNumber(row)" class="plate-tag" :class="getPlateColorClass(getVehicleField(row, 'plate_color'))">
              {{ getPlateNumber(row) }}
            </span>
            <span v-else class="no-plate">-</span>
          </template>
        </el-table-column>
        <el-table-column label="摄像头" width="120">
          <template #default="{ row }">
            {{ row.camera_id || 'default' }}
          </template>
        </el-table-column>
        <el-table-column label="触发时间" width="180">
          <template #default="{ row }">{{ formatTriggerTime(row.trigger_time) || formatDate(row.created_at) || '-' }}</template>
        </el-table-column>
        <el-table-column label="识别置信度" width="160">
          <template #default="{ row }">
            <div class="confidence-cell">
              <el-progress
                v-if="typeof row.ai_confidence === 'number' && row.ai_confidence > 0"
                :percentage="Math.round(row.ai_confidence * 100)"
                :color="getConfidenceColor(row.ai_confidence)"
                :stroke-width="14"
                :text-inside="true"
                style="width: 120px"
              />
              <span v-else class="no-data">-</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="140">
          <template #default="{ row }">
            <el-tag :type="getStateTagType(row.state)" effect="dark">
              {{ getStateLabel(row.state) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click.stop="handleView(row)">
              <el-icon><View /></el-icon> 详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadData"
          @current-change="loadData"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getEventList, getActiveEvents } from '../api'
import { formatDate, getTypeName } from '../utils/format'
import TypeTag from '../components/TypeTag.vue'
import {
  Search,
  Refresh,
  RefreshRight,
  View
} from '@element-plus/icons-vue'

const router = useRouter()

const loading = ref(false)
const tableData = ref([])
const activeEvents = ref([])
const activeEventsAvailable = ref(false)
const tableAvailable = ref(false)
const lastSyncAt = ref('')
const pollingTimer = ref(null)

const searchForm = reactive({
  event_type: '',
  state: 'all',
  camera_id: ''
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

// 状态选项（8 状态 + 全部）
const stateOptions = [
  { value: 'all', label: '全部' },
  { value: 'detecting', label: '检测中' },
  { value: 'triggered', label: '已触发' },
  { value: 'recording', label: '录制中' },
  { value: 'pending_ai', label: '待自动研判' },
  { value: 'ai_reviewed', label: '研判完成' },
  { value: 'confirmed', label: '已确认' },
  { value: 'rejected', label: '已排除' },
  { value: 'manual_review', label: '待人工复核' }
]

// 状态标签文本映射
const stateLabelMap = {
  'detecting': '检测中',
  'triggered': '已触发',
  'recording': '录制中',
  'pending_ai': '待自动研判',
  'ai_reviewed': '研判完成',
  'confirmed': '已确认',
  'rejected': '已排除',
  'manual_review': '待人工复核'
}

// 状态标签类型映射（颜色）
const stateTagTypeMap = {
  'detecting': 'info',
  'triggered': 'warning',
  'recording': 'warning',
  'pending_ai': 'primary',
  'ai_reviewed': 'primary',
  'confirmed': 'success',
  'rejected': 'info',
  'manual_review': 'danger'
}

function getStateLabel(state) {
  return stateLabelMap[state] || state || '-'
}

function getStateTagType(state) {
  return stateTagTypeMap[state] || 'info'
}

// 统计指标（基于活跃事件 + 当前列表）
const activeCount = computed(() => activeEventsAvailable.value ? activeEvents.value.length : null)
const pendingAiCount = computed(() => activeEventsAvailable.value
  ? activeEvents.value.filter(e => e.state === 'pending_ai').length : null
)
const manualReviewCount = computed(() => tableAvailable.value
  ? tableData.value.filter(e => e.state === 'manual_review').length : null
)
const confirmedCount = computed(() => tableAvailable.value
  ? tableData.value.filter(e => e.state === 'confirmed').length : null
)

// 车牌颜色对应 CSS 类名
function getPlateColorClass(color) {
  const map = {
    'blue': 'plate-blue',
    'green': 'plate-green',
    'yellow': 'plate-yellow',
    'unknown': 'plate-unknown'
  }
  return map[color] || 'plate-unknown'
}

// 从 vehicle_info JSON 中提取字段（graceful degradation）
function getVehicleField(row, field) {
  if (!row?.vehicle_info) return ''
  try {
    const info = typeof row.vehicle_info === 'string'
      ? JSON.parse(row.vehicle_info)
      : row.vehicle_info
    return info?.[field] || ''
  } catch {
    return ''
  }
}

function getPlateNumber(row) {
  return getVehicleField(row, 'plate_number') || ''
}

function getConfidenceColor(conf) {
  if (conf >= 0.85) return '#52c41a'
  if (conf >= 0.6) return '#faad14'
  return '#ff4d4f'
}

function formatTriggerTime(value) {
  if (value === null || value === undefined || value === '') return ''
  const isRelativeOffset = typeof value === 'number' || (typeof value === 'string' && value.trim() !== '' && Number.isFinite(Number(value)))
  if (!isRelativeOffset) return formatDate(value)
  const seconds = Number(value)
  if (seconds < 0) return ''
  const minutes = Math.floor(seconds / 60)
  const remainder = (seconds % 60).toFixed(2).padStart(5, '0')
  return `视频内 ${minutes}:${remainder}`
}

function getRowClassName({ row }) {
  if (row.state === 'manual_review') return 'manual-review-row'
  if (row.state === 'confirmed') return 'confirmed-row'
  if (row.state === 'rejected') return 'rejected-row'
  return ''
}

function handleQuickState(value) {
  searchForm.state = value
  pagination.page = 1
  loadData()
}

function handleSearch() {
  pagination.page = 1
  loadData()
}

function handleReset() {
  searchForm.event_type = ''
  searchForm.state = 'all'
  searchForm.camera_id = ''
  pagination.page = 1
  loadData()
}

function handleView(row) {
  if (!row?.event_id) {
    ElMessage.error('事件 ID 缺失，无法打开详情')
    return
  }
  router.push(`/events/${encodeURIComponent(row.event_id)}`)
}

// 加载事件列表
async function loadData() {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      size: pagination.pageSize,
      event_type: searchForm.event_type || undefined,
      state: searchForm.state && searchForm.state !== 'all' ? searchForm.state : undefined,
      camera_id: searchForm.camera_id || undefined
    }
    const res = await getEventList(params)
    if (res.success === false) {
      ElMessage.error(res.message || '获取事件列表失败')
      tableData.value = []
      pagination.total = 0
      tableAvailable.value = false
    } else {
      tableData.value = res.data || []
      pagination.total = res.total || 0
      tableAvailable.value = true
      lastSyncAt.value = new Date().toLocaleTimeString('zh-CN', { hour12: false })
    }
  } catch (err) {
    console.error('[EventCenter] 获取事件列表失败', err)
    tableData.value = []
    pagination.total = 0
    tableAvailable.value = false
  } finally {
    loading.value = false
  }
}


// 加载活跃事件（用于顶部统计）
async function loadActiveEvents() {
  try {
    const res = await getActiveEvents()
    if (res.success !== false) {
      activeEvents.value = res.data || []
      activeEventsAvailable.value = true
    } else {
      activeEventsAvailable.value = false
    }
  } catch (err) {
    activeEventsAvailable.value = false
    // graceful degradation：静默失败
    console.warn('[EventCenter] 获取活跃事件失败', err)
  }
}

// 启动轮询（每 5 秒刷新活跃事件）
function startPolling() {
  stopPolling()
  pollingTimer.value = setInterval(() => {
    loadActiveEvents()
  }, 5000)
}

function stopPolling() {
  if (pollingTimer.value) {
    clearInterval(pollingTimer.value)
    pollingTimer.value = null
  }
}

onMounted(() => {
  loadData()
  loadActiveEvents()
  startPolling()
})

onBeforeUnmount(() => {
  stopPolling()
})
</script>

<style scoped lang="scss">
.event-center {
  .stats-row {
    margin-bottom: 16px;

    .stat-card {
      text-align: center;
      padding: 8px 0;

      .stat-value {
        font-size: 28px;
        font-weight: 700;
        line-height: 1.2;
      }

      .stat-label {
        margin-top: 4px;
        font-size: 13px;
        color: #909399;
      }

      &.stat-active .stat-value { color: #409eff; }
      &.stat-pending .stat-value { color: #722ed1; }
      &.stat-review .stat-value { color: #f56c6c; }
      &.stat-confirmed .stat-value { color: #52c41a; }
    }
  }

  .quick-filter {
    margin-bottom: 16px;
    padding: 12px 16px;
    background: #fff;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);

    :deep(.el-button-group) {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;

      .el-button {
        border-radius: 4px;
        font-weight: 500;
        transition: all 0.3s;
        padding: 8px 14px;

        &:not(.is-active) {
          background: #fff;
          border-color: #dcdfe6;
          color: #606266;

          &:hover {
            color: #409eff;
            border-color: #c6e2ff;
            background: #ecf5ff;
          }
        }
      }
    }
  }

  .search-card {
    margin-bottom: 16px;
  }

  .table-card {
    :deep(.el-card__header) {
      padding: 16px 20px;
    }
  }

  .toolbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .pagination {
    margin-top: 20px;
    display: flex;
    justify-content: flex-end;
  }

  .event-id {
    font-family: 'Consolas', 'Monaco', monospace;
    font-size: 12px;
    color: #606266;
  }

  .track-id {
    font-family: 'Consolas', 'Monaco', monospace;
    color: #409eff;
    font-weight: 500;
  }

  .plate-tag {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 4px;
    font-family: 'Consolas', 'Monaco', monospace;
    font-weight: 600;
    font-size: 13px;
    letter-spacing: 1px;
    min-width: 90px;
    text-align: center;
  }

  .plate-blue {
    background: #0066CC;
    color: #fff;
    border: 1px solid #004499;
  }

  .plate-green {
    background: #009933;
    color: #000;
    border: 1px solid #006622;
  }

  .plate-yellow {
    background: #FFCC00;
    color: #000;
    border: 1px solid #CC9900;
  }

  .plate-unknown {
    background: #f0f0f0;
    color: #606266;
    border: 1px solid #dcdfe6;
  }

  .no-plate {
    color: #999;
    font-size: 12px;
  }

  .confidence-cell {
    display: flex;
    align-items: center;
  }

  .no-data {
    color: #999;
    font-size: 12px;
  }

  // 行样式
  :deep(.manual-review-row) {
    background-color: #FFF1F0 !important;

    &:hover > td {
      background-color: #FFE7E5 !important;
    }
  }

  :deep(.confirmed-row) {
    background-color: #F6FFED !important;

    &:hover > td {
      background-color: #EBF8E5 !important;
    }
  }

  :deep(.rejected-row) {
    opacity: 0.7;
  }
}

/* Traffic operations layout: restrained surfaces, task-first hierarchy */
.event-center {
  color: #263445;
}
.event-page-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  margin: 0 0 20px;
  padding: 0 0 18px;
  border-bottom: 1px solid #dfe5ec;
}
.event-page-head h1 {
  margin: 0;
  color: #1f2d3d;
  font-size: 24px;
  line-height: 1.3;
  font-weight: 700;
  letter-spacing: -.025em;
}
.event-page-head p {
  margin: 6px 0 0;
  color: #758294;
  font-size: 13px;
}
.event-page-actions {
  display: flex;
  align-items: center;
  gap: 9px;
  flex: none;
}
.sync-label {
  color: #8995a4;
  font-size: 11px;
  font-variant-numeric: tabular-nums;
}
.event-center .stats-row {
  margin: 0 0 16px;
}
.event-center .stat-card {
  min-height: 94px;
  padding: 15px 18px;
  text-align: left;
  border: 1px solid #e1e7ee;
  border-radius: 9px;
  background: #fff;
  box-shadow: none;
  transition: border-color .16s ease, background .16s ease;
}
.event-center .stat-card:hover {
  border-color: #c4d1df;
  background: #fcfdff;
}
.event-center .stat-card .stat-value {
  font-size: 27px;
  line-height: 1.15;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}
.event-center .stat-card .stat-label {
  margin-top: 7px;
  color: #788697;
  font-size: 12px;
}
.event-center .stat-active .stat-value { color: #2d5d91; }
.event-center .stat-pending .stat-value { color: #a36a21; }
.event-center .stat-review .stat-value { color: #bd4848; }
.event-center .stat-confirmed .stat-value { color: #39815b; }
.event-center .quick-filter {
  margin-bottom: 12px;
  padding: 10px 12px;
  border: 1px solid #e1e7ee;
  border-radius: 9px;
  box-shadow: none;
}
.event-center .quick-filter :deep(.el-button-group) { gap: 5px; }
.event-center .quick-filter :deep(.el-button) {
  min-height: 32px;
  padding: 6px 13px;
  border: 1px solid transparent;
  border-radius: 6px;
  color: #637184;
  background: transparent;
  box-shadow: none;
}
.event-center .quick-filter :deep(.el-button.is-plain:hover),
.event-center .quick-filter :deep(.el-button:not(.el-button--primary):hover) {
  color: #244f7d;
  border-color: #d7e1ec;
  background: #f5f8fb;
}
.event-center .quick-filter :deep(.el-button--primary) {
  color: #fff;
  border-color: #315d88;
  background: #315d88;
}
.event-center .search-card,
.event-center .table-card {
  border: 1px solid #e1e7ee;
  border-radius: 9px;
  box-shadow: none;
}
.event-center .search-card { margin-bottom: 12px; }
.event-center .search-card :deep(.el-card__body) { padding: 15px 16px 2px; }
.event-center .search-card :deep(.el-form-item) { margin-bottom: 13px; }
.event-center .table-card :deep(.el-card__header) {
  padding: 14px 17px;
  background: #fff;
}
.event-center .table-card :deep(.el-card__body) { padding: 0 16px 15px; }
.event-center .toolbar-title {
  display: flex;
  align-items: baseline;
  gap: 10px;
}
.event-center .toolbar-title strong {
  color: #29394d;
  font-size: 14px;
}
.event-center .toolbar-title span {
  color: #8793a2;
  font-size: 11px;
  font-weight: 400;
}
.event-center :deep(.el-table) {
  --el-table-header-bg-color: #f5f7fa;
  --el-table-row-hover-bg-color: #f5f8fc;
  --el-table-border-color: #e9edf2;
  color: #354458;
}
.event-center :deep(.el-table th.el-table__cell) {
  height: 44px;
  color: #657488;
  font-size: 12px;
  font-weight: 650;
  background: #f5f7fa;
}
.event-center :deep(.el-table td.el-table__cell) {
  height: 52px;
  padding-top: 7px;
  padding-bottom: 7px;
}
.event-center :deep(.el-table__row) { cursor: pointer; }
.event-center .event-id,
.event-center .track-id { color: #53657b; }
.event-center .pagination {
  padding-top: 14px;
  margin-top: 0;
  border-top: 1px solid #edf0f4;
}
.event-center .plate-tag {
  border-radius: 3px;
  letter-spacing: .5px;
}
@media (max-width: 900px) {
  .event-page-head { align-items: flex-start; flex-direction: column; }
  .event-page-actions { width: 100%; justify-content: flex-end; flex-wrap: wrap; }
}
@media (max-width: 600px) {
  .event-page-head h1 { font-size: 21px; }
  .event-page-actions { justify-content: flex-start; }
  .event-center .toolbar { align-items: flex-start; flex-direction: column; gap: 5px; }
}
@media (prefers-reduced-motion: reduce) {
  .event-center .stat-card { transition: none; }
}

/* Event queue workspace: dark command header, compact status rail, task-first records */
.event-center { padding-bottom:18px; }
.event-page-head { position:relative; align-items:center; min-height:148px; margin-bottom:18px; padding:25px 28px; overflow:hidden; border:1px solid #213a58; border-radius:17px; background:linear-gradient(112deg,#132840 0%,#1c3858 68%,#294b70 100%); box-shadow:0 10px 25px rgba(20,43,69,.12); }
.event-page-head::after { position:absolute; content:''; width:270px; height:270px; right:-38px; top:-105px; border:1px solid rgba(226,239,255,.12); border-radius:50%; box-shadow:0 0 0 28px rgba(226,239,255,.035),0 0 0 58px rgba(226,239,255,.025); pointer-events:none; }
.event-page-head > div, .event-page-actions { position:relative; z-index:1; }
.event-page-kicker { display:flex; align-items:center; gap:8px; margin-bottom:9px; color:#a9c1dc; font-size:10px; font-weight:750; letter-spacing:.08em; }
.event-page-kicker i { width:4px; height:4px; border-radius:50%; background:#8bb8e7; }
.event-page-head h1 { color:#fff; font-size:25px; letter-spacing:-.035em; }
.event-page-head p { color:#bfd0e2; font-size:12px; }
.event-page-actions { gap:8px; }
.event-page-actions .sync-label { color:#b5c9df; }
.event-page-actions :deep(.el-button:not(.el-button--primary)) { color:#e5eef8; border-color:rgba(226,239,255,.28); background:rgba(255,255,255,.06); }
.event-page-actions :deep(.el-button--primary) { color:#1c3855; border-color:#e8b775; background:#e8b775; }
.event-center .stats-row { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:12px; margin:0 0 15px; }
.event-center .stats-row > .el-col { width:auto; max-width:none; flex:none; padding:0 !important; }
.event-center .stat-card { position:relative; min-height:100px; padding:16px 18px 14px 20px; overflow:hidden; border-radius:12px; background:#fff; }
.event-center .stat-card::before { position:absolute; left:0; top:15px; bottom:15px; width:3px; content:''; border-radius:0 3px 3px 0; background:#6d8fb4; }
.event-center .stat-pending::before { background:#d59a48; }
.event-center .stat-review::before { background:#d65b5b; }
.event-center .stat-confirmed::before { background:#48a17a; }
.event-center .stat-card .stat-value { font-size:29px; letter-spacing:-.04em; }
.event-center .quick-filter { margin-bottom:12px; padding:8px 10px; border:1px solid #e1e8f0; border-radius:10px; background:#fff; }
.event-center .search-card, .event-center .table-card { border-radius:12px; border-color:#e1e8f0; box-shadow:0 3px 12px rgba(26,47,73,.025); }
.event-center .search-card { margin-bottom:12px; }
.event-center .search-card :deep(.el-card__body) { padding:16px 18px 3px; }
.event-center .table-card :deep(.el-card__header) { background:#fbfcfe; }
.event-center .table-card :deep(.el-table th.el-table__cell) { height:46px; background:#f5f8fb; }
.event-center .table-card :deep(.el-table td.el-table__cell) { height:56px; }
.event-center .pagination { padding-top:16px; }
@media (max-width:900px) { .event-center .stats-row { grid-template-columns:repeat(2,minmax(0,1fr)); } }
@media (max-width:600px) { .event-page-head { padding:20px; } .event-center .stats-row { grid-template-columns:1fr 1fr; } }
</style>
