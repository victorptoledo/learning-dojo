"""Stage 1 contract: `scan PATH...` finds keys, tokens, private keys and passwords."""

from pathlib import Path

from fakes import (
    AWS_KEY,
    AWS_TEMP_KEY,
    GITHUB_OAUTH,
    GITHUB_TOKEN,
    OPENSSH_KEY_HEADER,
    PRIVATE_KEY_HEADER,
)
from secretscan import main


def write(root: Path, name: str, text: str) -> Path:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def scan(capsys, *args: str) -> tuple[int, list[str], str]:
    code = main(["scan", *args])
    captured = capsys.readouterr()
    return code, captured.out.splitlines(), captured.err


def test_a_clean_folder_exits_0(tmp_path, capsys):
    write(tmp_path, "app.py", "print('hello')\n")
    code, out, err = scan(capsys, str(tmp_path))
    assert (code, out) == (0, [])
    assert "0 secrets found" in err


def test_an_aws_key_is_found_with_its_line(tmp_path, capsys):
    write(tmp_path, "config.py", f"region = 'eu-west-1'\nkey = '{AWS_KEY}'\n")
    code, out, err = scan(capsys, str(tmp_path / "config.py"))
    assert code == 1
    assert out == [f"{tmp_path / 'config.py'}:2:aws-access-key-id:AKIA***"]
    assert "1 secrets found" in err


def test_temporary_aws_keys_count_too(tmp_path, capsys):
    path = write(tmp_path, "env.sh", f"export AWS_ACCESS_KEY_ID={AWS_TEMP_KEY}\n")
    _, out, _ = scan(capsys, str(path))
    assert out == [f"{path}:1:aws-access-key-id:ASIA***"]


def test_github_tokens(tmp_path, capsys):
    path = write(tmp_path, "ci.yml", f"token: {GITHUB_TOKEN}\nother: {GITHUB_OAUTH}\n")
    _, out, _ = scan(capsys, str(path))
    assert out == [f"{path}:1:github-token:ghp_***", f"{path}:2:github-token:gho_***"]


def test_private_key_headers(tmp_path, capsys):
    path = write(tmp_path, "id_rsa", f"{PRIVATE_KEY_HEADER}\nMIIB...\n")
    other = write(tmp_path, "id_ed25519", f"{OPENSSH_KEY_HEADER}\nb3Bl...\n")
    _, out, _ = scan(capsys, str(path), str(other))
    assert out == [f"{other}:1:private-key:----***", f"{path}:1:private-key:----***"]


def test_a_public_key_is_not_a_secret(tmp_path, capsys):
    path = write(tmp_path, "id_rsa.pub", "-----BEGIN PUBLIC KEY-----\nMIIB\n")
    assert scan(capsys, str(path))[:2] == (0, [])


def test_password_assignments_in_quotes(tmp_path, capsys):
    path = write(
        tmp_path,
        "settings.py",
        'PASSWORD = "s3cr3t-Pa55"\n'
        "pwd: 'hunter2hunter2'\n"
        'password = "short"\n'
        "password = os.environ['DB_PASSWORD']\n",
    )
    _, out, _ = scan(capsys, str(path))
    assert out == [f"{path}:1:password-assignment:s3cr***", f"{path}:2:password-assignment:hunt***"]


def test_the_secret_itself_is_never_printed(tmp_path, capsys):
    write(tmp_path, "a.txt", f"{AWS_KEY} {GITHUB_TOKEN}\n")
    code = main(["scan", str(tmp_path)])
    captured = capsys.readouterr()
    assert code == 1
    for secret in (AWS_KEY, GITHUB_TOKEN, AWS_KEY[4:], GITHUB_TOKEN[4:12]):
        assert secret not in captured.out + captured.err


def test_folders_are_walked_and_findings_sorted(tmp_path, capsys):
    write(tmp_path, "src/b.py", f"x = '{AWS_KEY}'\ny = '{GITHUB_TOKEN}'\n")
    write(tmp_path, "src/a.py", f"\n\npassword = 'correct-horse'  # {AWS_KEY}\n")
    write(tmp_path, "README.md", "nothing here\n")
    _, out, _ = scan(capsys, str(tmp_path))
    assert out == [
        f"{tmp_path}/src/a.py:3:aws-access-key-id:AKIA***",
        f"{tmp_path}/src/a.py:3:password-assignment:corr***",
        f"{tmp_path}/src/b.py:1:aws-access-key-id:AKIA***",
        f"{tmp_path}/src/b.py:2:github-token:ghp_***",
    ]


def test_two_secrets_on_one_line_are_two_findings(tmp_path, capsys):
    path = write(tmp_path, "pair.txt", f"{AWS_KEY},{AWS_TEMP_KEY}\n")
    _, out, _ = scan(capsys, str(path))
    assert len(out) == 2


def test_the_git_folder_is_skipped(tmp_path, capsys):
    write(tmp_path, ".git/config", f"token = {GITHUB_TOKEN}\n")
    write(tmp_path, "ok.txt", "fine\n")
    assert scan(capsys, str(tmp_path))[:2] == (0, [])


def test_binary_files_are_skipped(tmp_path, capsys):
    (tmp_path / "blob.bin").write_bytes(b"\0\1\2" + AWS_KEY.encode() + b"\0")
    assert scan(capsys, str(tmp_path))[:2] == (0, [])


def test_invalid_utf8_does_not_crash(tmp_path, capsys):
    (tmp_path / "latin1.txt").write_bytes("café = 1\n".encode("latin-1") + AWS_KEY.encode() + b"\n")
    _, out, _ = scan(capsys, str(tmp_path))
    assert out == [f"{tmp_path}/latin1.txt:2:aws-access-key-id:AKIA***"]


def test_a_key_inside_a_longer_word_is_not_a_key(tmp_path, capsys):
    path = write(tmp_path, "ids.txt", f"X{AWS_KEY}Y\n")
    assert scan(capsys, str(path))[:2] == (0, [])


def test_a_missing_path_is_exit_2(tmp_path, capsys):
    code, _, err = scan(capsys, str(tmp_path / "nope"))
    assert code == 2
    assert "nope" in err


def test_no_path_is_exit_2(capsys):
    assert main(["scan"]) == 2
    assert main([]) == 2
    assert capsys.readouterr().err.strip()
