import cors from 'cors';
import express from 'express';
import { env } from './config.js';
import { healthRouter } from './routes/health.js';
import { authRouter } from './routes/auth.js';
import { postsRouter } from './routes/posts.js';

export const app = express();

app.use(
  cors({
    origin: env.CORS_ORIGIN,
    credentials: true
  })
);
app.use(express.json());

app.get('/', (_req, res) => {
  return res.json({
    name: 'Burnit backend API',
    docs: '/api/health',
    routes: ['/api/auth/signup', '/api/auth/signin', '/api/posts']
  });
});

app.use('/api/health', healthRouter);
app.use('/api/auth', authRouter);
app.use('/api/posts', postsRouter);

app.use((err: unknown, _req: express.Request, res: express.Response, _next: express.NextFunction) => {
  console.error(err);
  return res.status(500).json({ error: 'Internal server error' });
});
