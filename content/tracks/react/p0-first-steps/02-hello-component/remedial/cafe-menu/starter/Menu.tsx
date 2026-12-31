import type { ReactNode } from "react";

export type Dish = { id: number; name: string; cents: number; vegan?: boolean };

export function Price(_props: { cents: number }): ReactNode {
  throw new Error("todo: write Price");
}

export function Menu(_props: { title: string; dishes: readonly Dish[] }): ReactNode {
  throw new Error("todo: write Menu");
}
