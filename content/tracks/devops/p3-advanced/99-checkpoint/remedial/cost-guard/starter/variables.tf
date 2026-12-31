# todo: the validations (see README.md)
variable "environment" {
  type = string
}

variable "servers" {
  type = map(object({ size = string, count = number }))
}

variable "budget" {
  type = number
}
