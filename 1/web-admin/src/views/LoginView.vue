<template>
  <div class="login-page">
    <div class="login-orbit login-orbit--one"></div>
    <div class="login-orbit login-orbit--two"></div>

    <div class="login-shell">
      <section class="login-brand-panel">
        <div class="login-brand">
          <div class="login-brand__mark"><el-icon><VideoCamera /></el-icon></div>
          <div>
            <div class="login-brand__name">智瞳灵声</div>
            <div class="login-brand__english">CITYGUARDIAN</div>
          </div>
        </div>

        <div class="login-hero">
          <div class="login-hero__eyebrow"><span></span> AI-POWERED TRAFFIC INTELLIGENCE</div>
          <h1>让道路感知更智能，<br />让每一次判定都有依据。</h1>
          <p>融合视觉识别、车辆追踪与云端推理，构建可追溯、可复核的智慧交通事件管理平台。</p>

          <div class="login-feature-list">
            <div class="login-feature">
              <span class="login-feature__icon"><el-icon><View /></el-icon></span>
              <div><strong>智能视觉识别</strong><small>道路视频分析与异常行为检测</small></div>
            </div>
            <div class="login-feature">
              <span class="login-feature__icon"><el-icon><Connection /></el-icon></span>
              <div><strong>证据链协同</strong><small>关键帧、事件信息与审核记录关联</small></div>
            </div>
            <div class="login-feature">
              <span class="login-feature__icon"><el-icon><DataAnalysis /></el-icon></span>
              <div><strong>数据态势分析</strong><small>多维统计与交通事件趋势洞察</small></div>
            </div>
          </div>
        </div>

        <div class="login-brand-footer">
          <span>视觉识别</span><i></i><span>云端推理</span><i></i><span>人机协同</span>
        </div>
      </section>

      <section class="login-form-panel">
        <div class="login-box">
          <div class="login-header">
            <div class="login-header__eyebrow">WELCOME BACK</div>
            <h2>登录管理平台</h2>
            <p>请输入您的账号信息以继续使用</p>
          </div>

          <el-form
            ref="formRef"
            :model="form"
            :rules="rules"
            size="large"
            @keyup.enter="handleLogin"
          >
            <el-form-item prop="username">
              <el-input
                v-model="form.username"
                placeholder="请输入用户名"
                :prefix-icon="User"
                clearable
              />
            </el-form-item>
            <el-form-item prop="password">
              <el-input
                v-model="form.password"
                type="password"
                placeholder="请输入密码"
                :prefix-icon="Lock"
                show-password
              />
            </el-form-item>
            <el-form-item>
              <el-button
                type="primary"
                :loading="loading"
                class="login-btn"
                @click="handleLogin"
              >
                {{ loading ? '正在验证身份…' : '登 录 系 统' }}
                <el-icon v-if="!loading"><ArrowRight /></el-icon>
              </el-button>
            </el-form-item>
          </el-form>

          <div class="login-security">
            <el-icon><Lock /></el-icon>
            <span>安全登录 · 访问权限由系统角色统一管理</span>
          </div>

          <div class="login-hint">
            <div class="login-hint__title">演示账号</div>
            <div class="login-hint__row"><span>管理员</span><code>admin / admin123</code></div>
            <div class="login-hint__row"><span>操作员</span><code>operator / operator123</code></div>
          </div>
        </div>
        <div class="login-copyright">© {{ currentYear }} 智瞳灵声 · 智慧交通管理平台</div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  User,
  Lock,
  VideoCamera,
  View,
  Connection,
  DataAnalysis,
  ArrowRight
} from '@element-plus/icons-vue'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()

const formRef = ref(null)
const loading = ref(false)
const currentYear = new Date().getFullYear()

const form = reactive({
  username: '',
  password: ''
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 3, message: '密码至少 3 位', trigger: 'blur' }
  ]
}

