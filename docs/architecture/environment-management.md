# Environment Management

## Supported Demo Environments

- DEV
- UAT
- PROD

All environments are simulated and contain
synthetic data exclusively.

## Configuration Isolation

Each environment maintains its own:

- Report catalog
- Permission configuration
- Synchronization history
- Diagnostics configuration
- Service configuration

## Environment Resolution

```mermaid
flowchart TD
    A[Application Bootstrap] --> B[Resolve Environment]
    B --> C[DEV Configuration]
    B --> D[UAT Configuration]
    B --> E[PROD Configuration]
    C --> F[Initialize Services]
    D --> F
    E --> F
    F --> G[Initialize Authentication]
    G --> H[Load Analytics Portal]
```

## Design Principles

- Centralized environment configuration
- Explicit environment identification
- Environment-scoped permission caching
- Independent synchronization state
- No production credentials in frontend code

## Public Deployment

The public UI uses a fixed simulated PROD context; DEV and UAT remain configuration and test references, not selectable environments in the public UI.

It does not represent three independently
deployed production environments.
