---
from: python
status: draft
concept: "Provisioning"
from_way: "Fabric scripts that SSH in and run commands, or a manual setup checklist."
native_way: "Declarative Ansible modules (Ansible itself is written in Python), Terraform and cloud-init."
sensei_tip: "Ansible templates are Jinja2, the same engine as Flask's templates: {{ app_port }} and filters work the same way."
---

| Python habit | Provisioning |
| --- | --- |
| Fabric `run("apt-get ...")` | `ansible.builtin.apt` |
| Jinja2 in Flask | Jinja2 in Ansible templates |
| `.env` files | variables, Vault, secrets manager |
