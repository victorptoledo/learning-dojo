import { shortName } from "../core/itemName.ts";
import { MemoryItemRepository } from "../store/memoryItemRepository.ts";

export class ItemController {
  readonly #repository = new MemoryItemRepository();

  get(id: string): string {
    const item = this.#repository.find(id);
    return item ? shortName(item) : "404";
  }
}
