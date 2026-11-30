"""Stage 2 contract: the generic-secret rule with entropy, placeholders, allow and ignore."""

from pathlib import Path

from fakes import AWS_KEY, GITHUB_TOKEN
from secretscan import main

HIGH = "q8Zr2LmX0vN7bTk4Wc9JhP1s"  # 24 characters, entropy about 4.6
LOW = "abababababababababababab"  # entropy 1


def write(root: Path, name: str, text: str) -> Path:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def scan(capsys, *args: str) -> tuple[int, list[str]]:
    code = main(["scan", *args])
    return code, capsys.readouterr().out.splitlines()


def test_a_random_api_key_is_a_generic_secret(tmp_path, capsys):
    path = write(tmp_path, "app.env", f'API_KEY="{HIGH}"\n')
    assert scan(capsys, str(path)) == (1, [f"{path}:1:generic-secret:q8Zr***"])


def test_the_key_names_that_count(tmp_path, capsys):
    lines = [
        f"apikey: '{HIGH}'",
        f'api-key = "{HIGH}"',
        f'SECRET_KEY = "{HIGH}"',
        f"tokenValue: '{HIGH}'",
        f'access_key="{HIGH}"',
        f'monkey = "{HIGH}"',
    ]
    path = write(tmp_path, "keys.txt", "\n".join(lines) + "\n")
    _, out = scan(capsys, str(path))
    assert [line.split(":")[-3] for line in out] == ["1", "2", "3", "4", "5"]


def test_low_entropy_values_are_not_reported(tmp_path, capsys):
    path = write(tmp_path, "a.cfg", f'token = "{LOW}"\nsecret = "user_user_user_user_user"\n')
    assert scan(capsys, str(path)) == (0, [])


def test_short_values_are_not_reported(tmp_path, capsys):
    path = write(tmp_path, "a.cfg", 'token = "q8Zr2LmX0vN7bTk4"\n')
    assert scan(capsys, str(path)) == (0, [])


def test_placeholders_are_not_secrets(tmp_path, capsys):
    path = write(
        tmp_path,
        "docs.md",
        "aws: AKIA" + "IOSFODNN7EXAMPLE\n"
        'password = "changeme123"\n'
        'api_key = "xxxxXXXX1234567890abcdef"\n'
        'secret = "Dummy-q8Zr2LmX0vN7bTk4Wc"\n',
    )
    assert scan(capsys, str(path)) == (0, [])


def test_an_allowed_line_reports_nothing(tmp_path, capsys):
    path = write(
        tmp_path,
        "test_fixture.py",
        f"KEY = '{AWS_KEY}'  # secretscan: allow\nOTHER = '{AWS_KEY}'\n",
    )
    assert scan(capsys, str(path)) == (1, [f"{path}:2:aws-access-key-id:AKIA***"])


def test_the_ignore_file_skips_matching_paths(tmp_path, capsys):
    write(tmp_path, ".secretscan-ignore", "# fixtures hold fake keys\n\nfixtures/*\n*.lock\n")
    write(tmp_path, "fixtures/deep/keys.txt", f"{AWS_KEY}\n")
    write(tmp_path, "poetry.lock", f"{GITHUB_TOKEN}\n")
    write(tmp_path, "src/app.py", f"x = '{AWS_KEY}'\n")
    assert scan(capsys, str(tmp_path)) == (1, [f"{tmp_path}/src/app.py:1:aws-access-key-id:AKIA***"])


def test_the_ignore_file_is_case_sensitive_and_never_scanned(tmp_path, capsys):
    write(tmp_path, ".secretscan-ignore", f"*.LOCK\n# {AWS_KEY}\n")
    write(tmp_path, "poetry.lock", f"{GITHUB_TOKEN}\n")
    assert scan(capsys, str(tmp_path)) == (1, [f"{tmp_path}/poetry.lock:1:github-token:ghp_***"])


def test_without_an_ignore_file_everything_is_scanned(tmp_path, capsys):
    write(tmp_path, "fixtures/keys.txt", f"{AWS_KEY}\n")
    assert scan(capsys, str(tmp_path))[0] == 1
