import type { Category, PriceRequest, Pricing } from "./api.ts";

export type Mode = "legacy" | "shadow" | "modern";

/** A shadow run where the modern price differed: `modern` is the price or "error: ...". */
export interface Mismatch {
  readonly request: PriceRequest;
  readonly legacyCents: number;
  readonly modern: string;
}

interface ShadowRun {
  compared: number;
  clean: boolean;
}

const CLEAN_COMPARISONS_BEFORE_CUTOVER = 3;

/**
 * Routes each category to the legacy engine, to a shadow run of both, or to the modern pricing.
 * A category cuts over only after a clean shadow run.
 */
export class StranglerPricing implements Pricing {
  readonly #legacy: Pricing;
  readonly #modern: Pricing;
  readonly #modes = new Map<Category, Mode>();
  readonly #runs = new Map<Category, ShadowRun>();
  readonly #mismatches: Mismatch[] = [];

  constructor(legacy: Pricing, modern: Pricing) {
    this.#legacy = legacy;
    this.#modern = modern;
  }

  mode(category: Category): Mode {
    return this.#modes.get(category) ?? "legacy";
  }

  get mismatches(): readonly Mismatch[] {
    return [...this.#mismatches];
  }

  route(category: Category, mode: Mode): void {
    if (mode === "modern" && !this.#readyToCutOver(category)) {
      throw new Error(`${category} needs a clean shadow run first`);
    }
    if (mode === "shadow" && this.mode(category) !== "shadow") {
      this.#runs.set(category, { compared: 0, clean: true });
    }
    this.#modes.set(category, mode);
  }

  priceCents(request: PriceRequest): number {
    switch (this.mode(request.category)) {
      case "legacy":
        return this.#legacy.priceCents(request);
      case "shadow":
        return this.#shadow(request);
      case "modern":
        return this.#modern.priceCents(request);
    }
  }

  #shadow(request: PriceRequest): number {
    const legacyCents = this.#legacy.priceCents(request);
    const modern = this.#modernResult(request);
    const clean = modern === String(legacyCents);
    if (!clean) this.#mismatches.push({ request, legacyCents, modern });
    const run = this.#runs.get(request.category);
    if (run) {
      run.compared++;
      run.clean &&= clean;
    }
    return legacyCents;
  }

  /** The modern answer as text: a modern failure must never fail the customer's request. */
  #modernResult(request: PriceRequest): string {
    try {
      return String(this.#modern.priceCents(request));
    } catch (error) {
      return `error: ${error instanceof Error ? error.message : String(error)}`;
    }
  }

  #readyToCutOver(category: Category): boolean {
    const run = this.#runs.get(category);
    if (!run || this.mode(category) !== "shadow") return false;
    return run.clean && run.compared >= CLEAN_COMPARISONS_BEFORE_CUTOVER;
  }
}
