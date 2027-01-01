/**
 * Zanzibar-style relation tuples "object#relation@subject", where a subject is a user ("user:ana")
 * or a userset ("group:eng#member"), and a fixed schema: editor = direct editors + owners; viewer =
 * direct viewers + editors + viewers of each parent.
 */
export class RelationGraph {
  write(object: string, relation: string, subject: string): void {
    throw new Error("todo ");
  }

  delete(object: string, relation: string, subject: string): void {
    throw new Error("todo ");
  }

  /** True if the user has the relation on the object. */
  check(object: string, relation: string, user: string): boolean {
    throw new Error("todo ");
  }
}
