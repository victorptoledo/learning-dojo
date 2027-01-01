import type { Item } from "../core/item.ts";
import type { ItemRepository } from "../core/itemRepository.ts";
import { note } from "../web/requestLog.ts";

export class MemoryItemRepository implements ItemRepository {
  readonly #items = new Map<string, Item>();

  find(id: string): Item | undefined {
    note(`find ${id}`);
    return this.#items.get(id);
  }

  save(item: Item): void {
    this.#items.set(item.id, item);
  }
}
