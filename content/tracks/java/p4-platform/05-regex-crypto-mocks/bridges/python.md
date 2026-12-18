---
from: python
status: draft
concept: "Regex, crypto and mocks"
from_way: "The re module, hashlib, hmac.compare_digest, secrets, and unittest.mock."
native_way: "java.util.regex, MessageDigest and Mac, MessageDigest.isEqual, SecureRandom, and Mockito."
sensei_tip: "Python's (?P<name>...) is (?<name>...) in Java; re.fullmatch is Matcher.matches; unittest.mock creates permissive mocks, while Mockito's strict stubs fail on stubs you never use."
---

| Python | Java |
| --- | --- |
| `re.compile`, `re.fullmatch` | `Pattern.compile`, `matcher().matches()` |
| `hashlib.sha256(b).hexdigest()` | `MessageDigest` + `HexFormat` |
| `hmac.new(k, m, sha256)` | `Mac.getInstance("HmacSHA256")` |
| `hmac.compare_digest` | `MessageDigest.isEqual` |
| `secrets.token_bytes` | `SecureRandom.nextBytes` |
| `Mock()`, `assert_called_with` | `mock()`, `verify(...)` |
