# ADR-0001: Modular monolith with Hexagonal Architecture + DDD

- **Status:** Accepted
- **Date:** 2026-07-02

## Context

NexusAI is a flagship platform that must demonstrate production-grade engineering while
staying fast to iterate on by a small team. We need clear module boundaries and the
option to extract services later, without paying distributed-systems costs up front.

## Decision

Build a **modular monolith** using **Hexagonal (Ports & Adapters)** architecture with
**Domain-Driven Design**. Enforce a strict inward dependency rule:

```
interface → infrastructure → application → domain
```

The domain layer contains no framework or SDK imports. Ports are defined in the
application layer; adapters implement them in infrastructure. The rule is enforced
automatically by **import-linter** in CI, not by convention.

## Consequences

- Fast local development and a single deployable artifact.
- Business logic is isolated and independently testable with in-memory adapters.
- Modules can later be promoted to standalone services along existing port seams.
- Requires discipline at boundaries — mitigated by automated architecture contracts.
