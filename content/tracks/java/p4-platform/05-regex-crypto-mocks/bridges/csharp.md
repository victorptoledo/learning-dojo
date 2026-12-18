---
from: csharp
status: draft
concept: "Regex, crypto and mocks"
from_way: "System.Text.RegularExpressions with RegexOptions.Compiled and timeouts, System.Security.Cryptography, and Moq or NSubstitute."
native_way: "java.util.regex, the JCA, and Mockito."
sensei_tip: ".NET regexes accept a match timeout against ReDoS; Java's do not, so bound the input length and keep patterns simple. CryptographicOperations.FixedTimeEquals is MessageDigest.isEqual."
---

| C# | Java |
| --- | --- |
| `new Regex(p, RegexOptions.Compiled)` | `Pattern.compile(p)` |
| `match.Groups["day"]` | `m.group("day")` |
| `HMACSHA256` | `Mac` with `HmacSHA256` |
| `FixedTimeEquals` | `MessageDigest.isEqual` |
| `RandomNumberGenerator` | `SecureRandom` |
| Moq `Setup`, `Verify` | Mockito `when`, `verify` |
