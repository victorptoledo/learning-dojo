import type { ComponentType } from "react";

/** Wraps a component so that it shows a status message while `loading` is true. */
export function withLoading<P extends object>(Component: ComponentType<P>): ComponentType<P & { loading: boolean }> {
  // Yours: show the status while loading, pass the other props through, set a displayName.
  return (props: P & { loading: boolean }) => <Component {...props} />;
}
