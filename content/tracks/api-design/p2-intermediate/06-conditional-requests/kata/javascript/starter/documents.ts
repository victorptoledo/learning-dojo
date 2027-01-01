import { HttpError } from "./http.ts";

/** The new content of a document. */
export interface DocumentRequest {
  readonly title: string;
  readonly body: string;
}

/** The version goes up by one on every change; `updatedAt` has whole seconds. */
export interface Document extends DocumentRequest {
  readonly id: string;
  readonly version: number;
  readonly updatedAt: Date;
}

/** Checks the JSON of a request. */
export function parseDocument(value: unknown): DocumentRequest {
  const { title, body } = (value ?? {}) as Partial<Record<keyof DocumentRequest, unknown>>;
  if (typeof title !== "string" || title.trim() === "") throw new HttpError(400, "title must not be blank");
  if (typeof body !== "string") throw new HttpError(400, "body must be a text");
  return { title, body };
}

/** 404. */
export class DocumentNotFound extends Error {
  constructor(id: string) {
    super(`document ${id} does not exist`);
  }
}

/** 428: a change was sent without If-Match. */
export class PreconditionRequired extends Error {
  constructor() {
    super("send If-Match with the ETag you last read, so a change cannot overwrite another one");
  }
}

/** 412: the document is not the one the client read. */
export class PreconditionFailed extends Error {
  constructor(id: string) {
    super(`document ${id} changed since you read it; read it again and reapply your change`);
  }
}

/** The current time, in whole seconds, but not before `earliest`. */
function now(earliest = 0): Date {
  return new Date(Math.max(Math.floor(Date.now() / 1000) * 1000, earliest));
}

/**
 * The documents, in memory. Written for you. Seeded with "readme", "changelog" and "license"
 * (version 1, updated 2026-04-01T12:00:00Z). Every change raises the version by one and moves
 * `updatedAt` forward by at least a second.
 */
export class DocumentStore {
  readonly #documents = new Map<string, Document>();
  #nextId = 1;

  constructor() {
    const updatedAt = new Date("2026-04-01T12:00:00Z");
    for (const id of ["readme", "changelog", "license"]) {
      this.#documents.set(id, { id, title: id.toUpperCase(), body: `The ${id}.`, version: 1, updatedAt });
    }
  }

  get(id: string): Document {
    const document = this.#documents.get(id);
    if (!document) throw new DocumentNotFound(id);
    return document;
  }

  create(request: DocumentRequest): Document {
    const id = `doc-${this.#nextId++}`;
    const document = { id, ...request, version: 1, updatedAt: now() };
    this.#documents.set(id, document);
    return document;
  }

  /** Changes the document, unless it is no longer the one you read. */
  replace(read: Document, request: DocumentRequest): Document {
    this.#check(read);
    const { id, version } = read;
    const changed = { id, ...request, version: version + 1, updatedAt: now(read.updatedAt.getTime() + 1000) };
    this.#documents.set(id, changed);
    return changed;
  }

  /** Deletes the document, unless it is no longer the one you read. */
  delete(read: Document): void {
    this.#check(read);
    this.#documents.delete(read.id);
  }

  #check({ id, version }: Document): void {
    if (this.get(id).version !== version) throw new PreconditionFailed(id);
  }
}
