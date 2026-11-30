import { defineStore } from 'pinia'
import { ElMessage } from 'element-plus'

const TOKEN_KEY = 'zhitong_token'
const USER_KEY = 'zhitong_user'

function readStoredUser() {
  try {
    const raw = localStorage.getItem(USER_KEY)
    return raw ? JSON.parse(raw) : null
  } catch {
    return null
  }
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem(TOKEN_KEY) || '',
    user: readStoredUser(),
    returnTo: '' // 登录前想去的路径，登录成功后跳回
  }),
  getters: {
    isLoggedIn: (state) => Boolean(state.token),
    isAdmin: (state) => state.user?.role === 'admin',
    displayName: (state) => state.user?.name || state.user?.username || '未登录'
  },
  actions: {
    /** 调 /api/auth/login 换 token，存起来。失败抛错由调用方提示。 */
    async login(username, password) {
      const params = new URLSearchParams()
      params.append('username', username)
      params.append('password', password)
      const resp = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: params
      })
      if (!resp.ok) {
        // 后端 401 detail 是「用户名或密码错误」，直接透传给用户看
        let detail = '登录失败'
        try {
          const err = await resp.json()
          detail = err.detail || detail
        } catch { /* 忽略非 JSON 错误体 */ }
        throw new Error(detail)
      }
      const data = await resp.json()
      this.token = data.access_token
      this.user = data.user
      localStorage.setItem(TOKEN_KEY, this.token)
      localStorage.setItem(USER_KEY, JSON.stringify(this.user))
      return data
    },
    /** 清空本地登录态。logout: true 时给一句提示。 */
    logout(silent = false) {
      this.token = ''
      this.user = null
      localStorage.removeItem(TOKEN_KEY)
      localStorage.removeItem(USER_KEY)
      if (!silent) ElMessage.success('已退出登录')
    },
    /** 想去某页但没登录 → 记下来，登录后跳回。 */
    setReturnTo(path) {
      this.returnTo = path
    },
    /** 登录成功后取回目标路径并清空。 */
    popReturnTo() {
      const p = this.returnTo || '/'
      this.returnTo = ''
      return p
    }
  }
})
