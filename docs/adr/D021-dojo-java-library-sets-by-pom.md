# D021 dojo-java library sets chosen by the kata pom

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** kata environments

## Context

Spring Boot auto-configures everything on the classpath: with Spring Security present, every endpoint requires a login, even in katas that are not about security.

## Decision

- The image holds five nested library sets: `base` (JUnit), `web` (Spring MVC, validation, MockMvc), `data` (+ JPA, H2), `security` (+ Spring Security), `full` (+ Actuator, cache, RestClient). Versions come from the Spring Boot 4.1 BOM (JUnit 6, Spring 7, Jackson 3, Hibernate 7).
- The check picks the set from the starters in the kata's own `pom.xml`, so the classpath matches the learner's IDE.

## Consequences

- A Spring check takes 6 to 9 s. A learner who adds a starter changes the set used.

## Alternatives considered

- One classpath with per-kata exclusions: confusing. `mvn test` offline: slow. One image per set: more images.
