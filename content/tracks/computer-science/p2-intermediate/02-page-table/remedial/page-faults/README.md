# Page Faults

Practice for *Page Table*. Memory has a few **frames**, and the program uses more pages than that. When a page is not there, it is a **page fault**: the system loads it, and when all frames are full, one page has to go. Which one? Write three answers and compare them.

`faults(pages, frames, policy)` returns the number of page faults for the list of page numbers that the program uses. The memory is empty at the start. With `0` frames every use is a fault.

| `Policy` | The page that has to go |
| --- | --- |
| `Fifo` | the one that came into memory first. Using it again does not help it |
| `Lru` | the one that was not used for the longest time |
| `Optimal` | the one whose next use is farthest in the future, or that is never used again. No real system can do this: it is the best possible number, to compare with |

`belady(pages, policy, most)` looks for a surprise. It returns the first number of frames `f` with `1 <= f < most` where `f + 1` frames have **more** faults than `f`, or `None`. For the pages `1 2 3 4 1 2 5 1 2 3 4 5` and `Fifo`, that is 3: nine faults with three frames, ten with four. This cannot happen with `Lru`
and `Optimal`, because everything that is in a small memory would also be in the larger one.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
