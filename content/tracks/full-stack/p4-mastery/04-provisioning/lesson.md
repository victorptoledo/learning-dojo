# Provisioning a Server: Terraform, cloud-init and Ansible

Serverless platforms and managed containers hide servers, but many full stack apps still run
on a virtual machine: a small product, a self-hosted tool, a client project with a fixed budget.
Doing that well means the server is **described in code**, can be rebuilt from scratch, and is
configured the same way every time. This lesson covers the three layers most teams use.

## The layers

```text
Terraform      → creates the VM, network, firewall, DNS record and volume (infrastructure)
cloud-init     → runs once on first boot: users, SSH keys, packages, hardening
Ansible        → configures and updates software over SSH, repeatably (configuration)
your pipeline  → ships the app (a container, a binary, or files) onto the configured server
```

Each layer can be replaced: Pulumi or OpenTofu instead of Terraform, a pre-baked image (Packer)
instead of most of cloud-init and Ansible, or Docker Compose on the host for the app.

## Terraform for the machine

```hcl
resource "hcloud_server" "web" {            # Hetzner here; aws_instance, digitalocean_droplet... elsewhere
  name        = "${var.app}-${var.environment}"
  server_type = local.sizes[var.size]
  image       = "debian-13"
  ssh_keys    = [hcloud_ssh_key.deploy.id]
  user_data   = templatefile("${path.module}/cloud-init.yaml.tftpl", { keys = var.ssh_keys })
  firewall_ids = [hcloud_firewall.web.id]
}

resource "cloudflare_dns_record" "app" {
  zone_id = var.zone_id
  name    = var.app
  type    = "A"
  content = hcloud_server.web.ipv4_address
}
```

- **Variables with validation** reject bad input at plan time (`environment` must be `staging`
  or `production`, ports above 1024), long before a half-created environment.
- **State** maps code to real resources: keep it remote (an S3 bucket or Terraform Cloud) with
  locking, never in git, since it can hold secrets.
- **Plan, review, apply**: run `terraform plan` in CI on every pull request and apply after
  review. `prevent_destroy` on the database volume and backups protect what cannot be
  recreated.
- `user_data` changes usually **replace** the VM: fine for stateless web servers, so keep data
  on separate volumes or managed databases.

## cloud-init for the first boot

Nearly every cloud image runs **cloud-init**, which reads user data that starts with
`#cloud-config`:

```yaml
#cloud-config
hostname: shop-staging
disable_root: true
ssh_pwauth: false
package_update: true
packages: [nginx, ufw, fail2ban, unattended-upgrades]
users:
  - name: deploy
    groups: [sudo]
    shell: /bin/bash
    sudo: "ALL=(ALL) NOPASSWD:ALL"
    ssh_authorized_keys: ["ssh-ed25519 AAAA... ana@laptop"]
runcmd:
  - [ufw, allow, OpenSSH]
  - [ufw, allow, "Nginx Full"]
  - [ufw, --force, enable]
```

The hardening baseline: no root login, no password SSH (keys only), a non-root deploy user, a
host firewall that allows only SSH and HTTP(S) (plus the cloud firewall), automatic security
updates, and fail2ban or similar against brute force. Debug first boots with
`cloud-init status --long` and `/var/log/cloud-init-output.log`.

## Ansible for configuration

Ansible connects over SSH (nothing to install on the server) and applies **playbooks**: ordered
tasks that call **modules** which describe the desired state, so running them twice changes
nothing the second time (**idempotency**).

```yaml
- name: Web server
  hosts: web                     # a group from the inventory
  become: true                   # sudo
  tasks:
    - name: Install nginx
      ansible.builtin.apt: { name: nginx, state: present, update_cache: true }
    - name: Configure the site
      ansible.builtin.template: { src: nginx.conf.j2, dest: /etc/nginx/sites-available/app.conf }
      notify: reload nginx       # only if the file changed
  handlers:
    - name: reload nginx
      ansible.builtin.service: { name: nginx, state: reloaded }
```

- The **inventory** lists hosts and groups, with variables (`ansible_user`, `app_port`);
  Terraform can write it, or a dynamic inventory plugin can ask the cloud.
- **Templates** use Jinja2: `server_name {{ inventory_hostname }};`.
- **Handlers** run once at the end, only when notified, so nginx reloads only after a change.
- Avoid `shell` and `command`: they run every time and report "changed". If you must use them,
  add `creates:` or `changed_when:`.
- `ansible-playbook site.yml --check --diff` shows what would change; **roles** package reusable
  tasks; **Ansible Vault** or a secrets manager holds secrets; `ansible-lint` checks style.

## Nginx in front of the app

A reverse proxy terminates TLS (Let's Encrypt with certbot, or Caddy, which does it
automatically), serves static files, compresses, and forwards to the app on `127.0.0.1` so the
app port is never exposed. Forward `Host`, `X-Forwarded-For` and `X-Forwarded-Proto`, and make the
app trust them only from the proxy.

## Mutable or immutable

- **Mutable**: one long-lived server updated in place by Ansible. Simple, but servers drift
  ("snowflakes") when people change things by hand.
- **Immutable**: bake an image (Packer) or run containers, and replace servers instead of
  changing them. Rollbacks are a redeploy of the previous image.

Most small teams start mutable with everything in code, forbid manual changes, and move toward
immutable images or containers as they grow.

## Summary

- Terraform creates infrastructure from validated variables and keeps state remotely; review
  plans before applying.
- cloud-init hardens the first boot: deploy user with keys, no root or password logins,
  firewall and updates.
- Ansible configures servers idempotently with modules, templates and handlers from an
  inventory; avoid `shell` and `command`.
- Put nginx or Caddy in front of the app; prefer rebuildable servers over hand-tuned ones.

## Further reading

- Terraform, "Input Variables: custom validation rules": <https://developer.hashicorp.com/terraform/language/values/variables#custom-validation-rules>
- cloud-init documentation, "Module reference": <https://cloudinit.readthedocs.io/en/latest/reference/modules.html>
- Ansible, "Intro to playbooks": <https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_intro.html>
- Ansible, "Handlers": <https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html>
- nginx, "NGINX Reverse Proxy": <https://docs.nginx.com/nginx/admin-guide/web-server/reverse-proxy/>
- Kief Morris, "Infrastructure as Code" (O'Reilly, 3rd edition)
