# The Hopeful Like

Practice for *Checkpoint 4*. A like that waits for the server feels broken. Show it at once with `useOptimistic`, and undo it if
the server refuses. Write `LikeButton` in `LikeButton.tsx`:

```tsx
<LikeButton initial={{ liked: false, count: 7 }} save={(liked) => api.like(postId, liked)} />
```

| Rule |
| --- |
| a `<button type="button" aria-pressed={liked}>` with the text `Like (7)` |
| a click turns `liked` around and changes the count by one, **at once** |
| `save(liked)` gets the new value and returns a promise of the real `{ liked, count }`. When it resolves, show that: somebody else may have liked too |
| when it rejects, show the last real state again, and `<p role="alert">Could not save your like</p>` |
| the message disappears with the next click |

The pieces:

```tsx
const [likes, setLikes] = useState(initial);              // what the server said last
const [shown, setShown] = useOptimistic(likes);           // what the person sees
startTransition(async () => {
  setShown(...);                                          // holds while this action runs
  // await save(...), then setLikes(...) or the message
});
```

You do not write the undo. When the action ends, `useOptimistic` goes back to `likes`. If `likes` was never changed, that is the
old state.

One detail: after an `await`, wrap `setLikes` in another `startTransition`, so that it becomes part of the same transition.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
