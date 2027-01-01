from pii import PiiKind, redact
from rbac import Rbac


def test_an_editor_can_read():
    rbac = Rbac(
        {"viewer": {"documents:read"}, "editor": {"documents:write"}}, {"editor": {"viewer"}}
    )
    assert rbac.allows({"editor"}, "documents:read")


def test_an_email_is_masked_without_the_scope():
    redacted = redact({"email": "ana@example.com"}, {"email": PiiKind.EMAIL}, set())
    assert redacted == {"email": "a***@example.com"}
