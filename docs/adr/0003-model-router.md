# ADR-0003: Model provider abstraction and routing

- **Status:** Accepted
- **Date:** 2026-07-02

## Context

The platform must call multiple LLM providers, survive provider outages, and avoid
coupling business logic to any one vendor SDK.

## Decision

Define a `ModelProvider` **port** in the application layer. Implement it with a
**LiteLLM**-backed adapter that offers a single interface across providers. Route to
**Claude (`claude-opus-4-8`)** as the primary model with an **OpenAI** fallback. Model
selection and keys are injected via configuration, never hardcoded.

## Consequences

- Business/agent code depends only on the `ModelProvider` port, not a vendor SDK.
- Failover and per-task model selection live in one routing adapter.
- Adding a provider is an adapter/config change, not a domain change.
