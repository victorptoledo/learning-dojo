// The SQL interpreter of a CustomerSpec: values always travel as parameters.
import type { CustomerSpec } from "./customerSpec.ts";

/** A WHERE clause with ? placeholders and the values that go in them, in order. */
export interface SqlWhere {
  readonly clause: string;
  readonly params: readonly (string | number)[];
}

export function where(spec: CustomerSpec): SqlWhere {
  const params: (string | number)[] = [];
  const clause = render(spec, params);
  return { clause, params };
}

function render(spec: CustomerSpec, params: (string | number)[]): string {
  switch (spec.kind) {
    case "active":
      return "active = TRUE";
    case "inCountry":
      params.push(spec.country);
      return "country = ?";
    case "minOrders":
      params.push(spec.count);
      return "orders >= ?";
    case "and":
      return `(${render(spec.left, params)} AND ${render(spec.right, params)})`;
    case "or":
      return `(${render(spec.left, params)} OR ${render(spec.right, params)})`;
    case "not":
      return `NOT ${wrap(render(spec.spec, params))}`;
  }
}

function wrap(clause: string): string {
  return clause.startsWith("(") ? clause : `(${clause})`;
}
