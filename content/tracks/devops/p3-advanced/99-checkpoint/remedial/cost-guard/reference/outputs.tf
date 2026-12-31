output "monthly_cost" {
  value = sum(concat([0], values(local.costs)))
}

output "cost_by_server" {
  value = local.costs
}

locals {
  costs = { for name, s in var.servers : name => lookup(local.prices, s.size, 0) * s.count }
}
