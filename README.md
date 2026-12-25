<p align="center"><img src="frontend/src/assets/fabric-logo.png" width="80" alt="Microsoft Fabric logo"></p>
<h1 align="center">Fabric Embedded Business Reports Analytics</h1>
<p align="center"><strong>Enterprise Business Intelligence & Report Access Management</strong></p>
<p align="center">Microsoft Fabric Apps · Rayfin · Power BI Embedded · <strong>Business Intelligence Analyst</strong></p>
<p align="center">
<img src="https://img.shields.io/badge/Microsoft_Fabric-Reference-008575?style=for-the-badge" alt="Fabric">
<img src="https://img.shields.io/badge/Rayfin-SDK_Reference-008575?style=for-the-badge" alt="Rayfin SDK">
<img src="https://img.shields.io/badge/Power_BI-Reference-F2C811?style=for-the-badge&logo=powerbi&logoColor=black" alt="Power BI">
<img src="https://img.shields.io/badge/React-19-20232A?style=for-the-badge&logo=react" alt="React">
<img src="https://img.shields.io/badge/TypeScript-5.8-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript">
<img src="https://img.shields.io/badge/Python-Data_Engineering-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
<img src="https://img.shields.io/badge/GitHub_Actions-CI%2FCD-2088FF?style=for-the-badge&logo=githubactions&logoColor=white" alt="GitHub Actions">
</p>
<p align="center"><strong>8 Dashboards · 69 KPI Cards · 39,572 Synthetic Records · 70 Local Tests Passed</strong></p>
<p align="center">🚀 Interactive Demo — Live on GitHub Pages</p>

---

<!-- LIVE-DEMO-START -->

<p align="center">
  <a href="https://github.com/Minhphan0302/fabric-embedded-analytics-application/actions/workflows/ci.yml">
    <img src="https://github.com/Minhphan0302/fabric-embedded-analytics-application/actions/workflows/ci.yml/badge.svg?branch=main" alt="Continuous Integration">
  </a>
  <a href="https://github.com/Minhphan0302/fabric-embedded-analytics-application/actions/workflows/deploy.yml">
    <img src="https://github.com/Minhphan0302/fabric-embedded-analytics-application/actions/workflows/deploy.yml/badge.svg?branch=main" alt="Deployment">
  </a>
  <img src="https://img.shields.io/badge/Tests-70%20passed-238636" alt="70 tests passed">
</p>

<p align="center">
  <a href="https://minhphan0302.github.io/fabric-embedded-analytics-application/">
    <img src="https://img.shields.io/badge/Launch%20Interactive%20Dashboard-008575?style=for-the-badge&amp;logo=microsoftfabric&amp;logoColor=white" alt="Launch Interactive Dashboard">
  </a>
</p>

<p align="center">
  <strong>8 Interactive Dashboards · 5 Demo Accounts · 39,572 Synthetic Records</strong>
</p>

<!-- LIVE-DEMO-END -->

## 🎯 Business Problem

Enterprise Power BI reports serve a growing number of business users across departments, operational teams, and management levels. However, many of these users only need to consume reports rather than develop or manage them.

Depending on the existing capacity and licensing model, assigning individual Power BI licenses to every report consumer can significantly increase recurring operational costs as the organization scales.

To address this challenge, the enterprise solution leverages **Microsoft Fabric Apps and Rayfin** to build and host a centralized embedded analytics application, adopting the **Power BI Embedded — App Owns Data** architecture.

Rayfin provides the application development framework, SDK, and backend capabilities, while Microsoft Fabric Apps provides the managed hosting environment.

Instead of granting every business user direct access to Power BI workspaces, the application provides a centralized entry point for authorized report consumption. The backend authenticates with Power BI REST APIs using a **Microsoft Entra ID service principal**, retrieves report metadata, and generates embed tokens after validating user-level report permissions.

### Business Objectives

