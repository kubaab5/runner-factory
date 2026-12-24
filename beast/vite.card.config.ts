import { defineConfig } from 'vite';
import { renameSync } from 'fs';
export default defineConfig({
  base: './', publicDir: 'card-public',
  build: { outDir: 'dist-card', target: 'es2020', rollupOptions: { input: 'card.html' } },
  plugins: [{ name: 'index', closeBundle() { renameSync('dist-card/card.html', 'dist-card/index.html'); } }],
});
