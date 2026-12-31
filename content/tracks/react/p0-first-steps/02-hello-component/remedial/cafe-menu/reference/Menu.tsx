import type { ReactNode } from "react";

export type Dish = { id: number; name: string; cents: number; vegan?: boolean };

export function Price({ cents }: { cents: number }): ReactNode {
  return <span className="price">{cents === 0 ? "free" : `$${(cents / 100).toFixed(2)}`}</span>;
}

export function Menu({ title, dishes }: { title: string; dishes: readonly Dish[] }): ReactNode {
  return (
    <section aria-label={title}>
      <h2>{title}</h2>
      {dishes.length > 0 ? (
        <ul>
          {dishes.map((dish) => (
            <li key={dish.id}>
              <strong>{dish.name}</strong> <Price cents={dish.cents} /> {dish.vegan && <em>vegan</em>}
            </li>
          ))}
        </ul>
      ) : (
        <p>The kitchen is closed</p>
      )}
    </section>
  );
}
