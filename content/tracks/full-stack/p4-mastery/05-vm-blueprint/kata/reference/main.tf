locals {
  name     = "${var.app}-${var.environment}"
  hostname = "${local.name}.${var.domain}"

  sizes = {
    small  = { cpus = 1, memory_gb = 2 }
    medium = { cpus = 2, memory_gb = 4 }
    large  = { cpus = 4, memory_gb = 8 }
  }

  cloud_config = {
    hostname       = local.name
    fqdn           = local.hostname
    disable_root   = true
    ssh_pwauth     = false
    package_update = true
    packages       = ["nginx", "ufw"]
    users = [{
      name                = "deploy"
      groups              = ["sudo"]
      shell               = "/bin/bash"
      sudo                = "ALL=(ALL) NOPASSWD:ALL"
      ssh_authorized_keys = var.ssh_keys
    }]
    runcmd = [
      ["ufw", "allow", "OpenSSH"],
      ["ufw", "allow", "Nginx Full"],
      ["ufw", "--force", "enable"],
    ]
  }
}

resource "local_file" "cloud_init" {
  filename        = "out/${local.name}/cloud-init.yaml"
  file_permission = "0600"
  content         = "#cloud-config\n${yamlencode(local.cloud_config)}"
}

resource "local_file" "inventory" {
  filename        = "out/${local.name}/inventory.ini"
  file_permission = "0644"
  content         = "[web]\n${local.hostname} ansible_user=deploy app_port=${var.app_port}\n"
}
