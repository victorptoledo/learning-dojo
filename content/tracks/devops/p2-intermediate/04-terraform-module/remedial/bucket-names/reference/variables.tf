variable "team" {
  description = "The team that owns the buckets."
  type        = string

  validation {
    condition     = can(regex("^[a-z]{2,12}$", var.team))
    error_message = "team must be 2 to 12 lower-case letters."
  }
}

variable "buckets" {
  description = "Purpose of each bucket and how many days it keeps its objects."
  type        = map(number)

  validation {
    condition     = length(var.buckets) > 0
    error_message = "buckets must not be empty."
  }

  validation {
    condition     = alltrue([for days in var.buckets : days >= 1])
    error_message = "every bucket must keep its objects for 1 day or more."
  }
}
