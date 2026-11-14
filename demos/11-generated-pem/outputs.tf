output "public_ips" { value = module.classroom.public_ips }
output "private_ips" { value = module.classroom.private_ips }
output "instance_ids" { value = module.classroom.instance_ids }
output "key_name" { value = module.classroom.key_name }
output "ssh_command" {
  value = "ssh -i ./classroom-key.pem ubuntu@${module.classroom.public_ips[0]}"
}
