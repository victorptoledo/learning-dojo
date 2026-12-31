# The Sticky Form

Practice for *Checkpoint 1*. You fill in a long form and press the button. One date is wrong, the page loads again, and **everything** is empty. A good form keeps what you wrote. And it works without any script in the browser. Write in `form.ts`:

`handle(request: FormRequest, bookings: Booking[]): FormResponse` for a small restaurant with the one address `/book`. A request has `method`, `path` and `body`. The body is a form: `name=Ada+L&guests=2`. A response has `status`, `headers` and `body`.

| Request | Response |
| --- | --- |
| `GET /book` | `200` with the empty form |
| `POST /book`, all fine | adds the booking to the list, then `303` with `Location: /book/thanks` and an empty body. So a reload of the page does not book again |
| `POST /book` with mistakes | `422` with the form, all values as they were typed, and the messages. Nothing is booked |
| `GET /book/thanks` | `200` with `<p>Thank you!</p>` |
| any other method on these two | `405` with `Allow: GET, POST` for `/book` and `Allow: GET` for `/book/thanks` |
| any other path | `404` |

Every response with a body has `Content-Type: text/html; charset=utf-8`. The bodies of `404` and `405` are up to you.

The fields: `name` must not be empty without the spaces at both ends (`Please tell us your name.`), and `guests` must be a whole number from 1 to 8, only digits (`We have tables for 1 to 8 guests.`). The booking has the name without these spaces.

The form is one line for each field, in this order, with the message only when there is a mistake:

```html
<form method="post" action="/book">
<label>Name <input name="name" value="Ada"></label>
<label>Guests <input name="guests" value="20" aria-invalid="true"></label><p role="alert">We have tables for 1 to 8 guests.</p>
<button>Book</button>
</form>
```

Escape `&`, `<`, `>` and `"` in the values. `URLSearchParams` reads the body for you.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
