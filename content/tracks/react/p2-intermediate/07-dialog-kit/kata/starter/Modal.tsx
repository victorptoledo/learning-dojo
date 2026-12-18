import type { ReactNode } from "react";

export interface ModalProps {
  open: boolean;
  title: string;
  onClose: () => void;
  children?: ReactNode;
  /** Where the portal goes; document.body when left out. */
  container?: Element;
}

// Yours: a portal, an accessible name, focus in and back out, Escape and backdrop clicks.
export function Modal({ open, title, children }: ModalProps) {
  if (!open) {
    return null;
  }
  return (
    <div role="dialog">
      <h2>{title}</h2>
      {children}
    </div>
  );
}
