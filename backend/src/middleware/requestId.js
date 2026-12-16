const { randomUUID } = require('node:crypto');

function requestId(req, res, next) {
  const candidate = req.get('x-request-id');
  req.requestId = typeof candidate === 'string' && /^[A-Za-z0-9._:-]{1,128}$/.test(candidate)
    ? candidate
    : randomUUID();
  const controller = new AbortController();
  req.signal = controller.signal;
  const abort = () => controller.abort();
  const cleanup = () => {
    req.removeListener?.('aborted', abort);
    res.removeListener?.('close', close);
  };
  const close = () => {
    if (!res.writableEnded) abort();
    cleanup();
  };
  req.once?.('aborted', abort);
  res.once?.('close', close);
  res.once?.('finish', cleanup);
  res.set('X-Request-Id', req.requestId);
  next();
}

module.exports = requestId;
