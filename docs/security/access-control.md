# Authentication and Authorization

## Security Model

The reference architecture separates identity
authentication from application authorization
and report-level authorization. In the enterprise reference, Microsoft Entra ID authenticates the user, Rayfin backend functions validate trusted caller identity and permissions, and a separate service principal authenticates backend requests to Microsoft APIs. The service principal does not grant end-user report access.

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

## Authentication Implementation and Validation

### Public Portfolio Demo

The application uses synthetic identities and an in-memory
authentication session. No Microsoft account, credentials,
Azure subscription, or Fabric capacity is required.

Application authorization requires an active and authorized
demo account. Report permissions are resolved using user ID,
environment, active permission records, and active reports.

The application uses PROD as its fixed internal environment.
Environment selection is intentionally excluded from the UI.

### Verified Permission Matrix

| Report | Administrator | Executive | Operations | Finance | Unauthorized |
|---|---|---|---|---|---|
| Portfolio Overview | Yes | Yes | Yes | Yes | No |
| Work Order Intelligence | Yes | Yes | Yes | No | No |
| Asset Health & Reliability | Yes | Yes | Yes | No | No |
| Maintenance Planning | Yes | Yes | Yes | No | No |
| Financial & Cost Control | Yes | Yes | No | Yes | No |
| Energy & Carbon Insights | Yes | Yes | Yes | No | No |
| Supplier Performance | Yes | Yes | No | No | No |
| Service Experience | Yes | Yes | No | No | No |
| Sync User Access | Yes | No | No | No | No |
| Total reports | 8 | 8 | 5 | 2 | 0 |

The synthetic permission matrix was validated across
DEV, UAT, and PROD environments.

### Session Lifecycle

- Permission cache TTL: 60 seconds.
- Simulated report session TTL: 5 minutes.
- Renewal scheduled 30 seconds before expiration.
- Renewal re-evaluates report permissions.
- Expiration clears the current report session.
- Sign-out clears identity and report permission cache.
- Browser refresh requires a new demo sign-in.

### Enterprise Authentication Reference

The production reference architecture separates user
authentication from service-to-service authentication.

1. Microsoft Entra ID authenticates the user through MSAL.
2. The frontend obtains an access token for the backend API.
3. The backend validates token signature, issuer, audience,
   expiration, and caller identity.
4. Application and report permissions are evaluated server-side.
5. A backend service principal obtains a Power BI access token.
6. The backend generates a scoped Power BI embed token
   for the authorized report.
7. The frontend receives the embed configuration and
   renders the report using the Power BI JavaScript SDK.
8. Token renewal requires a new backend authorization check.

Service principal credentials must remain server-side.
Production deployment should use secure secret management,
least-privilege access, and appropriate tenant configuration.

### Interactive Demo Walkthrough

1. Open the published application.
2. Select Sign in and choose System Administrator.
3. Explore all eight reports and interactive filters.
4. Open Sync User Access to explore simulated synchronization.
5. Sign out and select Finance Analyst.
6. Verify that only Portfolio Overview and Financial
   & Cost Control are available.
7. Sign out and select Unauthorized User.
8. Verify that application access is denied.

### Extended Validation Scenarios

- Verify report counts for all five demo accounts.
- Verify administrator-only synchronization access.
- Switch accounts and confirm previous permissions are cleared.
- Leave a report open for at least five minutes to
  observe successful simulated session renewal.
- Refresh the browser and confirm a new sign-in is required.

Automated service and security tests are planned for Step 9.

### Security Boundary

The public demo is a client-side simulation, not a
production security boundary. Synthetic datasets and
permission records are publicly accessible browser assets.

No real authentication, confidential business data,
Microsoft access tokens, service principal credentials,
or production Power BI embed tokens are included.

Production authorization must be enforced by the backend.
Browser timers and hidden navigation items must not be
treated as security enforcement mechanisms.
