---
from: java
status: draft
concept: "Provisioning"
from_way: "Deploying a JAR or WAR to an application server someone else set up."
native_way: "Describing the server itself: Terraform for the machine, cloud-init for first boot, Ansible for configuration."
sensei_tip: "Think of Ansible's handlers like a Spring event published only when a bean actually changed: the listener (reload nginx) runs once, at the end."
---

| Java world | Provisioning |
| --- | --- |
| `application.yml` per environment | Terraform variables per environment |
| app server admin console | Ansible playbook |
| systemd unit by hand | template + service module |
