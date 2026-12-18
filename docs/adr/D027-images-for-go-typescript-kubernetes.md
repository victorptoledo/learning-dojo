# D027 Kata images for Go, TypeScript and Kubernetes

- **Status:** accepted
- **Date:** 2026-11-15
- **Area:** kata environments

## Context

The Kubernetes, Go, TypeScript, DSA and Design Patterns tracks needed three more runtimes.

## Decision

- **Go:** `dojo-go`, standard library only; `go test -race`, `go vet` and `gofmt`.
- **TypeScript:** `dojo-node` with TypeScript and Node.js; `tsc` must pass, then `node:test` runs.
- **Kubernetes:** `dojo-k8s` with no cluster: renders manifests (`kustomize build`, `helm template`), validates them with kubeconform and checks rules with bats.
- **DSA and Design Patterns** run in Java on `dojo-java`; DSA katas time large inputs so a quadratic solution fails. Design Patterns later gained variants in five languages ([D079](D079-katas-in-several-languages.md)).

## Consequences

- Two `verify-katas` runs at the same time compete for Docker and give false failures: run one at a time.

## Alternatives considered

- A kind cluster for Kubernetes: heavy and slow. vitest: more dependencies. External Go modules: need network or vendoring.
