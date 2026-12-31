output "names" {
  description = "The bucket name for each purpose."
  value       = { for purpose, days in var.buckets : purpose => "acme-${var.team}-${purpose}" }
}

output "short_lived" {
  description = "The purposes kept for a week or less."
  value       = sort([for purpose, days in var.buckets : purpose if days <= 7])
}
