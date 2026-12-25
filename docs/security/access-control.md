# Authentication and Authorization

## Security Model

The reference architecture separates identity
authentication from application authorization
and report-level authorization.

## Authorization Layers

### Layer 1 - Application Access

Determine whether an authenticated identity
is authorized to access the application.

### Layer 2 - Report Access

Determine which reports the authorized
application user is permitted to access.

### Administrative Access

Administrative operations require additional
permissions independent of report visibility.

## Access Flow

```mermaid
flowchart TD
    A[User Authentication] --> B[Identity Validation]
    B --> C{Application Access}
    C -->|Denied| D[Access Denied]
    C -->|Allowed| E[Analytics Portal]
    E --> F[Select Report]
    F --> G{Report Permission}
    G -->|Denied| D
    G -->|Allowed| H[Create Report Session]
    H --> I[Render Dashboard]
```

## Demo Personas

| Role | Application Access | Report Scope | Sync Admin |
| --- | --- | --- | --- |
| System Administrator | Yes | All | Yes |
| Executive | Yes | All | No |
| Operations Manager | Yes | Operations | No |
| Finance Analyst | Yes | Finance | No |
| Unauthorized User | No | None | No |

## Permission Caching

Report access decisions may be cached to reduce
repeated authorization lookups.

Cache entries must be scoped by identity,
environment, and relevant permission context.

Permission changes require cache invalidation.

## Security Boundary

The public demo uses simulated identities
and client-side permission checks.

These checks demonstrate application behavior
and are not a production security boundary.

All public demo datasets are synthetic.

Production authorization must be enforced
by trusted backend services.
