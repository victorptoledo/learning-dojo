from datetime import UTC, datetime, timedelta

from jwt_service import JwtService


def test_verifies_its_own_tokens():
    now = datetime(2026, 11, 14, 10, tzinfo=UTC)
    service = JwtService(b"a-secret-of-thirty-two-bytes-or-more", lambda: now)
    token = service.issue("ada", ["USER"], timedelta(minutes=5))
    assert service.verify(token).subject == "ada"
