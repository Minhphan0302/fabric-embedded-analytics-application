# System Architecture

## Overview

The application demonstrates an enterprise-inspired
embedded analytics architecture with independent
presentation, application, and integration layers.

## High-Level Architecture

```mermaid
flowchart TD
    U[Application Users] --> UI[React Analytics Portal]

    UI --> AUTH[Authentication Service]
    UI --> ACCESS[Authorization Service]
    UI --> REPORT[Report Service]
    UI --> SYNC[Synchronization Service]
    UI --> LOG[Diagnostics Service]

    AUTH --> DI[Service Provider]
    ACCESS --> DI
    REPORT --> DI
    SYNC --> DI
    LOG --> DI

    DI --> ENT[Enterprise Reference Adapters]
    DI --> MOCK[Public Demo Adapters]

    ENT --> HOST[Microsoft Fabric Apps hosting]
    HOST --> RAY[Rayfin SDK and backend functions]
    RAY --> PBI[Power BI REST API]
    RAY --> FAB[Microsoft Fabric]
    RAY --> IDP[Identity Provider]

    MOCK --> JSON[Synthetic Datasets]
    MOCK --> SIM[Simulated Services]
    MOCK --> CHART[Interactive Charts]
```

## Architecture Layers

### Presentation Layer

- Analytics portal
- Dashboard navigation
- Report viewer
- Access management console
- Synchronization management
- Operational diagnostics

### Application Layer

- Authentication abstraction
- Report-level authorization
- Report lifecycle management
- Permission caching
- Synchronization orchestration
- Structured diagnostics

### Integration Layer

Enterprise reference integrations:

- Microsoft Fabric Apps managed hosting
- Rayfin SDK and CLI for development and deployment
- Rayfin backend functions
- Microsoft Fabric SQL
- Fabric pipeline REST API
- Power BI REST API
- Identity provider

Public demonstration integrations:

- Synthetic JSON datasets
- Mock identity provider
- Simulated report services
- Simulated pipeline execution
- Browser-based demo state

## Dependency Injection

Service implementations are selected through
a centralized application bootstrap.

Presentation components depend on interfaces
rather than concrete infrastructure providers.

## Deployment Boundary

The public demo is independently deployable
to GitHub Pages.

The enterprise reference uses Fabric Apps hosting and Rayfin development tooling, with Entra ID user authentication and service principal API authentication. Power BI App Owns Data embedding requires eligible capacity and applicable licensing compliance.

Enterprise integration examples are documented
as reference patterns and are not connected
to production infrastructure.
