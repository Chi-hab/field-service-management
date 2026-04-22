# Field Service Management

A production-oriented Field Service Management platform: Django REST Framework backend + React (Vite + TypeScript) frontend, orchestrated with Docker Compose (Postgres, Redis, Celery worker & beat, backend, frontend, nginx).

## Stack

- **Backend:** Django 5, DRF, Simple JWT (rotating refresh + blacklist), django-filter, drf-spectacular, Celery 5, Redis caching with `vary_on_headers` and signal-based invalidation, PostgreSQL 16.
- **Frontend:** React 18 + Vite + TypeScript, Tailwind CSS, shadcn/ui primitives, React Query (server state), Redux Toolkit (auth/UI slice), Axios with interceptors (auto-refresh JWT), React Router v6 with protected & role-scoped routes.
- **Infra:** docker-compose orchestrating `db`, `redis`, `backend`, `worker`, `beat`, `frontend`, `nginx`.

## Quick start

```bash
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
docker compose up --build
# backend:  http://localhost:8000
# api docs: http://localhost:8000/api/docs/
# frontend: http://localhost:5173
```

Seed demo data (admin, dispatcher, technician, customer accounts):

```bash
docker compose exec backend python manage.py seed_demo
```

Demo credentials (printed by `seed_demo`):

| role | email | password |
| --- | --- | --- |
| admin | admin@example.com | demo1234 |
| dispatcher | dispatcher@example.com | demo1234 |
| technician | tech@example.com | demo1234 |
| customer | customer@example.com | demo1234 |

## Layout

```
backend/                 Django project (apps under backend/apps/)
frontend/                Vite React app
nginx/                   reverse proxy config (dev + prod-style)
docker-compose.yml       service orchestration
docs/ARCHITECTURE.md     architecture + schema
```

## Backend highlights

- Custom `User` model with role enum (`ADMIN`, `DISPATCHER`, `TECHNICIAN`, `CUSTOMER`).
- Nested **writable** serializers for `WorkOrder` (tasks, assignments, part usages, time entries) with explicit `create`/`update` overrides.
- Custom DRF permission classes enforcing RBAC (object-level scoping in `get_queryset`).
- Redis cache with `vary_on_headers('Authorization')` on list endpoints; versioned cache keys bumped by `post_save`/`post_delete` signals.
- Celery tasks: email dispatch, SLA breach scanner (beat every 5 min), geocoding stub.
- Scoped throttling (`auth`, `read`, `write`, `heavy-report`), HTTPS settings gated by `DJANGO_DEBUG=0`.
- OpenAPI 3.0 schema at `/api/schema/`, Swagger UI at `/api/docs/`, ReDoc at `/api/redoc/`.

## Frontend highlights

- `src/lib/api.ts` — Axios instance with request (attach access token) and response (queue 401 requests during refresh) interceptors.
- `src/routes/ProtectedRoute.tsx` / `RoleRoute.tsx` — redirects unauthenticated users, enforces role on routes.
- React Query for `useWorkOrders`, `useCustomers`, etc. with automatic refetch on window focus.
- Redux Toolkit `authSlice` persists tokens to `localStorage` (access) + `httpOnly`-ish handling of refresh (stored separately to allow easy rotation).

## Tests

Backend: `docker compose exec backend pytest -q`
Frontend: `docker compose exec frontend npm test`

## License

MIT
