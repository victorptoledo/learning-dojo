# Kitchen Burners

Practice for *Task Queue*. A stove has a few burners and many cooks want one. Write the members in
`burners.cpp`.

## `Burners`: a mutex and a condition variable

| Member | Does |
| --- | --- |
| `Burners(count)` | All burners are free. `std::invalid_argument` when `count < 1` |
| `take()` | Waits until a burner is free, and takes it |
| `try_take()` | Takes a burner when one is free, without waiting; `false` otherwise |
| `give_back()` | Frees a burner and wakes a waiting thread. `std::logic_error` when all are free already |
| `free() const` | How many are free now |

## `Flame`: RAII

The constructor takes a burner and the destructor gives it back, so an exception in the middle of
a dish cannot lose one. It cannot be copied.

## `cook_all(burners, dishes)`

Runs every dish (a `std::function<int()>`) on **its own thread**, each one while it holds a `Flame`, and
returns the results **in the order of the dishes**. When dishes throw, the others still finish, and
then `cook_all` throws the exception of the first one in the list that failed.

> [!TIP]
> Wait with a predicate, `free_again_.wait(lock, [this] { return free_ > 0; })`, because a thread
> can wake up without a reason. `std::async(std::launch::async, ...)` returns a `std::future`
> that carries the result or the exception; its destructor waits for the thread.

The tests run under **ThreadSanitizer**: reading `free_` without the lock is a failure.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
