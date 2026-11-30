import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('../views/LoginView.vue'),
      meta: { public: true, layout: 'none' }
    },
    {
      path: '/',
      name: 'Dashboard',
      component: () => import('../views/Dashboard.vue')
    },
    {
      path: '/violations',
      name: 'ViolationList',
      component: () => import('../views/ViolationList.vue')
    },
    {
      path: '/violations/:id',
      name: 'ViolationDetail',
      component: () => import('../views/ViolationDetail.vue')
    },
    {
      path: '/events',
      name: 'EventCenter',
      component: () => import('../views/EventCenter.vue')
    },
    {
      // 实时直播页（2026-10-03 由 DSH 新增）
      // 三栏裸眼 3D 布局：左=未违规车辆 / 中=视频处理效果 / 右=违规车辆
      path: '/live',
      name: 'LiveMonitor',
      component: () => import('../views/LiveMonitor.vue')
    },
    {
      path: '/events/:id',
      name: 'EventDetail',
      component: () => import('../views/EventDetail.vue')
    },
    {
      path: '/devices',
      name: 'DeviceList',
      component: () => import('../views/DeviceList.vue')
    },
    {
      path: '/appeals',
      name: 'AppealList',
      component: () => import('../views/AppealList.vue')
    },
    {
      path: '/ai-detect',
      name: 'AIDetect',
      component: () => import('../views/AIDetect.vue')
    },
    {
      path: '/ai-trace',
      name: 'AITrace',
      component: () => import('../views/AITrace.vue')
    },
    {
      // 兼容旧书签：旧版浏览器摄像头监测页不再作为主入口，统一进入固定摄像头监测中心。
      path: '/realtime',
      redirect: '/live'
    },
    {
      // 零硬件俯视数字孪生（2026-11-08 由 DSH 新增）
      path: '/twin',
      name: 'Twin2D',
      component: () => import('../views/Twin2D.vue')
    },
    {
      // 真实路口孪生 · SinD 轨迹真值（2026-11-21 新增）
      path: '/sind-twin',
      name: 'SindTwin',
      component: () => import('../views/SindTwin.vue')
    },
    {
      path: '/collab-stats',
      name: 'CollabStats',
      component: () => import('../views/CollabStats.vue')
    },
    {
      path: '/disagreements',
      name: 'DisagreementList',
      component: () => import('../views/DisagreementList.vue')
    },
    {
      path: '/quota',
      name: 'QuotaMonitor',
      component: () => import('../views/QuotaMonitor.vue')
    },
    {
      path: '/statistics',
      name: 'Statistics',
      component: () => import('../views/Statistics.vue')
    },
    {
      path: '/settings',
      name: 'Settings',
      component: () => import('../views/Settings.vue'),
      meta: { adminOnly: true }
    },
    {
      path: '/system-log',
      name: 'SystemLog',
      component: () => import('../views/SystemLog.vue'),
      meta: { adminOnly: true }
    },
    {
      path: '/about',
      name: 'About',
      component: () => import('../views/About.vue')
    }
  ]
})

// 全局守卫：未登录 → /login；admin 专属页 → 普通账号回首页
router.beforeEach((to) => {
  const auth = useAuthStore()

  // 公开页（登录页本身）放行；已登录访问登录页 → 踢回首页
  if (to.meta.public) {
    if (auth.isLoggedIn) return { name: 'Dashboard' }
    return true
  }

  // 未登录一律跳登录页，记下目标以便登录后回跳
  if (!auth.isLoggedIn) {
    return { name: 'Login', query: { redirect: to.fullPath } }
  }

  // admin 专属页：普通账号（role=operator）拦回首页
  if (to.meta.adminOnly && !auth.isAdmin) {
    return { name: 'Dashboard' }
  }

  return true
})

export default router