"""Stage 3 contract: --stdin-name reads standard input, --format json prints an array."""

import io
import json
import sys
from pathlib import Path

import pytest

from fakes import AWS_KEY, GITHUB_TOKEN
from secretscan import main


class FakeStdin:
    def __init__(self, data: bytes):
        self.buffer = io.BytesIO(data)


def scan_stdin(monkeypatch, capsys, data: bytes, *args: str) -> tuple[int, str, str]:
    monkeypatch.setattr(sys, "stdin", FakeStdin(data))
    code = main(["scan", *args])
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def test_stdin_is_scanned_under_the_given_name(monkeypatch, capsys, tmp_path):
    monkeypatch.chdir(tmp_path)
    data = f"ok\nkey = '{AWS_KEY}'\n".encode()
    code, out, err = scan_stdin(monkeypatch, capsys, data, "--stdin-name", "src/config.py")
    assert code == 1
    assert out.splitlines() == ["src/config.py:2:aws-access-key-id:AKIA***"]
    assert "1 secrets found" in err


def test_clean_stdin_exits_0(monkeypatch, capsys, tmp_path):
    monkeypatch.chdir(tmp_path)
    assert scan_stdin(monkeypatch, capsys, b"nothing\n", "--stdin-name", "a.txt")[:2] == (0, "")


def test_binary_stdin_is_skipped(monkeypatch, capsys, tmp_path):
    monkeypatch.chdir(tmp_path)
    data = b"\0\0" + AWS_KEY.encode()
    assert scan_stdin(monkeypatch, capsys, data, "--stdin-name", "blob.bin")[0] == 0


def test_the_ignore_file_of_the_current_folder_applies_to_the_name(monkeypatch, capsys, tmp_path):
    (tmp_path / ".secretscan-ignore").write_text("fixtures/*\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    data = f"{AWS_KEY}\n".encode()
    assert scan_stdin(monkeypatch, capsys, data, "--stdin-name", "fixtures/keys.txt")[0] == 0
    assert scan_stdin(monkeypatch, capsys, data, "--stdin-name", "src/keys.txt")[0] == 1


@pytest.mark.parametrize(
    "args",
    [["--stdin-name"], ["--stdin-name", "a.txt", "some/path"], ["--format", "xml", "."], ["--format"]],
)
def test_bad_combinations_are_exit_2(monkeypatch, capsys, tmp_path, args):
    monkeypatch.chdir(tmp_path)
    assert scan_stdin(monkeypatch, capsys, b"", *args)[0] == 2


def write(root: Path, name: str, text: str) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_json_lists_the_findings_in_order(capsys, tmp_path):
    write(tmp_path, "b.txt", f"{GITHUB_TOKEN}\n")
    write(tmp_path, "a.txt", f"\n{AWS_KEY}\n")
    code = main(["scan", "--format", "json", str(tmp_path)])
    assert code == 1
    assert json.loads(capsys.readouterr().out) == [
        {"path": f"{tmp_path}/a.txt", "line": 2, "rule": "aws-access-key-id", "secret": "AKIA***"},
        {"path": f"{tmp_path}/b.txt", "line": 1, "rule": "github-token", "secret": "ghp_***"},
    ]


def test_json_with_no_findings_is_an_empty_array(capsys, tmp_path):
    write(tmp_path, "a.txt", "fine\n")
    assert main(["scan", str(tmp_path), "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out) == []


def test_json_from_stdin(monkeypatch, capsys, tmp_path):
    monkeypatch.chdir(tmp_path)
    data = f"{AWS_KEY}\n".encode()
    code, out, _ = scan_stdin(monkeypatch, capsys, data, "--format", "json", "--stdin-name", "x.env")
    assert code == 1
    assert json.loads(out) == [{"path": "x.env", "line": 1, "rule": "aws-access-key-id", "secret": "AKIA***"}]


def test_json_never_holds_the_secret(capsys, tmp_path):
    write(tmp_path, "a.txt", f"{AWS_KEY}\n")
    main(["scan", "--format", "json", str(tmp_path)])
    assert AWS_KEY[4:] not in capsys.readouterr().out


def test_text_is_still_the_default(capsys, tmp_path):
    write(tmp_path, "a.txt", f"{AWS_KEY}\n")
    main(["scan", "--format", "text", str(tmp_path)])
    assert capsys.readouterr().out == f"{tmp_path}/a.txt:1:aws-access-key-id:AKIA***\n"
