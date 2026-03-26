import { app } from './app.js';
import { env } from './config.js';

app.listen(env.PORT, () => {
  console.log(`Burnit backend listening on port ${env.PORT}`);
});
