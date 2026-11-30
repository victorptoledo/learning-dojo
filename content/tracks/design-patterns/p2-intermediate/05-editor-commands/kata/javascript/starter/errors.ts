/** The editor cannot do that now ("nothing to undo", "nothing to redo"). */
export class EditorError extends Error {
  override name = "EditorError";
}
