<template>
  <div class="traffic-assistant">
    <Transition name="assistant-pop">
      <section v-if="open" class="assistant-panel" aria-label="灵瞳助手快捷面板">
        <header class="assistant-panel__head">
          <div class="assistant-brand">
            <span class="assistant-avatar">
              <svg viewBox="0 0 48 48" role="img" aria-hidden="true">
                <path d="M24 5v5" stroke="#F59E0B" stroke-width="3" stroke-linecap="round" />
                <circle cx="24" cy="4" r="3" fill="#FDBA74" />
                <rect x="8" y="12" width="32" height="27" rx="10" fill="#F28C28" />
                <rect x="12" y="17" width="24" height="15" rx="6" fill="#FFF7ED" />
                <circle cx="19" cy="24.5" r="2.4" fill="#26364A" />
                <circle cx="29" cy="24.5" r="2.4" fill="#26364A" />
                <path d="M20 29h8" stroke="#26364A" stroke-width="2" stroke-linecap="round" />
                <path d="M5 22v7M43 22v7" stroke="#D97706" stroke-width="3" stroke-linecap="round" />
                <path d="M17 39v3M31 39v3" stroke="#D97706" stroke-width="3" stroke-linecap="round" />
              </svg>
            </span>
            <span class="assistant-brand__copy">
              <strong>灵瞳助手</strong>
              <small>TRAFFIC COPILOT</small>
            </span>
          </div>
          <button class="assistant-close" type="button" aria-label="关闭助手" @click="open = false">×</button>
        </header>

        <div class="assistant-welcome">
          <span class="assistant-status"><i></i> 情境感知 · 快捷协作</span>
          <h3>{{ welcomeTitle }}</h3>
          <p>{{ welcomeDescription }}</p>
        </div>
        <div class="assistant-context"><span>当前所在</span><strong>{{ currentSection }}</strong></div>
        <div class="assistant-insight">
          <div class="assistant-insight__title"><span>✦</span> 当前页面提示</div>
          <p>{{ contextTip }}</p>
        </div>
        <div class="assistant-actions">
          <button v-for="action in suggestedActions" :key="action.path" type="button" class="assistant-action" @click="navigate(action.path)">
            <span :class="['assistant-action__icon', `assistant-action__icon--${action.tone}`]">{{ action.symbol }}</span>
            <span><strong>{{ action.title }}</strong><small>{{ action.description }}</small></span>
            <b>›</b>
          </button>
        </div>
        <footer class="assistant-disclaimer">
          <span class="assistant-lock">✦</span>
          <span><strong>辅助入口预览</strong><br />当前提供快捷导航；自然语言问答、事件总结等 AI 能力需在模型服务接入后启用。</span>
        </footer>
      </section>
    </Transition>

    <button
      class="assistant-launcher"
      type="button"
      :aria-expanded="open"
      aria-label="打开灵瞳助手"
      @click="open = !open"
    >
      <span class="assistant-launcher__robot">
        <svg viewBox="0 0 48 48" aria-hidden="true">
          <path d="M24 5v5" stroke="#F59E0B" stroke-width="3" stroke-linecap="round" />
          <circle cx="24" cy="4" r="3" fill="#FDBA74" />
          <rect x="8" y="12" width="32" height="27" rx="10" fill="#F28C28" />
          <rect x="12" y="17" width="24" height="15" rx="6" fill="#FFF7ED" />
          <circle cx="19" cy="24.5" r="2.4" fill="#26364A" />
          <circle cx="29" cy="24.5" r="2.4" fill="#26364A" />
          <path d="M20 29h8" stroke="#26364A" stroke-width="2" stroke-linecap="round" />
          <path d="M5 22v7M43 22v7" stroke="#D97706" stroke-width="3" stroke-linecap="round" />
          <path d="M17 39v3M31 39v3" stroke="#D97706" stroke-width="3" stroke-linecap="round" />
        </svg>
      </span>
      <span class="assistant-launcher__label">{{ open ? '收起助手' : '灵瞳助手' }}</span>
      <i class="assistant-launcher__ping"></i>
    </button>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const open = ref(false)
const route = useRoute()
const router = useRouter()

const currentSection = computed(() => {
  const path = route.path
  if (path.startsWith('/live')) return '实时监测中心'
  if (path.startsWith('/ai-detect')) return '智能识别工作台'
  if (path.startsWith('/events/')) return '交通事件详情'
  if (path.startsWith('/events')) return '交通事件中心'
  if (path.startsWith('/violations/')) return '违规事件详情'
  if (path.startsWith('/violations')) return '违规事件管理'
  if (path.startsWith('/disagreements')) return 'AI 分歧审核'
  if (path.startsWith('/devices')) return '设备管理'
  if (path.startsWith('/statistics')) return '统计分析'
  return '交通态势总览'
})

const welcomeTitle = computed(() => {
  if (route.path.startsWith('/live')) return '先确认监控链路是否正常'
  if (route.path.startsWith('/ai-detect')) return '选择合适的识别入口'
  if (route.path.startsWith('/violations/')) return '先核验事实，再形成结论'
  if (route.path.startsWith('/disagreements')) return '这里需要人工判断'
  return '你好，需要我协助什么？'
})

