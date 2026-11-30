"""Stage 1 contract: `clean` turns a raw till export into orders.csv and rejects.csv."""

from pathlib import Path

import pytest

from pipeline import main

HEADER = "order_id,sold_at,store,product,quantity,unit_price"
ORDERS_HEADER = "order_id,sale_date,store,product,quantity,unit_price"


def run(tmp_path: Path, *lines: str, raw_text: str | None = None) -> int:
    raw = tmp_path / "raw.csv"
    text = raw_text if raw_text is not None else "\n".join(lines) + "\n"
    raw.write_bytes(text.encode("utf-8"))
    return main(["clean", str(raw), str(tmp_path / "out")])


def orders(tmp_path: Path) -> list[str]:
    return (tmp_path / "out" / "orders.csv").read_text(encoding="utf-8").splitlines()


def rejects(tmp_path: Path) -> list[str]:
    return (tmp_path / "out" / "rejects.csv").read_text(encoding="utf-8").splitlines()


def test_a_clean_file_passes_through(tmp_path, capsys):
    code = run(
        tmp_path,
        HEADER,
        "A-1,2026-11-02,north,Sourdough loaf,2,6.50",
        "A-2,2026-11-02,north,Croissant,3,2.10",
    )
    assert code == 0
    assert orders(tmp_path) == [
        ORDERS_HEADER,
        "A-1,2026-11-02,NORTH,Sourdough loaf,2,6.50",
        "A-2,2026-11-02,NORTH,Croissant,3,2.10",
    ]
    assert rejects(tmp_path) == ["line,reason,raw"]
    assert "kept 2, rejected 0" in capsys.readouterr().out


def test_values_are_trimmed_and_normalised(tmp_path):
    run(
        tmp_path,
        HEADER,
        '  A-1 , 02/11/2026 , north ,  Pain   au  chocolat ,007," 3,5 "',
        "A-2,2026-11-02 08:15,South,Baguette,1,4",
        "A-3,2026-11-02,East,Rye,1,\"2,25\"",
    )
    assert orders(tmp_path)[1:] == [
        "A-1,2026-11-02,NORTH,Pain au chocolat,7,3.50",
        "A-2,2026-11-02,SOUTH,Baguette,1,4.00",
        "A-3,2026-11-02,EAST,Rye,1,2.25",
    ]


def test_the_quoted_comma_price_is_one_field(tmp_path):
    # Without quotes, "3,5" splits into two fields and the line has the wrong width.
    run(tmp_path, HEADER, "A-1,2026-11-02,north,Rye,1,3,5", *ok_lines(9))
    assert rejects(tmp_path)[1] == "2,wrong_field_count,\"A-1,2026-11-02,north,Rye,1,3,5\""


def ok_lines(count: int, start: int = 100) -> list[str]:
    return [f"OK-{n},2026-11-02,north,Bagel,1,1.00" for n in range(start, start + count)]


def test_columns_may_come_in_any_order_with_extra_ones(tmp_path):
    run(
        tmp_path,
        " Unit_Price ,QUANTITY,till,product,store,sold_at,order_id",
        "1.20,2,T7,Scone,west,2026-11-03,W-9",
    )
    assert orders(tmp_path)[1:] == ["W-9,2026-11-03,WEST,Scone,2,1.20"]


@pytest.mark.parametrize(
    ("line", "reason"),
    [
        ("B-1,2026-11-02,north,Rye", "wrong_field_count"),
        ("  ,2026-11-02,north,Rye,1,2.00", "missing_order_id"),
        ("B-2,2026-02-31,north,Rye,1,2.00", "bad_date"),
        ("B-3,31/02/2026,north,Rye,1,2.00", "bad_date"),
        ("B-4,yesterday,north,Rye,1,2.00", "bad_date"),
        ("B-5,2026-11-02, ,Rye,1,2.00", "missing_store"),
        ("B-6,2026-11-02,north,  ,1,2.00", "missing_product"),
        ("B-7,2026-11-02,north,Rye,0,2.00", "bad_quantity"),
        ("B-8,2026-11-02,north,Rye,1.5,2.00", "bad_quantity"),
        ("B-9,2026-11-02,north,Rye,-2,2.00", "bad_quantity"),
        ("B-10,2026-11-02,north,Rye,2,0", "bad_price"),
        ("B-11,2026-11-02,north,Rye,2,1.999", "bad_price"),
        ("B-12,2026-11-02,north,Rye,2,abc", "bad_price"),
        ("B-13,2026-11-02,north,Rye,2,-1.00", "bad_price"),
    ],
)
def test_each_rule_names_its_reason(tmp_path, line, reason):
    run(tmp_path, HEADER, line, *ok_lines(9))
    assert rejects(tmp_path)[1:] == [f"2,{reason},{quote(line)}"]
    assert len(orders(tmp_path)) == 10


def quote(raw: str) -> str:
    return f'"{raw}"' if "," in raw else raw


