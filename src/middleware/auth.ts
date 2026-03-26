import { NextFunction, Request, Response } from 'express';
import { supabaseAdmin } from '../lib/supabase.js';

type AuthenticatedRequest = Request & {
  userId?: string;
};

export async function requireAuth(req: AuthenticatedRequest, res: Response, next: NextFunction) {
  const authHeader = req.header('Authorization');
  const token = authHeader?.replace('Bearer ', '');

  if (!token) {
    return res.status(401).json({ error: 'Missing Authorization bearer token' });
  }

  const { data, error } = await supabaseAdmin.auth.getUser(token);

  if (error || !data.user) {
    return res.status(401).json({ error: 'Invalid or expired token' });
  }

  req.userId = data.user.id;
  return next();
}

export type { AuthenticatedRequest };
