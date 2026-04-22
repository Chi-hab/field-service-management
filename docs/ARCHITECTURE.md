# Architecture

See the approved schema + roadmap for full entity/RBAC coverage. This doc captures the runtime architecture and invariants.

## Services (docker-compose)

| Service | Image | Port | Purpose |
| --- | --- | --- | --- |
| `db` | postgres:16-alpine | 5432 | Primary store |
| `redis` | redis:7-alpine | 6379 | Cache (db 0), Celery broker (db 1), result backend (db 2) |
| `backend` | built from `backend/` | 8000 | Django + DRF (gunicorn) |
| `worker` | same image | — | Celery worker |
| `beat` | same image | — | Celery beat (`django_celery_beat.DatabaseScheduler`) |
| `frontend` | built from `frontend/` (dev target) | 5173 | Vite dev server |

## Request flow

```
Browser  ─HTTPS─►  Nginx (prod) / Vite (dev)  ─/api─►  Django (gunicorn)
                                                         │
                      ┌──────────────────────────────────┼──────────────────────────────┐
                      ▼                                  ▼                              ▼
                Redis cache                        PostgreSQL                    Celery broker → worker / beat
```

## Caching + invalidation

- Per-view `cache_page` with `vary_on_headers('Authorization')` ensures per-user cache separation.
- Cache keys embed a *version* (`ver:<model>`) looked up from Redis — `post_save`/`post_delete` signals call `INCR` on that version, effectively invalidating all cached entries for the affected model. This beats enumerating keys and is resilient to partial cache misses.

## Authentication

- `POST /api/v1/auth/login/` returns `{ access, refresh, user }`. Access TTL is 15m, refresh TTL is 7d with rotation + blacklist (`rest_framework_simplejwt.token_blacklist`).
- Frontend stores tokens in `localStorage`. Axios response interceptor detects 401, fires a single `refresh` request, queues parallel in-flight requests against it, then retries on success. On refresh failure it clears tokens and dispatches a `fsm:auth:logout` DOM event the root app listens to.

## RBAC

| Layer | Responsibility |
| --- | --- |
| `HasRole` / `IsAdmin` / etc. in `apps/common/permissions.py` | Coarse method-level checks. |
| View `get_queryset` | Row-level scoping (e.g. technicians see only assigned WOs). |
| `WorkOrderAccessPolicy.has_object_permission` | Guards detail/mutation actions against cross-role leakage. |

## Throttling

Scoped throttles: `auth` (20/min), `read` (1000/min), `write` (120/min), `heavy-report` (10/min). Each viewset sets `throttle_scope` on the class and per-action via `get_throttles`.

## Testing

- Backend: `pytest`. Uses `config.settings.test` (sqlite in-memory, eager Celery, locmem cache).
- Frontend: `vitest` + jsdom.

## Logging

- Dev: human-readable `[timestamp] LEVEL name message` on stdout.
- Prod: structured JSON via `python-json-logger`, ready to ship to any log aggregator.

## Extensions deferred for v2 (not in this PR)

- Invoices, payments, reports (revenue, tech utilization, SLA compliance).
- Multi-tenancy (Organization → Customer).
- PostGIS + geodistance-based technician dispatch.
- SMS (Twilio) / push (FCM) notification channels.
- S3 / cloud storage via `django-storages`.
