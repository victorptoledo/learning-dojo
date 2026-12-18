Write `star-rating.js`: define `<star-rating>` with `customElements.define`. The page already
has `<star-rating id="score" name="score" label="Overall rating">`.

**Shadow DOM.** Attach an **open** shadow root holding a `role="radiogroup"` whose
`aria-label` is the `label` attribute (`Rating` without one), with one `role="radio"` per
star: `aria-label` `1 star`, `2 stars`..., `aria-checked` `"true"` only on the chosen one.
Style it from inside (`adoptedStyleSheets` with a `CSSStyleSheet`, or a `<style>` in the
shadow root).

**Attributes and properties.**

| | |
| --- | --- |
| `max` | number of stars, 1 to 10, default 5 |
| `value` | the chosen star, 0 (none) to `max`; the property is a number and is reflected to the attribute (`el.value = 9` with `max="3"` gives `3` and `value="3"`; negative or not a number gives 0) |

Re-render when they change (`observedAttributes` and `attributeChangedCallback`). Each
element is independent: put state in the instance, not in module variables.

**Keyboard and focus (roving tabindex).** One star is in the tab order (`tabIndex = 0`): the
chosen one, or the first while nothing is chosen; the others have `-1`.

| Key | New value |
| --- | --- |
| `ArrowRight`, `ArrowUp` | one more, up to `max` |
| `ArrowLeft`, `ArrowDown` | one less, down to 1 |
| `Home` / `End` | 1 / `max` |

Clicking a star chooses it. Focus moves to the chosen star.

**Events.** When the **user** changes the value, dispatch one `change` event that `bubbles`
and is `composed` (so it leaves the shadow root). Setting `value` from code fires nothing,
like a native input.

> [!TIP]
> A single `click` and a single `keydown` listener on the radio group (delegation) are enough;
> `event.target.closest('[role="radio"]')` tells you the star.
