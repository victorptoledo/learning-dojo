import type { ReactNode } from "react";

export type Feedback = { rating: "good" | "bad"; comment: string };

export function FeedbackForm(_props: { onSend: (feedback: Feedback) => void }): ReactNode {
  throw new Error("todo: write FeedbackForm");
}
