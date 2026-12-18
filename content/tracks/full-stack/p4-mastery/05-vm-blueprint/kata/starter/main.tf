locals {
  name = "${var.app}-${var.environment}"
  # todo: hostname, sizes and the cloud-config object
}

# todo: local_file "cloud_init" at out/<name>/cloud-init.yaml, mode 0600, "#cloud-config" + YAML
# todo: local_file "inventory" at out/<name>/inventory.ini, mode 0644
