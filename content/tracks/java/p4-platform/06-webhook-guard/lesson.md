# Webhook Guard

The lesson covered regular expressions, the JDK's hashing and MAC APIs, and testing with Mockito.
This kata uses all three on one real problem: verifying signed webhooks. You parse a signature
header with named groups, compute SHA-256 digests and HMAC signatures, compare them in constant
time and reject stale requests, then write the Mockito tests that pin down the request handler
and kill five mutants of it. Press **Enter** to create the kata folder and open it.
