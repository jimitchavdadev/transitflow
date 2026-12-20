# System Architecture — TransitFlow: Public Transport Optimizer (U04)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Architectural Style
TransitFlow: Public Transport Optimizer follows a decoupled client-server architecture with a dedicated API backend, persistent datastore(s), and an interactive frontend client.

## 2. High-Level Architecture Diagram
```mermaid
flowchart LR
    User["User / Operator"] --> UI["Frontend Client (@tailwindcss/vite, @types/react, @types/react-dom)"]
    UI -->|HTTP / JSON| API["Backend Service (Django, celery, django-cors-headers)"]
    API --> DB["Data Store (apache/kafka:3.9.0, postgis/postgis:16-3.4-alpine, redis:7-alpine)"]
```

## 3. Component Responsibilities
- **Frontend:** Located in `frontend/src/App.tsx`, handles user workflows, forms, and live API state rendering.
- **Backend API:** Exposes REST/HTTP endpoints (5 detected) and executes domain logic.
- **Database & Infrastructure:** Provisioned via `docker-compose.yml` (apache/kafka:3.9.0, postgis/postgis:16-3.4-alpine, redis:7-alpine).

## 4. Error Handling & Recovery
- Input validation errors return HTTP `400` / `422` JSON responses.
- Database schema initialization is idempotent on startup or migration execution.
