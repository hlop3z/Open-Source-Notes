# Authorization & Policy Infrastructure

A collection of technologies, frameworks, languages, and engines for defining, evaluating, and enforcing authorization policies and access control decisions.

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

## Technologies

### Authorization Policy Languages & Engines

Tools designed to define, validate, and evaluate authorization policies.

| Technology                                                  | Description                                                                   |
| ----------------------------------------------------------- | ----------------------------------------------------------------------------- |
| [Cedar](https://www.cedarpolicy.com/)                       | Declarative authorization policy language with a dedicated evaluation engine. |
| [Open Policy Agent (OPA)](https://www.openpolicyagent.org/) | General-purpose policy engine using the Rego policy language.                 |
| [Cerbos](https://www.cerbos.dev/)                           | Policy-based authorization engine for application access control.             |
| [Oso](https://www.osohq.com/)                               | Authorization framework for implementing application-level access control.    |

### Relationship-Based Authorization (ReBAC)

Systems focused on fine-grained permissions through relationships between users, resources, and other entities.

| Technology                             | Description                                                                     |
| -------------------------------------- | ------------------------------------------------------------------------------- |
| [OpenFGA](https://openfga.dev/)        | Fine-grained authorization system inspired by Google's Zanzibar architecture.   |
| [SpiceDB](https://authzed.com/spicedb) | Relationship-based authorization database inspired by Zanzibar.                 |
| [Permify](https://permify.co/)         | Fine-grained authorization system supporting relationship-based access control. |
| [Ory Keto](https://www.ory.sh/keto/)   | Relationship-based access control system inspired by Zanzibar.                  |

### Authorization Frameworks & Libraries

Libraries and frameworks providing authorization primitives and access control abstractions.

| Technology                    | Description                                                                        |
| ----------------------------- | ---------------------------------------------------------------------------------- |
| [Casbin](https://casbin.org/) | Authorization library supporting ACL, RBAC, ABAC, and other access control models. |
| [CASL](https://casl.js.org/)  | JavaScript authorization library for defining and managing access permissions.     |

### Expression & Policy Languages

Languages and evaluation frameworks that can serve as building blocks for policy and authorization systems.

| Technology                                                   | Description                                                                            |
| ------------------------------------------------------------ | -------------------------------------------------------------------------------------- |
| [Common Expression Language (CEL)](https://cel.dev/)         | Portable, non-Turing-complete expression language for evaluating conditions and rules. |
| [Rego](https://www.openpolicyagent.org/docs/policy-language) | Declarative policy language used by Open Policy Agent.                                 |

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
