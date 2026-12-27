locals {
  name          = "software-support-tracker-staging"
  instance_type = "t3.small"
  vpc_cidr      = "10.82.0.0/24"
}

data "aws_ec2_instance_type_offerings" "staging" {
  location_type = "availability-zone"

  filter {
    name   = "instance-type"
    values = [local.instance_type]
  }
}

resource "aws_vpc" "staging" {
  cidr_block           = local.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = { Name = local.name }
}

resource "aws_subnet" "web" {
  vpc_id                  = aws_vpc.staging.id
  cidr_block              = cidrsubnet(local.vpc_cidr, 2, 0)
  availability_zone       = sort(data.aws_ec2_instance_type_offerings.staging.locations)[0]
  map_public_ip_on_launch = false

  tags = { Name = "${local.name}-web" }
}

resource "aws_internet_gateway" "staging" {
  vpc_id = aws_vpc.staging.id
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.staging.id
}

resource "aws_route" "internet" {
  route_table_id         = aws_route_table.public.id
  destination_cidr_block = "0.0.0.0/0"
  gateway_id             = aws_internet_gateway.staging.id
}

resource "aws_route_table_association" "web" {
  subnet_id      = aws_subnet.web.id
  route_table_id = aws_route_table.public.id
}

module "web_security_group" {
  source = "../modules/web_security_group"
  vpc_id = aws_vpc.staging.id
}

resource "aws_eip" "web" {
  domain = "vpc"

  tags = { Name = local.name }
}

resource "aws_eip_association" "web" {
  allocation_id = aws_eip.web.id
  instance_id   = aws_instance.web.id

  depends_on = [aws_route.internet, aws_route_table_association.web]
}
