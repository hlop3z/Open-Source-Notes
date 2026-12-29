# Authorization & Policy Infrastructure

Concepts, distinctions, and references for defining, evaluating, and enforcing authorization policies and access control decisions.

This category covers fine-grained authorization, policy-as-code, declarative policy evaluation, and access control models across distributed systems and applications.

## Core Concepts

- **RBAC** — Role-Based Access Control
- **ABAC** — Attribute-Based Access Control
- **ReBAC** — Relationship-Based Access Control
- **ACL** — Access Control Lists
- **PBAC** — Policy-Based Access Control
- **Policy-as-Code** — Defining and managing policies through code and declarative languages.
- **PDP** — Policy Decision Point
- **PEP** — Policy Enforcement Point
- **PAP** — Policy Administration Point
- **PIP** — Policy Information Point

## Tools

The tools are in the [catalog](../dist/CATALOG.md) under Enterprise Foundations, with licenses and version advice. This draft keeps only what the catalog doesn't cover.

## Expression Languages

- [Common Expression Language (CEL)](https://cel.dev/) — Portable, non-Turing-complete expression language for evaluating conditions and rules. A building block for policy systems, not an authorization system.

## Architectural References

- [Google Zanzibar](https://research.google/pubs/zanzibar-googles-consistent-global-authorization-system/) — Google's global authorization system and architectural model for relationship-based access control.
- [NIST ABAC Guide](https://csrc.nist.gov/pubs/sp/800/162/upd2/final) — Guidance on attribute-based access control.
- [NIST RBAC](https://csrc.nist.gov/projects/role-based-access-control) — Research and standards related to role-based access control.

## Important Distinctions

These technologies are not interchangeable:

- **Cedar** provides an authorization-specific policy language and evaluation engine.
- **OpenFGA** provides a relationship-based authorization system with a dedicated relationship model and authorization API.
- **OPA** provides a general-purpose policy engine capable of evaluating authorization and non-authorization policies.
- **CEL** provides an expression language that can be embedded into applications and policy systems; it is not an authorization system by itself.
- **Google Zanzibar** is an architectural reference rather than an independently available open-source implementation.

The technologies in this collection can be used independently or combined as part of a broader authorization architecture.
