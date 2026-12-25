# Service Contracts

## Design Objective

Separate application behavior from concrete
infrastructure implementations.

## Service Interfaces

| Interface | Responsibility |
| --- | --- |
| IAuthService | Identity and authentication |
| IAuthorizationService | Application, report and admin access |
| IReportService | Report catalog and session lifecycle |
| IDataService | Dataset retrieval |
| ISyncService | Synchronization orchestration |
| IPermissionService | Permission snapshots and comparison |
| IDiagnosticsService | Structured logging and execution metrics |
| IEnvironmentService | Environment configuration |

## Dependency Direction

```mermaid
flowchart TD
    A[React Components] --> B[Application Hooks]
    B --> C[Service Interfaces]
    D[Mock Implementations] -. Implements .-> C
    E[Enterprise Reference Adapters] -. Implements .-> C
    F[Application Bootstrap] --> D
    F --> E
```

## Implementation Strategy

Public demo services are implemented
using TypeScript and synthetic datasets.

Enterprise reference adapters describe integration boundaries for Rayfin backend functions hosted in Microsoft Fabric Apps, without proprietary code or deployed enterprise adapters.

## Cross-Cutting Concerns

- Error handling
- Input validation
- Identity context
- Environment context
- Structured diagnostics
- Cache invalidation
- Testability
