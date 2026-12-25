# Fabric Pipeline and Permission Synchronization

## Objective

Demonstrate controlled synchronization between
an enterprise data platform and application
authorization state.

## Synchronization Workflow

```mermaid
flowchart TD
    A[Sync Request] --> B{Admin Authorized}
    B -->|No| C[Reject Request]
    B -->|Yes| D{Acquire Lock}
    D -->|Unavailable| E[Reject Concurrent Sync]
    D -->|Acquired| F[Capture Before Snapshot]
    F --> G[Trigger Fabric Pipeline]
    G --> H[Monitor Pipeline Status]
    H --> I{Execution Result}
    I -->|Succeeded| J[Capture After Snapshot]
    J --> K[Compare Permission Changes]
    K --> L[Invalidate Permission Cache]
    L --> M[Record Success]
    I -->|Failed or Timeout| N[Record Failure]
    F -->|Error| N
    G -->|Error| N
    J -->|Error| N
    K -->|Error| N
    L -->|Error| N
    M --> O[Release Lock]
    N --> O
```

## Execution States

- Pending
- Running
- Succeeded
- Failed
- Timed Out

## Change Detection

Permission snapshots are compared using
stable synthetic identity and report identifiers.

Change classifications:

- Added
- Removed
- Modified
- Unchanged

## Concurrency Control

Only one synchronization operation may
execute within the same synchronization scope.

The lock must be released when processing
completes or fails.

Production implementations require durable,
atomic locking and recovery from abandoned locks.

## Operational History

Each execution records:

- Execution identifier
- Initiating identity
- Environment
- Start and end timestamps
- Execution duration
- Final status
- Permission change summary
- Error details

## Public Demo

Pipeline execution and permission changes
are simulated using synthetic data.

The demo supports success, failure, timeout,
and concurrent execution scenarios.

Browser-based locking is illustrative and
does not provide distributed concurrency control.

## Synchronization Implementation and Validation

### Public Demo Implementation

The synchronization service demonstrates operational
management of report access permissions.

Only authorized synchronization administrators can
execute synchronization operations.

The service implements:

- Dynamic caller identity resolution.
- Environment-scoped permission snapshots.
- Duplicate permission key validation.
- Added, removed, modified and unchanged detection.
- In-memory concurrency control.
- Caller and environment revalidation.
- Execution history and function diagnostics.
- Correlation identifiers.
- Permission cache invalidation.
- Guaranteed execution lock cleanup.

Permission snapshots include active and inactive records.
Deactivation is classified as modification rather than
physical removal.

### Simulation Outcomes

| Outcome | Diagnostic status | Requires review |
|---|---|---|
| Succeeded | 200 | No |
| Failed | 500 | Yes |
| Timed Out | 504 | Yes |

Unexpected execution exceptions are recorded as failed
runs with a sanitized error message.

The public demo does not modify permission records
or execute a live Fabric pipeline.

### Enterprise Fabric Pipeline Integration

The enterprise reference architecture uses a backend
API to coordinate synchronization.

1. Validate the authenticated caller.
2. Verify synchronization administrator permissions.
3. Acquire a persistent execution lock.
4. Check for existing active pipeline executions.
5. Capture the current permission snapshot.
6. Trigger the Fabric pipeline through its REST API.
7. Persist the pipeline job identifier.
8. Monitor pipeline execution status.
9. Capture the resulting permission snapshot.
10. Validate and calculate permission changes.
11. Persist execution history and diagnostics.
12. Invalidate permission caches.
13. Release the execution lock when safe.

### Timeout and Reconciliation

A monitoring timeout does not necessarily indicate
that the underlying Fabric pipeline has failed.

The production reference architecture should retain
the pipeline job identifier and mark unresolved
executions as requiring review.

A reconciliation process should retrieve the actual
pipeline status before allowing conflicting executions.

The public demo simulates this review state but does
not implement live pipeline reconciliation.

### Operational Audit Trail

Each execution records:

- Synchronization ID.
- Pipeline run ID.
- Environment.
- Initiating user ID.
- Start and completion timestamps.
- Execution duration.
- Execution status.
- Before and after permission counts.
- Permission change counts.
- Error message.
- Review requirement.

Function diagnostics use correlation identifiers to
associate operational events with synchronization runs.

### Implementation Boundaries

The public demo uses an in-memory execution lock.
It does not provide distributed concurrency guarantees.

Runtime execution history and diagnostics are not
persisted across browser refreshes.

Production integration requires persistent control
tables, backend authorization, secure credentials,
distributed locking and durable operational logging.

### Validation Status

TypeScript validation and production build passed.
Automated synchronization tests are planned for Step 9.
