---
from: java
status: draft
concept: "Certificates and secure connections"
from_way: "HttpClient with the JVM's own trust store, cacerts, and SSLHandshakeException."
native_way: "The same chain, name and date checks as everywhere, with a different list of roots."
sensei_tip: "The JVM does not use the system's trust store: a corporate CA installed in Windows or Linux is still unknown to Java. Import it with keytool."
---

| Java | On the network |
| --- | --- |
| `PKIX path building failed` | a missing intermediate or an unknown root |
| `-Djavax.net.debug=ssl:handshake` | `openssl s_client` |
| `SSLParameters.setServerNames` | SNI |
| `KeyManagerFactory` | the client certificate of mTLS |
