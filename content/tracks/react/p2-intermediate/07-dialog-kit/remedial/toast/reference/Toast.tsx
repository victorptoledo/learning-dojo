import { useEffect, useRef, useState, type ReactNode } from "react";
import { createPortal } from "react-dom";

export type ToastProps = { message: string | null; onClose: () => void; durationMs?: number };

export function Toast({ message, onClose, durationMs = 4000 }: ToastProps): ReactNode {
  const [held, setHeld] = useState(false);
  const latest = useRef(onClose);

  useEffect(() => {
    latest.current = onClose;
  });

  useEffect(() => {
    if (message === null || held) return undefined;
    const timer = setTimeout(() => latest.current(), durationMs);
    return () => clearTimeout(timer);
  }, [message, held, durationMs]);

  if (message === null) return null;
  return createPortal(
    <div role="status" className="toast" onMouseEnter={() => setHeld(true)} onMouseLeave={() => setHeld(false)}>
      <span>{message}</span>
      <button type="button" aria-label="Close" onClick={onClose}>
        ×
      </button>
    </div>,
    document.body,
  );
}
