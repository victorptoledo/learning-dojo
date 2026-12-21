# Ledger Without Switch Patterns

A sealed interface of account events, written the way Java 17 code has to: `instanceof`
patterns instead of a `switch` over the types, and list indexes instead of `getLast`. The kata
compiles with `--release 17`, so Java 21 syntax and API fail. Press **Enter** to create the kata
folder and open it.
