import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';
export default defineConfig({ plugins: [react()], worker: { format: 'es' }, build: { target: 'es2022', chunkSizeWarningLimit: 1200, rollupOptions: { output: { manualChunks: id => /classics\.json/.test(id) ? 'strecken' : /node_modules.(@firebase|firebase)/.test(id) ? 'firebase' : undefined } } } });
