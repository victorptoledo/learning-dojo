/** Intrinsic, immutable state shared by every cell that looks the same (Flyweight). */
export interface Style {
  readonly bold: boolean;
  readonly color: string;
}

/** The flyweight factory: one frozen Style per distinct look. */
export class Styles {
  readonly #pool = new Map<string, Style>();
  readonly #plain: Style = this.of(false, "black");

  plain(): Style {
    return this.#plain;
  }

  of(bold: boolean, color: string): Style {
    const key = `${bold}|${color}`;
    let style = this.#pool.get(key);
    if (style === undefined) {
      style = Object.freeze({ bold, color });
      this.#pool.set(key, style);
    }
    return style;
  }

  count(): number {
    return this.#pool.size;
  }
}
