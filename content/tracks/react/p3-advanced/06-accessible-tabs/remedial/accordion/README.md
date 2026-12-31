# The Accordion

Practice for *Accessible Tabs*. A page of frequent questions, after the
[WAI-ARIA accordion pattern](https://www.w3.org/WAI/ARIA/apg/patterns/accordion/). Write `Accordion` in `Accordion.tsx`:

```tsx
<Accordion items={[{ id: "ship", question: "Do you ship abroad?", answer: <p>Yes.</p> }]} />
```

| Part | Rule |
| --- | --- |
| each question | an `<h3>` with a `<button type="button">` inside, and the question as its text |
| the button | `aria-expanded` is `"true"` or `"false"`; `aria-controls` is the id of the answer |
| each answer | a `<div role="region">` with that id, and `aria-labelledby` with the id of the button. It is always in the page, with the attribute `hidden` while it is closed |
| a click | opens a closed answer and closes an open one. Several can be open at once |
| **ArrowDown**, **ArrowUp** on a question | move the focus to the next or the previous question, and wrap around at the ends. They do not open anything |

- Everything starts closed.
- Ids must be unique even with two accordions with the same items on a page: build them from `useId()`.
- Enter and Space work without any code, because it is a real button. A `<div onClick>` would need all of that by hand.

Why keep the closed answer in the page? The `aria-controls` must point at something, and the browser can find the text with
its search when you later change `hidden` to `hidden="until-found"`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
