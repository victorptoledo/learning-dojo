# Sidequest: Architecture guard

An architecture that lives only in a slide drifts away from the code within months. What holds
it in place is what runs and what is written down next to the code. The Mastery phase built the
fitness functions and the strangler migration. You build the rest of the toolkit in package
`dojo.guard`, in five stages:

1. **Radar:** a technology radar, edition after edition, that checks what projects use.
2. **Docs drift:** diagrams kept as text and compared with the code's real dependencies, and an
   arc42 document checked for what each audience needs.
3. **C4:** a model checked against the notation rules and drawn as views.
4. **ADRs:** decision records parsed, checked for a consistent lifecycle and indexed.
5. **Evaluation:** a utility tree, risks, tradeoff points and sensitivity points.

How it is checked: JUnit tests
call what each stage README names. Build locally with `mvn test`.

When you are done, `[A]` copies a review prompt: describe a system you know and ask an AI which
of these five would have caught its last architectural surprise first.
