<template>
  <section class="world-state-panel">
    <header class="world-state-head">
      <div>
        <div class="world-state-kicker">INTERSECTION WORLD MODEL <span></span> LIVE SNAPSHOT</div>
        <h2>实时空间态势 <small>WorldState v1</small></h2>
        <p>由当前 YOLO 检测与 VehicleTracker 轨迹生成，不使用 CARLA 真值</p>
      </div>
      <div class="world-state-badges">
        <span class="state-pill" :class="isMetric ? 'is-degraded' : 'is-muted'">
          {{ isMetric ? 'CAMERA-LOCAL / M' : 'IMAGE-SPACE / PX' }}
        </span>
        <span class="state-pill is-live">{{ worldState?.fusion?.mode || 'WAITING' }}</span>
      </div>
    </header>

    <div class="world-state-grid">
      <div class="world-map-card">
        <div class="world-map-meta">
          <span>GROUND-PLANE PROJECTION</span>
          <span>{{ worldState?.coordinate_frame?.id || '等待观测' }}</span>
        </div>
        <div v-if="!isMetric" class="world-map-empty">
          <div class="empty-mark">⌖</div>
          <strong>等待有效空间标定</strong>
          <span>当前保留图像检测，不将像素位置伪装成米制坐标</span>
        </div>
        <svg v-else class="world-map-svg" viewBox="0 0 1000 520" role="img" aria-label="单摄像头局部地面坐标中的车辆位置">
          <defs>
            <pattern id="world-grid" width="50" height="50" patternUnits="userSpaceOnUse">
              <path d="M 50 0 L 0 0 0 50" fill="none" stroke="#24374b" stroke-width="1" />
            </pattern>
            <radialGradient id="world-glow">
              <stop offset="0%" stop-color="#4dd9a1" stop-opacity=".22" />
              <stop offset="100%" stop-color="#4dd9a1" stop-opacity="0" />
            </radialGradient>
          </defs>
          <rect x="28" y="24" width="944" height="462" rx="10" fill="#0b1725" />
          <rect x="28" y="24" width="944" height="462" rx="10" fill="url(#world-grid)" />
          <line x1="80" y1="450" x2="930" y2="450" stroke="#60758b" stroke-width="1.5" />
          <line x1="80" y1="450" x2="80" y2="60" stroke="#60758b" stroke-width="1.5" />
          <text x="925" y="474" fill="#8298ae" font-size="15" text-anchor="end">X / m</text>
          <text x="54" y="66" fill="#8298ae" font-size="15">Y / m</text>
          <g v-for="vehicle in plottedVehicles" :key="vehicle.key">
            <circle :cx="vehicle.x" :cy="vehicle.y" r="31" fill="url(#world-glow)" />
            <circle :cx="vehicle.x" :cy="vehicle.y" r="10" fill="#52d6a0" stroke="#c4ffe5" stroke-width="2" />
            <circle :cx="vehicle.x" :cy="vehicle.y" r="3" fill="#f2fff9" />
            <text :x="vehicle.x + 15" :y="vehicle.y - 13" fill="#d7e8f6" font-size="15">{{ vehicle.label }}</text>
          </g>
          <text v-if="!plottedVehicles.length" x="500" y="260" fill="#71869c" font-size="20" text-anchor="middle">当前帧暂无有效地面位置</text>
          <text x="930" y="455" fill="#526a82" font-size="12" text-anchor="end">LOCAL FRAME</text>
        </svg>
        <div class="world-map-footer">
          <span><i class="legend-dot"></i> 当前跟踪目标</span>
          <span>坐标范围按当前帧观测自适应</span>
        </div>
      </div>

      <aside class="world-state-side">
        <div class="world-metrics">
          <div class="world-metric">
            <span>跟踪目标</span>
            <strong>{{ roadUsers.length }}</strong>
          </div>
          <div class="world-metric">
            <span>米制定位</span>
            <strong>{{ plottedVehicles.length }}<small> / {{ roadUsers.length }}</small></strong>
          </div>
          <div class="world-metric">
            <span>60 秒过线</span>
            <strong>{{ flowCount }}</strong>
          </div>
          <div class="world-metric">
            <span>当前排队</span>
            <strong>{{ queueCount }}</strong>
          </div>
        </div>

        <div class="world-state-details">
          <div class="detail-row"><span>数据源</span><b>{{ sourceLabel }}</b></div>
          <div class="detail-row"><span>摄像头 / 源 ID</span><b>{{ worldState?.cameras?.[0]?.camera_id || '—' }}</b></div>
          <div class="detail-row"><span>时间基准</span><b>{{ clockLabel }}</b></div>
          <div class="detail-row"><span>融合模式</span><b>单摄像头 · 未跨相机关联</b></div>
          <div class="detail-row"><span>信号相位</span><b class="detail-muted">尚未映射</b></div>
          <div class="detail-row"><span>位置协方差</span><b class="detail-muted">尚无实测模型</b></div>
        </div>

        <div class="world-quality" :class="isMetric ? 'quality-degraded' : 'quality-unavailable'">
          <span class="quality-indicator"></span>
          <div>
            <strong>{{ isMetric ? '空间态势：降级可用' : '空间态势：米制定位不可计算' }}</strong>
            <p>{{ worldState?.quality?.reason || '等待实时观测' }}</p>
          </div>
        </div>
      </aside>
    </div>
    <footer class="world-state-foot">
      <span>TRACK KEY = SOURCE ID + LOCAL TRACK ID</span>
      <span>单相机局部坐标 ≠ 统一路口坐标；本页不宣称多摄像头融合</span>
    </footer>
  </section>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  worldState: { type: Object, default: null }
})

