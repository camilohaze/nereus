import checker from 'vite-plugin-checker'
import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  const target = env.VITE_PROXY_TARGET || 'http://localhost:8000'
  return {
    plugins: [react()],
    server: {
      host: true,
      port: 5173,
      proxy: {
        // API principal FastAPI
        '/api': {
          target,
          changeOrigin: true,
          secure: false,
          ws: true
        },
        // websockets/telemetría si aplica
        '/ws': {
          target,
          changeOrigin: true,
          ws: true
        }
      }
    },
    preview: {
      port: 4173
    }
  }
})
