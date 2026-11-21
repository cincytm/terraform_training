# EKS requires subnets in at least two different availability zones.
# AZ letter names differ between accounts. Exclude the unsupported physical AZ ID.
data "aws_availability_zones" "eks" {
  state            = "available"
  exclude_zone_ids = ["use1-az3"]
  filter {
    name   = "zone-type"
    values = ["availability-zone"]
  }
}

locals {
  public_subnets = {
    a = { az = data.aws_availability_zones.eks.names[0], cidr = "10.60.1.0/24" }
    b = { az = data.aws_availability_zones.eks.names[1], cidr = "10.60.2.0/24" }
  }
}

resource "aws_vpc" "lab" {
  cidr_block           = "10.60.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = { Name = "${var.cluster_name}-vpc" }
}

resource "aws_internet_gateway" "lab" {
  vpc_id = aws_vpc.lab.id
  tags   = { Name = "${var.cluster_name}-igw" }
}

resource "aws_subnet" "public" {
  for_each                = local.public_subnets
  vpc_id                  = aws_vpc.lab.id
  availability_zone       = each.value.az
  cidr_block              = each.value.cidr
  map_public_ip_on_launch = true
  tags = {
    Name                     = "${var.cluster_name}-public-${each.key}"
    "kubernetes.io/role/elb" = "1"
  }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.lab.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.lab.id
  }
  tags = { Name = "${var.cluster_name}-public-routes" }
}

resource "aws_route_table_association" "public" {
  for_each       = aws_subnet.public
  subnet_id      = each.value.id
  route_table_id = aws_route_table.public.id
}
