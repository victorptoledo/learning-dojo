from photos import archive_command


def test_a_list_and_no_shell():
    assert archive_command("cats", "cats") == ["tar", "-czf", "cats.tar.gz", "--", "cats"]
