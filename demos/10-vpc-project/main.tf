# Read ../../modules/classroom/main.tf to see every AWS resource.
module "classroom" {
  source        = "../../modules/classroom"
  name          = var.lab_name
  ssh_cidr      = var.ssh_cidr
  public_key    = file(pathexpand(var.public_key_path))
  instance_type = var.instance_type
  ami_id        = var.ami_id
  use_eni       = true
  user_data     = file("${path.module}/user-data.sh")
}
