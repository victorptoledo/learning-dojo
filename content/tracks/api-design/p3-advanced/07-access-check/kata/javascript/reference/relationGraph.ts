/**
 * Zanzibar-style relation tuples "object#relation@subject", where a subject is a user ("user:ana")
 * or a userset ("group:eng#member"), and a fixed schema: editor = direct editors + owners; viewer =
 * direct viewers + editors + viewers of each parent.
 */
export class RelationGraph {
  /** "object#relation" -> its subjects. */
  readonly #subjects = new Map<string, Set<string>>();

  write(object: string, relation: string, subject: string): void {
    const userset = `${object}#${relation}`;
    const subjects = this.#subjects.get(userset) ?? new Set();
    this.#subjects.set(userset, subjects.add(subject));
  }

  delete(object: string, relation: string, subject: string): void {
    this.#subjects.get(`${object}#${relation}`)?.delete(subject);
  }

  /** True if the user has the relation on the object. */
  check(object: string, relation: string, user: string): boolean {
    return this.#check(`${object}#${relation}`, user, new Set());
  }

  #check(userset: string, user: string, visited: Set<string>): boolean {
    if (visited.has(userset)) return false;
    visited.add(userset);
    const subjects = this.#subjects.get(userset) ?? new Set();
    if (subjects.has(user)) return true;
    return [...subjects, ...this.#rewrites(userset)].some(
      (subject) => subject.includes("#") && this.#check(subject, user, visited),
    );
  }

  /** The usersets that have this relation because of the schema. */
  #rewrites(userset: string): string[] {
    const [object = "", relation] = userset.split("#");
    if (relation === "editor") return [`${object}#owner`];
    if (relation !== "viewer") return [];
    const parents = this.#subjects.get(`${object}#parent`) ?? new Set();
    return [`${object}#editor`, ...[...parents].map((parent) => `${parent}#viewer`)];
  }
}
