const { test } = require('node:test');
const assert = require('node:assert/strict');

const {
  EnvironmentService
} = require('./.compiled/environment.js');

const {
  comparePermissions
} = require('./.compiled/operations.js');

function permission(user, report, overrides = {}) {
  return {
    access_id: `${user}-${report}`,
    user_id: user,
    report_id: report,
    environment: 'PROD',
    permission: 'View',
    is_active: true,
    ...overrides
  };
}

test('Environment defaults to PROD', () => {
  const environment = new EnvironmentService();

  assert.equal(environment.get(), 'PROD');
});

test('Environment accepts valid values', () => {
  const environment = new EnvironmentService();

  for (const value of ['DEV', 'UAT', 'PROD']) {
    environment.set(value);
    assert.equal(environment.get(), value);
  }
});

test('Environment rejects invalid values', () => {
  const environment = new EnvironmentService();

  assert.throws(
    () => environment.set('INVALID'),
    /Invalid environment/
  );

  assert.equal(environment.get(), 'PROD');
});

test('Permission comparison handles empty snapshots', () => {
  assert.deepEqual(
    comparePermissions([], []),
    {
      added: 0,
      removed: 0,
      modified: 0,
      unchanged: 0
    }
  );
});

test('Permission comparison detects all change categories', () => {
  const before = [
    permission('USR001', 'RPT001'),
    permission('USR002', 'RPT002'),
    permission('USR003', 'RPT003')
  ];

  const after = [
    permission('USR001', 'RPT001'),
    permission('USR002', 'RPT002', {
      is_active: false
    }),
    permission('USR004', 'RPT004')
  ];

  assert.deepEqual(
    comparePermissions(before, after),
    {
      added: 1,
      removed: 1,
      modified: 1,
      unchanged: 1
    }
  );
});

test('Permission comparison rejects duplicate keys', () => {
  const record = permission('USR001', 'RPT001');

  assert.throws(
    () => comparePermissions([record, record], []),
    /Duplicate permission key/
  );

  assert.throws(
    () => comparePermissions([], [record, record]),
    /Duplicate permission key/
  );
});
