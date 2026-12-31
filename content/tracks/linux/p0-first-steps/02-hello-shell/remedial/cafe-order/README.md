# Cafe Order

Practice for *Hello, Shell*. Write `order.sh`. It repeats an order: the drink, then the size, then any extras.

```text
bash order.sh tea large              ->  1 large tea
bash order.sh tea                    ->  1 medium tea             (no size: medium)
bash order.sh                        ->  1 medium coffee          (no drink: coffee)
bash order.sh "" small               ->  1 small coffee           (an empty drink counts as no drink)
bash order.sh "green tea" small milk ->  1 small green tea with 1 extra
bash order.sh tea large milk "2 sugars"  ->  1 large tea with 2 extras
```

The script always exits with status `0`.

Tools: `$1`, `$2` and `$#`; `${1:-coffee}` gives `$1`, or `coffee` when it is unset or empty; `$(($# - 2))`
calculates; `[ "$#" -gt 2 ]` compares numbers. Quote your variables.

Try it: `bash order.sh tea large`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
