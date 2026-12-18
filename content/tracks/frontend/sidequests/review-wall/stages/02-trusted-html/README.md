Reviews now carry a `bodyHtml` with a little markup (`<p>`, `<em>`, `<strong>`, links...).
Some of it is hostile. Show the safe part, and make the browser refuse the unsafe paths.

**1. A sanitizer with an allowlist.** Parse the string with `DOMParser` (its document is
inert: scripts there never run, images never load), then walk it and **rebuild** the allowed
part with `createElement` and text nodes:

| In the review | Shown as |
| --- | --- |
| `p`, `em`, `strong`, `br`, `ul`, `ol`, `li` | the same element, with no attributes |
| `a` with an `http:` or `https:` `href` | `<a href="..." rel="nofollow ugc noopener noreferrer">`, nothing else (no `target`, no handlers) |
| `a` with any other `href` (`javascript:`...) | its text only |
| `script`, `style`, `template`, `iframe`, `object`, `embed`, `noscript`, `svg`, `math`, `title`, `textarea`, `select` | nothing, not even their text |
| any other element (`div`, `span`, `img`...) | its children, unwrapped |

A review without `bodyHtml` shows `body` as text, as before.

**2. A CSP with Trusted Types**, in a `_headers` file for `/*` (the dojo's server, Netlify and
Cloudflare Pages read it):

```
default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self';
object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none';
require-trusted-types-for 'script'; trusted-types reviews
```

(on one line), plus `X-Content-Type-Options: nosniff` and
`Referrer-Policy: strict-origin-when-cross-origin`.

With `require-trusted-types-for 'script'`, `innerHTML`, `DOMParser.parseFromString` and the
other HTML sinks throw a `TypeError` when given a plain string. They only take a
`TrustedHTML` made by a **policy**, and `trusted-types reviews` allows one policy, named
`reviews`: create it with `trustedTypes.createPolicy("reviews", { createHTML })` and use it
only to feed `DOMParser`. Anything else on the page, or in a library you add later, that
writes a string to `innerHTML` now fails loudly instead of opening a hole.

> [!WARNING]
> Clearing with `element.innerHTML = ""` breaks too. Use `replaceChildren()`. The tests fail
> on any CSP or Trusted Types violation in the console.
