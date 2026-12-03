const { randomUUID } = require('node:crypto');
const { rateLimit } = require('express-rate-limit');

function createRateLimit({ windowMs, limit, skipHealth = false }) {
  return rateLimit({
    windowMs,
    limit,
    standardHeaders: 'draft-8',
    legacyHeaders: false,
    skip: skipHealth
      ? (req) => req.path === '/health' || req.path.startsWith('/health/')
      : undefined,
    handler(_req, res) {
      res.status(429).json({
        success: false,
        error: {
          code: 'RATE_LIMITED',
          message: 'Too many requests; try again later.',
          details: [],
          requestId: randomUUID(),
        },
      });
    },
  });
}

module.exports = createRateLimit;
