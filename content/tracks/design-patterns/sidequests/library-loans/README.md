# Sidequest: Library loans

Frameworks hand you repositories, query builders and dependency injection ready-made, and they
work until something surprises you. The surest way to know what they do is to build each one
small. You build them for a lending library, in package `dojo.library`, in four stages:

1. **Unit of work:** an identity map and change tracking, written in one transaction.
2. **Specification:** loan rules as sealed records, checked in memory and rendered as
   parameterised SQL.
3. **Container:** dependency injection with singleton and transient scopes, and errors that say
   which path needed what.
4. **Ports:** an application service that only knows ports, and an adapter that is also an
   anti-corruption layer over a supplier's legacy records.

`Book`, `Database` (a fake) and `Loan` are given in the starter. How it is checked: JUnit tests
call what each stage README names. Build locally with `mvn test`.

When you are done, `[A]` copies a review prompt: ask an AI which of the four you would rather
take from a framework in a real project, and what you would lose by building it yourself.
