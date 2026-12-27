variable "aws_account_id" {
  type        = string
  description = "ID of the staging account approved for this plan."

  validation {
    condition     = can(regex("^[0-9]{12}$", var.aws_account_id))
    error_message = "Supply the approved 12-digit staging AWS account ID."
  }
}

variable "aws_region" {
  type        = string
  description = "AWS region approved for the staging rehearsal."
  default     = "ap-southeast-7"

  validation {
    condition     = contains(["ap-southeast-7", "ap-southeast-1"], var.aws_region)
    error_message = "Use AWS Thailand or re-confirm the budget before selecting AWS Singapore."
  }
}

variable "staging_hostname" {
  type        = string
  description = "Hostname for the external A record and later Caddy deployment."
  default     = null

  validation {
    condition = var.staging_hostname == null ? true : (
      length(var.staging_hostname) <= 253 &&
      can(regex("^([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\\.)+[a-z]{2,63}$", var.staging_hostname))
    )
    error_message = "Use a lowercase fully qualified hostname without a scheme, port, or path."
  }
}
