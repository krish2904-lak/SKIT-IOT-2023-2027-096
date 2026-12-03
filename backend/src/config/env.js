const path = require('node:path');
const dotenv = require('dotenv');

dotenv.config({ path: path.resolve(__dirname, '../../.env') });

function integerSetting(name, fallback, minimum, maximum) {
  const value = Number(process.env[name] || fallback);
  if (!Number.isInteger(value) || value < minimum || value > maximum) {
    throw new Error(`${name} must be an integer between ${minimum} and ${maximum}`);
  }
  return value;
}

const port = Number(process.env.PORT || 5000);
const aiServiceTimeoutMs = Number(process.env.AI_SERVICE_TIMEOUT_MS || 10000);
const aiServiceUrl = process.env.AI_SERVICE_URL || 'http://127.0.0.1:8000';
const nodeEnv = process.env.NODE_ENV || 'development';
const corsOriginsSetting = process.env.CORS_ORIGINS;
const corsOrigins = (corsOriginsSetting || 'http://localhost:5173,http://127.0.0.1:5173')
  .split(',')
  .map((origin) => origin.trim())
  .filter(Boolean);

if (!Number.isInteger(port) || port < 1 || port > 65535) {
  throw new Error('PORT must be an integer between 1 and 65535');
}

if (!Number.isInteger(aiServiceTimeoutMs) || aiServiceTimeoutMs < 1000 || aiServiceTimeoutMs > 60000) {
  throw new Error('AI_SERVICE_TIMEOUT_MS must be an integer between 1000 and 60000');
}

const parsedAiServiceUrl = new URL(aiServiceUrl);
if (!['http:', 'https:'].includes(parsedAiServiceUrl.protocol) || parsedAiServiceUrl.username || parsedAiServiceUrl.password) {
  throw new Error('AI_SERVICE_URL must be an HTTP(S) URL without embedded credentials');
}

if (corsOrigins.some((origin) => {
  if (origin === '*') return true;
  try {
    const parsedOrigin = new URL(origin);
    return !['http:', 'https:'].includes(parsedOrigin.protocol) || parsedOrigin.origin !== origin;
  } catch (_error) {
    return true;
  }
})) {
  throw new Error('CORS_ORIGINS must contain exact HTTP(S) origins without paths or wildcards');
}

const jwtSecret = process.env.JWT_SECRET || '';
if (nodeEnv === 'production') {
  if (Buffer.byteLength(jwtSecret, 'utf8') < 32) {
    throw new Error('JWT_SECRET must contain at least 32 UTF-8 bytes in production');
  }
  if (!corsOriginsSetting || corsOrigins.length === 0) {
    throw new Error('CORS_ORIGINS must be explicitly configured in production');
  }
}

module.exports = Object.freeze({
  port,
  nodeEnv,
  mongodbUri: process.env.MONGODB_URI || '',
  jwtSecret,
  jwtIssuer: process.env.JWT_ISSUER || '',
  jwtAudience: process.env.JWT_AUDIENCE || '',
  aiServiceUrl: aiServiceUrl.replace(/\/+$/, ''),
  aiServiceTimeoutMs,
  readinessTimeoutMs: integerSetting('READINESS_TIMEOUT_MS', 2000, 100, 10000),
  apiRateLimitWindowMs: integerSetting('API_RATE_LIMIT_WINDOW_MS', 15 * 60 * 1000, 1000, 24 * 60 * 60 * 1000),
  apiRateLimitMax: integerSetting('API_RATE_LIMIT_MAX', 120, 1, 100000),
  resumeRateLimitMax: integerSetting('RESUME_RATE_LIMIT_MAX', 10, 1, 10000),
  trustProxyHops: integerSetting('TRUST_PROXY_HOPS', 0, 0, 10),
  corsOrigins,
});