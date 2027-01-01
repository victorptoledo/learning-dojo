/**
 * The pricing engine from 2009. A library: do not change it. Every rounding step rounds down,
 * and the shop's invoices depend on it.
 */
export class PriceEngine {
  /** `cat`: "BK" books, "EL" electronics, "GR" grocery. `custType`: "M" member, "G" guest. */
  calc(cat: string, unit: number, qty: number, custType: string): number {
    if (!Number.isInteger(qty) || qty < 1 || !Number.isInteger(unit) || unit < 0) throw new RangeError("bad line");
    if (custType !== "M" && custType !== "G") throw new RangeError("bad customer type " + custType);
    let t = unit * qty;
    switch (cat) {
      case "BK":
        if (custType === "M") t = Math.floor((t * 95) / 100);
        if (qty >= 10) t = Math.floor((t * 90) / 100);
        return t;
      case "EL":
        if (qty >= 3) t = Math.floor((t * 97) / 100);
        return t + 150 * qty;
      case "GR":
        if (t < 1000) t = t + 300;
        if (custType === "M") t = Math.floor((t * 90) / 100);
        return t;
      default:
        throw new RangeError("unknown category " + cat);
    }
  }
}
