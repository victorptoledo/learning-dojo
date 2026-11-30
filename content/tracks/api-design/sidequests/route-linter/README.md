# Sidequest: Route linter

Design reviews catch the same mistakes every week: `POST /getProducts`, a `GET` that answers
`201`, an item route with no `404`, errors as plain text, a collection with no pages. You write
the tool that catches them before the review, in three stages:

1. **URL rules:** verbs, kebab-case, plural collections, parameter names, nesting, duplicates.
2. **Method and status rules:** what each method must answer, `404` for items, problem
   details for errors and pagination for collections.
3. **A command for CI:** severities, a `.apilint` config next to the routes file and a strict
   mode.

How it is checked:

- The contract is `ApiLinter.lint(String spec) -> List<Finding>` (the starter declares the
  `Finding` record) and, in stage 3, `LintCommand.run(args, out, err) -> int`. Plain Java 25,
  no framework.
- The rule ids, the messages and the order of the findings are the contract: each stage
  gives them exactly. How you structure the rules is yours.

When you are done, `[A]` copies a review prompt: ask an AI which rules of a real API style
guide your linter still cannot express.