const roadUsers = computed(() => props.worldState?.road_users || [])
const isMetric = computed(() => props.worldState?.coordinate_frame?.unit === 'm')
const plottedVehicles = computed(() => {
  const valid = roadUsers.value.filter(item =>
    Number.isFinite(Number(item?.position?.x)) &&
    Number.isFinite(Number(item?.position?.y))
  )
  if (!valid.length) return []
  const xs = valid.map(item => Number(item.position.x))
  const ys = valid.map(item => Number(item.position.y))
  let minX = Math.min(...xs), maxX = Math.max(...xs)
  let minY = Math.min(...ys), maxY = Math.max(...ys)
  if (maxX - minX < 8) { const mid = (maxX + minX) / 2; minX = mid - 4; maxX = mid + 4 }
  if (maxY - minY < 8) { const mid = (maxY + minY) / 2; minY = mid - 4; maxY = mid + 4 }
  const pad = 36
  return valid.map(item => ({
    key: item.track_key || String(item.local_track_id),
    label: item.local_track_id == null ? '—' : 'ID ' + item.local_track_id,
    x: 80 + pad + ((Number(item.position.x) - minX) / (maxX - minX)) * 770,
    y: 450 - pad - ((Number(item.position.y) - minY) / (maxY - minY)) * 330
  }))
})
const flowCount = computed(() => (props.worldState?.traffic?.flow_counts || [])
  .reduce((sum, row) => sum + (Number(row.count) || 0), 0))
const queueCount = computed(() => (props.worldState?.traffic?.queue_metrics || [])
  .reduce((sum, row) => sum + (Number(row.vehicles) || 0), 0))
const sourceLabel = computed(() => ({
  carla: 'CARLA 仿真相机',
  camera: '实时摄像头',
  video: '视频回放',
  stream: '视频流'
}[props.worldState?.source_type] || props.worldState?.source_type || '—'))
const clockLabel = computed(() => ({
  media: '视频媒体时间',
  capture: '设备采集时间',
  arrival: '服务端到达时间',
  simulation: '仿真时间',
  unknown: '未知'
}[props.worldState?.clock] || '未知'))
</script>

