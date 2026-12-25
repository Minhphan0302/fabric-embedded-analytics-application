const { test } = require('node:test');
const assert = require('node:assert/strict');

const {
  createServices
} = require('./helpers/services.cjs');

const noop = () => {};

async function adminServices() {
  const services = createServices();

  await services.security.signIn('USR001');

  return services;
}

test('Unauthenticated synchronization is rejected', async () => {
  const { operations } = createServices();

  await assert.rejects(
    () => operations.run('Succeeded', noop),
    /Administrator access required/
  );
});

test('Non-administrator synchronization is rejected', async () => {
  const { security, operations } = createServices();

  for (const userId of ['USR002', 'USR003', 'USR004']) {
    await security.signIn(userId);

    await assert.rejects(
      () => operations.run('Succeeded', noop),
      /Administrator access required/
    );
  }
});

test('Unauthorized synchronization history is rejected', async () => {
  const { security, operations } = createServices();

  await security.signIn('USR002');

  await assert.rejects(
    () => operations.history(),
    /Administrator access required/
  );
});

test('Unauthorized diagnostics access is rejected', async () => {
  const { security, operations } = createServices();

  await security.signIn('USR004');

  await assert.rejects(
    () => operations.diagnostics(),
    /Administrator access required/
  );
});

test('Successful synchronization reconciles permissions', async () => {
  const { operations, data } = await adminServices();

  const records = await data.load('report_access');

  const expected = records.filter(
    r => r.environment === 'PROD'
  ).length;

  const messages = [];

  const run = await operations.run(
    'Succeeded',
    message => messages.push(message)
  );

  assert.equal(run.status, 'Succeeded');
  assert.equal(run.environment, 'PROD');
  assert.equal(run.triggered_by, 'USR001');
  assert.equal(run.permissions_before, expected);
  assert.equal(run.permissions_after, expected);
  assert.equal(run.added_count, 0);
  assert.equal(run.removed_count, 0);
  assert.equal(run.modified_count, 0);
  assert.equal(run.unchanged_count, expected);
  assert.equal(run.requires_review, false);
  assert.equal(run.error_message, null);

  assert.ok(messages.length >= 3);
});

test('Failed synchronization requires review', async () => {
  const { operations } = await adminServices();

  const run = await operations.run('Failed', noop);

  assert.equal(run.status, 'Failed');
  assert.equal(run.requires_review, true);
  assert.equal(run.permissions_after, null);
  assert.ok(run.error_message);

  const logs = await operations.diagnostics();

  const diagnostic = logs.find(
    d => d.sync_id === run.sync_id
  );

  assert.ok(diagnostic);
  assert.equal(diagnostic.status_code, 500);
  assert.equal(diagnostic.level, 'ERROR');
});

test('Timed-out synchronization requires review', async () => {
  const { operations } = await adminServices();

  const run = await operations.run('Timed Out', noop);

  assert.equal(run.status, 'Timed Out');
  assert.equal(run.requires_review, true);
  assert.equal(run.permissions_after, null);

  const logs = await operations.diagnostics();

  const diagnostic = logs.find(
    d => d.sync_id === run.sync_id
  );

  assert.ok(diagnostic);
  assert.equal(diagnostic.status_code, 504);
});

test('Concurrent synchronization requests are rejected', async () => {
  const { operations } = await adminServices();

  let notifyStarted;

  const started = new Promise(resolve => {
    notifyStarted = resolve;
  });

  const first = operations.run(
    'Succeeded',
    () => notifyStarted()
  );

  await started;

  try {
    await assert.rejects(
      () => operations.run('Succeeded', noop),
      /Synchronization already running/
    );
  } finally {
    await first;
  }

  assert.equal((await first).status, 'Succeeded');
});

test('Execution lock is released after failure and timeout', async () => {
  const { operations } = await adminServices();

  const failed = await operations.run('Failed', noop);
  const timedOut = await operations.run('Timed Out', noop);
  const recovered = await operations.run('Succeeded', noop);

  assert.equal(failed.status, 'Failed');
  assert.equal(timedOut.status, 'Timed Out');
  assert.equal(recovered.status, 'Succeeded');
});

