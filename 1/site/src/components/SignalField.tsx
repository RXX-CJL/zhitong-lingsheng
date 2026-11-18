import { useEffect, useRef } from 'react'

/**
 * 信号网络背景：节点 + 连线 + 沿路径流动的光点。
 * 纯 canvas 实现，不依赖第三方服务，无水印。
 * 视觉目标：像路口检测的轨迹网络，而不是通用的粒子特效。
 */
export function SignalField({ className = '' }: { className?: string }) {
  const ref = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    const canvas = ref.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches

    let w = 0
    let h = 0
    let dpr = 1
    let raf = 0

    type Node = { x: number; y: number; vx: number; vy: number }
    type Edge = { a: number; b: number }
    type Pulse = { from: number; to: number; t: number; speed: number; hue: number }

    let nodes: Node[] = []
    let edges: Edge[] = []
    let adj: number[][] = []
    let pulses: Pulse[] = []

    function build() {
      const rect = canvas!.getBoundingClientRect()
      w = rect.width
      h = rect.height
      dpr = Math.min(window.devicePixelRatio || 1, 2)
      canvas!.width = Math.round(w * dpr)
      canvas!.height = Math.round(h * dpr)
      ctx!.setTransform(dpr, 0, 0, dpr, 0, 0)

      const cols = Math.max(6, Math.round(w / 210))
      const rows = Math.max(4, Math.round(h / 190))
      nodes = []
      for (let r = 0; r < rows; r++) {
        for (let c = 0; c < cols; c++) {
          const jx = (Math.random() - 0.5) * w * 0.05
          const jy = (Math.random() - 0.5) * h * 0.07
          nodes.push({
            x: ((c + 0.5) / cols) * w + jx,
            y: ((r + 0.5) / rows) * h + jy,
            vx: (Math.random() - 0.5) * 0.05,
            vy: (Math.random() - 0.5) * 0.05,
          })
        }
      }

      // 只连距离足够近的节点，形成不规则网
      edges = []
      adj = nodes.map(() => [])
      const maxD = Math.hypot(w / cols, h / rows) * 1.45
      for (let i = 0; i < nodes.length; i++) {
        for (let j = i + 1; j < nodes.length; j++) {
          const d = Math.hypot(nodes[i].x - nodes[j].x, nodes[i].y - nodes[j].y)
          if (d < maxD) {
            edges.push({ a: i, b: j })
            adj[i].push(j)
            adj[j].push(i)
          }
        }
      }
      pulses = []
      const seed = Math.min(26, Math.round(edges.length / 8))
      for (let k = 0; k < seed; k++) pulses.push(makePulse())
    }

    function makePulse(): Pulse {
      const e = edges[Math.floor(Math.random() * edges.length)] ?? { a: 0, b: 1 }
      return {
        from: e.a,
        to: e.b,
        t: Math.random(),
        speed: 0.0035 + Math.random() * 0.006,
        hue: Math.random() < 0.25 ? 160 : 188,
      }
    }

    let last = performance.now()
    function frame(now: number) {
      const dt = Math.min(48, now - last)
      last = now

      ctx!.clearRect(0, 0, w, h)

      // 节点轻微漂移，让网不是死的
      if (!reduce) {
        for (const n of nodes) {
          n.x += n.vx * dt * 0.06
          n.y += n.vy * dt * 0.06
          if (n.x < 0 || n.x > w) n.vx *= -1
          if (n.y < 0 || n.y > h) n.vy *= -1
        }
      }

      // 连线
      ctx!.lineWidth = 1
      for (const e of edges) {
        const a = nodes[e.a]
        const b = nodes[e.b]
        const d = Math.hypot(a.x - b.x, a.y - b.y)
        const alpha = Math.max(0, 0.15 - d / (w + h) * 0.18)
        if (alpha <= 0.004) continue
        ctx!.strokeStyle = `rgba(126, 226, 246, ${alpha * 1.5})`
        ctx!.beginPath()
        ctx!.moveTo(a.x, a.y)
        ctx!.lineTo(b.x, b.y)
        ctx!.stroke()
      }

      // 节点
      for (const n of nodes) {
        ctx!.beginPath()
        ctx!.arc(n.x, n.y, 1.15, 0, Math.PI * 2)
        ctx!.fillStyle = 'rgba(160, 236, 250, 0.34)'
        ctx!.fill()
      }

      // 光点：走到头就换一条相邻边继续走
      for (const p of pulses) {
        if (!reduce) p.t += p.speed * (dt / 16.67)
        if (p.t >= 1) {
          p.t = 0
          p.from = p.to
          const next = adj[p.to]
          p.to = next.length ? next[Math.floor(Math.random() * next.length)] : p.from
        }
        const a = nodes[p.from]
        const b = nodes[p.to]
        if (!a || !b) continue
        const x = a.x + (b.x - a.x) * p.t
        const y = a.y + (b.y - a.y) * p.t
        const fade = Math.sin(Math.PI * p.t)

        const g = ctx!.createRadialGradient(x, y, 0, x, y, 16)
        g.addColorStop(0, `hsla(${p.hue}, 90%, 72%, ${0.8 * fade})`)
        g.addColorStop(1, `hsla(${p.hue}, 90%, 60%, 0)`)
        ctx!.fillStyle = g
        ctx!.beginPath()
        ctx!.arc(x, y, 16, 0, Math.PI * 2)
        ctx!.fill()

        ctx!.fillStyle = `hsla(${p.hue}, 95%, 88%, ${0.85 * fade})`
        ctx!.beginPath()
        ctx!.arc(x, y, 1.7, 0, Math.PI * 2)
        ctx!.fill()
      }

      raf = requestAnimationFrame(frame)
    }

    build()
    raf = requestAnimationFrame(frame)

    const ro = new ResizeObserver(() => {
      cancelAnimationFrame(raf)
      build()
      raf = requestAnimationFrame(frame)
    })
    ro.observe(canvas)

    return () => {
      cancelAnimationFrame(raf)
      ro.disconnect()
    }
  }, [])

  return <canvas ref={ref} className={className} aria-hidden />
}

export default SignalField
