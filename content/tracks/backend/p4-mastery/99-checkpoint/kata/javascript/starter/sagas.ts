/** The state of a saga, and the place where it survives a crash. Written for you. */
import { randomUUID } from "node:crypto";
import type { CheckoutRequest } from "./models.ts";

/**
 * RESERVING, CHARGING and SHIPPING mean "this step is next (or was running when the process died)".
 * COMPENSATING means that a step failed and the earlier ones are being undone.
 */
export type SagaStep = "RESERVING" | "CHARGING" | "SHIPPING" | "DONE" | "COMPENSATING" | "COMPENSATED";

export interface Saga {
  /** Also the idempotency key for every remote service. */
  readonly id: string;
  readonly orderId: number;
  readonly request: CheckoutRequest;
  readonly step: SagaStep;
  /** The step that failed, once the saga is compensating. */
  readonly failedAt: SagaStep | null;
  readonly reason: string | null;
}

export function newSaga(orderId: number, request: CheckoutRequest): Saga {
  return { id: randomUUID(), orderId, request, step: "RESERVING", failedAt: null, reason: null };
}

export function isFinished({ step }: Saga): boolean {
  return step === "DONE" || step === "COMPENSATED";
}

export function moveTo(saga: Saga, step: SagaStep): Saga {
  return { ...saga, step };
}

/** The current step failed for a business reason: undo the steps before it. */
export function fail(saga: Saga, reason: string): Saga {
  return { ...saga, step: "COMPENSATING", failedAt: saga.step, reason };
}

/** Stands for the table of sagas: every method is one short transaction. */
export class SagaStore {
  readonly #sagas = new Map<string, Saga>();

  /** Inserts the saga, or replaces the one with the same id. */
  save(saga: Saga): void {
    this.#sagas.set(saga.id, saga);
  }

  /** The saga, or an error. */
  get(id: string): Saga {
    const saga = this.#sagas.get(id);
    if (!saga) throw new Error(`no saga ${id}`);
    return saga;
  }

  all(): Saga[] {
    return [...this.#sagas.values()];
  }
}
