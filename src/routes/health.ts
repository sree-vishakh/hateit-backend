import { Router } from 'express';

export const healthRouter = Router();

healthRouter.get('/', (_req, res) => {
  return res.json({ status: 'ok', service: 'burnit-backend' });
});
