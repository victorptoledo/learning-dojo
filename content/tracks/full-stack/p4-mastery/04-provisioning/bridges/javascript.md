---
from: javascript
status: draft
concept: "Provisioning"
from_way: "Platforms that deploy for you (Vercel, Netlify, Render)."
native_way: "Owning a VM: Terraform, cloud-init, Ansible and a reverse proxy in front of the Node.js process."
sensei_tip: "On a VM, run Node behind nginx or Caddy on 127.0.0.1, under systemd or a container, never as root on port 80."
---

| Platform | Your VM |
| --- | --- |
| managed TLS | certbot or Caddy |
| automatic restarts | systemd or Docker restart policy |
| environment variables UI | Ansible variables, secrets manager |
| preview deploys | a staging environment from the same Terraform |
