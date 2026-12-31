import type { Item } from "./item.ts";

export const shortName = (item: Item): string => item.name.slice(0, 20);
