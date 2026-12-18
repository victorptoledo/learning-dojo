If the script fails to load (a flaky network, a blocked CDN, an old browser), the form must
still work. Put the fallback **inside** the element in `index.html`:

```html
<star-rating id="score" name="score" label="Overall rating" required>
  <label for="score-fallback">Overall rating</label>
  <select id="score-fallback" name="score" required>
    <option value="">Choose…</option>
    <option value="1">1 star</option>
    <option value="2">2 stars</option>
    <option value="3">3 stars</option>
    <option value="4">4 stars</option>
    <option value="5">5 stars</option>
  </select>
</star-rating>
```

Before the upgrade, an unknown element is a plain inline box: the label and the select show,
and the form submits the select. When the component is defined:

- the shadow root has no `<slot>`, so the light DOM fallback is not rendered;
- **disable** the select (in the first `connectedCallback`), so `score` is not submitted twice
  and the hidden `required` select does not block the form;
- if the element has no `value` attribute and the select has a value (a server may render
  one as `selected`), that becomes the value, and the value reset goes back to.

The tests submit the form with JavaScript turned off, and again with it on.
