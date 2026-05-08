# Architecture

DealLens AI uses a modular monorepo with a typed frontend, typed FastAPI backend, shared contracts, and a bot-oriented search pipeline.

## Layers

- `apps/web`
  - public product discovery UI
  - admin UI
  - legal/compliance pages
- `apps/api`
  - search and comparison APIs
  - affiliate link generation
  - outbound click logging
  - admin and compliance endpoints
- `packages/shared`
  - shared TypeScript interfaces
- `infrastructure`
  - Docker Compose and PostgreSQL bootstrap schema

## Runtime model

The MVP runs on an in-memory repository to stay easy to demo and test, but the schema and deployment assets are shaped for PostgreSQL, Redis, and OpenSearch migration.

## Search flow

1. Create trace
2. Parse query
3. Plan marketplaces
4. Execute marketplace bots concurrently
5. Normalize
6. Deduplicate
7. Score
8. Recommend
9. Record bot runs and trace state
