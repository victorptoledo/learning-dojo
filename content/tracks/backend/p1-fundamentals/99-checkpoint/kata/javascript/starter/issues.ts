/** Projects, issues and what can go wrong with them. Written for you. */
import { HttpError } from "./http.ts";

const STATUSES = ["OPEN", "IN_PROGRESS", "DONE"] as const;

export type IssueStatus = (typeof STATUSES)[number];

export function isStatus(value: unknown): value is IssueStatus {
  return STATUSES.includes(value as IssueStatus);
}

/** A project, and the body of POST /projects. */
export interface Project {
  readonly key: string;
  readonly name: string;
}

/** The body of POST /projects/{key}/issues. */
export interface NewIssue {
  readonly title: string;
  readonly assignee: string | null;
}

/** An issue; `version` grows by one on every change. */
export interface Issue extends NewIssue {
  readonly key: string;
  readonly number: number;
  readonly status: IssueStatus;
  readonly version: number;
}

/** What a list may be filtered by, and which page of it to give. */
export interface Search {
  readonly status: IssueStatus | null;
  readonly assignee: string | null;
  readonly page: number;
  readonly size: number;
}

/** One page of a list; `total` counts the issues of every page. */
export interface IssuePage {
  readonly items: readonly Issue[];
  readonly page: number;
  readonly size: number;
  readonly total: number;
}

export type Patch = Readonly<Record<string, unknown>>;

export class BadRequest extends HttpError {
  constructor(message: string) {
    super(400, message);
  }
}

export class ProjectNotFound extends HttpError {
  constructor(key: string) {
    super(404, `project ${key} not found`);
  }
}

export class IssueNotFound extends HttpError {
  constructor(key: string, number: number) {
    super(404, `issue ${key}-${number} not found`);
  }
}

export class DuplicateProject extends HttpError {
  constructor(key: string) {
    super(409, `project ${key} already exists`);
  }
}

export class StaleIssue extends HttpError {
  constructor(current: number) {
    super(412, `the issue changed; its version is now ${current}`);
  }
}

export class IfMatchRequired extends HttpError {
  constructor() {
    super(428, "send If-Match with the issue's ETag");
  }
}

/** The fields of a JSON object, or a `BadRequest`. */
export function parsePatch(value: unknown): Patch {
  if (typeof value !== "object" || value === null || Array.isArray(value)) throw new BadRequest("send a JSON object");
  return value as Patch;
}

export function parseProject(value: unknown): Project {
  const { key, name } = parsePatch(value);
  if (typeof key !== "string" || !/^[A-Z]{2,10}$/.test(key)) throw new BadRequest("key must be 2 to 10 capital letters");
  return { key, name: text("name", name) };
}

export function parseNewIssue(value: unknown): NewIssue {
  const { title, assignee = null } = parsePatch(value);
  if (assignee !== null && typeof assignee !== "string") throw new BadRequest("assignee must be a text");
  return { title: text("title", title), assignee: assignee?.trim() || null };
}

function text(field: string, value: unknown): string {
  const trimmed = typeof value === "string" ? value.trim() : "";
  if (trimmed === "" || trimmed.length > 200) throw new BadRequest(`${field} must have 1 to 200 characters`);
  return trimmed;
}
