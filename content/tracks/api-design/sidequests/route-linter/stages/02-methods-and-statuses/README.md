Routes can now end with **flags**, after the statuses: `problem` (the error responses are
`application/problem+json`) and `paged` (the collection is paginated):

```text
GET /products 200 400 problem paged
```

A flag before a status, or any other word, is a `syntax` finding.

A **collection** is a path whose last segment is a literal ending in `s` (`/products`,
`/orders/{orderId}/items`). Add these rules, checked after the URL rules and
`duplicate-route`, in this order:

| Rule | Message (exactly) | When |
|---|---|---|
| `success` | `no 2xx status: what does the client get when it works?` | no status from 200 to 299 |
| `get-status` | `GET must answer 200` | a `GET` without `200` |
| `post-create` | `POST to a collection should answer 201 Created` | a `POST` to a collection without `201` (an action such as `/orders/{orderId}/cancellation` is not a collection) |
| `delete-status` | `DELETE should answer 204, 200 or 202` | a `DELETE` with 2xx statuses but none of those |
| `not-found` | `a route with a {parameter} must declare 404` | any parameter and no `404` |
| `problem-details` | `error statuses must be problem details: add the problem flag` | a 4xx or 5xx status without the `problem` flag |
| `pagination` | `a GET on a collection must be paged: add the paged flag` | a `GET` on a collection without `paged` |

> [!TIP]
> These are the rules of the phase's lessons, one per lesson section: reread the status codes
> and the problem details lessons if a test surprises you.
