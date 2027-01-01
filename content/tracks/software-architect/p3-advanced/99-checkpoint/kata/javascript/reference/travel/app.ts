import { InMemoryTrips } from "./adapters/inMemoryTrips.ts";
import { TripBookingSaga } from "./application/tripBookingSaga.ts";
import type { TripEvent } from "./domain/tripEvents.ts";
import type { CommandBus, DeadLetterChannel } from "./messaging/suppliers.ts";

/** The composition root. */
export function createSaga(
  bus: CommandBus,
  publish: (event: TripEvent) => void,
  deadLetters: DeadLetterChannel,
): TripBookingSaga {
  return new TripBookingSaga(new InMemoryTrips(), bus, publish, deadLetters);
}
