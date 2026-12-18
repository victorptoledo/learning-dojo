Add a balances section after the expenses, inside `main`:

```html
<section aria-labelledby="balances-title">
  <h2 id="balances-title">Balances</h2>
  <ul id="balances"></ul>
  <h3>Settle up</h3>
  <ol id="transfers"></ol>
</section>
```

**Delete.** The fifth cell of each row holds a `button` named `Delete <description>` (with
`aria-label`). Handle every delete with **one** listener on `#expenses` (event delegation),
since rows come and go. Deleting updates the table, the total and the balances.

**Balances.** For each expense, the payer gets the whole amount and each person in the split
owes an equal share, in cents: `Math.floor(cents / n)` each, and the leftover cents one each
to the first people of the split (in the order Ana, Bruno, Carla). €10.00 between three is
3.34, 3.33 and 3.33. `#balances` has one item per person, in that order:
`Ana owes €15.00`, `Bruno is owed €30.00` or `Carla is settled`.

**Settle up.** `#transfers` lists the payments that settle everybody: while someone owes
money, the person who owes the most pays the person who is owed the most (ties: in the order
Ana, Bruno, Carla) the smaller of the two amounts, as `Ana pays Bruno €15.00`. When nobody
owes anything, it has the single item `Nobody owes anything.`

> [!TIP]
> `event.target.closest("button")` finds the button from a click on it, and a `data-id` on
> the row tells you which expense it was. Write the balance and transfer calculations as
> functions of the expense list, then render from their results.
