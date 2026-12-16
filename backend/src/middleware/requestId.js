const { randomUUID } = require('node:crypto');

function requestId(req, res, next) {
  const candidate = req.get('x-request-id');
  req.requestId = typeof candidate === 'string' && /^[A-Za-z0-9._:-]{1,128}$/.test(candidate)
    ? candidate
    : randomUUID();
  res.set('X-Request-Id', req.requestId);
  next();
}

module.exports = requestId;
