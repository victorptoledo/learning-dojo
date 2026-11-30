"""Cleans a bakery's daily till export into a clean orders file and a rejects file."""

import csv
import re
import sys
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

COLUMNS = ("order_id", "sold_at", "store", "product", "quantity", "unit_price")
CLEAN_HEADER = ("order_id", "sale_date", "store", "product", "quantity", "unit_price")
DATE_FORMATS = ("%Y-%m-%d", "%Y-%m-%d %H:%M", "%d/%m/%Y")
PRICE = re.compile(r"\d+([.,]\d{1,2})?")
QUANTITY = re.compile(r"\d+")
MAX_REJECTED_SHARE = Decimal("0.2")


class UsageError(Exception):
    """A problem that stops the run before anything is written (exit code 2)."""


def parse_date(text: str) -> date | None:
    for pattern in DATE_FORMATS:
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            continue
    return None


def clean_row(fields: dict[str, str], seen: set[str]) -> tuple[str, ...] | str:
    """The cleaned row, or the reason it is rejected."""
    order_id = fields["order_id"]
    if not order_id:
        return "missing_order_id"
    sold_on = parse_date(fields["sold_at"])
    if sold_on is None:
        return "bad_date"
    store = fields["store"].upper()
    if not store:
        return "missing_store"
    product = " ".join(fields["product"].split())
    if not product:
        return "missing_product"
    quantity = fields["quantity"]
    if not QUANTITY.fullmatch(quantity) or int(quantity) < 1:
        return "bad_quantity"
    price = fields["unit_price"]
    if not PRICE.fullmatch(price) or Decimal(price.replace(",", ".")) <= 0:
        return "bad_price"
    if order_id in seen:
        return "duplicate"
    seen.add(order_id)
    unit_price = Decimal(price.replace(",", ".")).quantize(Decimal("0.01"))
    return (order_id, sold_on.isoformat(), store, product, str(int(quantity)), str(unit_price))


def read_header(line: str) -> dict[str, int]:
    names = [name.strip().lower() for name in next(csv.reader([line]))]
    missing = [column for column in COLUMNS if column not in names]
    if missing:
        raise UsageError(f"the header lacks: {', '.join(missing)}")
    return {column: names.index(column) for column in COLUMNS}


def clean(raw: Path, out_dir: Path) -> tuple[int, int]:
    if not raw.is_file():
        raise UsageError(f"{raw}: no such file")
    lines = raw.read_text(encoding="utf-8-sig").splitlines()
    if not lines:
        raise UsageError(f"{raw}: the file is empty")
    positions = read_header(lines[0])
    width = len(next(csv.reader([lines[0]])))
    kept: list[tuple[str, ...]] = []
    rejected: list[tuple[str, str, str]] = []
    seen: set[str] = set()
    for number, line in enumerate(lines[1:], start=2):
        if not line.strip():
            continue
        values = next(csv.reader([line]))
        if len(values) != width:
            rejected.append((str(number), "wrong_field_count", line))
            continue
        fields = {column: values[index].strip() for column, index in positions.items()}
        result = clean_row(fields, seen)
        if isinstance(result, str):
            rejected.append((str(number), result, line))
        else:
            kept.append(result)
    out_dir.mkdir(parents=True, exist_ok=True)
    write(out_dir / "orders.csv", CLEAN_HEADER, kept)
    write(out_dir / "rejects.csv", ("line", "reason", "raw"), rejected)
    return len(kept), len(rejected)


def write(path: Path, header: tuple[str, ...], rows: list[tuple[str, ...]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as target:
        writer = csv.writer(target, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main(argv: list[str]) -> int:
    if len(argv) != 3 or argv[0] != "clean":
        print("usage: python pipeline.py clean RAW_FILE OUT_DIR", file=sys.stderr)
        return 2
    try:
        kept, rejected = clean(Path(argv[1]), Path(argv[2]))
    except UsageError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    print(f"kept {kept}, rejected {rejected}")
    total = kept + rejected
    if total and Decimal(rejected) / Decimal(total) > MAX_REJECTED_SHARE:
        print("error: more than 20% of the orders were rejected", file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
