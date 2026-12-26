# TransitFlow — Public Transport Optimizer

![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL%20%2B%20PostGIS-16-4169E1?logo=postgresql&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Analytics-150458?logo=pandas&logoColor=white)

TransitFlow is a transit operations and timetable adherence platform built with Django 5.2, Django REST Framework, Pandas, PostgreSQL/PostGIS, and React 19. It compares route performance, ingests vehicle telemetry with crowding detection, provides a route-filtered playback scrubber, and manages service disruption notices.

## Table of Contents

- [Real-World Problem & Value Proposition](#real-world-problem--value-proposition)
- [Key Capabilities](#key-capabilities)
- [Application Screenshots](#application-screenshots)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [Major Workflows](#major-workflows)
- [Database & Data Model](#database--data-model)
- [API Overview](#api-overview)
- [Security & Validation](#security--validation)
- [Project Structure](#project-structure)
- [Local Setup & Running](#local-setup--running)
- [Automated Tests & Verification](#automated-tests--verification)
- [Limitations & Roadmap](#limitations--roadmap)
- [Documentation Index](#documentation-index)

## Real-World Problem & Value Proposition

Transit dispatchers need immediate visibility into which corridors are slipping off-schedule or exceeding vehicle capacity (`>= 85%` load) so they can adjust headways and publish rider disruption notices before bunching cascades.

## Key Capabilities

- **Route Comparison Analytics**: Pandas-backed aggregation (`compute_route_comparison`) calculating on-time adherence (`|delay| <= 180s`), average load `%`, average delay, and crowding alert counts.
- **Vehicle Telemetry & Playback**: Ingest validated vehicle telemetry (`POST /api/v1/telemetry`), filter playback samples by route, and scrub through historical samples.
- **Disruption Notice Lifecycle**: Publish validated disruption notices (`MODERATE`, `HIGH`, `CRITICAL`) and resolve active disruptions (`PATCH /api/v1/disruptions/{id}/resolve`).

## Application Screenshots

| Desktop Operations Console | Mobile Responsive View (`375px`) |
|---|---|
| ![TransitFlow Desktop Dashboard](docs/assets/screenshots/dashboard.png) | ![TransitFlow Mobile View](docs/assets/screenshots/mobile-dashboard.png) |

| Screenshot | What It Demonstrates | Linked Verification |
|---|---|---|
| `docs/assets/screenshots/dashboard.png` | Route comparison cards, vehicle playback scrubber, telemetry form, and disruption notices | `frontend/e2e/run-e2e.mjs` (desktop `1280x800`) |
| `docs/assets/screenshots/tablet-dashboard.png` | Responsive layout at tablet width | `frontend/e2e/run-e2e.mjs` (tablet `768x1024`) |
| `docs/assets/screenshots/mobile-dashboard.png` | Single-column mobile layout with zero horizontal overflow | `frontend/e2e/run-e2e.mjs` (mobile `375x812`) |

## Technology Stack

- **Backend**: Python 3.14, Django 5.2, Django REST Framework, Pandas, `psycopg` (v3)
- **Frontend**: React 19, TypeScript, Vite, Tailwind CSS v4
- **Infrastructure**: PostgreSQL 16 + PostGIS 3.4 (`15504`), Redis 7 (`16404`), Apache Kafka 3.9 (`19094`, provisioned in Docker Compose)

## System Architecture

```mermaid
flowchart LR
    Operator["Dispatcher Browser (React 19 :13104)"] -->|REST / JSON| API["Django + DRF API (:14104)"]
    API --> Analytics["Pandas Route Analytics (transit/services.py)"]
    API --> PG["PostgreSQL + PostGIS (:15504)"]
```

## Major Workflows

1. **Telemetry Ingestion & Crowding Detection**: Dispatcher submits route, vehicle ID, passenger count, and schedule delay. DRF `TelemetryInputSerializer` validates bounds; the backend flags `crowding_alert` when `passenger_count >= capacity * 0.85`.
2. **Disruption Publish & Resolve**: Dispatcher publishes a notice (`POST /api/v1/disruptions`) and resolves it (`PATCH /api/v1/disruptions/{id}/resolve`) once cleared.

## Database & Data Model

- `TransitRoute`: `code` (unique), `name`, `corridor`, `headway_minutes`, `capacity_per_vehicle`
- `VehicleTelemetry`: `route` (FK), `vehicle_id`, `latitude`, `longitude`, `speed_kmh`, `passenger_count`, `schedule_delay_sec`, `recorded_at`
- `DisruptionNotice`: `route` (FK), `severity`, `title`, `message`, `active`, `created_at`

## API Overview

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/v1/health` | Database connectivity check (`503` if down) |
| `GET` | `/api/v1/routes/compare` | Pandas route adherence & crowding summary |
| `GET` / `POST` | `/api/v1/telemetry` | List (optional `?route=`) or ingest vehicle telemetry |
| `GET` / `POST` | `/api/v1/disruptions` | List active or publish disruption notices |
| `PATCH` | `/api/v1/disruptions/{pk}/resolve` | Deactivate a disruption notice (`409` if already resolved) |

## Security & Validation

- `DEBUG` defaults to `False` (`0`) in `settings.py` to prevent stack-trace/settings disclosure.
- `CORS_ALLOWED_ORIGINS` and `ALLOWED_HOSTS` are restricted via environment configuration.
- `TelemetryInputSerializer` and `DisruptionInputSerializer` enforce bounds, choices, and non-blank strings.

## Project Structure

```text
transitflow/
├── backend/
│   ├── transit/             # models.py, serializers.py, services.py, views.py, urls.py, tests.py
│   ├── transitflow_api/     # settings.py, urls.py, wsgi.py
│   └── requirements.txt
├── frontend/
│   ├── e2e/run-e2e.mjs      # Playwright E2E suite
│   └── src/App.tsx
├── docs/
├── docker-compose.yml
└── docker-compose.host.yml
```

## Local Setup & Running

```bash
cp .env.example .env
docker compose -f docker-compose.yml -f docker-compose.host.yml up -d

# Backend
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_transit
.venv/bin/python manage.py runserver 127.0.0.1:14104

# Frontend (new terminal)
cd frontend && npm install && npm run build && npx vite preview --port 13104 --host 127.0.0.1
```

## Automated Tests & Verification

- **Backend Pytest** (`DJANGO_SETTINGS_MODULE=transitflow_api.settings .venv/bin/python -m pytest -v transit/tests.py`): **2 passed** (Pandas analytics + telemetry/disruption validation & resolution).
- **Frontend Build** (`tsc && vite build`): **passed**.
- **Playwright E2E** (`node frontend/e2e/run-e2e.mjs`): **passed** across desktop, tablet, and mobile viewports with reload persistence and 0 console/page errors.

## Limitations & Roadmap

- Kafka and Celery are provisioned in Docker Compose and `requirements.txt` for future streaming ingestion, while current telemetry ingestion is synchronous via DRF.
- No authentication/RBAC is implemented on API endpoints.
- Planned: MapLibre live vehicle map, Kafka consumer worker, and DRF JWT authentication.

## Documentation Index

- [Audit Report](docs/AUDIT_REPORT.md) · [Feature Verification Matrix](docs/FEATURE_VERIFICATION_MATRIX.md) · [Defect Register](docs/DEFECT_REGISTER.md)
- [E2E Test Report](docs/E2E_TEST_REPORT.md) · [Security Audit](docs/SECURITY_AUDIT.md) · [Final Quality Report](docs/FINAL_QUALITY_REPORT.md)

## License

Copyright 2026 Jimit Chavda. Licensed under the [Apache License, Version 2.0](LICENSE).
