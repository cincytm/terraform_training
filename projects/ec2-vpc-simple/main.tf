# Read a current regional Ubuntu image instead of reusing an old AMI ID.
data "aws_ssm_parameter" "ubuntu" {
  count = var.ami_id == "" ? 1 : 0
  name  = "/aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
}

# This confirms that the existing key pair is in the selected region.
data "aws_key_pair" "existing" {
  key_name = var.key_pair_name
}

resource "aws_vpc" "proj_vpc" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = { Name = "project-vpc" }
}

resource "aws_internet_gateway" "proj_ig" {
  vpc_id = aws_vpc.proj_vpc.id
  tags   = { Name = "gateway1" }
}

resource "aws_subnet" "proj_subnet" {
  vpc_id            = aws_vpc.proj_vpc.id
  cidr_block        = "10.0.1.0/24"
  availability_zone = "us-east-1b"
  tags              = { Name = "subnet1" }
}

resource "aws_route_table" "proj_rt" {
  vpc_id = aws_vpc.proj_vpc.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.proj_ig.id
  }
  tags = { Name = "rt1" }
}

resource "aws_route_table_association" "public" {
  subnet_id      = aws_subnet.proj_subnet.id
  route_table_id = aws_route_table.proj_rt.id
}

resource "aws_security_group" "proj_sg" {
  name_prefix = "project-web-"
  description = "Public demo HTTP and SSH from the learner only"
  vpc_id      = aws_vpc.proj_vpc.id

  ingress {
    description = "HTTP demo website"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    description = "SSH from your public IP only"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.ssh_cidr]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
  tags = { Name = "project-sg" }
}

resource "aws_network_interface" "proj_ni" {
  subnet_id       = aws_subnet.proj_subnet.id
  private_ips     = ["10.0.1.10"]
  security_groups = [aws_security_group.proj_sg.id]
  tags            = { Name = "project-eni" }
}

resource "aws_instance" "proj_instance" {
  ami           = var.ami_id != "" ? var.ami_id : nonsensitive(data.aws_ssm_parameter.ubuntu[0].value)
  instance_type = var.instance_type
  key_name      = data.aws_key_pair.existing.key_name

  # EC2 inherits its AZ and security group from this primary interface.
  network_interface {
    device_index         = 0
    network_interface_id = aws_network_interface.proj_ni.id
  }
  user_data                   = file("${path.module}/user-data.sh")
  user_data_replace_on_change = true
  metadata_options { http_tokens = "required" }
  root_block_device {
    volume_type           = "gp3"
    volume_size           = 8
    encrypted             = true
    delete_on_termination = true
  }
  tags       = { Name = "project-instance" }
  depends_on = [aws_route_table_association.public]
}

resource "aws_eip" "proj_eip" {
  domain                    = "vpc"
  network_interface         = aws_network_interface.proj_ni.id
  associate_with_private_ip = "10.0.1.10"
  tags                      = { Name = "project-public-ip" }
  # Attach the ENI to EC2 and create the Internet Gateway before associating.
  depends_on = [aws_instance.proj_instance, aws_internet_gateway.proj_ig]
}