const welcomeDescription = computed(() => {
  if (route.path.startsWith('/live')) return '关注视频源、推理状态和告警变化，确保监测数据可信。'
  if (route.path.startsWith('/ai-detect')) return '单张图片或短视频可在本页分析，长视频请使用实时监测。'
  if (route.path.startsWith('/violations/')) return '结合原始证据、模型结果和审核记录进行复核。'
  if (route.path.startsWith('/disagreements')) return '模型意见不一致时，不自动替代人工审核。'
  return '我会根据你当前所在的工作区，提供更直接的操作入口。'
})

const contextTip = computed(() => {
  if (route.path.startsWith('/live')) return '采集 FPS 与推理 FPS 含义不同；若推理年龄持续升高，应先检查处理链路，而不是只看画面是否流畅。'
  if (route.path.startsWith('/ai-detect')) return '上传分析适合单张图片和短视频；整段长视频建议进入实时监测，按文件路径接入。'
  if (route.path.startsWith('/violations/')) return '重点核对事件时间、车辆/车牌信息、关键帧和模型输出。AI 结果是辅助意见，最终结论由审核人员确认。'
  if (route.path.startsWith('/disagreements')) return '优先检查模型分歧原因、各自置信度与原始证据；信息不足时应保留待复核状态。'
  if (route.path.startsWith('/events')) return '从事件列表进入详情，沿时间线检查检测记录与证据材料。'
  return '先处理待审核事项，再查看实时监测与设备状态。所有建议均以页面实际数据为准。'
})

const suggestedActions = computed(() => {
  const path = route.path
  if (path.startsWith('/live')) return [
    { path: '/ai-detect', title: '打开智能识别', description: '进行单张或短视频 AI 分析', symbol: '✦', tone: 'blue' },
    { path: '/violations', title: '查看违规记录', description: '核对检测结果与审核状态', symbol: '!', tone: 'orange' }
  ]
  if (path.startsWith('/ai-detect')) return [
    { path: '/live', title: '进入实时监测', description: '测试长视频与持续检测', symbol: '◉', tone: 'blue' },
    { path: '/disagreements', title: '查看分歧审核', description: '处理模型意见不一致的记录', symbol: '◇', tone: 'violet' }
  ]
  if (path.startsWith('/violations/')) return [
    { path: '/violations', title: '返回违规列表', description: '继续处理其他待审核记录', symbol: '≡', tone: 'blue' },
    { path: '/disagreements', title: '查看 AI 分歧', description: '检查需要人工判断的结果', symbol: '◇', tone: 'violet' }
  ]
  if (path.startsWith('/disagreements')) return [
    { path: '/violations', title: '打开违规管理', description: '查看完整事件记录', symbol: '≡', tone: 'blue' },
    { path: '/live', title: '查看实时监测', description: '回到道路监控工作台', symbol: '◉', tone: 'orange' }
  ]
  return [
    { path: '/live', title: '查看实时监测', description: '检查视频源与检测状态', symbol: '◉', tone: 'blue' },
    { path: '/violations', title: '处理待复核事件', description: '查看违规记录与证据详情', symbol: '!', tone: 'orange' },
    { path: '/disagreements', title: '查看 AI 分歧审核', description: '定位需要人工判断的结果', symbol: '◇', tone: 'violet' }
  ]
})

function navigate(path) {
  open.value = false
  if (route.path !== path) router.push(path)
}
</script>
<style scoped lang="scss">
.traffic-assistant {
  position: fixed;
  right: 28px;
  bottom: 26px;
  z-index: 1200;
  display: flex;
  align-items: flex-end;
  flex-direction: column;
  gap: 14px;
  font-family: var(--zt-font-ui);
}

