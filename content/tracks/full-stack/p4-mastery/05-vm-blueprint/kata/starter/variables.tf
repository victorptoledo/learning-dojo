# todo: add a validation block to every variable but domain (see README.md)

variable "app" {
  description = "The application's name."
  type        = string
}

variable "environment" {
  description = "staging or production."
  type        = string
}

variable "domain" {
  description = "The DNS zone the server lives in, such as example.com."
  type        = string
}

variable "app_port" {
  description = "The port the application listens on, behind nginx."
  type        = number
  default     = 3000
}

variable "ssh_keys" {
  description = "Public keys allowed to log in as deploy."
  type        = list(string)
}

variable "size" {
  description = "small, medium or large."
  type        = string
  default     = "small"
}
