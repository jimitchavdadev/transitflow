# Database and Data Model — TransitFlow: Public Transport Optimizer (U04)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Database Technology
- Infrastructure images: apache/kafka:3.9.0, postgis/postgis:16-3.4-alpine, redis:7-alpine

## 2. Detected Entities / Tables
- `TransitRoute`
- `VehicleTelemetry`
- `DisruptionNotice`

## 3. Entity Relationship Diagram
```mermaid
erDiagram
    TransitRoute {
        int id PK
    }
    VehicleTelemetry {
        int id PK
    }
    DisruptionNotice {
        int id PK
    }
```

## 4. Migrations & Seed Data
- Schema creation and seed data are executed during service startup or via project migration commands documented in `DEVELOPMENT_AND_SETUP.md`.
