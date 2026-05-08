# Deployment

## Local

- `docker compose up --build` from `infrastructure/`

## Production notes

- move runtime state from in-memory storage to PostgreSQL/Redis
- run Next.js behind Nginx or a managed proxy
- store secrets in a proper secret manager
- restrict admin accounts and rotate credentials
- enable real observability and job scheduling
