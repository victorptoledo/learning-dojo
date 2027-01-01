import { BadRequest, DuplicateProject, IfMatchRequired, isStatus, IssueNotFound, ProjectNotFound, StaleIssue, type Issue, type IssuePage, type NewIssue, type Patch, type Project, type Search } from "./issues.ts";

/** The rules of the issue tracker, with everything in memory. */
export class Tracker {
  readonly #projects = new Map<string, { readonly project: Project; readonly issues: Issue[] }>();

  createProject(project: Project): Project {
    if (this.#projects.has(project.key)) throw new DuplicateProject(project.key);
    this.#projects.set(project.key, { project, issues: [] });
    return project;
  }

  createIssue(projectKey: string, { title, assignee }: NewIssue): Issue {
    const issues = this.#issuesOf(projectKey);
    const number = issues.length + 1;
    const issue: Issue = { key: `${projectKey}-${number}`, number, title, status: "OPEN", assignee, version: 0 };
    issues.push(issue);
    return issue;
  }

  get(projectKey: string, number: number): Issue {
    const issue = this.#issuesOf(projectKey)[number - 1];
    if (!issue) throw new IssueNotFound(projectKey, number);
    return issue;
  }

  search(projectKey: string, { status, assignee, page, size }: Search): IssuePage {
    const found = this.#issuesOf(projectKey).filter(
      (issue) => (status === null || issue.status === status) && (assignee === null || issue.assignee === assignee),
    );
    return { items: found.slice(page * size, (page + 1) * size), page, size, total: found.length };
  }

  /** Applies a merge patch if `expectedVersion` is the issue's current version. */
  patch(projectKey: string, number: number, expectedVersion: number | undefined, patch: Patch): Issue {
    const issue = this.get(projectKey, number);
    if (expectedVersion === undefined) throw new IfMatchRequired();
    if (expectedVersion !== issue.version) throw new StaleIssue(issue.version);
    const changed = { ...issue, ...checked(patch), version: issue.version + 1 };
    this.#issuesOf(projectKey)[number - 1] = changed;
    return changed;
  }

  #issuesOf(projectKey: string): Issue[] {
    const found = this.#projects.get(projectKey);
    if (!found) throw new ProjectNotFound(projectKey);
    return found.issues;
  }
}

/** The new values of the fields in the patch, or a `BadRequest`. */
function checked(patch: Patch): Partial<Issue> {
  const changes: { -readonly [Field in keyof Issue]?: Issue[Field] } = {};
  for (const [name, value] of Object.entries(patch)) {
    switch (name) {
      case "title":
        if (typeof value !== "string" || value.trim() === "") throw new BadRequest("title must not be blank");
        changes.title = value.trim();
        break;
      case "status":
        if (!isStatus(value)) throw new BadRequest(`unknown status ${value}`);
        changes.status = value;
        break;
      case "assignee":
        if (value !== null && typeof value !== "string") throw new BadRequest("assignee must be a text");
        changes.assignee = value?.trim() || null;
        break;
      default:
        throw new BadRequest(`cannot change ${name}`);
    }
  }
  return changes;
}
