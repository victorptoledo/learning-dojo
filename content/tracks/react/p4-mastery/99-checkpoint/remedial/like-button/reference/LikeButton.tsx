import { startTransition, useOptimistic, useState, type ReactNode } from "react";

export type Likes = { liked: boolean; count: number };

export function LikeButton({
  initial,
  save,
}: {
  initial: Likes;
  save: (liked: boolean) => Promise<Likes>;
}): ReactNode {
  const [likes, setLikes] = useState(initial);
  const [shown, setShown] = useOptimistic(likes);
  const [failed, setFailed] = useState(false);

  function click() {
    const liked = !shown.liked;
    setFailed(false);
    startTransition(async () => {
      setShown({ liked, count: shown.count + (liked ? 1 : -1) });
      try {
        const real = await save(liked);
        startTransition(() => setLikes(real));
      } catch {
        startTransition(() => setFailed(true));
      }
    });
  }

  return (
    <>
      <button type="button" aria-pressed={shown.liked} onClick={click}>
        {`Like (${shown.count})`}
      </button>
      {failed && <p role="alert">Could not save your like</p>}
    </>
  );
}
