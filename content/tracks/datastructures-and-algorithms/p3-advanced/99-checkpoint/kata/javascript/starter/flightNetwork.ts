/** Airports joined by one-way routes, each with a price. */
export class FlightNetwork {
  /** Adds an airport without routes; adding a known one does nothing. */
  addAirport(code: string): void {
    throw new Error("todo add airport");
  }

  /** Adds a one-way route, and its airports when they are new. */
  addRoute(from: string, to: string, price: number): void {
    throw new Error("todo add route");
  }

  /** Whether a chain of routes, in either direction, joins the airports. */
  connected(a: string, b: string): boolean {
    throw new Error("todo connected");
  }

  /** The lowest total price from one airport to another, or -1. */
  cheapest(from: string, to: string): number {
    throw new Error("todo cheapest");
  }

  /** The lowest total price with at most this number of flights, or -1. */
  cheapestWithin(from: string, to: string, maxFlights: number): number {
    throw new Error("todo cheapest within");
  }

  /** The codes with this prefix, the most routes first, then by code. */
  suggest(prefix: string, limit: number): string[] {
    throw new Error("todo suggest");
  }

  /** The lowest total price of routes, both ways, that join every airport, or -1. */
  networkCost(): number {
    throw new Error("todo network cost");
  }
}
