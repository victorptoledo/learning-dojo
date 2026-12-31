import type { ReactNode } from "react";

export type Likes = { liked: boolean; count: number };

export function LikeButton(_props: { initial: Likes; save: (liked: boolean) => Promise<Likes> }): ReactNode {
  throw new Error("todo: write LikeButton");
}
