# The Safe Template

Practice for *Hello, Full Stack*. If you must remember to escape every text, you will forget one. It is better when the **template** does it alone. In TypeScript, a function can stand in front of a template text:

```ts
const name = "<b>Eve</b>";
html`<p>Hello ${name}!</p>`.text; // <p>Hello &lt;b&gt;Eve&lt;/b&gt;!</p>
```

The function gets the fixed pieces and the values separately. The pieces are from you, so they are safe. The values can be from anybody. Write in `template.ts`:

**`html`** returns a `Html` object. Each value goes in like this:

| Value | Result |
| --- | --- |
| a string or a number | escaped: `&` `<` `>` `"` `'` become `&amp;` `&lt;` `&gt;` `&quot;` `&#39;` |
| a `Html` object | as it is: it was already made safe by the same function |
| `null`, `undefined`, `true`, `false` | nothing, so that `${isNew && html`<b>new</b>`}` works |
| an array | each element by these rules, one after the other |

**`safeLink(url: string): string`** is for `href`. Escaping is not enough there: `javascript:steal()` has no special character. Return the address when it begins with `https://`, `http://` or `mailto:` (in any case), or when it is an address on your own page: it begins with one `/` (not two), `#` or `?`. For everything else return `#`. Browsers ignore
spaces and control characters at the beginning, and line breaks and tabs **anywhere**: remove them first (all characters up to the code 32 at both ends, and `\t`, `\n`, `\r` inside). They also read `\` as `/`: an address of your own with a `\` in it is `#`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
