mock_provider "aws" {}

variables {
  vpc_id = "vpc-00000000000000000"
}

run "allows_only_http_and_https_by_default" {
  command = plan

  assert {
    condition = (
      toset([for rule in aws_vpc_security_group_ingress_rule.web : rule.from_port]) == toset([80, 443]) &&
      alltrue([for rule in aws_vpc_security_group_ingress_rule.web : rule.ip_protocol == "tcp" && rule.from_port == rule.to_port])
    )
    error_message = "The public web security group must only allow TCP ports 80 and 443."
  }
}

run "rejects_public_ssh_ipv4" {
  command = plan
  variables {
    ingress_rules = [{ port = 22, ipv4_cidr = "0.0.0.0/0" }]
  }
  expect_failures = [var.ingress_rules]
}

run "rejects_public_ssh_ipv6" {
  command = plan
  variables {
    ingress_rules = [{ port = 22, ipv6_cidr = "::/0" }]
  }
  expect_failures = [var.ingress_rules]
}
