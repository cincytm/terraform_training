output "cluster_name" { value = aws_eks_cluster.lab.name }
output "region" { value = "us-east-1" }
output "cluster_endpoint" { value = aws_eks_cluster.lab.endpoint }
output "vpc_id" { value = aws_vpc.lab.id }
output "subnet_ids" { value = [for subnet in aws_subnet.public : subnet.id] }
output "availability_zones" { value = [for subnet in aws_subnet.public : subnet.availability_zone] }
output "node_group_name" { value = aws_eks_node_group.single.node_group_name }
output "authorized_admin" { value = aws_eks_access_entry.local_admin.principal_arn }
output "connect_command" {
  description = "Run on your laptop after selecting the AWS profile matching authorized_admin."
  value       = "aws eks update-kubeconfig --region us-east-1 --name ${aws_eks_cluster.lab.name} --alias ${aws_eks_cluster.lab.name}"
}
