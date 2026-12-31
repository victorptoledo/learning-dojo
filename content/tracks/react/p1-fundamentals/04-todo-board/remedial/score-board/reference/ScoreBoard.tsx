import { useState, type ReactNode } from "react";

export function addPoint(scores: readonly number[], index: number): readonly number[] {
  return scores.map((score, i) => (i === index ? score + 1 : score));
}

export function ScoreBoard({ players, target }: { players: readonly string[]; target: number }): ReactNode {
  const [scores, setScores] = useState<readonly number[]>(() => players.map(() => 0));
  const winner = players.find((_, i) => (scores[i] ?? 0) >= target);

  return (
    <>
      <ul aria-label="Scores">
        {players.map((player, i) => (
          <li key={player}>
            <span>{`${player}: ${scores[i]}`}</span>
            <button
              type="button"
              disabled={winner !== undefined}
              onClick={() => setScores((current) => addPoint(current, i))}
            >
              Point for {player}
            </button>
          </li>
        ))}
      </ul>
      <p role="status">{winner === undefined ? `First to ${target} wins` : `${winner} wins!`}</p>
      <button
        type="button"
        disabled={scores.every((score) => score === 0)}
        onClick={() => setScores(players.map(() => 0))}
      >
        New game
      </button>
    </>
  );
}
