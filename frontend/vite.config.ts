// Tamas Lippenyi
// 2026-05-17
// lippi@lippi.hu
//
// Vite configuration for the Plex Retention Manager frontend.
// In dev mode, all /api/* requests are proxied to the FastAPI backend
// so the Vite dev server and the API can run side by side.

import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { fileURLToPath } from 'node:url'

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:7878',
        changeOrigin: true,
      },
      '/health': {
        target: 'http://localhost:7878',
        changeOrigin: true,
      },
    },
  },
  build: {
    outDir: 'dist',
    sourcemap: false,
  },
})
