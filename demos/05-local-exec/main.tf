# Read ../../modules/classroom/main.tf to see every AWS resource.
module "classroom" {
  source        = "../../modules/classroom"
  name          = var.lab_name
  ssh_cidr      = var.ssh_cidr
  public_key    = file(pathexpand(var.public_key_path))
  instance_type = var.instance_type
  ami_id        = var.ami_id

}
resource "terraform_data" "local_message" {
  triggers_replace = module.classroom.instance_ids[0]
  provisioner "local-exec" {
    command = "echo EC2 private IP: ${module.classroom.private_ips[0]}"
  }
}
