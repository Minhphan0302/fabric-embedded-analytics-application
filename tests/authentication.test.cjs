const { test } = require('node:test');
const assert = require('node:assert/strict');

const {
  createServices
} = require('./helpers/services.cjs');

const ALL_REPORTS = [
  'RPT001', 'RPT002', 'RPT003', 'RPT004',
  'RPT005', 'RPT006', 'RPT007', 'RPT008'
];

const EXPECTED_ACCESS = {
  USR001: ALL_REPORTS,
  USR002: ALL_REPORTS,
  USR003: [
    'RPT001', 'RPT002', 'RPT003',
    'RPT004', 'RPT006'
  ],
  USR004: ['RPT001', 'RPT005']
};

async function reportIds(security) {
  return (await security.reports())
    .map(r => r.report_id)
    .sort();
}

test('Authentication discovers five demo accounts', async () => {
  const { security } = createServices();

  const accounts = await security.accounts();

  assert.equal(accounts.length, 5);
});

test('Authorized account can sign in', async () => {
  const { security } = createServices();

  const user = await security.signIn('USR001');

  assert.equal(user.user_id, 'USR001');
  assert.equal(
    security.getCurrentUser().user_id,
    'USR001'
  );
});

test('Unauthorized account is rejected', async () => {
  const { security } = createServices();

  await assert.rejects(
    () => security.signIn('USR005'),
    /does not have application access/
  );

  assert.equal(security.getCurrentUser(), null);
});

test('Unknown identity is rejected', async () => {
  const { security } = createServices();

  await assert.rejects(
    () => security.signIn('UNKNOWN'),
    /does not have application access/
  );
});

test('Inactive account is rejected', async () => {
  const { data, security } = createServices();

  const users = await data.load('authorized_users');

  data.replace(
    'authorized_users',
    users.map(u =>
      u.user_id === 'USR001'
        ? { ...u, is_active: false }
        : u
    )
  );

  await assert.rejects(
    () => security.signIn('USR001'),
    /does not have application access/
  );
});

test('Unauthenticated report request is rejected', async () => {
  const { security } = createServices();

  await assert.rejects(
    () => security.reports(),
    /Sign in required/
  );
});

for (const [userId, expected] of Object.entries(EXPECTED_ACCESS)) {
  test(`Exact report permissions for ${userId}`, async () => {
    const { security } = createServices();

    await security.signIn(userId);

    assert.deepEqual(
      await reportIds(security),
      [...expected].sort()
    );
  });
}

test('Direct unauthorized report access is rejected', async () => {
  const { security } = createServices();

  await security.signIn('USR004');

  await assert.rejects(
    () => security.open('RPT002'),
    /Report access denied/
  );
});

test('Synchronization is administrator-only', async () => {
  const { security } = createServices();

  assert.equal(await security.canSync(), false);

  for (const userId of Object.keys(EXPECTED_ACCESS)) {
    await security.signIn(userId);

    assert.equal(
      await security.canSync(),
      userId === 'USR001'
    );
  }
});

test('Account switching clears previous permissions', async () => {
  const { security } = createServices();

  await security.signIn('USR001');

  assert.equal(
    (await security.reports()).length,
    8
  );

  await security.signIn('USR004');

  assert.deepEqual(
    await reportIds(security),
    ['RPT001', 'RPT005']
  );

  assert.equal(await security.canSync(), false);
});

test('Sign-out clears identity and access', async () => {
  const { security } = createServices();

  await security.signIn('USR001');
  await security.reports();

  security.signOut();

  assert.equal(security.getCurrentUser(), null);
  assert.equal(await security.canSync(), false);

  await assert.rejects(
    () => security.reports(),
    /Sign in required/
  );
});

test('Report session has valid identity and expiration', async () => {
  const { security } = createServices();

  await security.signIn('USR001');

  const before = Date.now();

  const session = await security.open('RPT001');

  const after = Date.now();

  assert.equal(session.userId, 'USR001');
  assert.equal(session.environment, 'PROD');
  assert.equal(session.report.report_id, 'RPT001');

  assert.ok(session.expiresAt >= before + 300000);
  assert.ok(session.expiresAt <= after + 300000);
});

test('Authorized report session can be renewed', async () => {
  const { security } = createServices();

  await security.signIn('USR001');

  const session = await security.open('RPT001');

  const renewed = await security.renew(session);

  assert.equal(
    renewed.report.report_id,
    session.report.report_id
  );

  assert.equal(renewed.userId, session.userId);
  assert.ok(renewed.expiresAt >= session.expiresAt);
});

test('Cross-account session renewal is rejected', async () => {
  const { security } = createServices();

  await security.signIn('USR001');

  const session = await security.open('RPT001');

  await security.signIn('USR004');

  await assert.rejects(
    () => security.renew(session),
    /Session changed/
  );
});

test('Cross-environment session renewal is rejected', async () => {
  const {
    security,
    environment
  } = createServices();

  await security.signIn('USR001');

  const session = await security.open('RPT001');

  environment.set('DEV');

  await assert.rejects(
    () => security.renew(session),
    /Session changed/
  );
});

test('Permission revocation prevents session renewal', async () => {
  const { data, security } = createServices();

  await security.signIn('USR004');

  const session = await security.open('RPT005');

  const access = await data.load('report_access');

  data.replace(
    'report_access',
    access.map(r =>
      r.user_id === 'USR004' &&
      r.report_id === 'RPT005' &&
      r.environment === 'PROD'
        ? { ...r, is_active: false }
        : r
    )
  );

  await assert.rejects(
    () => security.renew(session),
    /Report access denied/
  );
});

test('Failed sign-in clears previous authenticated identity', async () => {
  const { security } = createServices();

  await security.signIn('USR001');

  await assert.rejects(
    () => security.signIn('USR005'),
    /does not have application access/
  );

  assert.equal(security.getCurrentUser(), null);
  assert.equal(await security.canSync(), false);
});

test('Permission matrix is consistent across environments', async () => {
  const {
    security,
    environment
  } = createServices();

  for (const env of ['DEV', 'UAT', 'PROD']) {
    environment.set(env);

    for (const [userId, expected] of Object.entries(EXPECTED_ACCESS)) {
      await security.signIn(userId);

      assert.deepEqual(
        await reportIds(security),
        [...expected].sort()
      );
    }
  }
});