async function handleLogin() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    await auth.login(form.username, form.password)
    ElMessage.success('欢迎，' + (auth.user?.username || form.username))
    const redirect = route.query.redirect || '/'
    router.replace(redirect)
  } catch (err) {
    ElMessage.error(err.message || '登录失败，请检查用户名或密码')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped lang="scss">
.login-page {
  position: relative;
  display: grid;
  min-height: 100vh;
  overflow: hidden;
  place-items: center;
  padding: 40px 24px;
  background:
    radial-gradient(circle at 14% 16%, rgba(78, 140, 220, 0.2), transparent 26%),
    radial-gradient(circle at 86% 86%, rgba(43, 105, 183, 0.14), transparent 28%),
    #edf2f8;
}

.login-orbit {
  position: absolute;
  pointer-events: none;
  border: 1px solid rgba(52, 107, 178, 0.1);
  border-radius: 50%;
}

.login-orbit--one {
  top: -260px;
  left: -180px;
  width: 720px;
  height: 720px;
}

.login-orbit--two {
  right: -250px;
  bottom: -350px;
  width: 850px;
  height: 850px;
}

.login-shell {
  position: relative;
  z-index: 1;
  display: grid;
  width: min(1080px, 100%);
  min-height: 650px;
  overflow: hidden;
  grid-template-columns: minmax(0, 1.08fr) minmax(390px, 0.92fr);
  border: 1px solid rgba(255, 255, 255, 0.75);
  border-radius: 22px;
  background: #fff;
  box-shadow: 0 28px 80px rgba(28, 52, 82, 0.16);
}

.login-brand-panel {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  overflow: hidden;
  padding: 42px 48px 34px;
  color: #fff;
  background:
    radial-gradient(circle at 90% 18%, rgba(66, 139, 230, 0.28), transparent 30%),
    linear-gradient(145deg, #142b49 0%, #163b65 54%, #1d4d83 100%);

  &::before,
  &::after {
    position: absolute;
    right: -150px;
    bottom: 80px;
    width: 430px;
    height: 430px;
    content: '';
    pointer-events: none;
    border: 1px solid rgba(176, 211, 255, 0.12);
    border-radius: 50%;
  }

  &::after {
    right: -80px;
    bottom: 150px;
    width: 290px;
    height: 290px;
  }
}

.login-brand {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 14px;
}

.login-brand__mark {
  display: grid;
  width: 48px;
  height: 48px;
  place-items: center;
  font-size: 25px;
  border: 1px solid rgba(210, 231, 255, 0.28);
  border-radius: 15px;
  background: rgba(255, 255, 255, 0.12);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
}

.login-brand__name {
  font-size: 20px;
  font-weight: 750;
  letter-spacing: 0.08em;
}

.login-brand__english {
  margin-top: 3px;
  color: rgba(222, 237, 255, 0.54);
  font-size: 9px;
  letter-spacing: 0.22em;
}

.login-hero {
  position: relative;
  z-index: 1;
  max-width: 480px;
  margin: 56px 0 42px;
}

.login-hero__eyebrow {
  display: flex;
  align-items: center;
  gap: 9px;
  margin-bottom: 24px;
  color: #9fc8f8;
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.15em;

  span {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #62d6a1;
    box-shadow: 0 0 0 5px rgba(98, 214, 161, 0.12);
  }
}

.login-hero h1 {
  margin: 0;
  color: #fff;
  font-size: clamp(27px, 3vw, 36px);
  font-weight: 750;
  line-height: 1.45;
  letter-spacing: 0.015em;
}

.login-hero > p {
  max-width: 410px;
  margin: 18px 0 34px;
  color: rgba(224, 237, 252, 0.68);
  font-size: 13px;
  line-height: 1.9;
}

.login-feature-list {
  display: grid;
  gap: 18px;
}

.login-feature {
  display: flex;
  align-items: center;
  gap: 13px;

  strong,
  small {
    display: block;
  }

  strong {
    color: rgba(255, 255, 255, 0.92);
    font-size: 12px;
    font-weight: 650;
  }

  small {
    margin-top: 4px;
    color: rgba(213, 230, 250, 0.54);
    font-size: 10px;
  }
}

.login-feature__icon {
  display: grid;
  width: 36px;
  height: 36px;
  flex: none;
  place-items: center;
  color: #a9cefa;
  font-size: 17px;
  border: 1px solid rgba(179, 211, 248, 0.16);
  border-radius: 11px;
  background: rgba(255, 255, 255, 0.07);
}

.login-brand-footer {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 10px;
  color: rgba(207, 227, 250, 0.42);
  font-size: 10px;
  letter-spacing: 0.08em;

  i {
    width: 3px;
    height: 3px;
    border-radius: 50%;
    background: rgba(207, 227, 250, 0.38);
  }
}

.login-form-panel {
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 54px 52px 28px;
  background: #fff;
}

.login-box {
  width: 100%;
  max-width: 370px;
  margin: 0 auto;
}

.login-header {
  margin-bottom: 34px;

  h2 {
    margin: 8px 0 7px;
    color: #17263a;
    font-size: 25px;
    font-weight: 750;
    letter-spacing: -0.03em;
  }

  p {
    margin: 0;
    color: #8a97a9;
    font-size: 12px;
  }
}

.login-header__eyebrow {
  color: var(--zt-primary);
  font-size: 9px;
  font-weight: 750;
  letter-spacing: 0.2em;
}

.login-btn {
  display: flex;
  width: 100%;
  height: 46px;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-top: 6px;
  font-size: 13px;
  font-weight: 650;
  letter-spacing: 0.08em;
  border-radius: 9px;
  box-shadow: 0 7px 16px rgba(29, 78, 216, 0.18);
}

.login-security {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  margin-top: 8px;
  color: #9aa6b5;
  font-size: 10px;
}

.login-hint {
  margin-top: 34px;
  padding: 15px 16px;
  border: 1px solid #e8edf4;
  border-radius: 10px;
  background: #f8fafc;
}

.login-hint__title {
  margin-bottom: 10px;
  color: #68788d;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.06em;
}

.login-hint__row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 5px 0;
  color: #8995a5;
  font-size: 10px;

  code {
    color: #42536a;
    font-family: var(--zt-font-mono);
    font-size: 10px;
  }
}

.login-copyright {
  margin-top: 34px;
  color: #b0bac7;
  font-size: 10px;
  text-align: center;
}

@media (max-width: 820px) {
  .login-page {
    padding: 18px;
  }

  .login-shell {
    width: min(480px, 100%);
    min-height: 0;
    grid-template-columns: 1fr;
  }

  .login-brand-panel {
    min-height: 230px;
    padding: 26px 28px;
  }

  .login-hero {
    margin: 30px 0 10px;

    h1 {
      font-size: 24px;
    }

    > p,
    .login-feature-list,
    br {
      display: none;
    }
  }

  .login-brand-footer {
    display: none;
  }

  .login-form-panel {
    padding: 36px 28px 24px;
  }

  .login-copyright {
    margin-top: 24px;
  }
}

@media (max-width: 420px) {
  .login-form-panel {
    padding-right: 22px;
    padding-left: 22px;
  }
}
</style>