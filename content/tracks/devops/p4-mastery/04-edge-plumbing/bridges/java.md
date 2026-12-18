---
from: java
status: draft
concept: "Proxies, mesh, logs and artifacts"
from_way: "Tomcat or Jetty facing the internet, Logback to files, client-side resilience with Resilience4j, jars uploaded to Nexus by hand."
native_way: "A reverse proxy or gateway in front, JSON logs to stdout shipped by a collector, mesh or library resilience by design, and images promoted by digest."
sensei_tip: "Behind a proxy, set server.forward-headers-strategy=native (or framework) in Spring Boot so request.getRemoteAddr() and redirects use the forwarded values, and configure which proxies are trusted."
---

| Java habit | Platform equivalent |
| --- | --- |
| Tomcat on port 443 | TLS ends at the reverse proxy or gateway |
| `logback.xml` file appenders | JSON to stdout, collected by Fluent Bit or Vector |
| Resilience4j in every service | mesh retries, timeouts and circuit breaking (or both, carefully) |
| `mvn deploy` to Nexus | CI publishes, environments promote by version and digest |
