# Power BI Embedded Integration

## Enterprise Reference Pattern

The reference architecture demonstrates
backend-mediated Power BI report embedding.

## Embedding Sequence

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Backend
    participant P as Power BI API

    U->>F: Select report
    F->>B: Request report session
    B->>B: Validate identity and report access
    B->>B: Acquire service principal access token
    B->>P: Generate embed token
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

Service principal credentials must remain
within trusted backend infrastructure.

The public demo does not contain real
Power BI access tokens or embed tokens.

No enterprise report identifiers are included.
