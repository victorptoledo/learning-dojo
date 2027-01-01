/** How much a request matters when capacity is short. */
export type Priority = "critical" | "normal" | "batch";

export interface Request {
  readonly tenant: string;
  readonly priority: Priority;
  readonly body: string;
}

export type Response =
  /** A cell of the tenant's shard answered. */
  | { readonly outcome: "served"; readonly cell: string; readonly body: string }
  /** Dropped on purpose to protect a shard that is short of cells. */
  | { readonly outcome: "shed" }
  /** No cell of the tenant's shard could answer. */
  | { readonly outcome: "unavailable" };

/** What the control plane publishes: the version only goes up. */
export interface CellMap {
  readonly version: number;
  readonly cells: readonly string[];
  readonly shardSize: number;
}

/** A full, independent copy of the service serving part of the tenants. */
export interface Cell {
  /** Resolves to the response body, or rejects with CellDownError. */
  handle(request: Request): Promise<string>;
  /** Resolves to true when the cell says it is healthy. May reject with CellDownError. */
  ping(): Promise<boolean>;
}

/** The service that publishes cell maps. It is not on the request path. */
export interface ControlPlane {
  /** Resolves to the newest map it has, or rejects with ControlPlaneDownError. */
  latest(): Promise<CellMap>;
}

/** A cell could not serve (it crashed, timed out or refused the connection). */
export class CellDownError extends Error {
  override readonly name = "CellDownError";
}

/** The control plane cannot answer right now. */
export class ControlPlaneDownError extends Error {
  override readonly name = "ControlPlaneDownError";
}
