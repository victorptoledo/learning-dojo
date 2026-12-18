# Async Channel

The two async lessons of this phase in one piece of machinery that every async program uses: a
bounded channel. Its futures implement `poll` by hand, keep the waker contract in both directions
(a send wakes a waiting receive, a receive wakes a waiting send, and dropping either side wakes
the other), and give a producer back pressure without blocking a thread. It is the same idea as
`tokio::sync::mpsc`, with only the standard library. Press **Enter** to create the kata folder and
open it.
