import { Router } from 'express';
import { z } from 'zod';
import { supabasePublic } from '../lib/supabase.js';

const signUpSchema = z.object({
  email: z.string().email(),
  password: z.string().min(8)
});

const signInSchema = z.object({
  email: z.string().email(),
  password: z.string().min(8)
});

export const authRouter = Router();

authRouter.post('/signup', async (req, res) => {
  const parsed = signUpSchema.safeParse(req.body);
  if (!parsed.success) {
    return res.status(400).json({ error: parsed.error.flatten() });
  }

  const { email, password } = parsed.data;
  const { data, error } = await supabasePublic.auth.signUp({ email, password });

  if (error) {
    return res.status(400).json({ error: error.message });
  }

  return res.status(201).json({
    user: data.user,
    session: data.session,
    message: 'Signup successful. Check your email if confirmation is enabled.'
  });
});

authRouter.post('/signin', async (req, res) => {
  const parsed = signInSchema.safeParse(req.body);
  if (!parsed.success) {
    return res.status(400).json({ error: parsed.error.flatten() });
  }

  const { email, password } = parsed.data;
  const { data, error } = await supabasePublic.auth.signInWithPassword({ email, password });

  if (error) {
    return res.status(401).json({ error: error.message });
  }

  return res.json({ user: data.user, session: data.session });
});
