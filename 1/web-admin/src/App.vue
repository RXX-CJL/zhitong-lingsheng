<template>
  <router-view v-if="isBareLayout" />
  <div v-else class="app-shell">
    <aside class="app-sidebar">
      <div class="brand">
        <div class="brand-mark"><el-icon><VideoCamera /></el-icon></div>
        <div class="brand-copy">
          <span class="brand-title">智瞳灵声</span>
          <span class="brand-caption">城市交通智能中枢</span>
        </div>
      </div>

      <div class="workspace-switcher">
        <span class="workspace-switcher__icon"><el-icon><Position /></el-icon></span>
        <span class="workspace-switcher__copy"><small>当前工作区</small><strong>道路交通 · 总控</strong></span>
      </div>

      <div class="sidebar-section-label">业务工作空间</div>
      <el-menu :default-active="currentRoute" router class="sidebar-menu">
        <el-menu-item index="/" title="综合总览"><el-icon><DataAnalysis /></el-icon><span>综合总览</span></el-menu-item>
        <el-menu-item index="/live" title="智能运行中心"><el-icon><Monitor /></el-icon><span>智能运行中心</span></el-menu-item>
        <el-menu-item index="/statistics" title="交通分析与优化"><el-icon><PieChart /></el-icon><span>交通分析与优化</span></el-menu-item>
        <el-menu-item index="/events" title="事件与智能研判"><el-icon><Bell /></el-icon><span>事件与智能研判</span></el-menu-item>
        <el-menu-item :index="systemWorkspacePath" title="系统管理"><el-icon><Setting /></el-icon><span>系统管理</span></el-menu-item>
      </el-menu>

      <div class="sidebar-footer">
        <div class="sidebar-footer__identity">
          <span class="sidebar-footer__dot"></span>
          <div><strong>智瞳灵声平台</strong><small>道路监测 · 事件处置</small></div>
        </div>
        <div class="sidebar-footer__version">城市道路交通事件管理</div>
      </div>
    </aside>

    <section class="app-workspace">
      <header class="app-topbar">
        <div class="topbar-context">
          <span class="topbar-breadcrumb">智瞳灵声 <span>/</span> {{ currentSectionLabel }}</span>
          <span class="topbar-title">{{ currentPageTitle }}</span>
        </div>
        <div class="topbar-right">
          <el-button v-if="route.path !== '/live'" class="topbar-live-action" size="small" type="primary" plain @click="router.push('/live')"><el-icon><Monitor /></el-icon> 智能运行中心</el-button>
          <div class="topbar-date"><el-icon><Calendar /></el-icon><span>{{ currentDateLabel }}</span></div>
          <div class="topbar-divider"></div>
          <el-dropdown @command="handleUserCommand">
            <button class="user-trigger" type="button">
              <span class="user-avatar"><el-icon><User /></el-icon></span>
              <span class="user-copy"><strong>{{ auth.displayName }}</strong><small>{{ auth.isAdmin ? '系统管理员' : '系统操作员' }}</small></span>
              <el-icon class="user-chevron"><ArrowDown /></el-icon>
            </button>
            <template #dropdown><el-dropdown-menu><el-dropdown-item command="logout">退出登录</el-dropdown-item></el-dropdown-menu></template>
          </el-dropdown>
        </div>
      </header>
      <main class="app-main"><router-view /></main>
    </section>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from './stores/auth'
import {
  VideoCamera,
  DataAnalysis,
  PieChart,
  Setting,
  Monitor,
  Bell,
  Position,
  User,
  Calendar,
  ArrowDown
} from '@element-plus/icons-vue'
const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const isBareLayout = computed(() => route.meta.layout === 'none')

const pageTitles = {
  '/': '综合总览',
  '/live': '智能运行中心',
  '/ai-detect': '智能识别工作台',
  '/twin': '道路数字孪生',
  '/sind-twin': '真实路口孪生',
  '/events': '事件与智能研判',
  '/violations': '违规记录管理',
  '/disagreements': 'AI 分歧审核',
  '/statistics': '交通分析与优化',
  '/settings': '系统设置',
  '/appeals': '申诉处理',
  '/devices': '设备管理',
  '/quota': '云端推理配额',
  '/system-log': '系统运行日志',
  '/about': '关于智瞳灵声'
}

