# Read ../../modules/classroom/main.tf to see every AWS resource.
module "classroom" {
  source           = "../../modules/classroom"
  name             = var.lab_name
  ssh_cidr         = var.ssh_cidr
  public_key       = file(pathexpand(var.public_key_path))
  instance_type    = var.instance_type
  ami_id           = var.ami_id
  instance_profile = aws_iam_instance_profile.ec2.name
}
resource "aws_iam_role" "ec2" {
  name_prefix = "classroom-ec2-"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "ec2.amazonaws.com" }, Action = "sts:AssumeRole" }]
  })
}
resource "aws_iam_role_policy" "list_buckets" {
  role = aws_iam_role.ec2.id
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = ["s3:ListAllMyBuckets"], Resource = "*" }]
  })
}
resource "aws_iam_instance_profile" "ec2" {
  name_prefix = "classroom-ec2-"
  role        = aws_iam_role.ec2.name
}
