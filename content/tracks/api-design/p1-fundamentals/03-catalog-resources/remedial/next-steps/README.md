# Next Steps

Practice for *Catalog Resources*. A client that says `if (status == "PAID" && isAdmin) showRefundButton()` has copied your rules, and it is wrong after the next release. In the last level of REST the server sends **links**: when the link is there, the action is allowed. Write `Links.of(Ticket ticket, User user)` for train tickets.

It returns a sorted map from the name of the link to a `Link(method, href)`. The address of a ticket is `/tickets/{id}`.

| Name | Method and address | When |
| --- | --- | --- |
| `self` | `GET /tickets/{id}` | always |
| `pay` | `PUT /tickets/{id}/payment` | `RESERVED`, for the owner |
| `cancel` | `DELETE /tickets/{id}` | `RESERVED`, for the owner and for staff |
| `refund` | `PUT /tickets/{id}/refund` | `PAID`, for staff |
| `qr-code` | `GET /tickets/{id}/qr-code` | `PAID`, for the owner |
| `history` | `GET /tickets/{id}/events` | for staff, in every state |

- An id can have every character. In a path it must be **percent-encoded** as UTF-8: `A 7/ü` becomes `A%207%2F%C3%BC`. Only letters, digits and `-._~` stay as they are.
- `Links.page(String path, int page, int pages)` makes the links of a list: `self`, `first` and `last`, `prev` (not on the first page) and `next` (not on the last one), all `GET`, such as `/tickets?page=2`. An empty list has 0 pages: then there is only `self`.

Look at the names in the addresses: there is no `/payTicket`. A payment and a refund are **things** too, and `PUT` makes sure that two clicks pay once.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
