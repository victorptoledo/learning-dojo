# Sidequest: Library loans

Frameworks hand you mapping, identity, lazy loading and dependency injection ready-made, and they
work until something surprises you: two copies of one row that disagree, a report that runs four
hundred queries, a bean that cannot be built for a reason nobody can find. The surest way to
know what they do is to build each one small. In the Advanced phase you wrote specifications, a
unit of work and ports by hand. Here you build the rest, for a lending library, in package
`dojo.library`, in four stages:

1. **Data mapper and identity map:** text rows become objects, each row at most once per
   session.
2. **Lazy loading:** a member's loans load on first use, and a batch preload keeps a report at
   three queries.
3. **Container:** dependency injection with singleton and transient scopes, and errors that say
   which path needed what.
4. **Strategies:** fine policies as functions that combine, chosen by the member's category and
   wired by your container.

`Book`, `Member`, `Loan` and `Database` (a fake that counts and logs every query) are given in
the starter. How it is checked: JUnit tests call what each stage README names. Build locally with
`mvn test`.

When you are done, `[A]` copies a review prompt: ask an AI where in a JPA application you know
each of these four hides, and which of its defaults you would now change.
