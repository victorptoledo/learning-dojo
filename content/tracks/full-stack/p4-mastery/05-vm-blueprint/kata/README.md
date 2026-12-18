# VM Blueprint

Provision a server for the app the way teams do it without a platform: **Terraform** describes
the machine and writes its **cloud-init** user data and an **Ansible** inventory, cloud-init
hardens it on first boot, and an **Ansible playbook** configures nginx in front of the app.
There is no cloud here: the Terraform module writes files with the `local` provider, and the
playbook is checked as data.

## 1. The Terraform module

`versions.tf` is given. In `variables.tf`, add a `validation` block to every variable except
`domain`:

| Variable | Rule |
| --- | --- |
| `app` | 2 to 31 characters: a lowercase letter, then lowercase letters, digits or dashes |
| `environment` | `staging` or `production` |
| `app_port` (default 3000) | a whole number from 1024 to 65535 |
| `ssh_keys` | at least one key, each starting with `ssh-ed25519 `, `ssh-rsa ` or `ecdsa-sha2-nistp256 ` |
| `size` (default `small`) | `small`, `medium` or `large` |

In `main.tf`, with `name = "<app>-<environment>"` and `hostname = "<name>.<domain>"`:

- `local_file.cloud_init` at `out/<name>/cloud-init.yaml`, mode `0600`, whose content is the
  line `#cloud-config` followed by the YAML (`yamlencode`) of an object with: `hostname` (the
  name), `fqdn` (the hostname), `disable_root = true`, `ssh_pwauth = false`,
  `package_update = true`, `packages = ["nginx", "ufw"]`, one user `deploy` (`groups =
  ["sudo"]`, `shell = "/bin/bash"`, `sudo = "ALL=(ALL) NOPASSWD:ALL"`, `ssh_authorized_keys` =
  the keys), and `runcmd` with `["ufw", "allow", "OpenSSH"]`, `["ufw", "allow", "Nginx Full"]`
  and `["ufw", "--force", "enable"]`, in that order.
- `local_file.inventory` at `out/<name>/inventory.ini`, mode `0644`:
  ```ini
  [web]
  <hostname> ansible_user=deploy app_port=<app_port>
  ```

In `outputs.tf`: `hostname`, `machine` (`small` is `{ cpus = 1, memory_gb = 2 }`, `medium`
`{ 2, 4 }`, `large` `{ 4, 8 }`) and `files` (both file names, sorted).

## 2. The playbook

`site.yml`: one play for the `web` group with `become: true`, every task **named**, and only
idempotent modules (no `shell`, `command` or `raw`):

1. `ansible.builtin.apt`: `name: nginx`, `state: present`, `update_cache: true`.
2. `ansible.builtin.template`: `src: nginx.conf.j2`, `dest: /etc/nginx/sites-available/app.conf`,
   `notify: reload nginx`.
3. `ansible.builtin.file`: a `link` from `/etc/nginx/sites-available/app.conf` (`src`) at
   `/etc/nginx/sites-enabled/app.conf` (`dest`), `notify: reload nginx`.
4. `ansible.builtin.service`: `name: nginx`, `state: started`, `enabled: true`.

and a handler named `reload nginx` that uses `ansible.builtin.service` with `state: reloaded`.

`nginx.conf.j2` listens on port 80 with `server_name {{ inventory_hostname }};` and a
`location /` that has `proxy_pass http://127.0.0.1:{{ app_port }};` and
`proxy_set_header Host $host;`.

The hidden tests run `terraform test` (11 runs), 7 bats tests, `terraform fmt` and
`terraform validate`; there are 2 visible bats tests.
