// Replace each `unknown` with a definition.

/** Every property may also be null. */
export type Nullable<T> = unknown;

/** Every string key gets the prefix P. */
export type Prefixed<T, P extends string> = unknown;

/** The keys whose value is a function. */
export type MethodNames<T> = unknown;

/** The type of a function's first parameter. */
export type FirstArg<F> = unknown;

/** Every property optional, at every depth. */
export type DeepPartial<T> = unknown;

/** The text without the spaces at its start. */
export type TrimStart<S extends string> = unknown;
