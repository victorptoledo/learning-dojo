import type { ReactNode } from "react";

export type ToastProps = { message: string | null; onClose: () => void; durationMs?: number };

export function Toast(_props: ToastProps): ReactNode {
  throw new Error("todo: write Toast");
}
