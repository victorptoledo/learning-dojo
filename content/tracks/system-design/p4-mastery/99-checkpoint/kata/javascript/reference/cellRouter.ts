import { CellDownError, ControlPlaneDownError } from "./cells.ts";
import type { Cell, CellMap, ControlPlane, Priority, Request, Response } from "./cells.ts";
import { hash64 } from "./hashing.ts";

/** Sends each tenant to its shuffle shard, with the last good map of the control plane. */
export class CellRouter {
  private readonly controlPlane: ControlPlane;
  private readonly cells: ReadonlyMap<string, Cell>;
  private current: CellMap;
  private out: ReadonlySet<string> = new Set();
  private panic = false;
  private rejected = 0;

  constructor(initial: CellMap, controlPlane: ControlPlane, cells: ReadonlyMap<string, Cell>) {
    this.controlPlane = controlPlane;
    this.cells = new Map(cells);
    if (!this.valid(initial)) {
      throw new RangeError("the initial cell map is not valid");
    }
    this.current = initial;
  }

  /** The map in use. */
  map(): CellMap {
    return this.current;
  }

  /** Installs the control plane's map if it is newer and valid. */
  async refresh(): Promise<boolean> {
    let latest: CellMap;
    try {
      latest = await this.controlPlane.latest();
    } catch (error) {
      if (error instanceof ControlPlaneDownError) {
        return false;
      }
      throw error;
    }
    if (latest.version <= this.current.version) {
      return false;
    }
    if (!this.valid(latest)) {
      this.rejected++;
      return false;
    }
    this.current = latest;
    this.out = this.out.intersection(new Set(latest.cells));
    return true;
  }

  /** How many newer maps were not valid. */
  rejectedMaps(): number {
    return this.rejected;
  }

  /** The tenant's cells, in the order in which they are tried. */
  shardOf(tenant: string): string[] {
    return this.current.cells
      .map((cell) => ({ cell, score: hash64(`${tenant}|${cell}`) }))
      .sort((a, b) => (a.score < b.score || (a.score === b.score && a.cell < b.cell) ? -1 : 1))
      .slice(0, this.current.shardSize)
      .map(({ cell }) => cell);
  }

  /** Checks every cell of the map and ejects the unhealthy ones, unless they are most of them. */
  async probe(): Promise<void> {
    const { cells } = this.current;
    const healthy = await Promise.all(cells.map((name) => this.healthy(name)));
    const unhealthy = cells.filter((_, i) => !healthy[i]);
    this.panic = unhealthy.length * 2 > cells.length;
    this.out = new Set(this.panic ? [] : unhealthy);
  }

  panicking(): boolean {
    return this.panic;
  }

  /** The ejected cells, sorted by name. */
  ejected(): string[] {
    return [...this.out].sort();
  }

  /** Serves the request from its tenant's shard, or sheds it. */
  async route(request: Request): Promise<Response> {
    const shard = this.shardOf(request.tenant);
    const available = shard.filter((cell) => !this.out.has(cell));
    if (this.sheds(request.priority, available.length < shard.length)) {
      return { outcome: "shed" };
    }
    for (const cell of available) {
      try {
        return { outcome: "served", cell, body: await this.cells.get(cell)!.handle(request) };
      } catch (error) {
        if (!(error instanceof CellDownError)) {
          throw error;
        }
        // the next cell of the shard, never one outside it
      }
    }
    return { outcome: "unavailable" };
  }

  private sheds(priority: Priority, degraded: boolean): boolean {
    return this.panic ? priority !== "critical" : degraded && priority === "batch";
  }

  private async healthy(name: string): Promise<boolean> {
    try {
      return await this.cells.get(name)!.ping();
    } catch (error) {
      if (error instanceof CellDownError) {
        return false;
      }
      throw error;
    }
  }

  private valid({ version, cells, shardSize }: CellMap): boolean {
    return (
      version >= 1 &&
      new Set(cells).size === cells.length &&
      cells.every((cell) => this.cells.has(cell)) &&
      shardSize >= 1 &&
      shardSize <= cells.length
    );
  }
}
