import type { ComponentType } from "react";

/** Wraps a component so that it shows a status message while `loading` is true. */
export function withLoading<P extends object>(Component: ComponentType<P>): ComponentType<P & { loading: boolean }> {
  function WithLoading({ loading, ...rest }: P & { loading: boolean }) {
    if (loading) {
      return <p role="status">Loading…</p>;
    }
    return <Component {...(rest as P)} />;
  }
  WithLoading.displayName = `withLoading(${Component.displayName || Component.name || "Component"})`;
  return WithLoading;
}
