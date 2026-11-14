terraform {
  required_version = ">= 1.6, < 2.0"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.0" }
  }
}
variable "name" { type = string }
variable "ssh_cidr" { type = string }
variable "public_key" { type = string }
variable "instance_type" { type = string }
variable "ami_id" {
  type    = string
  default = ""
}
variable "instance_count" {
  type    = number
  default = 1
  validation {
    condition     = var.instance_count >= 1 && var.instance_count <= 3 && floor(var.instance_count) == var.instance_count
    error_message = "Choose 1, 2 or 3 instances for the classroom."
  }
}
variable "user_data" {
  type    = string
  default = null
}
variable "instance_profile" {
  type    = string
  default = null
}
variable "use_eni" {
  type    = bool
  default = false
}
data "aws_ssm_parameter" "ubuntu" {
  name = "/aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
}
data "aws_availability_zones" "available" { state = "available" }
resource "aws_vpc" "lab" {
  cidr_block           = "10.42.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = { Name = var.name }
}
resource "aws_internet_gateway" "lab" { vpc_id = aws_vpc.lab.id }
resource "aws_subnet" "public" {
  vpc_id                  = aws_vpc.lab.id
  cidr_block              = "10.42.1.0/24"
  availability_zone       = data.aws_availability_zones.available.names[0]
  map_public_ip_on_launch = true
}
resource "aws_route_table" "public" {
  vpc_id = aws_vpc.lab.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.lab.id
  }
}
resource "aws_route_table_association" "public" {
  subnet_id      = aws_subnet.public.id
  route_table_id = aws_route_table.public.id
}
resource "aws_security_group" "lab" {
  name_prefix = "${var.name}-"
  description = "Classroom SSH and HTTP from the learner IP only"
  vpc_id      = aws_vpc.lab.id
  ingress {
    description = "SSH from learner"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.ssh_cidr]
  }
  ingress {
    description = "HTTP from learner"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = [var.ssh_cidr]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}
resource "aws_key_pair" "lab" {
  key_name_prefix = "${var.name}-"
  public_key      = var.public_key
}
resource "aws_network_interface" "lab" {
  count           = var.use_eni ? var.instance_count : 0
  subnet_id       = aws_subnet.public.id
  private_ips     = ["10.42.1.${10 + count.index}"]
  security_groups = [aws_security_group.lab.id]
}
resource "aws_instance" "web" {
  count                       = var.instance_count
  ami                         = var.ami_id != "" ? var.ami_id : nonsensitive(data.aws_ssm_parameter.ubuntu.value)
  instance_type               = var.instance_type
  subnet_id                   = var.use_eni ? null : aws_subnet.public.id
  vpc_security_group_ids      = var.use_eni ? null : [aws_security_group.lab.id]
  associate_public_ip_address = var.use_eni ? null : true
  key_name                    = aws_key_pair.lab.key_name
  iam_instance_profile        = var.instance_profile
  user_data                   = var.user_data
  user_data_replace_on_change = true
  dynamic "network_interface" {
    for_each = var.use_eni ? [count.index] : []
    content {
      device_index         = 0
      network_interface_id = aws_network_interface.lab[network_interface.value].id
    }
  }
  metadata_options { http_tokens = "required" }
  root_block_device {
    volume_size           = 8
    volume_type           = "gp3"
    encrypted             = true
    delete_on_termination = true
  }
  tags       = { Name = "${var.name}-${count.index + 1}" }
  depends_on = [aws_route_table_association.public]
}
resource "aws_eip" "lab" {
  count             = var.use_eni ? var.instance_count : 0
  domain            = "vpc"
  network_interface = aws_network_interface.lab[count.index].id
  depends_on        = [aws_internet_gateway.lab, aws_instance.web]
}
output "public_ips" {
  value = var.use_eni ? aws_eip.lab[*].public_ip : aws_instance.web[*].public_ip
}
output "private_ips" { value = aws_instance.web[*].private_ip }
output "instance_ids" { value = aws_instance.web[*].id }
output "vpc_id" { value = aws_vpc.lab.id }
output "subnet_id" { value = aws_subnet.public.id }
output "security_group_id" { value = aws_security_group.lab.id }
output "key_name" { value = aws_key_pair.lab.key_name }
