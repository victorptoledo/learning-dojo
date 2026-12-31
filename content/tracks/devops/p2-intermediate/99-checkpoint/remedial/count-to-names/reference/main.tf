terraform {
  required_version = ">= 1.9"
}

variable "queues" {
  type    = set(string)
  default = ["orders", "emails", "invoices"]
}

resource "terraform_data" "queue" {
  for_each = var.queues
  input    = "acme-${each.key}"
}

moved {
  from = terraform_data.queue[0]
  to   = terraform_data.queue["orders"]
}

moved {
  from = terraform_data.queue[1]
  to   = terraform_data.queue["emails"]
}

moved {
  from = terraform_data.queue[2]
  to   = terraform_data.queue["invoices"]
}

output "queues" {
  value = { for name, queue in terraform_data.queue : name => queue.output }
}
