# Read ../../modules/classroom/main.tf to see every AWS resource.
module "classroom" {
  source        = "../../modules/classroom"
  name          = var.lab_name
  ssh_cidr      = var.ssh_cidr
  public_key    = tls_private_key.ssh.public_key_openssh
  instance_type = var.instance_type
  ami_id        = var.ami_id

}
resource "tls_private_key" "ssh" {
  algorithm = "RSA"
  rsa_bits  = 4096
}
resource "local_sensitive_file" "pem" {
  content         = tls_private_key.ssh.private_key_pem
  filename        = "${path.module}/classroom-key.pem"
  file_permission = "0600"
}
output "private_key_pem" {
  description = "Private SSH key. Deliberate reveal: terraform output -raw private_key_pem"
  value       = tls_private_key.ssh.private_key_pem
  sensitive   = true
}
output "pem_file" { value = local_sensitive_file.pem.filename }
