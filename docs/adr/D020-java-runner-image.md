# D020 Java 25 and Spring Boot 4 on the dojo-java image

- **Status:** accepted
- **Date:** 2026-11-14
- **Area:** kata environments

## Context

The Java, Spring Boot and Backend tracks needed katas checked in Java.

## Decision

- Versions: Java 25 and Spring Boot 4, the current LTS lines.
- Katas run on `dojo-java` (Temurin 25 and JUnit). Libraries are downloaded by Maven when the image is built; a check runs with no network and no Maven: `javac`, the JUnit console launcher and `DojoReport.java`, which prints results in the `cargo test` format so the runner keeps one result parser.
- A Java kata is a standard Maven project; unwritten code is marked `throw new UnsupportedOperationException("todo ...")`.
- Backend track katas use Java and Spring Boot with in-memory H2.

## Consequences

- The image is about 1 GB.

## Alternatives considered

- Java 21 and Boot 3.5; `mvn test` in the check (slow, needs network); one result parser per language.
