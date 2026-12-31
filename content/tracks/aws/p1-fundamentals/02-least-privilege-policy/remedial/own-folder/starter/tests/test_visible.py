from dojo_aws import iam


def test_ana_cannot_read_bens_files():
    request = iam.Request(
        principal="arn:aws:iam::111122223333:user/ana",
        action="s3:GetObject",
        resource="arn:aws:s3:::acme-home/home/ben/notes.txt",
        context={"aws:username": "ana"},
    )
    assert iam.evaluate(request, identity=[iam.load("policy.json")]) != iam.ALLOW
