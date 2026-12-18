---
from: java
status: draft
concept: "Architecture styles"
from_way: "Every system as a layered Spring application, with controllers, services and repositories."
native_way: "A deliberate style per need: plug-ins through ServiceLoader, pipelines with Spring Batch or streams, MVVM in JavaFX, reactive with WebFlux."
sensei_tip: "java.util.ServiceLoader is a microkernel in the JDK: the core declares an interface and plugins list implementations in META-INF/services or module-info provides clauses."
---

| Style | Java example |
| --- | --- |
| microkernel | `ServiceLoader`, Eclipse/OSGi, Jenkins plugins |
| pipeline | Spring Batch steps, `Stream` operations, Apache Camel routes |
| MVC | Spring MVC controllers and templates |
| MVVM | JavaFX properties and bindings |
| reactive | Project Reactor, Spring WebFlux, Akka |
