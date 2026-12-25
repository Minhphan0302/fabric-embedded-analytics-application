import type {
  IDataService,
  IEnvironmentService
} from './contracts';

import type { DemoSecurity } from './security';

import type {
  SyncRun,
  Diagnostic,
  ReportAccess
} from './types';

type SyncOutcome = 'Succeeded' | 'Failed' | 'Timed Out';

function permissionKey(record: ReportAccess): string {
  return `${record.environment}:${record.user_id}:${record.report_id}`;
}

function indexPermissions(records: readonly ReportAccess[]) {
  const index = new Map<string, ReportAccess>();

  for (const record of records) {
    const key = permissionKey(record);

    if (index.has(key)) {
      throw new Error(`Duplicate permission key: ${key}`);
    }

    index.set(key, record);
  }

  return index;
}

export function comparePermissions(
  before: readonly ReportAccess[],
  after: readonly ReportAccess[]
) {
  const a = indexPermissions(before);
  const b = indexPermissions(after);

  let added = 0;
  let removed = 0;
  let modified = 0;
  let unchanged = 0;

  for (const [key, record] of b) {
    const previous = a.get(key);

    if (!previous) {
      added++;
    } else if (
      previous.permission !== record.permission ||
      previous.is_active !== record.is_active
    ) {
      modified++;
    } else {
      unchanged++;
    }
  }

  for (const key of a.keys()) {
    if (!b.has(key)) removed++;
  }

  return { added, removed, modified, unchanged };
}

export class OperationsService {
  private running = false;
  private runs: SyncRun[] = [];
  private logs: Diagnostic[] = [];

  constructor(
    private data: IDataService,
    private env: IEnvironmentService,
    private security: DemoSecurity
  ) {}

  private async authorize() {
    const user = this.security.getCurrentUser();
    const environment = this.env.get();

    if (!user || !await this.security.canSync()) {
      throw new Error('Administrator access required.');
    }

    if (
      this.security.getCurrentUser() !== user ||
      this.env.get() !== environment
    ) {
      throw new Error('Session changed.');
    }

    return { user, environment };
  }

  async history() {
    const { user, environment } = await this.authorize();
    const records = await this.data.load('sync_history');

    if (
      this.security.getCurrentUser() !== user ||
      this.env.get() !== environment
    ) {
      throw new Error('Session changed.');
    }

    return [...this.runs, ...records]
      .filter(r => r.environment === environment)
      .sort((a, b) =>
        b.started_at.localeCompare(a.started_at)
      );
  }

  async diagnostics() {
    const { user, environment } = await this.authorize();
    const records = await this.data.load('function_diagnostics');

    if (
      this.security.getCurrentUser() !== user ||
      this.env.get() !== environment
    ) {
      throw new Error('Session changed.');
    }

    return [...this.logs, ...records]
      .filter(r => r.environment === environment)
      .sort((a, b) =>
        b.timestamp.localeCompare(a.timestamp)
      );
  }

  async run(
    outcome: SyncOutcome,
    progress: (message: string) => void
  ) {
    const { user, environment } = await this.authorize();

    if (this.running) {
      throw new Error('Synchronization already running.');
    }

    const id = `DEMO-${crypto.randomUUID()}`;
    const start = new Date();

    this.running = true;

    let before: ReportAccess[] = [];
    let after: ReportAccess[] | null = null;

    let status: SyncOutcome = 'Failed';
    let message: string | null = null;

    let diff = {
      added: 0,
      removed: 0,
      modified: 0,
      unchanged: 0
    };

    const assertCaller = async () => {
      const current = await this.authorize();

      if (
        current.user !== user ||
        current.environment !== environment
      ) {
        throw new Error('Synchronization caller changed.');
      }
    };

    const snapshot = async () => {
      const records = (
        await this.data.load('report_access')
      )
        .filter(r => r.environment === environment)
        .map(r => ({ ...r }));

      indexPermissions(records);

      return records;
    };

    try {
      try {
        progress('Capturing permission snapshot');

        before = await snapshot();

        await assertCaller();

        progress('Running simulated pipeline');

        await new Promise<void>(
          resolve => setTimeout(resolve, 1800)
        );

        await assertCaller();

        if (outcome === 'Succeeded') {
          progress('Reconciling permissions');

          after = await snapshot();

          await assertCaller();

          diff = comparePermissions(before, after);

          status = 'Succeeded';

        } else if (outcome === 'Timed Out') {
          status = 'Timed Out';

          message =
            'Simulated monitoring timeout; review required.';

        } else {
          status = 'Failed';

          message = 'Simulated pipeline failure.';
        }

      } catch {
        status = 'Failed';
        after = null;

        message =
          'Synchronization interrupted by an unexpected error. Review required.';
      }

      const end = new Date();
      const success = status === 'Succeeded';

      const run: SyncRun = {
        sync_id: id,
        pipeline_run_id: id,
        environment,
        triggered_by: user.user_id,
        started_at: start.toISOString(),
        ended_at: end.toISOString(),
        duration_seconds:
          (end.getTime() - start.getTime()) / 1000,
        status,
        permissions_before: before.length,
        permissions_after: success
          ? after?.length ?? null
          : null,
        added_count: success ? diff.added : 0,
        removed_count: success ? diff.removed : 0,
        modified_count: success ? diff.modified : 0,
        unchanged_count: success ? diff.unchanged : null,
        error_message: message,
        requires_review: !success
      };

      this.runs.unshift(run);

      this.logs.unshift({
        diagnostic_id: id,
        correlation_id: id,
        sync_id: id,
        timestamp: end.toISOString(),
        environment,
        function_name: 'executeSynchronization',
        user_id: user.user_id,
        level: success ? 'INFO' : 'ERROR',
        status_code: success
          ? 200
          : status === 'Timed Out'
            ? 504
            : 500,
        duration_ms:
          end.getTime() - start.getTime(),
        message: message ??
          'Simulated synchronization completed.'
      });

      this.security.invalidate();

      await assertCaller();

      return run;

    } finally {
      this.running = false;
    }
  }
}
