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
    handler(req, res) {
      const requestId = req.requestId || randomUUID();
      res.set('X-Request-Id', requestId);
      res.status(429).json({
        success: false,
        error: {
          code: 'RATE_LIMITED',
          message: 'Too many requests; try again later.',
          details: [],
          requestId,
        },
      });
    },
  });
}

module.exports = createRateLimit;
