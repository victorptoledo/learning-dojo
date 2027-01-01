"""The pricing engine from 2009. A library: do not change it.

Every rounding step is integer division, and the shop's invoices depend on it.
"""


class PriceEngine:
    def calc(self, cat: str, unit: int, qty: int, cust_type: str) -> int:
        """`cat`: "BK" books, "EL" electronics, "GR" grocery. `cust_type`: "M" member, "G" guest."""
        if qty < 1 or unit < 0:
            raise ValueError("bad line")
        if cust_type not in ("M", "G"):
            raise ValueError("bad customer type " + cust_type)
        t = unit * qty
        if cat == "BK":
            if cust_type == "M":
                t = t * 95 // 100
            if qty >= 10:
                t = t * 90 // 100
            return t
        if cat == "EL":
            if qty >= 3:
                t = t * 97 // 100
            return t + 150 * qty
        if cat == "GR":
            if t < 1000:
                t = t + 300
            if cust_type == "M":
                t = t * 90 // 100
            return t
        raise ValueError("unknown category " + cat)
