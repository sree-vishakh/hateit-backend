import { Router } from 'express';
import { z } from 'zod';
import { requireAuth, type AuthenticatedRequest } from '../middleware/auth.js';
import { supabaseAdmin } from '../lib/supabase.js';

const createPostSchema = z.object({
  content: z.string().min(1).max(300)
});

export const postsRouter = Router();

postsRouter.get('/', async (_req, res) => {
  const { data, error } = await supabaseAdmin
    .from('posts')
    .select('id, content, user_id, created_at')
    .order('created_at', { ascending: false })
    .limit(50);

  if (error) {
    return res.status(500).json({ error: error.message });
  }

  return res.json({ posts: data });
});

postsRouter.post('/', requireAuth, async (req: AuthenticatedRequest, res) => {
  const parsed = createPostSchema.safeParse(req.body);
  if (!parsed.success) {
    return res.status(400).json({ error: parsed.error.flatten() });
  }

  const { content } = parsed.data;

  const { data, error } = await supabaseAdmin
    .from('posts')
    .insert({ user_id: req.userId, content })
    .select('id, content, user_id, created_at')
    .single();

  if (error) {
    return res.status(400).json({ error: error.message });
  }

  return res.status(201).json({ post: data });
});
