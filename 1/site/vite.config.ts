import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  // 官网固定 5174，避免和 web-admin 的 5173 抢端口
  server: { port: 5174 },
  preview: { port: 5174 },
})
