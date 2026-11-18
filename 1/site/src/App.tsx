import { motion } from 'motion/react'
import { SignalField } from './components/SignalField'
import {
  Activity,
  ArrowRight,
  ArrowUpRight,
  Camera,
  Gauge,
  GitBranch,
  Radio,
  Timer,
} from 'lucide-react'
import { useEffect, useRef, useState } from 'react'

const STREAM_URL = 'http://localhost:8001/api/realtime/stream'

const rise = {
  hidden: { opacity: 0, y: 26 },
  show: { opacity: 1, y: 0, transition: { duration: 0.9, ease: 'easeOut' as const } },
}

type RuleStatus = 'live' | 'exp'

const RULES: { key: string; name: string; en: string; how: string; status: RuleStatus }[] = [
  { key: 'R01', name: '闯红灯', en: 'red_light', how: '灯态为红时轨迹越过停止线', status: 'live' },
  { key: 'R02', name: '逆行', en: 'wrong_way', how: '轨迹方向与车道方向夹角 > 150°', status: 'live' },
  { key: 'R03', name: '违规停车', en: 'illegal_parking', how: '停在标注禁停区内超过阈值时长', status: 'live' },
  { key: 'R04', name: '压线行驶', en: 'lane_departure', how: '车身中心持续落在车道线一侧', status: 'live' },
  { key: 'R05', name: '超速', en: 'speeding', how: '反投影换算车速超过路段限速', status: 'live' },
  { key: 'R06', name: '抢黄灯', en: 'running_yellow', how: '黄灯亮起后仍越过停止线', status: 'live' },
  { key: 'R07', name: '违规掉头', en: 'illegal_turn', how: '车头方向突变超过 150°', status: 'exp' },
  { key: 'R08', name: '未礼让行人', en: 'pedestrian_crossing', how: '人车轨迹交汇且车辆未减速', status: 'exp' },
]

function Stat({ value, unit, label }: { value: string; unit?: string; label: string }) {
  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-baseline gap-1.5">
        <span className="text-[34px] font-light leading-none tracking-[-0.03em] text-ink tabular-nums">
          {value}
        </span>
        {unit && <span className="text-[12px] text-muted">{unit}</span>}
      </div>
      <span className="text-[11px] tracking-[0.14em] text-muted uppercase">{label}</span>
    </div>
  )
}

function Capability({
  icon,
  index,
  title,
  desc,
}: {
  icon: React.ReactNode
  index: string
  title: string
  desc: string
}) {
  return (
    <motion.div
      variants={rise}
      className="group relative overflow-hidden rounded-2xl border border-line bg-white/[0.025] p-8 transition-colors duration-300 hover:border-line-2 hover:bg-white/[0.045]"
    >
      <div className="pointer-events-none absolute -right-16 -top-16 h-40 w-40 rounded-full bg-accent/[0.07] blur-3xl transition-opacity duration-500 group-hover:bg-accent/[0.13]" />
      <div className="mb-10 flex items-center justify-between">
        <span className="text-accent/80">{icon}</span>
        <span className="font-mono text-[11px] tracking-[0.2em] text-muted/70">{index}</span>
      </div>
      <h3 className="mb-3 text-[17px] font-medium tracking-[-0.01em] text-ink">{title}</h3>
      <p className="text-[13px] leading-[1.9] text-ink-2/80">{desc}</p>
    </motion.div>
  )
}

