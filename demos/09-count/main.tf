# Read ../../modules/classroom/main.tf to see every AWS resource.
module "classroom" {
  source         = "../../modules/classroom"
  name           = var.lab_name
  ssh_cidr       = var.ssh_cidr
  public_key     = file(pathexpand(var.public_key_path))
  instance_type  = var.instance_type
  ami_id         = var.ami_id
  instance_count = 3
}
resource "terraform_data" "configure" {
  count            = 3
  triggers_replace = [module.classroom.instance_ids[count.index], filesha256("${path.module}/script.sh")]
  input            = { host = module.classroom.public_ips[count.index] }
  connection {
    type        = "ssh"
    user        = "ubuntu"
    host        = self.input.host
    private_key = file(pathexpand(var.private_key_path))
    timeout     = "5m"
  }
  provisioner "file" {
    source      = "${path.module}/script.sh"
    destination = "/tmp/classroom-script.sh"
  }
  provisioner "remote-exec" {
    inline = ["chmod +x /tmp/classroom-script.sh", "sudo bash /tmp/classroom-script.sh"]
  }
}
