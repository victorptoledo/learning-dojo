# The Café Menu

Practice for *Hello, Components*. Write two components in `Menu.tsx`. The types of their props are given.

**`Price`** renders `<span className="price">$4.50</span>` for `cents={450}`, always with two decimals. For `cents={0}` it
renders the text `free`.

**`Menu`** renders a `<section aria-label={title}>` with:

1. the title in an `<h2>`;
2. a `<ul>` with one `<li>` per dish, in the order of the array. In each `<li>`: the name in a `<strong>`, a `Price`, and
   `<em>vegan</em>` **only** when `dish.vegan` is true;
3. instead of the list, `<p>The kitchen is closed</p>` when there are no dishes.

```tsx
<Menu title="Lunch" dishes={[{ id: 1, name: "Soup", cents: 450, vegan: true }]} />
```

Each `<li>` needs a `key`. Use the dish's `id`: names may repeat, and a position changes when the list does.

A trap: `{dishes.length && <ul>...</ul>}` shows a `0` on the page when the list is empty, because React renders numbers.
Compare first, as in `dishes.length > 0`.

Run the tests with `npm test` after `npm install`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
