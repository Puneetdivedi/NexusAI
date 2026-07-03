# Architecture

NexusAI is a **modular monolith** structured with **Hexagonal (Ports & Adapters)**
architecture and **Domain-Driven Design**.

## Layers

| Layer | Package | Responsibility | May depend on |
|-------|---------|----------------|---------------|
| Domain | `nexus.domain` | Entities, value objects, domain events, invariants | *(nothing)* |
| Application | `nexus.application` | Use cases, ports (interfaces), DTOs | domain |
| Infrastructure | `nexus.infrastructure` | Adapters implementing ports (DB, LLM, auth, cache) | application, domain |
| Interface | `nexus.interface` | Delivery mechanisms (FastAPI HTTP, CLI) | infrastructure, application, domain |

## The dependency rule

Dependencies point **inward only**. The domain is the stable core and knows nothing
about frameworks, databases, or transport. Ports are declared in `application`;
adapters live in `infrastructure`. This is enforced in CI by **import-linter**
(`make arch` / `lint-imports`), so a violating import fails the build rather than
relying on discipline.

## Why a monolith (for now)

A single deployable keeps the feedback loop fast and avoids premature distributed-systems
complexity. Because seams are drawn at the port boundaries, individual modules can be
extracted into services later without rewriting the domain. See
[ADR-0001](adr/0001-modular-monolith.md).
