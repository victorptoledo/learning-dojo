import { InMemoryTrips } from "./adapters/inMemoryTrips.ts";
import { TripBookingSaga } from "./application/tripBookingSaga.ts";
import type { CommandBus } from "./messaging/suppliers.ts";

/** The composition root. */
export function createSaga(bus: CommandBus): TripBookingSaga {
  return new TripBookingSaga(new InMemoryTrips(), bus);
}
