from conftest import event, record

from handler import handle


def test_indexes_one_file(items):
    assert handle(event(record("2026/report.pdf", size=1834)), None) == {"indexed": 1}
    assert items() == {"scans/2026/report.pdf": {"pk": "scans/2026/report.pdf", "size": 1834, "kind": "pdf"}}
