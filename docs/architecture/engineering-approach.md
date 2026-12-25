# Engineering Approach

## Project Objective

Demonstrate enterprise embedded analytics engineering
using Microsoft Fabric and Power BI integration patterns.

The public implementation uses synthetic data and
simulated services without requiring enterprise credentials.

## Core Engineering Patterns

1. Authentication abstraction and dependency injection
2. Application-level and report-level authorization
3. Environment-aware routing and configuration
4. Service principal authentication patterns
5. Power BI embedding and token lifecycle management
6. Report access caching
7. Fabric pipeline orchestration
8. Permission snapshot and change detection
9. Synchronization locking and concurrency control
10. Structured operational diagnostics

## Architecture Separation

### Enterprise Reference Architecture

- Microsoft Fabric SQL
- Fabric Pipelines
- Power BI REST API
- Power BI Embedded
- Backend authorization
- Service principal authentication
- Operational logging

### Public Demonstration

- React and TypeScript
- Synthetic datasets
- Mock authentication provider
- Simulated report authorization
- Interactive analytics dashboards
- Simulated pipeline execution
- Permission change tracking
- Diagnostics dashboard
- GitHub Pages deployment

## Synthetic Business Domain

Property and Facility Management Analytics.

## Dashboard Modules

- Executive Overview
- Work Order Analytics
- Asset Performance
- Preventive Maintenance
- Financial Performance
- Energy and Sustainability
- Vendor Performance
- Service Quality

## Security and Privacy

The public implementation must not contain:

- Production credentials
- Internal URLs or identifiers
- Real user information
- Enterprise datasets
- Proprietary source code

Public demo authorization is illustrative only
and is not a production security boundary.

## Design Principles

- Separation of concerns
- Interface-driven development
- Environment isolation
- Least privilege
- Observability
- Reproducibility
- Independent public deployment
