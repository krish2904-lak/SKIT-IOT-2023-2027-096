const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const morgan = require('morgan');
const env = require('./config/env');
const healthRoutes = require('./routes/health.routes');
const profileRoutes = require('./routes/profile.routes');
const recommendationRoutes = require('./routes/recommendation.routes');
const historyRoutes = require('./routes/history.routes');
const notFound = require('./middleware/notFound');
const errorHandler = require('./middleware/errorHandler');
const createRateLimit = require('./middleware/rateLimit');
const requestId = require('./middleware/requestId');

const app = express();

app.set('trust proxy', env.trustProxyHops);
app.use(requestId);
app.use(helmet());
app.use(cors({ origin: env.corsOrigins }));
app.use(express.json({ limit: '1mb' }));
app.use(morgan((tokens, req, res) => JSON.stringify({
  event: 'http_request',
  requestId: req.requestId,
  method: tokens.method(req, res),
  statusCode: Number(tokens.status(req, res)),
  responseTimeMs: Number(tokens['response-time'](req, res)),
})));
app.use('/api', createRateLimit({
  windowMs: env.apiRateLimitWindowMs,
  limit: env.apiRateLimitMax,
  skipHealth: true,
}));

app.use('/api/health', healthRoutes);
app.use('/api/profile', profileRoutes);
app.use('/api/recommendations', recommendationRoutes);
app.use('/api/history', historyRoutes);

app.use(notFound);
app.use(errorHandler);

module.exports = app;