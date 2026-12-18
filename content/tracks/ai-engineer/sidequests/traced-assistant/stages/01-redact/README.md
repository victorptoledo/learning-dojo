Write three functions in `assistant.py`.

| Name | Does |
| --- | --- |
| `luhn_ok(digits)` | `True` when the string of digits passes the Luhn check (from the right, double every second digit, subtract 9 above 9, the sum ends in 0); anything that is not only digits is `False` |
| `redact(text)` | `(safe_text, mapping)`: the text with each email, card number and phone number replaced by a placeholder, and a dict from placeholder to the original text |
| `restore(text, mapping)` | the text with every placeholder of the mapping replaced by its original; other text, and placeholders not in the mapping, stay |

What `redact` finds, in this order:

1. **Emails:** `name@domain.tld` (letters, digits, `._%+-` before the `@`; dot-separated
   labels after it), as `<EMAIL_1>`, `<EMAIL_2>`...
2. **Numbers:** runs of digits, optionally starting with `+`, where single spaces or dashes may
   separate the digits. Count the digits:
   - 13 to 19 digits, no `+`, Luhn-valid: a card, `<CARD_n>`;
   - otherwise 9 to 15 digits: a phone, `<PHONE_n>`;
   - anything else (an order number, a year) stays.

Each kind is numbered on its own, in order of first appearance. The same value always gets
the same placeholder: emails compared in lower case, numbers by their digits (and `+`), so
`912 345 678` and `912-345-678` are one `<PHONE_1>`. The mapping keeps the text as first
written.

> [!NOTE]
> Placeholders keep the meaning ("there is an email here") without the data. The provider
> sees `<EMAIL_1>`; your code puts the address back in the answer the customer reads.
