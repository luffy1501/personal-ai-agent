import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/query': 'http://localhost:8001',
      '/mcp': 'http://localhost:8001',
      '/memory': 'http://localhost:8001',
      '/ingest': 'http://localhost:8001',
      '/drive': 'http://localhost:8001',
      '/auth': 'http://localhost:8001',
    }
  },
  resolve: {
    alias: {
      "@": "/src",
    },
  },
})
