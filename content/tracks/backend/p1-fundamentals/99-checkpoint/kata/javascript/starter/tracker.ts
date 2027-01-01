import type { Issue, IssuePage, NewIssue, Patch, Project, Search } from "./issues.ts";

/** The rules of the issue tracker, with everything in memory. */
export class Tracker {
  createProject(project: Project): Project {
    throw new Error(`todo store the project ${project.key}, unless its key is taken`);
  }

  createIssue(projectKey: string, request: NewIssue): Issue {
    throw new Error(`todo store ${request.title} in ${projectKey} with the next number`);
  }

  get(projectKey: string, number: number): Issue {
    throw new Error(`todo find the issue ${projectKey}-${number}`);
  }

  search(projectKey: string, { page }: Search): IssuePage {
    throw new Error(`todo filter the issues of ${projectKey} and cut page ${page}`);
  }

  /** Applies a merge patch if `expectedVersion` is the issue's current version. */
  patch(projectKey: string, number: number, expectedVersion: number | undefined, patch: Patch): Issue {
    throw new Error(`todo change ${projectKey}-${number} at version ${expectedVersion}: ${Object.keys(patch)}`);
  }
}
