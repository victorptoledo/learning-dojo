# Resilient Client

The Spring Cloud lesson listed what a caller needs when the services it depends on run as many
instances that can fail: choose an instance (preferring the same zone), stop calling one that
keeps failing, try another, and fall back when nothing works. This kata builds a zone-aware
round-robin balancer, a circuit breaker with its three states and a client that combines them,
in plain Java, so you know exactly what the Spring Cloud starters do. Press **Enter** to create
the kata folder and open it.
