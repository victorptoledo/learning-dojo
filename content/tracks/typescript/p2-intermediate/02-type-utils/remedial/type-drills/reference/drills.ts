// Each drill uses one tool of the type system.

/** Every property may also be null. */
export type Nullable<T> = { [K in keyof T]: T[K] | null };

/** Every string key gets the prefix P. */
export type Prefixed<T, P extends string> = {
  [K in keyof T as K extends string ? `${P}${K}` : never]: T[K];
};

/** The keys whose value is a function. */
export type MethodNames<T> = {
  [K in keyof T]-?: T[K] extends (...args: never[]) => unknown ? K : never;
}[keyof T];

/** The type of a function's first parameter. */
export type FirstArg<F> = F extends (...args: infer A) => unknown
  ? A extends [infer First, ...unknown[]]
    ? First
    : never
  : never;

/** Every property optional, at every depth. */
export type DeepPartial<T> = T extends readonly unknown[] | ((...args: never[]) => unknown)
  ? T
  : T extends object
    ? { [K in keyof T]?: DeepPartial<T[K]> }
    : T;

/** The text without the spaces at its start. */
export type TrimStart<S extends string> = S extends ` ${infer Rest}` ? TrimStart<Rest> : S;
