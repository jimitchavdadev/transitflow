# Codebase Guide — TransitFlow: Public Transport Optimizer (U04)

**Verification Status:** `IMPLEMENTED AND VERIFIED`

## 1. Directory & File Inventory
Total tracked source/config files (excluding `node_modules`, `.next`, `.git`, build caches): **30**

```text
.env
.env.example
.gitignore
CHANGELOG.md
PROJECT_STATUS.md
README.md
TESTING.md
docker-compose.host.yml
docker-compose.yml
backend/manage.py
backend/requirements.txt
backend/transit/models.py
backend/transit/services.py
backend/transit/tests.py
backend/transit/urls.py
backend/transit/views.py
backend/transit/management/commands/seed_transit.py
backend/transit/migrations/0001_initial.py
backend/transit/migrations/__init__.py
backend/transitflow_api/settings.py
backend/transitflow_api/urls.py
backend/transitflow_api/wsgi.py
frontend/index.html
frontend/package-lock.json
frontend/package.json
frontend/tsconfig.json
frontend/vite.config.ts
frontend/src/App.tsx
frontend/src/index.css
frontend/src/main.tsx
```

## 2. Entry Points & Key Files
- **Frontend entry/pages:**
- `frontend/src/App.tsx`
- **Test suites:**
- None detected in static file scan.

## 3. Dependency Management
- **Backend packages:** Django, celery, django-cors-headers, djangorestframework, kafka-python-ng, pandas, psycopg[binary], pytest, pytest-django, redis
- **Frontend packages:** @tailwindcss/vite, @types/react, @types/react-dom, @vitejs/plugin-react, maplibre-gl, react, react-dom, tailwindcss, typescript