- **License Cost Optimization:** Reduce dependency on individual Power BI licenses for report consumers through an eligible capacity-based embedding model.
- **Centralized Report Distribution:** Provide a unified application for accessing enterprise business reports.
- **Controlled Report Access:** Manage application and report-level permissions independently of direct Power BI workspace access.
- **Scalable Report Consumption:** Support a growing business audience without relying solely on per-user licensing.
- **Operational Governance:** Automate permission synchronization, report session renewal, and diagnostic logging.
- **Fabric-Native Application Development:** Leverage Rayfin and Fabric Apps for integrated application development, backend services, authentication, and hosting.

This portfolio project demonstrates the enterprise architecture through a functional browser-based application for a fictional property and facility management business.

The public demonstration uses synthetic datasets and simulated application services hosted on GitHub Pages, while the technical documentation describes the enterprise integration architecture using Microsoft Fabric Apps, Rayfin, Microsoft Entra ID, and Power BI Embedded.

> Actual licensing requirements and cost savings depend on the selected capacity, application access requirements, embedding configuration, and applicable Microsoft licensing terms.

**Official References:**

- [Microsoft Fabric Apps](https://learn.microsoft.com/en-us/fabric/apps/overview)
- [Microsoft Rayfin](https://learn.microsoft.com/en-us/fabric/apps/rayfin-overview)
- [Rayfin SDK — GitHub](https://github.com/microsoft/rayfin)
- [Power BI Embedded Analytics](https://learn.microsoft.com/en-us/power-bi/developer/azure-pbie-what-is-power-bi-embedded)


## ✨ Key Features

| Capability | Implementation in the demo | Engineering value |
|---|---|---|
| 🔐 Access management | Application, report and admin checks | Explicit authorization boundaries |
| 🔑 Report sessions | Expiration and renewal simulation | Session lifecycle management |
| 🔄 Synchronization | Snapshots, reconciliation, history | Controlled permission updates |
| 🛡️ Concurrency | In-memory execution lock | Prevent overlapping simulated runs |
| 🩺 Diagnostics | Runtime records and synthetic history | Operational traceability |
| 📊 Analytics | Interactive SVG charts, KPIs and filters | Business performance exploration |
| 🧪 Validation | Node and Python tests | Reproducible quality checks |

## 🏗️ Solution Architecture

### Enterprise Integration — Microsoft Fabric Apps & Rayfin

![Enterprise Architecture](docs/diagrams/enterprise-architecture.svg)

The enterprise reference architecture adopts a Fabric-native application development approach using **Rayfin SDK and Microsoft Fabric Apps**.

The solution separates application hosting, user authentication, report authorization, embedded analytics, and operational data management into distinct architectural layers.

| Component | Responsibility |
|---|---|
| Microsoft Fabric Apps | Managed application hosting environment |
| Rayfin SDK | Application development and backend integration |
| Microsoft Entra ID | Business user authentication |
| Backend functions | Trusted identity validation and report authorization |
| Service Principal | Application-level authentication with Microsoft APIs |
| Power BI Embedded | Report metadata retrieval and embed token generation |
| Fabric SQL | User permissions, report access and operational records |
| Fabric Pipeline | Automated permission synchronization |
| Dataflow Gen2 | Source data ingestion and transformation |
| Fabric Workspace | Power BI reports and semantic models |

The enterprise diagram represents the target integration architecture. The public portfolio implements a browser-based simulation rather than deploying these enterprise services.

## 🔗 High-Level Integration Workflow

![Authorization Sequence](docs/diagrams/authorization-sequence.svg)

### Report Access and Embedding Lifecycle

1. A business user accesses the application hosted through Microsoft Fabric Apps.
2. Microsoft Entra ID establishes the authenticated user identity.
3. Rayfin backend functions validate application access and report-level permissions against the authorization store.
4. The backend acquires an application access token using a Microsoft Entra ID service principal.
5. Power BI REST APIs return report metadata and generate a scoped embed token.
6. The frontend renders the authorized Power BI report using the embedding client.
7. Before token expiration, the application requests renewal and the backend revalidates report permissions.

### Security and Authorization Principles

- Derive caller identity from trusted authentication context.
- Never trust browser-supplied email addresses as proof of identity.
- Separate service principal credentials from end-user permissions.
- Keep application credentials and API access tokens on the backend.
- Return only the required embedding configuration and scoped embed token.
- Reauthorize each embed request and token renewal.
- Supply effective identity and configured RLS roles where applicable.

Actual row-level security enforcement depends on the semantic model configuration and must be independently validated.

The public demo simulates this lifecycle without connecting to a live Microsoft tenant.

## 🔐 Authentication & Authorization

| Report | Admin | Executive | Operations | Finance |
|---|:---:|:---:|:---:|:---:|
| Portfolio Overview | ✓ | ✓ | ✓ | ✓ |
| Work Order Intelligence | ✓ | ✓ | ✓ | — |
| Asset Health & Reliability | ✓ | ✓ | ✓ | — |
| Maintenance Planning | ✓ | ✓ | ✓ | — |
| Financial & Cost Control | ✓ | ✓ | — | ✓ |
| Energy & Carbon Insights | ✓ | ✓ | ✓ | — |
| Supplier Performance | ✓ | ✓ | — | — |
| Service Experience | ✓ | ✓ | — | — |
| Synchronization | ✓ | — | — | — |

The demo models five-minute report sessions, renewal 30 seconds before expiration and a 60-second permission cache. Sign-out clears session state. DEV/UAT/PROD permission configurations exist in the model; the public UI uses simulated PROD without an environment selector.

## 🔄 User Access Synchronization

### Enterprise reference: source-to-permission pipeline

![Access Synchronization](docs/diagrams/access-synchronization.svg)

The demo includes duplicate-key validation, caller-change handling, permission reconciliation and concurrent execution prevention. No live pipeline is triggered.

## 🩺 Operational Diagnostics

The demo models correlation identifiers, execution state, history and diagnostic events. In an enterprise deployment, unexpected backend failures should produce sanitized, best-effort diagnostic records without replacing the original error. Persistent SQL logging and distributed locking are reference patterns, not deployed services in this project.

## 📊 Data Architecture & Business Analytics

| Dataset group | Tables | Records |
|---|---:|---:|
| Shared dimensions | 6 | 1,266 |
| Business facts | 5 | 37,531 |
| Application and operational data | 6 | 775 |
| **Total** | **17** | **39,572** |

Dimensions: date (730), region (4), property (24), asset (480), category (8), vendor (20).

| Fact | Records |
|---|---:|
| Work orders | 10,000 |
| Maintenance | 3,840 |
| Finance | 576 |
| Energy | 17,520 |
| Service quality | 5,595 |

Application data: 5 users, 8 reports, 69 access records, 3 sync-admin records, 90 sync history records and 600 diagnostic records.

## 🛠️ Technology Stack

### Public Demo — Implemented

| Layer | Technology |
|---|---|
| Frontend | React 19, TypeScript 5.8, CSS, SVG |
| Build | Vite 6.4, Node.js 24, npm |
| Application services | Typed TypeScript mock services |
| Data engineering | Python, JSON, fact/dimension modeling |
| Authentication | Synthetic identity simulation |
| Authorization | Role-based access simulation |
| Testing | Node.js test runner, Python unittest |
| CI/CD | GitHub Actions |
| Hosting | GitHub Pages |

### Enterprise Integration — Reference Architecture

| Layer | Technology |
|---|---|
| Application development | Microsoft Rayfin SDK |
| Application hosting | Microsoft Fabric Apps |
| Deployment tooling | Rayfin CLI |
| Backend integration | Rayfin backend functions |
| User authentication | Microsoft Entra ID |
| API authentication | Microsoft Entra ID Service Principal |
| Embedded analytics | Power BI Embedded — App Owns Data |
| API integration | Power BI REST APIs, Fabric REST APIs |
| Analytics platform | Microsoft Fabric |
| Authorization store | Fabric SQL |
| Data integration | Dataflow Gen2 |
| Orchestration | Fabric Pipeline |
| Semantic layer | Power BI semantic models |
| Operational monitoring | Synchronization history and backend diagnostics |

Enterprise technologies are documented integration references, not dependencies or live services deployed by the public demonstration.

## 🚀 CI/CD Pipeline

![Ci Cd](docs/diagrams/ci-cd.svg)

Two workflows are configured: [CI](.github/workflows/ci.yml) and [deployment](.github/workflows/deploy.yml). Deployment runs its own validation gate. Both workflows have been successfully executed on GitHub-hosted runners.

## 🌐 Interactive Demo — Report Access Management

<!-- DEMO-LINK-START -->
**Live Application:** [Open Interactive Dashboard](https://minhphan0302.github.io/fabric-embedded-analytics-application/)

No installation or Microsoft account is required. Select a demo
identity to explore the simulated report access permissions.
<!-- DEMO-LINK-END -->

**Deployment status:** Successfully deployed to GitHub Pages. The public application has been verified using Playwright across all eight dashboards.

1. Select **Sign in** and choose a synthetic identity.
2. Explore the permitted reports in the sidebar.
3. Use the administrator account to explore synchronization status and history.
4. Sign out and switch accounts to compare access.
5. Select Unauthorized User to observe application access denial.

| Identity | Application | Reports | Sync administration |
|---|---|---:|---|
| System Administrator | Allowed | 8/8 | Enabled |
| Executive | Allowed | 8/8 | Restricted |
| Operations Manager | Allowed | 5/8 | Restricted |
| Finance Analyst | Allowed | 2/8 | Restricted |
| Unauthorized User | Denied | 0/8 | Restricted |

> No real Microsoft account or password is required. The demo uses simulated identity and authorization; all bundled data is public synthetic data.

## 📸 Application & Dashboard Showcase

The application provides a centralized analytics workspace with
role-based report navigation, administrative synchronization,
and eight interactive business reporting modules.

All screenshots below were captured automatically using Playwright
from the local production build.

### Application Experience

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/screenshots/application/welcome-page.png" alt="Application welcome page" width="100%">
      <br><strong>Welcome Page</strong>
    </td>
    <td width="50%" align="center">
      <img src="docs/screenshots/application/account-selection.png" alt="Demo account selection" width="100%">
      <br><strong>Demo Account Selection</strong>
    </td>
  </tr>
</table>

### User Access Synchronization

Administrator-only synchronization interface demonstrating execution
status, permission reconciliation, and operational history.

![User Access Synchronization](docs/screenshots/application/access-synchronization.png)

### Business Analytics Dashboards

#### 01 — Portfolio Overview

A consolidated view of portfolio performance across operational,
financial, asset, energy, supplier, and service experience metrics.

![Portfolio Overview](docs/screenshots/dashboards/01-portfolio-overview.png)

#### 02 — Work Order Intelligence

Work order volume, completion, SLA compliance, backlog, lead time, and operational cost.

![02 — Work Order Intelligence](docs/screenshots/dashboards/02-work-order-intelligence.png)


#### 03 — Asset Health & Reliability

Asset condition, age distribution, reliability, maintenance expenditure, and asset attention priorities.

![03 — Asset Health & Reliability](docs/screenshots/dashboards/03-asset-health-reliability.png)


#### 04 — Maintenance Planning

Preventive maintenance schedules, completion performance, delays, and cost variance.

![04 — Maintenance Planning](docs/screenshots/dashboards/04-maintenance-planning.png)


#### 05 — Financial & Cost Control

Budget utilization, actual expenditure, cost composition, and financial variance.

![05 — Financial & Cost Control](docs/screenshots/dashboards/05-financial-cost-control.png)


#### 06 — Energy & Carbon Insights

Electricity consumption, water usage, carbon emissions, utility expenditure, and energy intensity.

![06 — Energy & Carbon Insights](docs/screenshots/dashboards/06-energy-carbon-insights.png)


#### 07 — Supplier Performance

Supplier workload, SLA performance, operational cost, and service quality.

![07 — Supplier Performance](docs/screenshots/dashboards/07-supplier-performance.png)


#### 08 — Service Experience

Customer satisfaction, feedback coverage, service ratings, and complaint analysis.

![08 — Service Experience](docs/screenshots/dashboards/08-service-experience.png)


---

## 📥 Installation & Setup

Prerequisites: Node.js 24, npm, Python 3 and Git. From the repository root:

```bash
npm ci --prefix frontend
npm --prefix frontend run dev
```

Open the URL displayed by Vite. To validate and preview the production build:

```bash
bash tests/run.sh
npm --prefix frontend run preview
```

## 🧪 Testing & Quality Assurance

| Test group | Local result |
|---|---:|
| Foundation and permission comparison | 6/6 |
| Authentication, authorization and sessions | 21/21 |
| Synchronization and diagnostics | 14/14 |
| Synthetic data integrity | 13/13 |
| Independent KPI baselines | 16/16 |
| **Total** | **70/70** |

Additional checks: 18 foreign-key relationships, TypeScript compilation, production preview, configured sensitive-data pattern screening, Git history screening and dependency audit. The recorded local npm audit found zero known vulnerabilities at the time of testing. These checks do not establish comprehensive security or browser-level KPI coverage.

## 📈 Build & Performance

| Metric | Recorded local build |
|---|---:|
| Vite build phase | 354 ms |
| Transformed modules | 72 |
| JavaScript bundle | 324.54 kB |
| JavaScript gzip | 93.47 kB |
| CSS bundle | 19.46 kB |
| CSS gzip | 3.92 kB |

These are local build measurements, not browser load-time or production latency benchmarks.

## 📚 Technical Documentation

| Document | Purpose |
|---|---|
| [Engineering approach](docs/architecture/engineering-approach.md) | Design principles |
| [System architecture](docs/architecture/system-architecture.md) | Component boundaries |
| [Service contracts](docs/architecture/service-contracts.md) | Interfaces and dependencies |
| [Environment management](docs/architecture/environment-management.md) | Configuration isolation |
| [Power BI embedding](docs/integration/power-bi-embedding.md) | Embed lifecycle reference |
| [Fabric synchronization](docs/integration/fabric-synchronization.md) | Pipeline and reconciliation patterns |
| [Access control](docs/security/access-control.md) | Authorization and session model |
| [Backend reference](backend/reference/README.md) | Enterprise implementation guidance |

## 🛡️ Data Privacy & Implementation Boundaries

| Capability | Public demo | Enterprise reference |
|---|---|---|
| Hosting | GitHub Pages | Microsoft Fabric Apps |
| Application framework | React and TypeScript | Rayfin SDK integration |
| Identity | Synthetic account picker | Entra ID / SSO |
| Authorization | Browser-side simulation | Trusted server-side checks |
| Reports | React and SVG | Power BI Embedded |
| Sessions | Simulated session lifecycle | Scoped embed tokens |
| Synchronization | Mock execution | Fabric REST API and pipelines |
| Diagnostics | Synthetic and runtime records | Persistent sanitized logging |
| Data | Public synthetic JSON | Protected enterprise data |

The demo is independently developed with synthetic data. It is not an official Microsoft product. No internal technical specification, proprietary code, production credentials or enterprise identifiers are intended for publication. Client-side authorization is not a security boundary. No real RLS enforcement, live tenant integration or distributed lock is deployed.

Known limitation: finance and energy synthetic datasets have a utilities cost reconciliation difference of 7,963,253.24. Independent KPI tests verify reference calculations rather than every React rendering path.

## 💼 Engineering Highlights

- Layered application design and typed service contracts.
- Fact/dimension data modeling and reproducible generation.
- Multi-layer authorization and session lifecycle simulation.
- Permission reconciliation, execution control and diagnostics.
- Interactive business reporting with eight analytical modules.
- Automated validation and static deployment configuration.

---

## 👨‍💻 Author

**Minh Phan — Business Intelligence Analyst** — Data Engineering | Microsoft Fabric | Power BI | Data Analytics

[GitHub Profile](https://github.com/Minhphan0302)
