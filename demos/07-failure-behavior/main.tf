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
  input            = { host = module.classroom.public_ips[0] }
  connection {
    type        = "ssh"
    user        = "ubuntu"
    host        = self.input.host
    private_key = file(pathexpand(var.private_key_path))
    timeout     = "5m"
  }
  provisioner "remote-exec" {
    on_failure = continue
    inline     = ["echo Intentional failure for learning; exit 1"]
  }
  provisioner "local-exec" {
    command = "echo Terraform continued; verify your application separately."
  }
}
