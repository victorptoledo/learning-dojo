import tarfile

import pytest

from photos import archive, archive_command

ODD_NAMES = ["my cats", "cats; touch hacked", "$(touch hacked)", "`touch hacked`", "it's", "--checkpoint=1", "a\nb"]


class Runner:
    def __init__(self):
        self.calls = []

    def __call__(self, command, **options):
        self.calls.append((command, options))


@pytest.fixture
def base(tmp_path):
    root = tmp_path / "photos"
    (root / "cats").mkdir(parents=True)
    (root / "cats" / "one.jpg").write_text("meow")
    (tmp_path / "secret").mkdir()
    return root


def test_it_packs_a_folder(base):
    path = archive("my-cats_1", "cats", base)
    assert path == base / "my-cats_1.tar.gz"
    with tarfile.open(path) as tar:
        assert tar.getnames() == ["cats", "cats/one.jpg"]


@pytest.mark.parametrize("folder", ODD_NAMES)
def test_odd_names_are_only_names(base, folder):
    (base / folder).mkdir()
    (base / folder / "x.jpg").write_text("x")
    archive("odd", folder, base)
    assert not list(base.rglob("hacked"))
    with tarfile.open(base / "odd.tar.gz") as tar:
        assert len(tar.getnames()) == 2


def test_the_command_reaches_the_runner(base):
    runner = Runner()
    assert archive("cats", "cats", base, runner) == base / "cats.tar.gz"
    ((command, options),) = runner.calls
    assert command == archive_command("cats", "cats")
    assert command == ["tar", "-czf", "cats.tar.gz", "--", "cats"]
    assert options == {"cwd": base, "check": True}


@pytest.mark.parametrize("name", ["", "a" * 41, "-rf", "a b", "a;b", "../a", "a.b", "cats\n", "kätzchen"])
def test_wrong_names(base, name):
    runner = Runner()
    with pytest.raises(ValueError):
        archive(name, "cats", base, runner)
    assert runner.calls == []


def test_a_name_with_forty_letters(base):
    runner = Runner()
    archive("a" * 40, "cats", base, runner)
    assert len(runner.calls) == 1


def test_folders_outside(base, tmp_path):
    (base / "link").symlink_to(tmp_path / "secret")
    (tmp_path / "photos-old").mkdir()
    runner = Runner()
    for folder in ["../secret", "link", str(tmp_path / "secret"), ".", "", "cats/..", "../photos-old", "nothing", "cats/one.jpg", "a\0b"]:
        with pytest.raises(ValueError):
            archive("x", folder, base, runner)
    assert runner.calls == []
    archive("x", "cats/../cats", base, runner)
    assert len(runner.calls) == 1
