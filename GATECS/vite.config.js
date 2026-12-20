import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PRIVATE_STUDY_DIR = path.resolve(__dirname, '../private-study');

/**
 * Dev-only Vite middleware serving user's local private study overlays and PDF diagram crops
 * from ../private-study on localhost only. Never runs during `vite build` or `vite preview`,
 * keeping private study materials strictly excluded from Git tracking and dist/ artifacts.
 */
function privateStudyLocalPlugin() {
  return {
    name: 'gateos-private-study-local-only',
    apply: 'serve',
    configureServer(server) {
      server.middlewares.use('/__private-study', (req, res, next) => {
        const host = String(req.headers.host || '').split(':')[0].toLowerCase();
        if (host && host !== 'localhost' && host !== '127.0.0.1' && host !== '[::1]') {
          res.statusCode = 403;
          res.end('Private study mode is restricted to localhost only.');
          return;
        }

        const urlPath = (req.url || '/').split('?')[0];
        const overlayFileMap = {
          '/linear-algebra.json': 'linear-algebra-private.json',
          '/probability-stats.json': 'probability-stats-private.json',
          '/calculus.json': 'calculus-private.json',
          '/discrete-math.json': 'discrete-math-private.json',
          '/digital-logic.json': 'digital-logic-private.json',
        };
        if (overlayFileMap[urlPath]) {
          const jsonPath = path.join(PRIVATE_STUDY_DIR, 'overlays', overlayFileMap[urlPath]);
          if (!fs.existsSync(jsonPath)) {
            res.statusCode = 404;
            res.setHeader('Content-Type', 'application/json');
            res.end(JSON.stringify({ available: false, overlays: [] }));
            return;
          }
          res.setHeader('Content-Type', 'application/json; charset=utf-8');
          res.setHeader('Cache-Control', 'no-store');
          res.end(fs.readFileSync(jsonPath, 'utf8'));
          return;
        }

        const diagMatch = urlPath.match(/^\/diagrams\/([a-z0-9-]+\.png)$/i);
        if (diagMatch) {
          const filePath = path.join(PRIVATE_STUDY_DIR, 'diagrams', diagMatch[1]);
          if (!fs.existsSync(filePath)) {
            res.statusCode = 404;
            res.end('Diagram not found');
            return;
          }
          res.setHeader('Content-Type', 'image/png');
          res.setHeader('Cache-Control', 'no-store');
          fs.createReadStream(filePath).pipe(res);
          return;
        }

        next();
      });
    },
  };
}

export default defineConfig({
  plugins: [react(), tailwindcss(), privateStudyLocalPlugin()],
});