const currentPageTitle = computed(() => {
  if (pageTitles[route.path]) return pageTitles[route.path]
  if (route.path.startsWith('/violations/')) return '违规证据详情'
  if (route.path.startsWith('/events/')) return '交通事件详情'
  return '业务管理'
})

const currentSectionLabel = computed(() => {
  const path = route.path
  if (path === '/') return '综合总览'
  if (path === '/live' || path === '/realtime' || path === '/ai-detect' || path === '/ai-trace' || path === '/twin') return '智能运行中心'
  if (path === '/statistics' || path === '/collab-stats' || path === '/sind-twin') return '交通分析与优化'
  if (path.startsWith('/events') || path.startsWith('/violations') || path === '/appeals' || path === '/disagreements') return '事件与智能研判'
  return '系统管理'
})

const systemWorkspacePath = computed(() => auth.isAdmin ? '/settings' : '/devices')

const currentDateLabel = new Intl.DateTimeFormat('zh-CN', {
  month: 'long',
  day: 'numeric',
  weekday: 'long'
}).format(new Date())

function handleUserCommand(command) {
  if (command === 'logout') {
    auth.logout()
    router.replace('/login')
  }
}

const subToMain = {
  '/live': '/live',
  '/ai-detect': '/live',
  '/ai-trace': '/live',
  '/twin': '/live',
  '/sind-twin': '/statistics',
  '/events': '/events',
  '/violations': '/events',
  '/appeals': '/events',
  '/disagreements': '/events',
  '/realtime': '/live',
  '/collab-stats': '/statistics',
  '/devices': '/settings',
  '/settings': '/settings',
  '/quota': '/settings',
  '/system-log': '/settings',
  '/about': '/settings'
}

const currentRoute = computed(() => {
  const path = route.path
  if (path === '/settings' || path === '/devices' || path === '/system-log' || path === '/quota' || path === '/about') return systemWorkspacePath.value
  for (const [sub, main] of Object.entries(subToMain)) {
    if (path === sub || path.startsWith(sub + '/')) return main
  }
  return path
})
</script>

<style scoped lang="scss">
.app-shell {
  display: flex;
  width: 100%;
  height: 100vh;
  min-height: 600px;
  overflow: hidden;
  background: var(--zt-bg);
}

