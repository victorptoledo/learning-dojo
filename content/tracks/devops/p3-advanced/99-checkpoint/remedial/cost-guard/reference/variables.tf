variable "environment" {
  type = string

  validation {
    condition     = contains(["dev", "prod"], var.environment)
    error_message = "environment must be dev or prod."
  }
}

variable "servers" {
  type = map(object({ size = string, count = number }))

  validation {
    condition     = alltrue([for s in var.servers : contains(keys(local.prices), s.size)])
    error_message = "size must be one of ${join(", ", keys(local.prices))}."
  }

  validation {
    condition     = var.environment != "dev" || alltrue([for s in var.servers : s.size != "large"])
    error_message = "dev must not use large servers."
  }
}

variable "budget" {
  type = number

  validation {
    condition     = sum(concat([0], [for s in var.servers : lookup(local.prices, s.size, 0) * s.count])) <= var.budget
    error_message = "the servers cost more than the budget of ${var.budget} USD per month."
  }
}
