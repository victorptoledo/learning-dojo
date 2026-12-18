---
from: java
status: draft
concept: "Running a Java service behind a proxy"
from_way: "A WAR deployed to a standalone Tomcat, with settings in server.xml and properties files per environment."
native_way: "A Spring Boot jar with embedded Tomcat, configured by environment variables, behind nginx or a load balancer."
sensei_tip: "Set server.forward-headers-strategy=native and server.tomcat.remoteip.internal-proxies to your proxies' range, server.shutdown=graceful, and bind settings with @ConfigurationProperties plus @Validated so bad config fails at startup."
---

| Classic Java EE | Spring Boot |
| --- | --- |
| `server.xml` connectors | `server.port` from `PORT` |
| `RemoteIpValve` by hand | `server.forward-headers-strategy` |
| `catalina.out` | logs to stdout |
