# Power BI Embedded Integration

## Enterprise Reference Pattern

The reference architecture demonstrates
backend-mediated Power BI report embedding using the App Owns Data model. The enterprise application is developed with Rayfin and hosted in Microsoft Fabric Apps. End-user identity and report permissions are validated separately from the service principal used for API authentication. Eligible capacity and applicable licensing terms govern report consumption; the public demo does not establish actual license savings.

## Embedding Sequence

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Rayfin Backend
    participant P as Power BI API

    U->>F: Select report
    F->>B: Request report session
    B->>B: Validate identity and report access
    B->>B: Acquire service principal access token
    B->>P: Retrieve report metadata
    P-->>B: Report metadata
    B->>P: Generate scoped embed token
    P-->>B: Embed token and expiration
    B-->>F: Authorized report session
    F->>F: Render embedded report
    F->>B: Request token renewal
    B->>B: Revalidate authorization
    B->>P: Generate new embed token
    P-->>B: Renewed token
    B-->>F: Updated report session
```

## Report Lifecycle

- Report selection
- Authorization validation
- Embed session creation
- Loading and rendering
- Token expiration monitoring
- Token renewal
- Error handling
- Session disposal

## Public Demo Implementation

The public demonstration uses interactive
React charts instead of live Power BI reports.

A simulated report service reproduces:

- Report loading states
- Permission validation
- Session creation
- Session expiration
- Session renewal
- Error and recovery states

## Security Considerations

Effective identity and configured RLS roles must be supplied where required by the semantic model.

Service principal credentials must remain
within trusted backend infrastructure.

The public demo does not contain real
Power BI access tokens or embed tokens.

No enterprise report identifiers are included.