def test_the_first_failing_rule_wins(tmp_path):
    run(tmp_path, HEADER, ",not-a-date, , ,0,free", *ok_lines(9))
    assert rejects(tmp_path)[1].split(",")[1] == "missing_order_id"


def test_a_repeated_order_keeps_the_first_line(tmp_path):
    run(
        tmp_path,
        HEADER,
        "C-1,2026-11-02,north,Rye,1,2.00",
        "C-2,2026-11-02,north,Rye,1,2.00",
        " C-1 ,2026-11-02,north,Rye,5,2.00",
        *ok_lines(7),
    )
    assert [row.split(",")[0] for row in orders(tmp_path)[1:3]] == ["C-1", "C-2"]
    assert orders(tmp_path)[1] == "C-1,2026-11-02,NORTH,Rye,1,2.00"
    assert rejects(tmp_path)[1:] == ['4,duplicate," C-1 ,2026-11-02,north,Rye,5,2.00"']


def test_line_numbers_count_the_header_and_blank_lines(tmp_path):
    run(tmp_path, HEADER, *ok_lines(5), "", "D-1,2026-11-02,north,Rye,x,2.00", *ok_lines(4, 200))
    assert rejects(tmp_path)[1] == '8,bad_quantity,"D-1,2026-11-02,north,Rye,x,2.00"'


def test_blank_lines_are_skipped_not_rejected(tmp_path, capsys):
    run(tmp_path, HEADER, "", "E-1,2026-11-02,north,Rye,1,2.00", "   ", "")
    assert rejects(tmp_path) == ["line,reason,raw"]
    assert "kept 1, rejected 0" in capsys.readouterr().out


def test_a_byte_order_mark_and_windows_line_ends_are_fine(tmp_path):
    text = "﻿" + HEADER + "\r\nF-1,2026-11-02,north,Rye,1,2.00\r\n"
    assert run(tmp_path, raw_text=text) == 0
    raw = (tmp_path / "out" / "orders.csv").read_bytes()
    assert raw == (ORDERS_HEADER + "\nF-1,2026-11-02,NORTH,Rye,1,2.00\n").encode()


def test_a_product_with_a_comma_comes_out_quoted(tmp_path):
    run(tmp_path, HEADER, 'G-1,2026-11-02,north,"Cake, carrot",1,9.00')
    assert orders(tmp_path)[1] == 'G-1,2026-11-02,NORTH,"Cake, carrot",1,9.00'


def test_running_twice_gives_the_same_bytes(tmp_path):
    lines = (HEADER, "H-1,2026-11-02,north,Rye,1,2.00", "H-1,2026-11-02,north,Rye,1,2.00")
    run(tmp_path, *lines, *ok_lines(8))
    first = [(tmp_path / "out" / name).read_bytes() for name in ("orders.csv", "rejects.csv")]
    run(tmp_path, *lines, *ok_lines(8))
    second = [(tmp_path / "out" / name).read_bytes() for name in ("orders.csv", "rejects.csv")]
    assert first == second


def test_the_output_folder_is_created(tmp_path):
    raw = tmp_path / "raw.csv"
    raw.write_text(HEADER + "\nI-1,2026-11-02,north,Rye,1,2.00\n", encoding="utf-8")
    assert main(["clean", str(raw), str(tmp_path / "a" / "b")]) == 0
    assert (tmp_path / "a" / "b" / "orders.csv").is_file()


def test_more_than_a_fifth_rejected_fails_the_run_but_writes_the_files(tmp_path, capsys):
    bad = [f"J-{n},2026-11-02,north,Rye,0,2.00" for n in range(3)]
    assert run(tmp_path, HEADER, *bad, *ok_lines(7)) == 3
    assert len(rejects(tmp_path)) == 4
    assert len(orders(tmp_path)) == 8
    assert "kept 7, rejected 3" in capsys.readouterr().out


def test_exactly_a_fifth_rejected_still_passes(tmp_path):
    bad = [f"K-{n},2026-11-02,north,Rye,0,2.00" for n in range(2)]
    assert run(tmp_path, HEADER, *bad, *ok_lines(8)) == 0


def test_a_missing_raw_file_is_exit_2_and_writes_nothing(tmp_path, capsys):
    code = main(["clean", str(tmp_path / "nope.csv"), str(tmp_path / "out")])
    assert code == 2
    assert capsys.readouterr().err.strip()
    assert not (tmp_path / "out").exists()


def test_a_header_without_a_column_is_exit_2_and_writes_nothing(tmp_path, capsys):
    code = run(tmp_path, "order_id,sold_at,store,product,quantity", "L-1,2026-11-02,north,Rye,1")
    assert code == 2
    assert "unit_price" in capsys.readouterr().err
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize("argv", [[], ["clean"], ["clean", "a.csv"], ["load", "a.csv", "out"]])
def test_wrong_arguments_are_exit_2(argv, capsys):
    assert main(argv) == 2
    assert capsys.readouterr().err.strip()
