# Security

## Authentication
- Production authenticates via **Auth0** (OIDC) behind the `AuthProvider` port; a local
  JWT + password path is used for development. The provider is selected in the
  composition root — no use case depends on the choice.
- Access tokens are short-lived JWTs. The dev token service signs HS256 with
  `NEXUS_JWT_SECRET`; **set a strong secret in every non-dev environment.**

## Secrets & configuration
- All secrets and endpoints are injected via `NEXUS_`-prefixed environment variables
  (see `.env.example`). Nothing is hardcoded. `.env` is git-ignored.

## Passwords
- Stored only as PBKDF2-HMAC-SHA256 hashes (dev path). Swap in bcrypt/argon2 via the
  `PasswordHasher` port for production without touching use cases.

## Transport & data
- Terminate TLS at the edge. The API emits a correlation id (`X-Request-ID`) on every
  response for traceability.
- Domain errors never leak stack traces to clients; the error handler returns a typed,
  minimal JSON body.

## Reporting
Report suspected vulnerabilities privately to the maintainer rather than opening a
public issue.
