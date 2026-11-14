# Read ../../modules/classroom/main.tf to see every AWS resource.
module "classroom" {
  source        = "../../modules/classroom"
  name          = var.lab_name
  ssh_cidr      = var.ssh_cidr
  public_key    = file(pathexpand(var.public_key_path))
  instance_type = var.instance_type
  ami_id        = var.ami_id

}
resource "terraform_data" "configure" {
  triggers_replace = module.classroom.instance_ids[0]
  input            = { host = module.classroom.public_ips[0], private_key_path = pathexpand(var.private_key_path) }
  connection {
    type        = "ssh"
    user        = "ubuntu"
    host        = self.input.host
    private_key = file(self.input.private_key_path)
    timeout     = "5m"
  }
  provisioner "remote-exec" {
    inline = [
      "sudo cloud-init status --wait",
      "sudo apt-get update",
      "sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y nginx",
      "sudo systemctl enable --now nginx"
    ]
  }
  provisioner "local-exec" {
    command = "echo EC2 private IP: ${module.classroom.private_ips[0]}"
  }
  provisioner "remote-exec" {
    when   = destroy
    inline = ["sudo systemctl stop nginx"]
  }
}
