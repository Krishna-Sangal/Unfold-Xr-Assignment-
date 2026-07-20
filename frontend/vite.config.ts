import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      // Covers POST /chat  AND  DELETE /chat/{session_id}
      '/chat':        { target: 'http://localhost:8000', changeOrigin: true },
      '/work-orders': { target: 'http://localhost:8000', changeOrigin: true },
      '/health':      { target: 'http://localhost:8000', changeOrigin: true },
      '/me':          { target: 'http://localhost:8000', changeOrigin: true },
    },
  },
})

