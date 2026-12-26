# Security Audit — TransitFlow: Public Transport Optimizer

## Verified Controls & Findings
- **Debug Mode**: Changed `DEBUG` default from `1` to `0` in `settings.py` so stack traces are never leaked.
- **CORS & Hosts**: Replaced `CORS_ALLOW_ALL_ORIGINS = True` with `CORS_ALLOWED_ORIGINS` and restricted `ALLOWED_HOSTS`.
- **Input Validation**: All POST endpoints now validate via DRF `Serializers`.
- **Auth Scope**: No authentication/RBAC implemented (operator dashboard).

## Operational Note
Local development secrets in `.env` are non-production placeholders and must be replaced via a secret manager before any production deployment.
