import { useState, type FormEvent, type ReactNode } from "react";

export type Feedback = { rating: "good" | "bad"; comment: string };

const LIMIT = 100;

export function FeedbackForm({ onSend }: { onSend: (feedback: Feedback) => void }): ReactNode {
  const [rating, setRating] = useState<Feedback["rating"] | "">("");
  const [comment, setComment] = useState("");
  const [problem, setProblem] = useState<string | null>(null);
  const [sent, setSent] = useState(false);

  function submit(event: FormEvent) {
    event.preventDefault();
    const text = comment.trim();
    if (rating === "") return setProblem("Choose a rating");
    if (rating === "bad" && text === "") return setProblem("Tell us what went wrong");
    if (text.length > LIMIT) return setProblem(`Keep it under ${LIMIT} characters`);
    onSend({ rating, comment: text });
    setSent(true);
  }

  if (sent) return <p role="status">Thank you!</p>;
  return (
    <form onSubmit={submit}>
      <label>
        Rating
        <select value={rating} onChange={(event) => setRating(event.target.value as Feedback["rating"] | "")}>
          <option value="">Choose…</option>
          <option value="good">Good</option>
          <option value="bad">Bad</option>
        </select>
      </label>
      <label>
        Comment
        <textarea value={comment} onChange={(event) => setComment(event.target.value)} />
      </label>
      <p>{`${comment.length} of ${LIMIT} characters`}</p>
      {problem && <p role="alert">{problem}</p>}
      <button type="submit">Send</button>
    </form>
  );
}
