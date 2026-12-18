# Authorization Models and Personal Data in APIs

Authentication says who is calling; **authorization** decides what they may do, to which
object, under which conditions. An earlier lesson covered OAuth scopes and object-level checks;
this one covers the **models** behind authorization decisions (RBAC, ABAC, ReBAC), where in an
API those decisions are made, and how an API handles **personal data (PII)** so it exposes,
logs and keeps no more than it must.

## Three models

| Model | Decides with | Good at | Weak at |
| --- | --- | --- | --- |
| **RBAC** (role-based) | the caller's roles, each a set of permissions | coarse, organisation-wide rights ("billing admins can refund") | per-object rights; roles multiply ("editor-of-project-42") |
| **ABAC** (attribute-based) | rules over attributes of subject, resource, action and context | conditions: tenant, department, data classification, time, location | hard to answer "who can see X?"; rules get complex |
| **ReBAC** (relationship-based) | a graph of relations between subjects and objects | sharing, hierarchies, groups ("viewers of the folder can view its documents") | needs a relation store kept in sync with the data |

### RBAC

```text
viewer:  documents:read
editor:  documents:read, documents:write          (inherits viewer)
admin:   documents:*, users:manage                 (inherits editor)
```

Keep roles few and meaningful, allow inheritance, and map them to OAuth scopes or token claims
at the edge. The classic failure is **role explosion**: once rights depend on the object, roles
are the wrong tool.

### ABAC

A policy is a rule over attributes:

```text
allow read on document
  if subject.tenant == resource.tenant
 and (resource.classification == "public" or subject.department == resource.department)
 and context.time within subject.working_hours
```

Policies live outside the code in a **policy engine** (Open Policy Agent with Rego, AWS Cedar,
XACML historically) and are evaluated by a **policy decision point (PDP)** that the API, the
**policy enforcement point (PEP)**, asks. Tenant isolation is the ABAC rule every multi-tenant
API needs, whatever else it uses.

### ReBAC

Google's **Zanzibar** paper popularised storing relations as tuples and deriving permissions
from them:

```text
document:roadmap#owner@user:ana
document:roadmap#parent@folder:plans
folder:plans#viewer@group:eng#member        (every member of eng is a viewer of the folder)
group:eng#member@user:bob

schema: editor = direct editors ∪ owners
        viewer = direct viewers ∪ editors ∪ viewers of the parent folder
check(document:roadmap, viewer, user:bob) → true, through the folder and the group
```

OpenFGA, SpiceDB, Permify and Ory Keto implement this model. They answer "can bob view the
roadmap?" and also "which documents can bob view?", which list endpoints need.

## Where decisions are made in an API

- **At the gateway or edge**: authenticate, check coarse scopes ("this token may call the
  billing API at all"). Cheap and early, but it does not know objects.
- **In the service, per object**: "may this caller read invoice 7?" This is where **Broken
  Object Level Authorization** (OWASP API1) happens when forgotten. Check on every access, by
  object, never by trusting an id from the client.
- **Per property**: some fields need more rights than the object (OWASP API3, broken object
  property level authorization): a user may read their profile but not their `risk_score`, may
  update `name` but not `role`. Use explicit response and input models per audience instead of
  serialising entities.
- **For lists and search**: filter in the query by what the caller may see (or ask the ReBAC
  service for the allowed ids); never fetch everything and filter afterwards, and never reveal
  counts of hidden objects.

Return `404` rather than `403` when even the existence of the object is secret; log every
denied decision with the reason; and test authorization like any other feature, with a matrix
of roles, tenants and objects.

## Personal data (PII) in APIs

Personal data is anything that identifies a person directly or indirectly: names, emails,
phone numbers, addresses, government ids, IP addresses, device ids, precise location, and
combinations of harmless-looking fields. Laws such as the GDPR and Brazil's LGPD require a legal
basis, purpose limitation, data minimisation, retention limits, and rights for the person
(access, correction, deletion, portability).

What this means for API design:

| Principle | In the API |
| --- | --- |
| **Minimise** | return only fields the client needs; separate `/users/{id}` from `/users/{id}/private` or require a `pii:read` scope for sensitive fields |
| **Mask by default** | `a***@example.com`, `***-***-1234` for callers without the right; show in full only when needed |
| **Keep it out of URLs** | never `GET /users?email=ana@example.com`: URLs end up in logs, proxies and browser history; use POST search bodies or opaque ids |
| **Keep it out of logs and traces** | redact at the logging layer; log ids, not values |
| **Classify fields** | mark PII in the OpenAPI schema (an `x-pii` or `x-data-classification` extension) so linters, gateways and logging can act on it |
| **Honour deletion and export** | design endpoints or processes for data subject requests; deletion must reach caches, search indexes, backups policy and partners |
| **Purpose and consent** | record why data is collected; consent is one legal basis among several, and it can be withdrawn |
| **Retention** | delete or anonymise when the purpose ends; pseudonymised data is still personal data |

Encrypt PII in transit (TLS everywhere) and at rest, restrict who can query it, and include it
in threat models: a leaked export endpoint is a breach.

## Summary

- RBAC for coarse rights, ABAC for conditions such as tenant and classification, ReBAC for
  sharing and hierarchies; real systems combine them.
- Enforce at every level: scopes at the edge, objects and properties in the service, filters
  for lists.
- Treat personal data as a liability: minimise, mask, keep it out of URLs and logs, classify it
  in the contract, and design for deletion and export.

## Further reading

- OWASP API Security Top 10 (2023): <https://owasp.org/API-Security/editions/2023/en/0x11-t10/>
- NIST SP 800-162, "Guide to Attribute Based Access Control (ABAC)": <https://csrc.nist.gov/pubs/sp/800/162/upd2/final>
- "Zanzibar: Google's Consistent, Global Authorization System" (USENIX ATC 2019): <https://research.google/pubs/zanzibar-googles-consistent-global-authorization-system/>
- OpenFGA concepts: <https://openfga.dev/docs/concepts>
- Open Policy Agent: <https://www.openpolicyagent.org/docs/latest/>
- Brazil's LGPD (Lei 13.709/2018): <https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm>
