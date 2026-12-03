const env = require('../config/env');
const { isDatabaseConnected } = require('../config/database');

function getHealth(_req, res, next) {
  if (!isDatabaseConnected()) {
    const error = new Error('Database is unavailable');
    error.statusCode = 503;
    error.code = 'SERVICE_UNAVAILABLE';
    return next(error);
  }

  res.status(200).json({
    success: true,
    data: {
      status: 'ok',
      message: 'F-096 backend is running',
      service: 'backend',
      environment: env.nodeEnv,
      database: 'connected',
      timestamp: new Date().toISOString(),
    },
  });
}

function getLiveness(_req, res) {
  res.status(200).json({
    success: true,
    data: { status: 'ok', service: 'backend' },
  });
}

async function getReadiness(_req, res, next, fetchImpl = fetch) {
  if (!isDatabaseConnected()) {
    const error = new Error('Database is unavailable');
    error.statusCode = 503;
    error.code = 'SERVICE_UNAVAILABLE';
    return next(error);
  }

  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), env.readinessTimeoutMs);
  try {
    const response = await fetchImpl(`${env.aiServiceUrl}/ready`, {
      signal: controller.signal,
    });
    if (!response.ok) {
      const error = new Error('AI service is not ready');
      error.statusCode = 503;
      error.code = 'SERVICE_UNAVAILABLE';
      return next(error);
    }
    let readiness;
    try {
      readiness = await response.json();
    } catch (_error) {
      const error = new Error('AI service returned an invalid readiness response');
      error.statusCode = 503;
      error.code = 'SERVICE_UNAVAILABLE';
      return next(error);
    }
    if (readiness.status !== 'ready' || readiness.service !== 'ai-service') {
      const error = new Error('AI service returned an invalid readiness response');
      error.statusCode = 503;
      error.code = 'SERVICE_UNAVAILABLE';
      return next(error);
    }

    return res.status(200).json({
      success: true,
      data: {
        status: 'ready',
        service: 'backend',
        dependencies: { database: 'ready', aiService: 'ready' },
      },
    });
  } catch (_error) {
    const error = new Error('AI service readiness could not be verified');
    error.statusCode = 503;
    error.code = 'SERVICE_UNAVAILABLE';
    return next(error);
  } finally {
    clearTimeout(timeout);
  }
}

module.exports = { getHealth, getLiveness, getReadiness };