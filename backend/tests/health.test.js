const test = require('node:test');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const path = require('node:path');
const mongoose = require('mongoose');

const app = require('../src/app');
const errorHandler = require('../src/middleware/errorHandler');

async function withServer(fn) {
  const server = await new Promise((resolve) => {
    const instance = app.listen(0, '127.0.0.1', () => resolve(instance));
  });
  const address = server.address();
  const baseUrl = `http://127.0.0.1:${address.port}`;
  try {
    await fn(baseUrl);
  } finally {
    await new Promise((resolve, reject) => {
      server.close((err) => (err ? reject(err) : resolve()));
    });
  }
}

test('GET /api/health returns 503 SERVICE_UNAVAILABLE when database is disconnected', async () => {
  const originalReadyState = Object.getOwnPropertyDescriptor(mongoose.connection, 'readyState');
  Object.defineProperty(mongoose.connection, 'readyState', {
    configurable: true,
    get: () => 0,
  });

  try {
    await withServer(async (baseUrl) => {
      const response = await fetch(`${baseUrl}/api/health`);
      const body = await response.json();

      assert.equal(response.status, 503);
      assert.ok(response.headers.get('x-request-id'));
      assert.equal(body.success, false);
      assert.equal(body.error.code, 'SERVICE_UNAVAILABLE');
      assert.equal(body.error.message, 'Internal server error');
      assert.deepEqual(body.error.details, []);
    });
  } finally {
    if (originalReadyState) {
      Object.defineProperty(mongoose.connection, 'readyState', originalReadyState);
    } else {
      delete mongoose.connection.readyState;
    }
  }
});

test('GET /api/health returns 200 OK envelope when database is connected', async () => {
  const originalReadyState = Object.getOwnPropertyDescriptor(mongoose.connection, 'readyState');
  Object.defineProperty(mongoose.connection, 'readyState', {
    configurable: true,
    get: () => 1,
  });

  try {
    await withServer(async (baseUrl) => {
      const response = await fetch(`${baseUrl}/api/health`);
      const body = await response.json();

      assert.equal(response.status, 200);
      assert.equal(body.success, true);
      assert.equal(body.data.status, 'ok');
      assert.equal(body.data.service, 'backend');
      assert.equal(body.data.database, 'connected');
      assert.ok(Date.parse(body.data.timestamp));
    });
  } finally {
    if (originalReadyState) {
      Object.defineProperty(mongoose.connection, 'readyState', originalReadyState);
    } else {
      delete mongoose.connection.readyState;
    }
  }
});

test('Unknown routes return 404 NOT_FOUND API contract error envelope', async () => {
  await withServer(async (baseUrl) => {
    const response = await fetch(`${baseUrl}/api/non-existent-endpoint`);
    const body = await response.json();

    assert.equal(response.status, 404);
    assert.ok(response.headers.get('x-request-id'));
    assert.equal(body.success, false);
    assert.equal(body.error.code, 'NOT_FOUND');
    assert.equal(body.error.message, 'Route not found');
  });
});

test('errorHandler masks internal 500 errors and preserves 4xx validation details', () => {
  const createMockRes = () => {
    const headers = {};
    let statusCode = 200;
    let payload = null;
    return {
      headersSent: false,
      set(name, value) {
        headers[name.toLowerCase()] = value;
      },
      status(code) {
        statusCode = code;
        return this;
      },
      json(body) {
        payload = body;
        return this;
      },
      snapshot: () => ({ headers, statusCode, payload }),
    };
  };

  const serverRes = createMockRes();
  errorHandler(new Error('sensitive connection string'), {}, serverRes, () => {});
  const serverSnapshot = serverRes.snapshot();
  assert.equal(serverSnapshot.statusCode, 500);
  assert.equal(serverSnapshot.payload.success, false);
  assert.equal(serverSnapshot.payload.error.code, 'INTERNAL_ERROR');
  assert.equal(serverSnapshot.payload.error.message, 'Internal server error');
  assert.deepEqual(serverSnapshot.payload.error.details, []);

  const validationErr = new Error('Invalid profile input');
  validationErr.statusCode = 422;
  validationErr.details = [{ field: 'cgpa', issue: 'must be <= 10' }];
  const clientRes = createMockRes();
  errorHandler(validationErr, {}, clientRes, () => {});
  const clientSnapshot = clientRes.snapshot();
  assert.equal(clientSnapshot.statusCode, 422);
  assert.equal(clientSnapshot.payload.error.code, 'VALIDATION_ERROR');
  assert.equal(clientSnapshot.payload.error.message, 'Invalid profile input');
  assert.deepEqual(clientSnapshot.payload.error.details, validationErr.details);
});

test('env configuration rejects out-of-range PORT values', () => {
  const envModulePath = path.resolve(__dirname, '../src/config/env.js');
  assert.throws(() => {
    execFileSync(process.execPath, ['-e', `require(${JSON.stringify(envModulePath)})`], {
      env: { ...process.env, PORT: '70000' },
      stdio: 'pipe',
    });
  }, /PORT must be an integer between 1 and 65535/);
});
