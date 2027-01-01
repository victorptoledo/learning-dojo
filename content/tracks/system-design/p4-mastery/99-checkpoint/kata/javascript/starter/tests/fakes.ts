import { CellDownError, ControlPlaneDownError } from "../cells.ts";
import type { Cell, CellMap, ControlPlane, Request } from "../cells.ts";

/** A cell that can be down, fail its health check, or crash on a poison request. */
export class FakeCell implements Cell {
  down = false;
  failsPing = false;
  pings = 0;
  readonly handled: Request[] = [];
  private readonly name: string;

  constructor(name: string) {
    this.name = name;
  }

  async handle(request: Request): Promise<string> {
    this.handled.push(request);
    this.down ||= request.body.includes("poison");
    if (this.down) throw new CellDownError(this.name);
    return `${this.name}:${request.body}`;
  }

  async ping(): Promise<boolean> {
    this.pings++;
    if (this.down) throw new CellDownError(this.name);
    return !this.failsPing;
  }
}

/** Publishes whatever the test sets, and counts the calls. Without a map, it is down. */
export class FakeControlPlane implements ControlPlane {
  next: CellMap | undefined;
  calls = 0;

  async latest(): Promise<CellMap> {
    this.calls++;
    if (this.next === undefined) throw new ControlPlaneDownError("the control plane is down");
    return this.next;
  }
}
