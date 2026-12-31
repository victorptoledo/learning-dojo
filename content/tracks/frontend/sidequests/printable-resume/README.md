# Sidequest: Printable resume

Ana's resume is a pile of `div`s: it looks fine on her laptop, a screen reader hears one long
paragraph, a phone scrolls sideways, and the printout has a Print button on it. You rebuild it
in three stages, from the HTML up:

1. **Structure:** landmarks, one `h1`, sections with `h2`, one article per job, `time`
   elements, an `address` with real `mailto:`, `tel:` and web links, a list of skills and a
   Print button that is a button.
2. **Layout:** mobile first, then a contact column next to the experience from 900px, inside
   a centred column of at most 60rem.
3. **Print:** a print stylesheet for A4: no button, black on white, one column, link addresses
   printed after the links, and no job split across two pages.

How it is checked:

- `index.html`, `style.css` and `app.js` are yours. The tests load the page in headless
  Chromium (`dojo-web`), measure boxes at several widths, run axe-core and html-validate, and
  for stage 3 switch the page to print media and render it to a PDF.
- Keep every text of the starter: the tests look for it.
- Try it with `docker run --rm -p 127.0.0.1:8080:8080 -v "${PWD}:/work" dojo-web serve`, and your
  browser's print preview for stage 3.

When you are done, `[A]` copies a review prompt: ask an AI what a recruiter's applicant
tracking system would make of your HTML.
