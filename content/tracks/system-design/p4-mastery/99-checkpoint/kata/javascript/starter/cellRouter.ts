import type { Cell, CellMap, ControlPlane, Request, Response } from "./cells.ts";

/** Sends each tenant to its shuffle shard, with the last good map of the control plane. */
export class CellRouter {
  constructor(initial: CellMap, controlPlane: ControlPlane, cells: ReadonlyMap<string, Cell>) {
    throw new Error("todo cell router");
  }

  /** The map in use. */
  map(): CellMap {
    throw new Error("todo map");
  }

  /** Installs the control plane's map if it is newer and valid. */
  async refresh(): Promise<boolean> {
    throw new Error("todo refresh");
  }

  /** How many newer maps were not valid. */
  rejectedMaps(): number {
    throw new Error("todo rejected maps");
  }

  /** The tenant's cells, in the order in which they are tried. */
  shardOf(tenant: string): string[] {
    throw new Error("todo shard of a tenant");
  }

  /** Checks every cell of the map and ejects the unhealthy ones, unless they are most of them. */
  async probe(): Promise<void> {
    throw new Error("todo probe");
  }

  panicking(): boolean {
    throw new Error("todo panicking");
  }

  /** The ejected cells, sorted by name. */
  ejected(): string[] {
    throw new Error("todo ejected");
  }

  /** Serves the request from its tenant's shard, or sheds it. */
  async route(request: Request): Promise<Response> {
    throw new Error("todo route");
  }
}