.assistant-launcher {
  position: relative;
  display: flex;
  align-items: center;
  gap: 9px;
  min-height: 54px;
  padding: 7px 16px 7px 8px;
  color: #fff;
  cursor: pointer;
  border: 1px solid rgba(255, 255, 255, .72);
  border-radius: 999px;
  background: linear-gradient(135deg, #f59b3d, #e87922);
  box-shadow: 0 9px 26px rgba(196, 105, 28, .28), 0 2px 6px rgba(16, 24, 40, .12);
  transition: transform 180ms ease, box-shadow 180ms ease;
}
.assistant-launcher:hover {
  transform: translateY(-3px);
  box-shadow: 0 13px 30px rgba(196, 105, 28, .34), 0 3px 8px rgba(16, 24, 40, .14);
}
.assistant-launcher__robot {
  display: grid;
  width: 38px;
  height: 38px;
  place-items: center;
  border-radius: 50%;
  background: #fff7ed;
}
.assistant-launcher__robot svg { width: 34px; height: 34px; }
.assistant-launcher__label { font-size: 13px; font-weight: 700; letter-spacing: .02em; }
.assistant-launcher__ping {
  position: absolute;
  top: 4px;
  right: 5px;
  width: 8px;
  height: 8px;
  border: 2px solid #fff;
  border-radius: 50%;
  background: #35b779;
}

.assistant-panel {
  width: 352px;
  overflow: hidden;
  border: 1px solid #e6eaf0;
  border-radius: 18px;
  background: #fff;
  box-shadow: 0 22px 60px rgba(15, 32, 54, .2), 0 4px 12px rgba(15, 32, 54, .08);
}
.assistant-panel__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 18px;
  color: #fff;
  background: linear-gradient(115deg, #172b45, #243e5c);
}
.assistant-brand { display: flex; align-items: center; gap: 10px; }
.assistant-avatar {
  display: grid;
  width: 42px;
  height: 42px;
  place-items: center;
  border: 1px solid rgba(255,255,255,.32);
  border-radius: 13px;
  background: rgba(255,255,255,.12);
}
.assistant-avatar svg { width: 34px; height: 34px; }
.assistant-brand__copy { display: flex; flex-direction: column; gap: 3px; }
.assistant-brand__copy strong { font-size: 15px; font-weight: 750; }
.assistant-brand__copy small { color: rgba(226,237,250,.58); font-size: 9px; letter-spacing: .16em; }
.assistant-close {
  width: 30px;
  height: 30px;
  color: rgba(255,255,255,.76);
  cursor: pointer;
  border: 0;
  border-radius: 8px;
  background: rgba(255,255,255,.1);
  font-size: 22px;
  line-height: 1;
}
.assistant-close:hover { color: #fff; background: rgba(255,255,255,.2); }

.assistant-welcome { padding: 18px 20px 14px; }
.assistant-status {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 8px;
  color: #a85a18;
  border-radius: 999px;
  background: #fff4e8;
  font-size: 10px;
  font-weight: 700;
}
.assistant-status i { width: 6px; height: 6px; border-radius: 50%; background: #ed963b; }
.assistant-welcome h3 { margin: 12px 0 5px; color: #1c2d42; font-size: 17px; }
.assistant-welcome p { color: #7b8797; font-size: 12px; line-height: 1.6; }

.assistant-context {
  display: flex;
  justify-content: space-between;
  margin: 0 20px 12px;
  padding: 10px 12px;
  border: 1px solid #edf0f4;
  border-radius: 9px;
  background: #f8fafc;
  font-size: 11px;
}
.assistant-context span { color: #8792a2; }
.assistant-context strong { color: #34465d; font-weight: 650; }

.assistant-insight {
  margin: 0 20px 13px;
  padding: 11px 12px;
  border: 1px solid #f4dfc9;
  border-radius: 10px;
  background: linear-gradient(135deg, #fffaf4, #fff);
}
.assistant-insight__title { display: flex; align-items: center; gap: 6px; color: #a85a18; font-size: 11px; font-weight: 750; }
.assistant-insight__title span { color: #e58b31; font-size: 14px; }
.assistant-insight p { margin: 6px 0 0; color: #6f7784; font-size: 10px; line-height: 1.65; }

.assistant-actions { display: flex; flex-direction: column; gap: 7px; padding: 0 14px 15px; }
.assistant-action {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 10px;
  text-align: left;
  cursor: pointer;
  border: 1px solid #edf0f4;
  border-radius: 10px;
  background: #fff;
  transition: border-color 160ms ease, background 160ms ease, transform 160ms ease;
}
.assistant-action:hover { transform: translateX(2px); border-color: #c8d8f4; background: #f8fbff; }
.assistant-action > span:nth-child(2) { display: flex; flex: 1; flex-direction: column; gap: 3px; }
.assistant-action strong { color: #27394f; font-size: 12px; font-weight: 700; }
.assistant-action small { color: #8792a2; font-size: 10px; }
.assistant-action b { color: #a2adba; font-size: 20px; font-weight: 400; }
.assistant-action__icon {
  display: grid;
  flex: none;
  width: 32px;
  height: 32px;
  place-items: center;
  border-radius: 9px;
  font-size: 16px;
  font-weight: 800;
}
.assistant-action__icon--blue { color: #245bb5; background: #edf4ff; }
.assistant-action__icon--orange { color: #c66b1c; background: #fff2e4; }
.assistant-action__icon--violet { color: #7250b5; background: #f3efff; }

.assistant-disclaimer {
  display: flex;
  gap: 9px;
  padding: 12px 18px 14px;
  color: #8a95a4;
  border-top: 1px solid #f0f2f5;
  background: #fbfcfd;
  font-size: 10px;
  line-height: 1.55;
}
.assistant-disclaimer strong { color: #596a7e; font-size: 10px; }
.assistant-lock { color: #d98534; font-size: 15px; }

.assistant-pop-enter-active, .assistant-pop-leave-active { transition: opacity 160ms ease, transform 180ms ease; }
.assistant-pop-enter-from, .assistant-pop-leave-to { opacity: 0; transform: translateY(10px) scale(.98); }

@media (max-width: 600px) {
  .traffic-assistant { right: 14px; bottom: 14px; }
  .assistant-panel { width: min(352px, calc(100vw - 28px)); }
}
@media (prefers-reduced-motion: reduce) {
  .assistant-launcher, .assistant-action, .assistant-pop-enter-active, .assistant-pop-leave-active { transition: none; }
}
</style>