/** What the warehouse publishes for its customers. */
export interface Stock {
  /** Takes `quantity` off the shelf, or returns false and changes nothing. */
  reserve(sku: string, quantity: number): boolean;
}
