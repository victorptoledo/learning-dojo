from conftest import event, record

from handler import handle


def test_decodes_the_key(items):
    handle(event(record("2026/my scan (1) é+b.PDF")), None)
    assert items()["scans/2026/my scan (1) é+b.PDF"]["kind"] == "pdf"


def test_indexes_every_record(items):
    found = handle(event(record("a.txt"), record("b.txt"), record("a.txt", bucket="photos")), None)
    assert found == {"indexed": 3}
    assert set(items()) == {"scans/a.txt", "scans/b.txt", "photos/a.txt"}


def test_a_file_without_an_extension(items):
    handle(event(record("v1.2/README")), None)
    assert items()["scans/v1.2/README"]["kind"] == "none"


def test_skips_folders_and_other_events(items):
    found = handle(event(record("2026/", size=0), record("old.txt", name="ObjectRemoved:Delete"),
                         record("new.txt", name="ObjectCreated:CompleteMultipartUpload")), None)
    assert found == {"indexed": 1}
    assert set(items()) == {"scans/new.txt"}


def test_the_same_event_twice_leaves_one_item(items):
    twice = event(record("a.txt", size=7))
    handle(twice, None)
    handle(twice, None)
    assert items() == {"scans/a.txt": {"pk": "scans/a.txt", "size": 7, "kind": "txt"}}
