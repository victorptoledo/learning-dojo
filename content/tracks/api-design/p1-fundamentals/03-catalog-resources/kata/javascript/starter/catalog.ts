/** A product of the catalog. Prices are in cents to avoid floating point. */
export interface Product {
  readonly id: number;
  readonly name: string;
  readonly category: string;
  readonly priceCents: number;
}

/** What a client sends to create or replace a product. Every field is required. */
export type ProductRequest = Omit<Product, "id">;

/** Whether some JSON is a request with every field, no blank text and a price of 0 or more. */
export function isProductRequest(value: unknown): value is ProductRequest {
  if (typeof value !== "object" || value === null) return false;
  const { name, category, priceCents } = value as Partial<Record<keyof ProductRequest, unknown>>;
  const isText = (text: unknown) => typeof text === "string" && text.trim() !== "";
  return isText(name) && isText(category) && Number.isSafeInteger(priceCents) && (priceCents as number) >= 0;
}

/** The catalog, in memory. Starts with three products (ids 1 to 3). Written for you. */
export class ProductStore {
  readonly #products = new Map<number, Product>();
  #nextId = 1;

  constructor() {
    this.create({ name: "Kettle", category: "kitchen", priceCents: 2999 });
    this.create({ name: "Toaster", category: "kitchen", priceCents: 3499 });
    this.create({ name: "Desk lamp", category: "lighting", priceCents: 1999 });
  }

  /** Every product, ordered by id. */
  all(): Product[] {
    return [...this.#products.values()].sort((a, b) => a.id - b.id);
  }

  inCategory(category: string): Product[] {
    return this.all().filter((product) => product.category === category);
  }

  find(id: number): Product | undefined {
    return this.#products.get(id);
  }

  create({ name, category, priceCents }: ProductRequest): Product {
    const product = { id: this.#nextId++, name, category, priceCents };
    this.#products.set(product.id, product);
    return product;
  }

  /** Replaces every field of an existing product; undefined if there is no such product. */
  replace(id: number, { name, category, priceCents }: ProductRequest): Product | undefined {
    if (!this.#products.has(id)) return undefined;
    const product = { id, name, category, priceCents };
    this.#products.set(id, product);
    return product;
  }

  /** True if a product was removed. */
  delete(id: number): boolean {
    return this.#products.delete(id);
  }
}