<style scoped>
.world-state-panel{padding:14px;border:1px solid #29394d;border-radius:13px;background:linear-gradient(145deg,#142438 0%,#101d2d 100%);box-shadow:0 12px 28px rgba(0,0,0,.16);color:#dce7f4}
.world-state-head{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;padding-bottom:14px;border-bottom:1px solid #29394d}
.world-state-kicker{font-size:9px;font-weight:800;letter-spacing:.15em;color:#7899b9}
.world-state-kicker span{display:inline-block;width:4px;height:4px;margin:0 7px 2px;border-radius:50%;background:#55d49c}
.world-state-head h2{margin:6px 0 3px;font-size:17px;font-weight:720;color:#edf4fc}
.world-state-head h2 small{margin-left:8px;font-size:10px;font-weight:600;color:#86a1bd}
.world-state-head p{margin:0;font-size:10px;color:#879bb1}
.world-state-badges{display:flex;gap:7px;flex-wrap:wrap;justify-content:flex-end}
.state-pill{padding:5px 8px;border:1px solid #344b63;border-radius:5px;font-size:9px;font-weight:750;letter-spacing:.08em;color:#9fb5cc;background:#172a3e}
.state-pill.is-live{color:#8de0b7;border-color:#285b4a;background:rgba(38,139,94,.12)}
.state-pill.is-degraded{color:#f0c98a;border-color:#6d5835;background:rgba(155,112,43,.12)}
.state-pill.is-muted{color:#9bacc0}
.world-state-grid{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(180px,.9fr);gap:10px;padding-top:12px}
.world-map-card{min-width:0;padding:12px;border:1px solid #263a50;border-radius:9px;background:#0d1927}
.world-map-meta,.world-map-footer{display:flex;justify-content:space-between;gap:10px;color:#7890a8;font-size:9px;letter-spacing:.08em}
.world-map-svg{display:block;width:100%;height:auto;max-height:260px;margin:8px auto}
.world-map-empty{display:flex;min-height:210px;align-items:center;justify-content:center;flex-direction:column;gap:8px;text-align:center;color:#8ea3b9}
.world-map-empty strong{font-size:13px;color:#d6e2ef}
.world-map-empty span{max-width:300px;font-size:10px;line-height:1.7}
.empty-mark{font-size:38px;color:#6687a7}
.world-map-footer{padding-top:7px;border-top:1px solid #203247;letter-spacing:0}
.world-map-footer span{display:flex;align-items:center;gap:6px}
.legend-dot{width:7px;height:7px;border-radius:50%;background:#52d6a0;box-shadow:0 0 9px rgba(82,214,160,.55)}
.world-state-side{display:flex;flex-direction:column;gap:10px}
.world-metrics{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.world-metric{padding:10px;border:1px solid #2a3d52;border-radius:8px;background:#17283b}
.world-metric span{display:block;margin-bottom:6px;color:#8da3ba;font-size:9px}
.world-metric strong{font-size:22px;line-height:1;color:#eff6fd;font-variant-numeric:tabular-nums}
.world-metric strong small{font-size:11px;color:#8ea3b8}
.world-state-details{padding:10px 12px;border:1px solid #2a3d52;border-radius:8px;background:#142438}
.detail-row{display:flex;justify-content:space-between;gap:10px;padding:6px 0;border-bottom:1px solid rgba(132,158,185,.12);font-size:10px}
.detail-row:last-child{border-bottom:0}
.detail-row span{color:#849ab1}
.detail-row b{color:#d8e5f2;text-align:right;font-weight:650}
.detail-row .detail-muted{color:#d6b77f}
.world-quality{display:flex;gap:9px;padding:10px 11px;border:1px solid #665334;border-radius:8px;background:rgba(125,91,36,.12)}
.world-quality.quality-unavailable{border-color:#60434a;background:rgba(125,51,62,.12)}
.quality-indicator{flex:0 0 7px;width:7px;height:7px;margin-top:4px;border-radius:50%;background:#e2b96f}
.quality-unavailable .quality-indicator{background:#d77d83}
.world-quality strong{font-size:10px;color:#e8cb91}
.quality-unavailable strong{color:#e7a1a6}
.world-quality p{margin:4px 0 0;color:#a9b8c8;font-size:9px;line-height:1.55}
.world-state-foot{display:flex;justify-content:space-between;gap:10px;margin-top:12px;padding-top:10px;border-top:1px solid #29394d;color:#6f879f;font-size:8px;letter-spacing:.05em}
@media(max-width:900px){.world-state-grid{grid-template-columns:1fr}.world-state-side{display:grid;grid-template-columns:1fr 1fr}.world-state-details{grid-row:span 2}}
@media(max-width:600px){.world-state-head,.world-state-foot{flex-direction:column}.world-state-side{display:flex}.world-state-head{gap:10px}}
</style>
