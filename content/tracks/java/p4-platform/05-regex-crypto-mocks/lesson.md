# Regular Expressions, JDK Cryptography and Mockito

Three everyday tools that the earlier lessons left out: `java.util.regex` for matching and
extracting text, the JDK's security APIs for hashes, MACs and random values, and Mockito for
testing a class without its real collaborators.

## Regular expressions

Compile a pattern once (it is immutable and thread-safe) and create a `Matcher` per input:

```java
private static final Pattern ISO_DATE =
        Pattern.compile("(?<year>\\d{4})-(?<month>\\d{2})-(?<day>\\d{2})");

Matcher m = ISO_DATE.matcher("2026-12-18");
if (m.matches()) {                       // the whole input
    int year = Integer.parseInt(m.group("year"));
}
```

| Method | Meaning |
| --- | --- |
| `matches()` | the **whole** input matches |
| `lookingAt()` | a prefix matches |
| `find()` | the next match anywhere; loop for all of them |
| `group(n)`, `group("name")` | captured text |
| `replaceAll("$1")`, `replaceAll(m -> ...)` | rewrite matches |
| `Pattern.split`, `splitAsStream` | split on a pattern |
| `results()` | a stream of `MatchResult` |

Syntax to know: character classes (`[a-z]`, `\d`, `\s`, `\w`), quantifiers (`*`, `+`, `?`,
`{m,n}`, lazy `*?`), anchors (`^`, `$`, `\b`), groups (capturing, `(?:...)` non-capturing,
`(?<name>...)` named), alternation `|`, lookarounds (`(?=...)`, `(?<!...)`), and flags
(`Pattern.CASE_INSENSITIVE`, `MULTILINE`, `COMMENTS`, or inline `(?i)`). In Java source every
backslash is doubled; text blocks do not remove that need.

Pitfalls:

- `String.matches`, `split` and `replaceAll` compile the pattern on each call: precompile in hot
  code. `split` drops trailing empty strings unless you pass a limit of `-1`.
- Nested quantifiers such as `(a+)+$` can backtrack exponentially (**ReDoS**). Keep patterns
  simple, bound input sizes, and prefer possessive (`a++`) or atomic groups (`(?>...)`) where
  backtracking is not needed.
- `Pattern.quote(userText)` matches user text literally; `Matcher.quoteReplacement` does the
  same for replacements.
- Do not parse HTML, JSON or e-mail addresses fully with a regex: use a parser.

## Cryptography in the JDK

The Java Cryptography Architecture (JCA) gives algorithms by name through factories, backed by
providers:

```java
byte[] hash = MessageDigest.getInstance("SHA-256").digest(bytes);   // integrity, fingerprints
String hex = HexFormat.of().formatHex(hash);                         // Java 17+

Mac mac = Mac.getInstance("HmacSHA256");                             // authenticity with a shared secret
mac.init(new SecretKeySpec(secret, "HmacSHA256"));
byte[] tag = mac.doFinal(message);

boolean ok = MessageDigest.isEqual(tag, received);                   // constant time
```

- **Hash** (SHA-256, SHA-3): anyone can compute it; it detects changes, not forgeries. MD5 and
  SHA-1 are broken for security.
- **MAC** (HMAC-SHA256): only holders of the secret can produce it; this is how webhooks and
  signed URLs are verified. Compare tags with `MessageDigest.isEqual`, not `Arrays.equals` or
  `String.equals`, which return early and leak timing.
- **Replays**: sign a timestamp with the message and reject old ones.
- **Random values** for tokens, salts and keys come from `SecureRandom`, never `Random`.
- **Passwords** are not hashed with SHA-256: use a slow, salted algorithm (PBKDF2 through
  `SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256")`, or bcrypt, scrypt or Argon2 from a
  library).
- **Encryption** uses `Cipher` with AES-GCM (a random 12-byte IV per message, never reused);
  signatures use `Signature` with Ed25519 or ECDSA; keys live in a `KeyStore` or a secrets
  manager, not in source code.
- `Base64.getEncoder()` and `getUrlEncoder()` encode bytes as text; encoding is not encryption.

## Mockito

A unit test checks one class; its collaborators (a repository, a client, a pager) are replaced
by **test doubles**. Mockito creates them:

```java
@ExtendWith(MockitoExtension.class)
class CheckoutTest {
    @Mock PaymentGateway gateway;
    @Mock Mailer mailer;
    @InjectMocks Checkout checkout;            // or build it yourself in @BeforeEach

    @Test
    void a_declined_card_sends_no_receipt() {
        when(gateway.charge(any(), eq(500L))).thenReturn(Result.DECLINED);

        assertEquals(Status.FAILED, checkout.pay("card", 500));

        verify(gateway).charge("card", 500L);
        verifyNoInteractions(mailer);
    }
}
```

| Tool | Use |
| --- | --- |
| `when(...).thenReturn(...)`, `thenThrow`, `thenAnswer` | stub a return value or behaviour |
| `doThrow(...).when(mock).voidMethod()` | stub a `void` method |
| `verify(mock).call(args)`, `times(n)`, `never()` | check that a call happened (or not) |
| `verifyNoInteractions`, `verifyNoMoreInteractions` | check that nothing (else) happened |
| `any()`, `eq(...)`, `argThat(...)` | argument matchers (all or none in one call) |
| `ArgumentCaptor` | capture an argument and assert on it |
| `spy(real)` | a real object with some methods stubbed |
| `InOrder` | check the order of calls |

Guidelines:

- **Stub queries, verify commands**: assert on return values where you can; verify only calls
  that are the point (sending, recording, paging).
- Mock types you own; for code you do not own, wrap it or use a fake (an in-memory
  implementation) or a real dependency in a container.
- `MockitoExtension` uses **strict stubs**: an unused stub fails the test, which keeps tests
  honest.
- Too many mocks in one test means the class does too much.
- Tests that only restate the implementation break on every refactor: pin down behaviour, and
  check them with mutation testing (PIT) as the kata does by hand.

## Summary

- Precompile patterns, use named groups and `matches` versus `find` deliberately, and beware of
  catastrophic backtracking.
- Hash with `MessageDigest`, authenticate with `Mac`, compare with `MessageDigest.isEqual`, and
  draw secrets from `SecureRandom`; passwords need a slow, salted algorithm.
- Mockito replaces collaborators: stub with `when`, check commands with `verify`, `never` and
  `verifyNoInteractions`.

## Further reading

- `java.util.regex.Pattern` (syntax reference): <https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/regex/Pattern.html>
- Java Security Standard Algorithm Names: <https://docs.oracle.com/en/java/javase/25/docs/specs/security/standard-names.html>
- OWASP, "Regular expression Denial of Service": <https://owasp.org/www-community/attacks/Regular_expression_Denial_of_Service_-_ReDoS>
- OWASP Password Storage Cheat Sheet: <https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html>
- Mockito documentation: <https://javadoc.io/doc/org.mockito/mockito-core/latest/org/mockito/Mockito.html>
- Martin Fowler, "Mocks Aren't Stubs": <https://martinfowler.com/articles/mocksArentStubs.html>
