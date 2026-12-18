---
from: go
status: draft
concept: "Regex, crypto and mocks"
from_way: "regexp (RE2, no backtracking), crypto/sha256, crypto/hmac with hmac.Equal, and hand-written fakes behind small interfaces."
native_way: "java.util.regex (backtracking), the JCA, and Mockito-generated doubles."
sensei_tip: "Go's RE2 engine cannot ReDoS but has no backreferences or lookarounds; Java's engine has both and can backtrack exponentially. hmac.Equal is MessageDigest.isEqual."
---

| Go | Java |
| --- | --- |
| `regexp.MustCompile` | `Pattern.compile` |
| `(?P<name>...)` | `(?<name>...)` |
| `sha256.Sum256` | `MessageDigest.getInstance("SHA-256")` |
| `hmac.New(sha256.New, key)` | `Mac.getInstance("HmacSHA256")` |
| `hmac.Equal` | `MessageDigest.isEqual` |
| hand-written fakes | Mockito mocks, or fakes |
