import { useState, type ReactNode } from "react";
import { useInterval } from "./useInterval.ts";

export function EggTimer({ seconds }: { seconds: number }): ReactNode {
  const [left, setLeft] = useState(seconds);
  const [running, setRunning] = useState(false);
  const label = running ? "Pause" : left === seconds ? "Start" : "Go on";

  useInterval(() => setLeft((current) => current - 1), running && left > 0 ? 1000 : null);

  return (
    <>
      <p role="timer">{`${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}`}</p>
      {left === 0 ? (
        <p role="alert">Your egg is ready</p>
      ) : (
        <button type="button" onClick={() => setRunning(!running)}>
          {label}
        </button>
      )}
    </>
  );
}
