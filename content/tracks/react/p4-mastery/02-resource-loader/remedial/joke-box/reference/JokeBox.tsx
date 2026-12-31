import { Suspense, use, useState, useTransition, type ReactNode } from "react";

export function Joke({ promise }: { promise: Promise<string> }): ReactNode {
  return <blockquote>{use(promise)}</blockquote>;
}

export function JokeBox({ loadJoke }: { loadJoke: () => Promise<string> }): ReactNode {
  const [promise, setPromise] = useState(() => loadJoke());
  const [isPending, startTransition] = useTransition();

  return (
    <>
      <Suspense fallback={<p role="status">Thinking…</p>}>
        <Joke promise={promise} />
      </Suspense>
      <button type="button" disabled={isPending} onClick={() => startTransition(() => setPromise(loadJoke()))}>
        Another one
      </button>
    </>
  );
}
