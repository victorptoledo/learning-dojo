terraform {
  required_version = ">= 1.9"
}

variable "queues" {
  type    = list(string)
  default = ["orders", "emails", "invoices"]
}

resource "terraform_data" "queue" {
  count = length(var.queues)
  input = "acme-${var.queues[count.index]}"
}

output "queues" {
  value = terraform_data.queue[*].output
}
