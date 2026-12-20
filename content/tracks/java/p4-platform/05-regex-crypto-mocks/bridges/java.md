---
from: java
status: draft
concept: "Regex, crypto and mocks"
from_way: "String.matches and replaceAll everywhere, DigestUtils from Commons Codec, hand-written stub classes in tests."
native_way: "Precompiled Patterns with named groups, the JCA's MessageDigest, Mac and HexFormat, and Mockito with strict stubs."
sensei_tip: "HexFormat (Java 17) and MessageDigest.isEqual remove the last reasons to pull in Commons Codec for webhook checks."
---

| Habit | Better |
| --- | --- |
| `s.matches(regex)` in a loop | `static final Pattern` |
| `m.group(3)` | `m.group("day")` |
| `Arrays.equals(tag, sig)` | `MessageDigest.isEqual` |
| `new Random()` for tokens | `SecureRandom` |
| a stub class per test | `@Mock`, `when`, `verify` |