test('Duplicate snapshot keys produce a failed execution', async () => {
  const { data, operations } = await adminServices();

  const records = await data.load('report_access');

  const duplicate = records.find(
    r => r.environment === 'PROD'
  );

  data.replace(
    'report_access',
    [...records, { ...duplicate }]
  );

  const run = await operations.run('Succeeded', noop);

  assert.equal(run.status, 'Failed');
  assert.equal(run.requires_review, true);

  const history = await operations.history();

  assert.ok(
    history.some(r => r.sync_id === run.sync_id)
  );

  data.replace('report_access', records);

  const recovered = await operations.run('Succeeded', noop);

  assert.equal(recovered.status, 'Succeeded');
});

test('Caller change interrupts synchronization safely', async () => {
  const { security, operations } = await adminServices();

  const previousHistory = await operations.history();

  const previousIds = new Set(
    previousHistory.map(r => r.sync_id)
  );

  let notifyStarted;

  const started = new Promise(resolve => {
    notifyStarted = resolve;
  });

  const execution = operations.run(
    'Succeeded',
    message => {
      if (message === 'Running simulated pipeline') {
        notifyStarted();
      }
    }
  );

  await started;

  await security.signIn('USR004');

  await assert.rejects(
    () => execution,
    /Administrator access required|Session changed|caller changed/i
  );

  await security.signIn('USR001');

  const history = await operations.history();

  const newRuns = history.filter(
    r => !previousIds.has(r.sync_id)
  );

  assert.equal(
    newRuns.length,
    1,
    'Expected exactly one new synchronization record'
  );

  const interrupted = newRuns[0];

  assert.equal(interrupted.status, 'Failed');
  assert.equal(interrupted.triggered_by, 'USR001');
  assert.equal(interrupted.requires_review, true);

  const diagnostics = await operations.diagnostics();

  const diagnostic = diagnostics.find(
    d => d.sync_id === interrupted.sync_id
  );

  assert.ok(diagnostic);
  assert.equal(diagnostic.user_id, 'USR001');
  assert.equal(diagnostic.status_code, 500);

  const recovered = await operations.run('Succeeded', noop);

  assert.equal(recovered.status, 'Succeeded');
});

test('Audit trail preserves identity and correlation ID', async () => {
  const { operations } = await adminServices();

  const run = await operations.run('Succeeded', noop);

  const history = await operations.history();
  const diagnostics = await operations.diagnostics();

  const recorded = history.find(
    r => r.sync_id === run.sync_id
  );

  const diagnostic = diagnostics.find(
    d => d.sync_id === run.sync_id
  );

  assert.ok(recorded);
  assert.ok(diagnostic);

  assert.equal(recorded.triggered_by, 'USR001');
  assert.equal(diagnostic.user_id, 'USR001');
  assert.equal(diagnostic.correlation_id, run.sync_id);
  assert.equal(diagnostic.environment, run.environment);
  assert.equal(diagnostic.status_code, 200);
  assert.equal(diagnostic.level, 'INFO');
  assert.ok(diagnostic.duration_ms >= 0);
  assert.ok(run.duration_seconds >= 0);
});

test('History and diagnostics are environment-scoped', async () => {
  const {
    environment,
    operations
  } = await adminServices();

  for (const env of ['DEV', 'UAT', 'PROD']) {
    environment.set(env);

    const history = await operations.history();
    const diagnostics = await operations.diagnostics();

    assert.ok(history.length > 0);
    assert.ok(diagnostics.length > 0);

    assert.ok(
      history.every(r => r.environment === env)
    );

    assert.ok(
      diagnostics.every(r => r.environment === env)
    );
  }
});

test('Synchronization invalidates cached report permissions', async () => {
  const {
    data,
    security,
    operations
  } = await adminServices();

  const before = await security.reports();

  assert.equal(before.length, 8);

  const records = await data.load('report_access');

  data.replace(
    'report_access',
    records.map(r =>
      r.user_id === 'USR001' &&
      r.report_id === 'RPT008' &&
      r.environment === 'PROD'
        ? { ...r, is_active: false }
        : r
    )
  );

  const run = await operations.run('Succeeded', noop);

  assert.equal(run.status, 'Succeeded');

  const after = await security.reports();

  assert.equal(after.length, 7);

  assert.ok(
    !after.some(r => r.report_id === 'RPT008')
  );
});
