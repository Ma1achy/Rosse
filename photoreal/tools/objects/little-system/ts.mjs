// Lets node read the shared TypeScript as it stands: a name without an ending means the .ts beside it.
import { registerHooks } from 'node:module';
registerHooks({ resolve(name, ctx, next) { try { return next(name, ctx); } catch (e) { if (name.startsWith('.') && !name.endsWith('.ts')) return next(name + '.ts', ctx); throw e; } } });
