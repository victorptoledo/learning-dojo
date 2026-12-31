# Six Digits

Practice for *JWT Tokens*. The app on your phone shows `492 039`, and thirty seconds later something else. It has no internet for that: your phone and the server have the same **secret** and the same time. This is TOTP (RFC 6238), and you need only the JDK. Write `Totp`.

**`static String code(byte[] secret, Instant time)`**:

1. The *step* is the number of full 30 seconds since 1970. Write it as 8 bytes, the largest one first.
2. Calculate the `HmacSHA1` of these bytes with the secret: 20 bytes.
3. The last 4 bits of the last byte are a place `p`, from 0 to 15. Take the 4 bytes from `p` on as one number, without its highest bit.
4. The code is the number modulo 1,000,000, always with 6 digits: `005924`.

**`new Totp(byte[] secret, Clock clock)`** checks logins with `boolean check(String code)`:

- The clock of a phone can be wrong: accept the code of the step now, the one before and the one after.
- A code works **once**. Whoever looks over your shoulder sees it too. So after a good code, this step and all earlier ones are used up.
- Compare with `MessageDigest.isEqual`, so that the time of the answer tells nothing. People type spaces: `492 039` is fine. Everything else that has not exactly six digits, also `null`, is `false`.

(SHA-1 is broken for signatures, but not in an HMAC, and all phones know it.)

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
