import pytest

from dojo_aws import template
from dojo_aws.stack import Stack


@pytest.fixture
def records():
    stack = Stack(template("dns.yaml"), {"Domain": "news.example.org", "OldHost": "a.net", "NewHost": "b.net"})
    zone = stack.ref("Zone")
    found = [stack.value(r["Properties"]) for r in stack.resources_of("AWS::Route53::RecordSet").values()]
    assert all(r.get("HostedZoneId") == zone for r in found), "every record goes in the zone"
    return found


def www(records):
    return {r.get("SetIdentifier"): r for r in records if r["Name"].rstrip(".") == "www.news.example.org"}


def test_two_records_answer_www(records):
    assert set(www(records)) == {"old", "new"}
    assert all(r["Type"] == "CNAME" for r in www(records).values())


def test_each_one_has_its_host(records):
    assert www(records)["old"]["ResourceRecords"] == ["a.net"]
    assert www(records)["new"]["ResourceRecords"] == ["b.net"]


def test_a_change_reaches_people_in_a_minute(records):
    assert [str(r["TTL"]) for r in www(records).values()] == ["60", "60"]


def test_the_domain_sends_no_mail(records):
    txt = [r for r in records if r["Type"] == "TXT"]
    assert [(r["Name"].rstrip("."), r["ResourceRecords"]) for r in txt] == [
        ("news.example.org", ['"v=spf1 -all"'])]


def test_there_are_exactly_three_records(records):
    assert len(records) == 3
