terraform {
  required_version = ">= 1.7.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

variable "vpc_id" {
  type = string
}

variable "ingress_rules" {
  type = list(object({
    port      = number
    ipv4_cidr = optional(string)
    ipv6_cidr = optional(string)
  }))
  default = [
    { port = 80, ipv4_cidr = "0.0.0.0/0" },
    { port = 443, ipv4_cidr = "0.0.0.0/0" },
  ]

  validation {
    condition = alltrue([
      for rule in var.ingress_rules :
      contains([80, 443], rule.port) && ((rule.ipv4_cidr == null) != (rule.ipv6_cidr == null))
    ])
    error_message = "Only HTTP and HTTPS ingress with one CIDR per rule is allowed. Use Systems Manager for administration."
  }
}

resource "aws_security_group" "web" {
  name_prefix = "support-tracker-web-"
  description = "Public HTTP and HTTPS for the software support tracker"
  vpc_id      = var.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "web" {
  for_each = {
    for rule in var.ingress_rules :
    format("%d-%s", rule.port, coalesce(rule.ipv4_cidr, rule.ipv6_cidr)) => rule
  }

  security_group_id = aws_security_group.web.id
  ip_protocol       = "tcp"
  from_port         = each.value.port
  to_port           = each.value.port
  cidr_ipv4         = each.value.ipv4_cidr
  cidr_ipv6         = each.value.ipv6_cidr
}

resource "aws_vpc_security_group_egress_rule" "https" {
  security_group_id = aws_security_group.web.id
  ip_protocol       = "tcp"
  from_port         = 443
  to_port           = 443
  cidr_ipv4         = "0.0.0.0/0"
}

output "id" {
  description = "Security group ID for the web instance."
  value       = aws_security_group.web.id
}
