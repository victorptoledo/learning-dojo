# VM Blueprint

The lesson covered provisioning: Terraform for the machine, cloud-init for its first boot, and
Ansible for configuration. This kata builds the three layers for one web server: a Terraform
module with validated variables that writes cloud-init user data and an Ansible inventory, a
hardened first boot (no root or password logins, a deploy user, a firewall), and an idempotent
playbook that puts nginx in front of the app with a template and a handler. Press **Enter** to
create the kata folder and open it.
