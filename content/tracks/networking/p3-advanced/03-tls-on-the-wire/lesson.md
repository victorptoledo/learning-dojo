# TLS on the Wire

TLS sits between TCP and your protocol and promises three things: nobody else can read the data, nobody
can change it, and the server is who it says it is. The Cyber Security track explains the cryptography. Here you look at the
conversation, because that is what you debug.

## The handshake, TLS 1.3

```text
client                                                      server
  | -- ClientHello: versions, ciphers, key share, SNI, ALPN --> |
  | <- ServerHello: chosen cipher, key share                    |
  | <- {EncryptedExtensions, Certificate, CertificateVerify, Finished}
  | -- {Finished}  [first request] -------------------------->  |
```

- Both sides send a **key share** in their first message, so they have a common secret after **one round trip**. What is in braces is
  already encrypted. TLS 1.2 needed two round trips.
- The **certificate** says who the server is; **CertificateVerify** is a signature that proves that it has the private key.
- The keys are temporary, so stealing the certificate's key later does not open old recordings (*forward secrecy*).
- Modern clients offer a **hybrid** key share that joins a classic curve with ML-KEM, a protection against future quantum
  computers. It adds more than 1 KB, so the ClientHello no longer fits in one packet: old middleboxes that expect
  it to are a new source of strange failures.

With TCP, a new connection costs two round trips before the request leaves. TLS 1.2 and 1.3 are the only versions to accept today.

## Two extensions that decide where you go

- **SNI** (server name indication): the name the client wants, in the clear, in the ClientHello. The server needs it to choose a certificate when many sites share an address.
  Without it you get the default site's certificate.
- **ALPN**: the protocols that the client speaks, such as `h2` and `http/1.1`. The server picks one, with no extra round trip.

**Encrypted Client Hello** (ECH, RFC 9849, March 2026) hides the real name inside an encrypted part, with a key published in
the `HTTPS` DNS record. It works only where the site and the browser both support it.

## Checking a certificate

The server sends its own certificate (the **leaf**) and the **intermediates**. The client builds a chain up to a **root** that it
already trusts and checks:

1. each certificate is signed by the next one;
2. the **name** is in the *Subject Alternative Name* list (the old "common name" is ignored). `*.example.com` covers one level: not `example.com`, nor `a.b.example.com`;
3. today is between `notBefore` and `notAfter`;
4. it has not been revoked, and it appears in the public *Certificate Transparency* logs (browsers).

| The error says | Usually |
| --- | --- |
| unable to get local issuer certificate | the server does not send the **intermediate**, or the root is private or missing |
| hostname mismatch | wrong name, no SNI, or you connected by IP address |
| certificate has expired | the renewal failed, or the server was not reloaded after it |
| self-signed certificate in chain | a corporate proxy that opens TLS, or a development server |
| handshake failure, protocol version | no version or cipher in common |
| `wrong version number` | the other side does not speak TLS on that port: it is plain HTTP |

Never "fix" these by turning verification off: you would be encrypting the conversation with whoever is in the middle. Add the missing certificate to the trust store instead.

Public certificates live less and less: at most **200 days** since March 2026, 100 from March 2027 and 47 from March 2029. Renewal by hand is over. Automate it (ACME), reload the server
afterwards, and monitor the expiry **from outside**.

## Faster the second time

- **Resumption**: the server gives a ticket, and the next connection skips the certificate.
- **0-RTT**: with a ticket, the client may send a request inside its first message. An attacker can copy that message and send it again, so accept it
  only for requests that are safe to repeat.
- **QUIC** (HTTP/3) joins the transport and TLS handshakes over UDP: one round trip in total, zero when resuming.

## Mutual TLS

Normally only the server proves who it is. In **mTLS** the client shows a certificate too. It suits machines: services in a mesh, partners, devices.
The difficult part is not the protocol but giving out, renewing and revoking all those certificates, so use a platform that does it (SPIFFE, a service mesh, a private CA).

## Where TLS ends

A load balancer can *terminate* TLS (it reads HTTP and may add headers), do *passthrough* (it routes by SNI without decrypting) or *re-encrypt* to
the backend. Know where it ends: after that point the data is readable.

An observer on the path still sees the two IP addresses, the SNI (without ECH), and the size and timing of everything. Not the path, the headers or the body.

## Tools

```bash
openssl s_client -connect api.example.com:443 -servername api.example.com -showcerts </dev/null
openssl s_client ... </dev/null | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
curl -v --resolve api.example.com:443:10.0.1.7 https://api.example.com/     # test one server behind the name
```

## Summary

- TLS 1.3 takes one round trip after TCP; QUIC merges both.
- SNI names the site in the clear; ALPN chooses the protocol.
- The server must send its intermediates; the client checks chain, name and dates.
- Certificates get shorter: automate the renewal and watch it from outside.
- 0-RTT can be replayed; mTLS identifies machines.

## Further reading

- RFC 8446, "The Transport Layer Security (TLS) Protocol Version 1.3": <https://www.rfc-editor.org/rfc/rfc8446>
- Michael Driscoll, "The Illustrated TLS 1.3 Connection": <https://tls13.xargs.org/>
- RFC 9849, "TLS Encrypted Client Hello": <https://www.rfc-editor.org/rfc/rfc9849>
- CA/Browser Forum, ballot SC-081v3 on certificate lifetimes: <https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/>
- Mozilla SSL Configuration Generator: <https://ssl-config.mozilla.org/>
