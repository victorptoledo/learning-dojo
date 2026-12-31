# The Clock Hand

Practice for the *Final Exam*. A database keeps some pages of its file in memory. An exact LRU has to move something at every single read. Real systems use the **clock** instead: the frames form a circle, each one has a *used* bit, and a hand goes around. Write `PagePool` in front of a `Disk` (done).

| Method | What it does |
| --- | --- |
| `PagePool(Disk disk, int frames)` | all frames are empty, the hand is at frame 0 |
| `Page pin(int id)` | gives the page, from memory or from the disk, sets its used bit and adds one **pin**. A pinned page cannot leave memory |
| `void unpin(int id, boolean dirty)` | takes one pin away. `dirty` says that the caller changed it: once dirty, it stays dirty until it is written |
| `void flush()` | writes all dirty pages in the order of the frames. They stay in memory and are clean |

When a page is not in memory, an **empty** frame is used first (the one with the smallest number; the hand does not move). Otherwise the hand looks for a victim, starting at the frame it points to:

- a pinned frame: go on;
- the used bit is set: clear it (this was the second chance) and go on;
- otherwise this is the victim. Write it when it is dirty, read the new page into this frame, and leave the hand on the **next** frame.

If all frames are pinned, throw `IllegalStateException("all pages are pinned")` and read nothing. `unpin` of a page that is not in memory or not pinned throws `IllegalStateException`.

`Page.data` is an array: the caller changes it directly and says so with `dirty`. A page that is not dirty is never written.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
