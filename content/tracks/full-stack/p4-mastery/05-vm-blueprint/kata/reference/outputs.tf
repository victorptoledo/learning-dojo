output "hostname" {
  value = local.hostname
}

output "machine" {
  value = local.sizes[var.size]
}

output "files" {
  value = sort([local_file.cloud_init.filename, local_file.inventory.filename])
}
