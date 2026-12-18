variables {
  app         = "shop"
  environment = "staging"
  domain      = "example.com"
  ssh_keys    = ["ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIExampleKey ana@laptop"]
}

run "names_files_and_machine" {
  command = plan

  assert {
    condition     = output.hostname == "shop-staging.example.com"
    error_message = "hostname should be <app>-<environment>.<domain>"
  }
  assert {
    condition     = output.machine.cpus == 1 && output.machine.memory_gb == 2
    error_message = "the default size, small, is 1 CPU and 2 GB"
  }
  assert {
    condition     = local_file.cloud_init.filename == "out/shop-staging/cloud-init.yaml" && local_file.cloud_init.file_permission == "0600"
    error_message = "cloud-init goes to out/<name>/cloud-init.yaml with mode 0600 (it lists who can log in)"
  }
}

run "cloud_init_hardens_the_server" {
  command = plan

  assert {
    condition     = startswith(local_file.cloud_init.content, "#cloud-config\n")
    error_message = "cloud-init user data must start with the line #cloud-config"
  }
  assert {
    condition     = yamldecode(trimprefix(local_file.cloud_init.content, "#cloud-config\n")).disable_root == true && yamldecode(trimprefix(local_file.cloud_init.content, "#cloud-config\n")).ssh_pwauth == false
    error_message = "disable root login and password SSH"
  }
  assert {
    condition     = yamldecode(trimprefix(local_file.cloud_init.content, "#cloud-config\n")).hostname == "shop-staging" && yamldecode(trimprefix(local_file.cloud_init.content, "#cloud-config\n")).fqdn == "shop-staging.example.com"
    error_message = "hostname is the name and fqdn the full hostname"
  }
  assert {
    condition     = yamldecode(trimprefix(local_file.cloud_init.content, "#cloud-config\n")).package_update == true && toset(yamldecode(trimprefix(local_file.cloud_init.content, "#cloud-config\n")).packages) == toset(["nginx", "ufw"])
    error_message = "update the package index and install nginx and ufw"
  }
}

run "cloud_init_creates_the_deploy_user" {
  command = plan

  variables {
    ssh_keys = ["ssh-ed25519 AAAAkey1 ana@laptop", "ssh-rsa AAAAkey2 bob@desk"]
  }

  assert {
    condition = yamldecode(trimprefix(local_file.cloud_init.content, "#cloud-config\n")).users == [{
      name                = "deploy"
      groups              = ["sudo"]
      shell               = "/bin/bash"
      sudo                = "ALL=(ALL) NOPASSWD:ALL"
      ssh_authorized_keys = ["ssh-ed25519 AAAAkey1 ana@laptop", "ssh-rsa AAAAkey2 bob@desk"]
    }]
    error_message = "one user, deploy, in the sudo group, with bash, passwordless sudo and the given keys"
  }
}

run "cloud_init_opens_only_ssh_and_web" {
  command = plan

  assert {
    condition     = yamldecode(trimprefix(local_file.cloud_init.content, "#cloud-config\n")).runcmd == [["ufw", "allow", "OpenSSH"], ["ufw", "allow", "Nginx Full"], ["ufw", "--force", "enable"]]
    error_message = "runcmd: ufw allow OpenSSH, ufw allow Nginx Full, ufw --force enable, in that order"
  }
}

run "inventory_for_ansible" {
  command = plan

  variables {
    environment = "production"
    app_port    = 8080
    size        = "large"
  }

  assert {
    condition     = local_file.inventory.filename == "out/shop-production/inventory.ini" && local_file.inventory.file_permission == "0644"
    error_message = "the inventory goes to out/<name>/inventory.ini with mode 0644"
  }
  assert {
    condition     = local_file.inventory.content == "[web]\nshop-production.example.com ansible_user=deploy app_port=8080\n"
    error_message = "the inventory has a [web] group with one host line"
  }
  assert {
    condition     = output.machine == { cpus = 4, memory_gb = 8 }
    error_message = "large is 4 CPUs and 8 GB"
  }
  assert {
    condition     = output.files == tolist(["out/shop-production/cloud-init.yaml", "out/shop-production/inventory.ini"])
    error_message = "files lists both paths, sorted"
  }
}

run "rejects_a_bad_environment" {
  command = plan
  variables {
    environment = "prod"
  }
  expect_failures = [var.environment]
}

run "rejects_a_bad_app_name" {
  command = plan
  variables {
    app = "Shop_App"
  }
  expect_failures = [var.app]
}

run "rejects_a_privileged_port" {
  command = plan
  variables {
    app_port = 80
  }
  expect_failures = [var.app_port]
}

run "rejects_missing_or_bad_keys" {
  command = plan
  variables {
    ssh_keys = []
  }
  expect_failures = [var.ssh_keys]
}

run "rejects_a_private_key" {
  command = plan
  variables {
    ssh_keys = ["-----BEGIN OPENSSH PRIVATE KEY-----"]
  }
  expect_failures = [var.ssh_keys]
}

run "rejects_an_unknown_size" {
  command = plan
  variables {
    size = "huge"
  }
  expect_failures = [var.size]
}
