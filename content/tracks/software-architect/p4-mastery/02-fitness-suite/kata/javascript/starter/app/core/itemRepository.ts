import type { Item } from "./item.ts";

export interface ItemRepository {
  find(id: string): Item | undefined;
  save(item: Item): void;
}
