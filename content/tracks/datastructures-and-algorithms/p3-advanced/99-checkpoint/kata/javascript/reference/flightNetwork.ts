import { MinHeap } from "./minHeap.ts";

interface Airport {
  readonly id: number;
  readonly code: string;
  /** The number of routes, in or out. */
  degree: number;
  readonly outgoing: { to: Airport; price: number }[];
}

/** Disjoint sets that can grow, with path compression and union by size. */
class UnionFind {
  sets = 0;
  private readonly parent: number[] = [];
  private readonly size: number[] = [];

  add(): void {
    this.parent.push(this.parent.length);
    this.size.push(1);
    this.sets++;
  }

  find(x: number): number {
    const { parent } = this;
    let root = x;
    while (parent[root] !== root) {
      root = parent[root]!;
    }
    while (parent[x] !== root) {
      const next = parent[x]!;
      parent[x] = root;
      x = next;
    }
    return root;
  }

  union(a: number, b: number): boolean {
    let large = this.find(a);
    let small = this.find(b);
    if (large === small) {
      return false;
    }
    if (this.size[large]! < this.size[small]!) {
      [large, small] = [small, large];
    }
    this.parent[small] = large;
    this.size[large]! += this.size[small]!;
    this.sets--;
    return true;
  }
}

/** Airports joined by one-way routes, each with a price. */
export class FlightNetwork {
  private readonly airports = new Map<string, Airport>();
  private readonly routes: { from: Airport; to: Airport; price: number }[] = [];
  private readonly regions = new UnionFind();
  /** The airports below every prefix: a flat trie. */
  private readonly byPrefix = new Map<string, Airport[]>();

  /** Adds an airport without routes; adding a known one does nothing. */
  addAirport(code: string): void {
    checkCode(code);
    this.airport(code);
  }

  /** Adds a one-way route, and its airports when they are new. */
  addRoute(from: string, to: string, price: number): void {
    checkCode(from);
    checkCode(to);
    if (from === to) {
      throw new RangeError(`a route joins two different airports, not ${from} twice`);
    }
    if (price < 0) {
      throw new RangeError(`negative price ${price}`);
    }
    const [a, b] = [this.airport(from), this.airport(to)];
    this.routes.push({ from: a, to: b, price });
    a.outgoing.push({ to: b, price });
    a.degree++;
    b.degree++;
    this.regions.union(a.id, b.id);
  }

  /** Whether a chain of routes, in either direction, joins the airports. */
  connected(a: string, b: string): boolean {
    return this.regions.find(this.known(a).id) === this.regions.find(this.known(b).id);
  }

  /** The lowest total price from one airport to another, or -1. */
  cheapest(from: string, to: string): number {
    const [source, target] = [this.known(from), this.known(to)];
    const best = new Map([[source, 0]]);
    const queue = new MinHeap<{ airport: Airport; soFar: number }>((a, b) => a.soFar - b.soFar);
    queue.add({ airport: source, soFar: 0 });
    for (let entry = queue.poll(); entry; entry = queue.poll()) {
      const { airport, soFar } = entry;
      if (airport === target) {
        return soFar;
      }
      if (soFar > best.get(airport)!) {
        continue; // an outdated entry
      }
      for (const route of airport.outgoing) {
        const candidate = soFar + route.price;
        if (candidate < (best.get(route.to) ?? Infinity)) {
          best.set(route.to, candidate);
          queue.add({ airport: route.to, soFar: candidate });
        }
      }
    }
    return -1;
  }

  /** The lowest total price with at most this number of flights, or -1. */
  cheapestWithin(from: string, to: string, maxFlights: number): number {
    const [source, target] = [this.known(from), this.known(to)];
    if (maxFlights < 0) {
      throw new RangeError(`negative flight limit ${maxFlights}`);
    }
    const best = new Map([[source, 0]]);
    let latest = new Map(best); // what the last round made cheaper
    for (let flights = 0; flights < maxFlights && latest.size > 0; flights++) {
      const improved = new Map<Airport, number>(); // apart: each round adds one flight only
      for (const [airport, soFar] of latest) {
        for (const route of airport.outgoing) {
          const candidate = soFar + route.price;
          if (candidate < (improved.get(route.to) ?? best.get(route.to) ?? Infinity)) {
            improved.set(route.to, candidate);
          }
        }
      }
      improved.forEach((price, airport) => best.set(airport, price));
      latest = improved;
    }
    return best.get(target) ?? -1;
  }

  /** The codes with this prefix, the most routes first, then by code. */
  suggest(prefix: string, limit: number): string[] {
    if (prefix !== "") {
      checkCode(prefix);
    }
    if (limit < 0) {
      throw new RangeError(`negative limit ${limit}`);
    }
    return (this.byPrefix.get(prefix) ?? [])
      .toSorted((a, b) => b.degree - a.degree || (a.code < b.code ? -1 : 1))
      .slice(0, limit)
      .map((airport) => airport.code);
  }

  /** The lowest total price of routes, both ways, that join every airport, or -1. */
  networkCost(): number {
    if (this.regions.sets > 1) {
      return -1;
    }
    const joined = new UnionFind();
    this.airports.forEach(() => joined.add());
    let total = 0;
    for (const { from, to, price } of this.routes.toSorted((a, b) => a.price - b.price)) {
      if (joined.union(from.id, to.id)) {
        total += price;
      }
    }
    return total;
  }

  private known(code: string): Airport {
    const airport = this.airports.get(code);
    if (!airport) {
      throw new RangeError(`unknown airport ${code}`);
    }
    return airport;
  }

  /** The airport with this code, added if it is new. */
  private airport(code: string): Airport {
    let airport = this.airports.get(code);
    if (!airport) {
      airport = { id: this.airports.size, code, degree: 0, outgoing: [] };
      this.airports.set(code, airport);
      this.regions.add();
      for (let end = 0; end <= code.length; end++) {
        const prefix = code.slice(0, end);
        const below = this.byPrefix.get(prefix);
        if (below) {
          below.push(airport);
        } else {
          this.byPrefix.set(prefix, [airport]);
        }
      }
    }
    return airport;
  }
}

function checkCode(code: string): void {
  if (!/^[A-Z]{1,8}$/.test(code)) {
    throw new RangeError(`not an airport code: "${code}"`);
  }
}