function App() {
  // ?noanim=1 用于截图与自动化校验：跳过入场动画，让内容直接处于终态。
  const noAnim =
    typeof window !== 'undefined' &&
    new URLSearchParams(window.location.search).has('noanim')
  const enter = noAnim ? (false as const) : ('hidden' as const)

  const [streamOk, setStreamOk] = useState(noAnim)
  const [scrolled, setScrolled] = useState(false)
  const heroRef = useRef<HTMLDivElement>(null)

  // multipart/x-mixed-replace 的 <img> 在部分浏览器里不触发 onLoad，
  // 用超时兜底，避免背景永远停在透明态。
  useEffect(() => {
    const t = window.setTimeout(() => setStreamOk(true), 2200)
    return () => window.clearTimeout(t)
  }, [])

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 24)
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  return (
    <div className="min-h-screen bg-void text-ink">
      {/* ---------- 导航 ---------- */}
      <header
        className={`fixed inset-x-0 top-0 z-50 transition-all duration-500 ${
          scrolled
            ? 'border-b border-line bg-void/70 backdrop-blur-xl'
            : 'border-b border-transparent'
        }`}
      >
        <div className="mx-auto flex h-[72px] w-full max-w-[1700px] items-center px-10">
          <div className="flex items-center gap-2.5">
            <div className="grid h-7 w-7 place-items-center rounded-lg bg-gradient-to-br from-accent to-signal text-[12px] font-semibold text-void">
              智
            </div>
            <span className="text-[14px] font-medium tracking-[0.02em]">智瞳灵声</span>
          </div>

          <nav className="ml-14 hidden items-center gap-9 text-[13px] text-ink-2/75 md:flex">
            {['能力', '识别', '流程', '进度', '演示'].map((item) => (
              <a
                key={item}
                href={`#${item}`}
                className="transition-colors duration-200 hover:text-ink"
              >
                {item}
              </a>
            ))}
          </nav>

          <div className="ml-auto flex items-center gap-5">
            <span className="hidden font-mono text-[11px] tracking-[0.16em] text-muted lg:block">
              TRAFFIC SIGNAL INTELLIGENCE
            </span>
            <a
              href="#联系"
              className="group inline-flex items-center gap-1.5 rounded-full border border-line-2 px-4 py-2 text-[12.5px] text-ink transition-colors duration-200 hover:border-accent/50 hover:text-accent"
            >
              联系我们
              <ArrowUpRight
                size={13}
                className="transition-transform duration-200 group-hover:-translate-y-0.5 group-hover:translate-x-0.5"
              />
            </a>
          </div>
        </div>
      </header>

      {/* ---------- Hero ---------- */}
      <section ref={heroRef} className="relative h-screen min-h-[720px] w-full overflow-hidden">
        {/* 实时画面做底，压暗后只留一点流动感 */}
        <img
          src={STREAM_URL}
          alt=""
          aria-hidden
          width={960}
          height={432}
          onLoad={() => setStreamOk(true)}
          onError={() => setStreamOk(false)}
          className={`absolute inset-0 h-full w-full object-cover transition-opacity duration-[1200ms] ${
            streamOk ? 'opacity-[0.5]' : 'opacity-0'
          }`}
        />

        {/* 冷色光斑 */}
        <div className="pointer-events-none absolute inset-0 overflow-hidden">
          <div className="blob-a absolute -left-[12%] top-[-18%] h-[62vw] w-[62vw] rounded-full bg-[#1d5f8a]/25 blur-[140px]" />
          <div className="blob-b absolute -right-[16%] bottom-[-24%] h-[54vw] w-[54vw] rounded-full bg-[#1b7f6a]/20 blur-[150px]" />
        </div>

        <div className="grid-veil absolute inset-0" />

        {/* 遮罩：上深下深，中间透气 */}
        <div className="pointer-events-none absolute inset-0 bg-gradient-to-b from-void via-void/35 to-void" />
        <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(120%_90%_at_50%_20%,transparent_18%,rgba(5,6,10,0.62)_78%)]" />
        {/* 左侧文字区压暗，保证可读性 */}
        <div className="pointer-events-none absolute inset-0 bg-gradient-to-r from-void via-void/55 to-transparent" />

        {/* 扫描线 */}
        <div className="pointer-events-none absolute inset-x-0 top-0 h-[1px] overflow-hidden">
          <div className="scanline h-[180px] w-full bg-gradient-to-b from-transparent via-accent/[0.16] to-transparent" />
        </div>

        <div className="relative z-10 mx-auto flex h-full w-full max-w-[1700px] flex-col justify-center px-10 pb-24">
          <motion.div initial={enter} animate="show" variants={{ show: { transition: { staggerChildren: 0.1 } } }}>
            <motion.div variants={rise} className="mb-8 flex items-center gap-3">
              <span className="relative flex h-1.5 w-1.5">
                <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-signal opacity-60" />
                <span className="relative inline-flex h-1.5 w-1.5 rounded-full bg-signal" />
              </span>
              <span className="font-mono text-[11px] tracking-[0.22em] text-ink-2/70">
                宁夏理工学院 · 大学生创新项目
              </span>
            </motion.div>

            <motion.h1
              variants={rise}
              className="max-w-[13em] text-[clamp(44px,4.9vw,82px)] font-normal leading-[1.14] tracking-[-0.02em]"
            >
              让信号灯
              <br />
              <span className="bg-gradient-to-r from-ink via-ink to-accent/70 bg-clip-text text-transparent">
                跟着车流走
              </span>
            </motion.h1>

            <motion.p
              variants={rise}
              className="mt-9 max-w-[38em] text-[14.5px] leading-[2] text-ink-2/75"
            >
              用路口已有的摄像头，采集流量、还原排队、给出配时建议。
              不换设备，不动线路 —— 让每一个没有预算的路口，也能拥有数据驱动的信号优化。
            </motion.p>

            <motion.div variants={rise} className="mt-12 flex items-center gap-4">
              <a
                href="#演示"
                className="group inline-flex items-center gap-2 rounded-full bg-ink px-6 py-3 text-[13.5px] font-medium text-void transition-transform duration-200 hover:-translate-y-0.5"
              >
                查看实时演示
                <ArrowRight size={15} className="transition-transform duration-200 group-hover:translate-x-1" />
              </a>
              <a
                href="#能力"
                className="inline-flex items-center gap-2 rounded-full border border-line-2 px-6 py-3 text-[13.5px] text-ink-2 transition-colors duration-200 hover:border-accent/40 hover:text-ink"
              >
                了解方案
              </a>
            </motion.div>
          </motion.div>
        </div>

        {/* 底部数据条 */}
        <div className="absolute inset-x-0 bottom-0 z-10 border-t border-line/70 bg-void/30 backdrop-blur-md">
          <div className="mx-auto grid w-full max-w-[1700px] grid-cols-2 gap-y-6 px-10 py-6 md:grid-cols-4">
            <Stat value="960" unit="p" label="检测分辨率" />
            <Stat value="12" unit="fps" label="实时检测帧率" />
            <Stat value="6" unit="类" label="支持的视频源" />
            <Stat value="0" unit="元" label="额外硬件投入" />
          </div>
        </div>
      </section>

      {/* ---------- 能力 ---------- */}
      <section id="能力" className="relative isolate mx-auto w-full max-w-[1700px] px-10 py-32">
        {/* 动态背景：自绘信号网络，无第三方水印 */}
        <div className="pointer-events-none absolute inset-0 -z-10 overflow-hidden">
          <div className="absolute inset-0 opacity-90 [mask-image:radial-gradient(58%_62%_at_50%_44%,#000_10%,transparent_82%)]">
            <SignalField className="h-full w-full" />
          </div>
          <div className="absolute inset-0 bg-gradient-to-b from-void/70 via-void/25 to-void" />
        </div>
        <motion.div
          initial={enter}
          whileInView="show"
          viewport={{ once: true, margin: '-120px' }}
          variants={{ show: { transition: { staggerChildren: 0.09 } } }}
        >
          <motion.div variants={rise} className="mb-16 flex items-end justify-between gap-10">
            <div>
              <span className="mb-5 block font-mono text-[11px] tracking-[0.22em] text-muted">
                01 — CAPABILITY
              </span>
              <h2 className="text-[clamp(30px,3vw,44px)] font-extralight leading-[1.2] tracking-[-0.03em]">
                三件事，把路口变成数据
              </h2>
            </div>
            <p className="hidden max-w-[26em] text-[13px] leading-[1.95] text-ink-2/60 lg:block">
              从看见，到看懂，再到给出建议。每一步都建立在同一条视频链路上，
              不依赖额外传感器，也不修改路口现有设备。
            </p>
          </motion.div>

          <div className="grid grid-cols-1 gap-5 md:grid-cols-3">
            <Capability
              icon={<Camera size={20} strokeWidth={1.5} />}
              index="PERCEIVE"
              title="感知"
              desc="多模型串联检测车辆、行人与信号灯，跨帧跟踪给每个目标稳定编号，输出可回溯的轨迹。"
            />
            <Capability
              icon={<Gauge size={20} strokeWidth={1.5} />}
              index="ANALYZE"
              title="分析"
              desc="从轨迹反推真实速度与排队长度，按车道、按时段统计流量，形成配时优化的输入。"
            />
            <Capability
              icon={<GitBranch size={20} strokeWidth={1.5} />}
              index="ADVISE"
              title="建议"
              desc="以经典配时模型给出周期与绿信比方案，在 CARLA 中做对照实验，量化延误变化。"
            />
          </div>
        </motion.div>
      </section>

      {/* ---------- 违规识别 ---------- */}
      <section id="识别" className="relative border-y border-line/70 bg-deep/30">
        <div className="mx-auto w-full max-w-[1700px] px-10 py-32">
          <motion.div
            initial={enter}
            whileInView="show"
            viewport={{ once: true, margin: '-120px' }}
            variants={rise}
            className="mb-16 flex flex-col justify-between gap-6 md:flex-row md:items-end"
          >
            <div>
              <span className="mb-5 block font-mono text-[11px] tracking-[0.22em] text-muted">
                02 — RULES
              </span>
              <h2 className="text-[clamp(30px,3vw,44px)] font-extralight leading-[1.2] tracking-[-0.03em]">
                八类行为，逐条可查
              </h2>
            </div>
            <p className="max-w-[26em] text-[13px] leading-[1.95] text-ink-2/60">
              每条规则只依赖几何与轨迹，不靠车牌、不加传感器。
              判据写死在校验过的代码里，任何一条触发都能回放当时的轨迹。
            </p>
          </motion.div>

          <div className="grid grid-cols-1 gap-px overflow-hidden rounded-2xl border border-line bg-line/60 sm:grid-cols-2 lg:grid-cols-4">
            {RULES.map((r) => (
              <motion.div
                key={r.key}
                variants={rise}
                className="group relative bg-void/70 p-7 transition-colors duration-300 hover:bg-white/[0.035]"
              >
                <div className="mb-9 flex items-center justify-between">
                  <span className="font-mono text-[11px] tracking-[0.18em] text-muted/70">{r.key}</span>
                  <span
                    className={`inline-flex items-center gap-1.5 rounded-full border px-2 py-0.5 font-mono text-[9.5px] tracking-[0.12em] ${
                      r.status === 'live'
                        ? 'border-signal/25 text-signal/80'
                        : 'border-warn/25 text-warn/80'
                    }`}
                  >
                    <i
                      className={`h-1 w-1 rounded-full ${
                        r.status === 'live' ? 'bg-signal' : 'bg-warn'
                      }`}
                    />
                    {r.status === 'live' ? 'LIVE' : 'EXP'}
                  </span>
                </div>

                <div className="mb-1.5 text-[17px] font-medium tracking-[-0.01em] text-ink">{r.name}</div>
                <div className="mb-4 font-mono text-[10.5px] tracking-[0.1em] text-muted/60">{r.en}</div>
                <p className="text-[12.5px] leading-[1.8] text-ink-2/60">{r.how}</p>
              </motion.div>
            ))}
          </div>

          <motion.p
            variants={rise}
            initial={enter}
            whileInView="show"
            viewport={{ once: true }}
            className="mt-7 text-[11.5px] text-muted/60"
          >
            LIVE = 已接入主链路并实测；EXP = 判据已实现，尚缺场景输入，默认不判。
          </motion.p>
        </div>
      </section>

      {/* ---------- 流程 ---------- */}
      <section id="流程" className="relative border-y border-line/70 bg-deep/40">
        <div className="mx-auto w-full max-w-[1700px] px-10 py-28">
          <motion.div
            initial={enter}
            whileInView="show"
            viewport={{ once: true, margin: '-100px' }}
            variants={rise}
          >
            <span className="mb-5 block font-mono text-[11px] tracking-[0.22em] text-muted">
              03 — PIPELINE
            </span>
            <h2 className="mb-20 text-[clamp(30px,3vw,44px)] font-extralight leading-[1.2] tracking-[-0.03em]">
              一条链路，从画面到方案
            </h2>
          </motion.div>

          <div className="grid grid-cols-1 gap-px overflow-hidden rounded-2xl border border-line bg-line/60 md:grid-cols-4">
            {[
              { n: '01', t: '接入', d: 'RTSP / HTTP / USB / 视频文件', i: <Radio size={17} strokeWidth={1.5} /> },
              { n: '02', t: '检测', d: '多模型并行，逐帧输出目标与轨迹', i: <Camera size={17} strokeWidth={1.5} /> },
              { n: '03', t: '统计', d: '流量、排队、延误按车道聚合', i: <Activity size={17} strokeWidth={1.5} /> },
              { n: '04', t: '建议', d: '配时方案 + 仿真对照验证', i: <Timer size={17} strokeWidth={1.5} /> },
            ].map((s) => (
              <motion.div
                key={s.n}
                variants={rise}
                className="group bg-void/60 p-8 transition-colors duration-300 hover:bg-white/[0.03]"
              >
                <div className="mb-12 flex items-center justify-between">
                  <span className="text-accent/70">{s.i}</span>
                  <span className="font-mono text-[11px] tracking-[0.2em] text-muted/60">{s.n}</span>
                </div>
                <div className="mb-2 text-[15px] font-medium">{s.t}</div>
                <div className="text-[12.5px] leading-[1.85] text-ink-2/60">{s.d}</div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* ---------- 进度 ---------- */}
      <section id="进度" className="relative mx-auto w-full max-w-[1700px] px-10 py-32">
        <motion.div
          initial={enter}
          whileInView="show"
          viewport={{ once: true, margin: '-120px' }}
          variants={rise}
          className="mb-16 flex flex-col justify-between gap-6 md:flex-row md:items-end"
        >
          <div>
            <span className="mb-5 block font-mono text-[11px] tracking-[0.22em] text-muted">
              04 — PROGRESS
            </span>
            <h2 className="text-[clamp(30px,3vw,44px)] font-extralight leading-[1.2] tracking-[-0.03em]">
              做到哪一步了
            </h2>
          </div>
          <p className="max-w-[24em] text-[13px] leading-[1.95] text-ink-2/60">
            「已完成」里每一项都能在系统里点开验证；「进行中」写清楚做到哪一步，不含糊。
          </p>
        </motion.div>

        <div className="grid grid-cols-1 gap-px overflow-hidden rounded-2xl border border-line bg-line/60 md:grid-cols-3">
          {[
            {
              label: '已完成',
              tone: 'text-signal',
              dot: 'bg-signal',
              items: [
                '检测与跟踪链路，960p / 12fps 稳定运行',
                '八类行为规则，六类已接入主链路',
                '事件落库与 H.264 回放',
                '管理端 20 个页面',
                '车牌识别接入（hyperlpr3）',
                'GPU 推理加速，单帧 174ms',
              ],
            },
            {
              label: '进行中',
              tone: 'text-accent',
              dot: 'bg-accent',
              items: [
                '车道级流量与排队长度统计',
                '配时建议模型（Webster 单点起步）',
                '项目官网与演示环境',
                '事件规则文档同步',
              ],
            },
            {
              label: '下一步',
              tone: 'text-muted',
              dot: 'bg-muted',
              items: [
                'CARLA 对照实验，量化延误变化',
                '真实路口数据校准参数',
                '校园 / 园区小范围验证',
                '论文与专利材料整理',
              ],
            },
          ].map((col) => (
            <motion.div key={col.label} variants={rise} className="bg-void/70 p-8">
              <div className="mb-7 flex items-center gap-2">
                <i className={`h-1.5 w-1.5 rounded-full ${col.dot}`} />
                <span className="font-mono text-[11px] tracking-[0.18em] text-muted">{col.label}</span>
              </div>
              <ul className="space-y-3.5">
                {col.items.map((it) => (
                  <li key={it} className="flex gap-3 text-[13px] leading-[1.75] text-ink-2/75">
                    <span className={`mt-[9px] h-px w-3 flex-none ${col.dot} opacity-50`} />
                    <span>{it}</span>
                  </li>
                ))}
              </ul>
            </motion.div>
          ))}
        </div>

        {/* 时间轴 */}
        <motion.div
          initial={enter}
          whileInView="show"
          viewport={{ once: true }}
          variants={rise}
          className="mt-14"
        >
          <div className="relative h-px w-full bg-line">
            <div className="absolute inset-y-0 left-0 w-[58%] bg-gradient-to-r from-accent/50 to-accent" />
            <div className="absolute -top-[3px] left-[58%] h-[7px] w-[7px] -translate-x-1/2 rounded-full bg-accent shadow-[0_0_12px_rgba(111,227,242,0.8)]" />
          </div>
          <div className="mt-5 flex justify-between font-mono text-[10.5px] tracking-[0.16em] text-muted/70">
            <span>2026.05 立项</span>
            <span className="text-accent/80">2026.11 中期</span>
            <span>2027.05 结题</span>
          </div>
        </motion.div>
      </section>

      {/* ---------- 演示 ---------- */}
      <section id="演示" className="relative mx-auto w-full max-w-[1700px] px-10 py-32">
        <motion.div
          initial={enter}
          whileInView="show"
          viewport={{ once: true, margin: '-120px' }}
          variants={rise}
          className="mb-14 flex flex-col justify-between gap-6 md:flex-row md:items-end"
        >
          <div>
            <span className="mb-5 block font-mono text-[11px] tracking-[0.22em] text-muted">
              05 — LIVE
            </span>
            <h2 className="text-[clamp(30px,3vw,44px)] font-extralight leading-[1.2] tracking-[-0.03em]">
              系统此刻看到的
            </h2>
          </div>
          <p className="max-w-[24em] text-[13px] leading-[1.95] text-ink-2/60">
            下面这条流来自真实运行中的检测服务，不是录屏。
            框、编号与计数都在实时更新。
          </p>
        </motion.div>

        <motion.div
          initial={noAnim ? false : { opacity: 0, y: 40 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: '-100px' }}
          transition={{ duration: 1, ease: 'easeOut' }}
          className="relative overflow-hidden rounded-2xl border border-line bg-surface"
        >
          <div className="flex items-center gap-2 border-b border-line px-5 py-3">
            <span className="h-2 w-2 rounded-full bg-signal/80" />
            <span className="font-mono text-[10.5px] tracking-[0.16em] text-muted">
              /api/realtime/stream
            </span>
            <span className="ml-auto font-mono text-[10.5px] tracking-[0.16em] text-muted/70">
              {streamOk ? 'LIVE' : 'NO SIGNAL'}
            </span>
          </div>
          <div className="relative aspect-[20/9] w-full bg-black">
            <img
              src={STREAM_URL}
              alt="实时检测画面"
              width={960}
              height={432}
              className={`h-full w-full object-cover ${streamOk ? 'opacity-100' : 'opacity-0'}`}
            />
            {!streamOk && (
              <div className="absolute inset-0 grid place-items-center text-[13px] text-muted">
                等待检测服务启动 · 请先运行 start-all.bat
              </div>
            )}
          </div>
        </motion.div>
      </section>

      {/* ---------- 页脚 ---------- */}
      <footer id="联系" className="border-t border-line/70">
        <div className="mx-auto w-full max-w-[1700px] px-10 py-20">
          <div className="flex flex-col justify-between gap-12 md:flex-row">
            <div>
              <div className="mb-4 flex items-center gap-2.5">
                <div className="grid h-7 w-7 place-items-center rounded-lg bg-gradient-to-br from-accent to-signal text-[12px] font-semibold text-void">
                  智
                </div>
                <span className="text-[14px] font-medium">智瞳灵声</span>
              </div>
              <p className="max-w-[26em] text-[12.5px] leading-[1.9] text-ink-2/55">
                基于视觉识别的路口流量分析与信号配时优化。
                宁夏理工学院 · 电气信息工程学院。
              </p>
            </div>

            <div className="flex gap-16 text-[12.5px] text-ink-2/60">
              <div className="flex flex-col gap-3">
                <span className="mb-1 font-mono text-[10.5px] tracking-[0.18em] text-muted">文档</span>
                <a href="#能力" className="transition-colors hover:text-ink">方案</a>
                <a href="#流程" className="transition-colors hover:text-ink">流程</a>
                <a href="#演示" className="transition-colors hover:text-ink">演示</a>
              </div>
              <div className="flex flex-col gap-3">
                <span className="mb-1 font-mono text-[10.5px] tracking-[0.18em] text-muted">联系</span>
                <a href="mailto:520c13j14l@gmail.com" className="transition-colors hover:text-ink">邮箱</a>
                <span className="text-muted/70">宁夏 · 石嘴山</span>
              </div>
            </div>
          </div>

          <div className="mt-16 flex flex-col justify-between gap-3 border-t border-line/60 pt-7 text-[11px] text-muted/60 md:flex-row">
            <span>© 2026 智瞳灵声</span>
            <span className="font-mono tracking-[0.14em]">BUILT FOR INTERSECTIONS WITHOUT BUDGET</span>
          </div>
        </div>
      </footer>
    </div>
  )
}

export default App
