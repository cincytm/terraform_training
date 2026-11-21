output "public_ip" { value = aws_eip.proj_eip.public_ip }
output "private_ip" { value = aws_network_interface.proj_ni.private_ip }
output "instance_id" { value = aws_instance.proj_instance.id }
output "website_url" { value = "http://${aws_eip.proj_eip.public_ip}" }
output "ssh_command" {
  value = "ssh -i \"${var.private_key_path}\" ubuntu@${aws_eip.proj_eip.public_ip}"
}
