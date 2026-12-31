import { type Choice, createTheme, defineTheme } from "@dojo/flags";
import type { Equal, Expect } from "./expect.ts";

const theme = defineTheme({ color: ["blue", "red"], density: ["cozy", "compact"] });

// test: Choice is the union of the literals
export type Color = Expect<Equal<Choice<typeof theme, "color">, "blue" | "red">>;

// test: get is typed by its key
const density = createTheme(theme).get("density");
export type Density = Expect<Equal<typeof density, "cozy" | "compact">>;

// test: get refuses an unknown option
// @ts-expect-error: "font" is not an option
createTheme(theme).get("font");

// test: internal files cannot be imported
// @ts-expect-error: the package exports only "."
export type Internal = typeof import("@dojo/flags/index.ts");