.app-sidebar {
  position: relative;
  z-index: 2;
  display: flex;
  flex: 0 0 252px;
  flex-direction: column;
  width: 252px;
  padding: 26px 14px 18px;
  overflow-y: auto;
  color: #e8eef8;
  background:
    radial-gradient(circle at 12% 0%, rgba(44, 111, 190, 0.2), transparent 34%),
    linear-gradient(180deg, #14263e 0%, #101e31 54%, #0d192a 100%);
  box-shadow: 8px 0 28px rgba(16, 34, 56, 0.08);
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 10px 28px;
}

.brand-mark {
  display: grid;
  flex: none;
  width: 42px;
  height: 42px;
  place-items: center;
  color: #fff;
  font-size: 22px;
  border: 1px solid rgba(143, 190, 255, 0.32);
  border-radius: 13px;
  background: linear-gradient(145deg, #3278d5, #2050a2);
  box-shadow: 0 7px 18px rgba(31, 92, 177, 0.28);
}

.brand-copy {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 4px;
}

.brand-title {
  color: #fff;
  font-size: 18px;
  font-weight: 750;
  letter-spacing: 0.04em;
  white-space: nowrap;
}

.brand-caption {
  color: rgba(211, 226, 246, 0.56);
  font-size: 11px;
  letter-spacing: 0.08em;
  white-space: nowrap;
}

.sidebar-section-label {
  padding: 0 13px 10px;
  color: rgba(177, 198, 225, 0.42);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.12em;
}

.sidebar-section-label--spaced {
  margin-top: 22px;
}

.sidebar-menu {
  flex: 0 0 auto;
  min-height: 0;
  overflow-y: visible;
  border: 0;
  background: transparent;

  :deep(.el-menu-item) {
    height: 44px;
    margin: 3px 0;
    padding: 0 14px !important;
    color: rgba(220, 231, 245, 0.72);
    font-size: 13px;
    border-radius: 9px;
    transition: color 160ms ease, background 160ms ease, transform 160ms ease;

    .el-icon {
      margin-right: 12px;
      color: rgba(177, 201, 231, 0.68);
      font-size: 17px;
    }

    &:hover {
      color: #fff;
      background: rgba(255, 255, 255, 0.075);
    }

    &.is-active {
      color: #fff;
      font-weight: 650;
      background: linear-gradient(100deg, rgba(48, 116, 207, 0.34), rgba(40, 91, 157, 0.18));
      box-shadow: inset 3px 0 0 #65a6ff;

      .el-icon {
        color: #8fc0ff;
      }
    }
  }
}

.sidebar-footer {
  margin-top: auto;
  padding: 16px 10px 0;
  border-top: 1px solid rgba(211, 226, 246, 0.1);
}

.sidebar-footer__identity {
  display: flex;
  align-items: center;
  gap: 10px;

  strong,
  small {
    display: block;
  }

  strong {
    color: rgba(241, 246, 253, 0.9);
    font-size: 12px;
    font-weight: 600;
  }

  small {
    margin-top: 3px;
    color: rgba(177, 198, 225, 0.48);
    font-size: 10px;
  }
}

.sidebar-footer__dot {
  width: 8px;
  height: 8px;
  flex: none;
  border-radius: 50%;
  background: #55c78a;
  box-shadow: 0 0 0 4px rgba(85, 199, 138, 0.12);
}

.sidebar-footer__version {
  margin-top: 18px;
  color: rgba(177, 198, 225, 0.3);
  font-size: 9px;
  letter-spacing: 0.12em;

  span {
    padding: 0 4px;
  }
}

.app-workspace {
  display: flex;
  flex: 1;
  flex-direction: column;
  min-width: 0;
  height: 100%;
}

.app-topbar {
  display: flex;
  flex: none;
  align-items: center;
  justify-content: space-between;
  min-height: 76px;
  padding: 0 30px;
  background: rgba(255, 255, 255, 0.96);
  border-bottom: 1px solid var(--zt-border);
}

.topbar-context {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.topbar-kicker {
  color: #8a97a9;
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.16em;
}

.topbar-title {
  color: var(--zt-text);
  font-size: 17px;
  font-weight: 700;
  letter-spacing: -0.02em;
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 18px;
}

.topbar-date {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--zt-text-muted);
  font-size: 12px;

  .el-icon {
    font-size: 15px;
  }
}

.topbar-divider {
  width: 1px;
  height: 28px;
  background: var(--zt-border);
}

.user-trigger {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 8px;
  color: var(--zt-text);
  text-align: left;
  cursor: pointer;
  border: 0;
  border-radius: 10px;
  background: transparent;
  outline: none;
  transition: background 160ms ease;

  &:hover {
    background: #f4f7fb;
  }
}

.user-avatar {
  display: grid;
  width: 34px;
  height: 34px;
  place-items: center;
  color: var(--zt-primary);
  font-size: 16px;
  border: 1px solid #dce7fb;
  border-radius: 11px;
  background: #eff4ff;
}

.user-copy {
  display: flex;
  flex-direction: column;
  gap: 2px;

  strong {
    max-width: 130px;
    overflow: hidden;
    color: var(--zt-text);
    font-size: 12px;
    font-weight: 650;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  small {
    color: var(--zt-text-muted);
    font-size: 10px;
  }
}

.user-chevron {
  margin-left: 2px;
  color: #98a2b3;
  font-size: 12px;
}

.app-main {
  flex: 1;
  min-height: 0;
  overflow: auto;
  padding: 26px 30px 34px;
  background:
    radial-gradient(ellipse at 100% 0%, rgba(219, 232, 255, 0.32), transparent 32%),
    var(--zt-bg);
}

@media (max-width: 1100px) {
  .app-sidebar {
    flex-basis: 220px;
    width: 220px;
  }

  .app-topbar {
    padding-right: 22px;
    padding-left: 22px;
  }

  .app-main {
    padding-right: 22px;
    padding-left: 22px;
  }
}

@media (max-width: 820px) {
  .app-sidebar {
    flex-basis: 72px;
    width: 72px;
    padding-right: 8px;
    padding-left: 8px;
  }

  .brand {
    justify-content: center;
    padding-right: 0;
    padding-left: 0;
  }

  .brand-copy,
  .sidebar-section-label,
  .sidebar-footer {
    display: none;
  }

  .sidebar-menu :deep(.el-menu-item) {
    justify-content: center;
    padding: 0 !important;

    .el-icon {
      margin-right: 0;
      font-size: 19px;
    }

    span {
      display: none;
    }
  }

  .topbar-date,
  .topbar-divider {
    display: none;
  }

  .app-topbar {
    min-height: 68px;
    padding: 0 16px;
  }

  .app-main {
    padding: 18px 16px 26px;
  }
}

@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    scroll-behavior: auto !important;
    transition-duration: 0.01ms !important;
  }
}

/* Workspace shell: clear contextual navigation and a calmer B2B application frame */
.app-sidebar { flex-basis:248px; width:248px; padding:22px 13px 16px; color:#26364b; background:#f8fafc; border-right:1px solid #e5eaf1; box-shadow:5px 0 22px rgba(25,43,68,.025); }
.brand { padding-bottom:25px; }
.brand-mark { border-color:rgba(255,255,255,.28); background:linear-gradient(145deg,#285d9d,#17385f); box-shadow:0 7px 18px rgba(31,73,123,.2); }
.brand-title { color:#182b43; }
.brand-caption { color:#8795a7; }
.workspace-switcher { display:flex; align-items:center; gap:10px; margin:-8px 4px 25px; padding:10px; border:1px solid #e2e9f1; border-radius:11px; background:#fff; box-shadow:0 2px 8px rgba(26,46,72,.035); }
.workspace-switcher__icon { display:grid; width:30px; height:30px; flex:none; place-items:center; color:#315f95; border-radius:8px; background:#edf4fc; }
.workspace-switcher__copy { display:flex; min-width:0; flex:1; flex-direction:column; gap:2px; }
.workspace-switcher__copy small { color:#98a5b5; font-size:9px; }
.workspace-switcher__copy strong { overflow:hidden; color:#31445d; font-size:11px; font-weight:700; text-overflow:ellipsis; white-space:nowrap; }
.workspace-switcher__chevron { color:#9aa7b7; font-size:11px; }
.sidebar-section-label { color:#98a5b5; }
.sidebar-menu :deep(.el-menu-item) { color:#617187; border-radius:8px; }
.sidebar-menu :deep(.el-menu-item .el-icon) { color:#9aa8b8; }
.sidebar-menu :deep(.el-menu-item:hover) { color:#244f7d; background:#edf3fa; }
.sidebar-menu :deep(.el-menu-item.is-active) { color:#214f80; background:#e9f1fa; box-shadow:inset 3px 0 0 #4776ae; }
.sidebar-menu :deep(.el-menu-item.is-active .el-icon) { color:#4776ae; }
.sidebar-footer { border-top-color:#e3e9f0; }
.sidebar-footer__identity strong { color:#30445d; }
.sidebar-footer__identity small { color:#93a0b0; }
.sidebar-footer__dot { border-radius:3px; background:#4776ae; box-shadow:0 0 0 4px rgba(71,118,174,.1); }
.sidebar-footer__version { color:#9ba7b6; }
.app-topbar { min-height:72px; padding:0 32px; background:rgba(255,255,255,.94); border-bottom-color:#e7ecf2; backdrop-filter:blur(14px); }
.topbar-context { gap:3px; }
.topbar-breadcrumb { color:#8b98a9; font-size:10px; font-weight:650; letter-spacing:.04em; }
.topbar-breadcrumb span { padding:0 5px; color:#c0c9d4; }
.topbar-title { color:#172b44; font-size:16px; }
.topbar-live-action { margin-right:2px; }
.app-main { padding:28px 34px 40px; background:#f3f6fa; }
@media (max-width:1100px) { .app-main { padding:22px; } }
@media (max-width:820px) { .workspace-switcher { display:none; } .app-main { padding:18px 16px 26px; } }
</style>
