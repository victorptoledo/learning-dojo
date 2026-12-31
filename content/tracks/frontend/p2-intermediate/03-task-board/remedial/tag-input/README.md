# The Tag Input

Practice for *Task Board*. A photo form lets you type tags. `index.html` and `style.css` are done. Write **`app.js`**.

`cleanTag(text)` returns the text in lower case, without spaces at the ends, and with every run of spaces inside turned into one
`-`: `"  Black   Cat "` becomes `"black-cat"`.

On the page:

| What happens | Result |
| --- | --- |
| `Enter` in the field | adds the cleaned text as a tag and empties the field. The form must **not** be sent |
| a comma is typed | the same, and the comma does not stay in the field |
| the text is blank, or the tag exists already | no new tag; the field is emptied |
| `Backspace` in an **empty** field | removes the last tag. With text in the field it only deletes a letter, as always |
| click on the button of a tag | removes that tag, and the focus goes to the field |

A tag is `<li data-tag="cat">cat <button type="button" aria-label="Remove cat">×</button></li>` in `#tags`. A tag is user input: build it with
`createElement` and `textContent`.

Use one `keydown` listener on the field (`event.key`, `event.preventDefault()`) and one `click` listener on the list. While a person
writes Japanese or Chinese, `Enter` picks a word: do nothing when `event.isComposing` is true.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
