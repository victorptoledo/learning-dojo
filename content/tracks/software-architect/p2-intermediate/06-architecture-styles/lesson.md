# A Catalog of Architecture Styles

Layered, hexagonal, modular monolith and microservices are the styles this track has used so far.
They are not the only ones. An **architecture style** is a named combination of how a system is
split (its components), how the parts talk (connectors) and which quality attributes that buys.
Knowing the catalog lets you recognise what you are looking at and pick on purpose. This lesson
covers the classic styles, the presentation patterns MVC, MVP and MVVM, micro-frontends and
reactive systems.

## The classic styles

| Style | Shape | Good at | Pays with | Seen in |
| --- | --- | --- | --- | --- |
| **Client-server** | clients send requests to a server that owns data and logic | central control, simple clients | the server is a bottleneck and a single point of failure | web apps, databases |
| **Layered (n-tier)** | horizontal layers, each using the one below | simple, familiar, separation of concerns | changes cut through every layer; the "sinkhole" of pass-through layers | business apps |
| **Pipeline (pipes and filters)** | data flows through independent filters connected by pipes | composing, reusing and reordering steps; streaming | poor fit for interactive work; error handling across filters | Unix shells, compilers, ETL, CI |
| **Microkernel (plug-in)** | a small core plus plugins that register through it | extensibility, product customisation | the plugin contract is hard to change; plugin isolation | IDEs (Eclipse, VS Code), browsers, Jenkins |
| **Service-based** | a handful of coarse-grained services, often sharing one database | pragmatic split without microservice cost | shared database couples services | many "first split" systems |
| **SOA with an ESB** | enterprise services integrated through a central bus that routes and transforms | reuse across a large organisation (in theory) | the bus becomes a monolith of its own, slow change | 2000s enterprise integration |
| **Event-driven** | components react to events through a broker (broker or mediator topologies) | decoupling, scalability, responsiveness | hard to trace and to keep consistent | trading, IoT, e-commerce back ends |
| **Space-based** | processing units with replicated in-memory data grids; the database is written asynchronously | extreme and spiky load | complexity, eventual consistency, cost | ticketing, auctions, flash sales |
| **Microservices** | many small, independently deployable services, each owning its data | team autonomy, independent scaling | distributed-system complexity, operations cost | large product organisations |
| **Serverless** | functions and managed services triggered by events | no servers to run, pay per use | cold starts, vendor lock-in, limits | glue code, spiky workloads |

Two things to remember from the catalog:

- **SOA versus microservices.** Both are service-oriented. SOA aimed at enterprise-wide reuse with
  smart pipes (the ESB orchestrates and transforms); microservices aim at independent change with
  "smart endpoints and dumb pipes" and data owned by each service.
- **Styles combine.** A microservice is often layered or hexagonal inside; an event-driven system
  may use a pipeline for each event; a microkernel product may ship as a modular monolith.

## Presentation patterns: MVC, MVP, MVVM

All three separate the **model** (data and rules) from the **view** (what the user sees); they
differ in who handles input and how the view gets data.

| Pattern | Who handles input | How the view gets data | Testability |
| --- | --- | --- | --- |
| **MVC** | the **controller** receives input and updates the model | the view reads the model (or the controller picks a view and passes data) | controllers are testable; views less so |
| **MVP** | the view forwards input to the **presenter** | the presenter calls methods on a passive view interface (`showError(...)`) | presenter fully testable with a fake view |
| **MVVM** | the view binds commands to the **view model** | the view **binds** to observable properties of the view model | view model fully testable; no view references at all |

```text
MVC:   input ─▶ Controller ─▶ Model ─▶ View
MVP:   input ─▶ View ─▶ Presenter ─▶ Model;  Presenter ─▶ View.showX()
MVVM:  View ◀═ bindings ═▶ ViewModel (observables, commands) ─▶ Model
```

Server-side web frameworks (Spring MVC, Rails, ASP.NET MVC) use MVC. MVP is common in older
Android and WinForms code. MVVM is the norm wherever there is data binding: WPF and .NET MAUI,
Android with ViewModel and Compose, SwiftUI, and, in spirit, React, Vue and Angular, where
components render from state. The rule that makes MVVM work: **the view model knows nothing about
the view**, so all screen logic (validation, enabled states, loading flags) is tested without a UI.

## Micro-frontends

Micro-frontends apply microservice thinking to the browser: each team owns a vertical slice,
from database to UI, and ships its part of the page independently.

- **Composition**: at build time (packages, which re-couples releases), on the server (server-side
  includes, edge composition), or at run time in the browser (Module Federation, import maps, Web
  Components, iframes).
- **Rules**: no shared mutable state between slices, communication through events or the URL,
  a shared design system for a consistent look, and one owner for the shell (routing, auth).
- **Costs**: duplicated dependencies and larger bundles, inconsistent UX, harder performance work.
  Worth it for many teams on one product, rarely for one team.

## Reactive systems

The **Reactive Manifesto** describes systems that are **responsive** (answer in time), **resilient**
(stay responsive under failure, by isolation and replication), **elastic** (stay responsive under
varying load) and **message-driven** (asynchronous messages with clear boundaries and back
pressure). Actor systems (Akka, Orleans, Erlang/OTP) and event-driven microservices are typical
implementations.

**Reactive programming** is a related but different idea: composing asynchronous streams with
operators and **back pressure** (Reactive Streams, Project Reactor in Spring WebFlux, RxJava, RxJS).
It helps build reactive systems, but a reactive library does not make a system resilient or
elastic on its own.

## Choosing

Start from the quality attributes that matter most (the decision records lesson), then shortlist
styles that favour them and reject those that fight them. Most systems start simple (layered or
modular monolith) and adopt other styles where a part of the system needs them: a plug-in
mechanism for customers, a pipeline for imports, events for integration.

## Further reading

- Mark Richards and Neal Ford, *Fundamentals of Software Architecture*, 2nd edition (O'Reilly, 2025), part II "Architecture Styles"
- Martin Fowler, "GUI Architectures": <https://martinfowler.com/eaaDev/uiArchs.html>
- Microsoft Learn, "Model-View-ViewModel": <https://learn.microsoft.com/en-us/dotnet/architecture/maui/mvvm>
- Cam Jackson, "Micro Frontends": <https://martinfowler.com/articles/micro-frontends.html>
- The Reactive Manifesto: <https://www.reactivemanifesto.org/>
