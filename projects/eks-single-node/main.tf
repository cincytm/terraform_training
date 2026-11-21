resource "aws_eks_cluster" "lab" {
  name     = var.cluster_name
  role_arn = aws_iam_role.cluster.arn
  version  = var.kubernetes_version

  # Manage the three core addons explicitly below.
  bootstrap_self_managed_addons = false
  access_config {
    authentication_mode                         = "API"
    bootstrap_cluster_creator_admin_permissions = false
  }
  # Avoid automatically entering the more expensive extended-support tier.
  # AWS can auto-upgrade when standard support ends; destroy the lab promptly.
  upgrade_policy { support_type = "STANDARD" }
  vpc_config {
    subnet_ids              = [for subnet in aws_subnet.public : subnet.id]
    endpoint_private_access = true
    endpoint_public_access  = true
    public_access_cidrs     = [var.local_public_ip_cidr]
  }
  depends_on = [
    aws_iam_role_policy_attachment.cluster,
    aws_route_table_association.public
  ]
}

data "aws_eks_addon_version" "core" {
  for_each           = toset(["vpc-cni", "kube-proxy", "coredns"])
  addon_name         = each.value
  kubernetes_version = aws_eks_cluster.lab.version
  most_recent        = true
}

# Networking must be available when the managed node first joins.
resource "aws_eks_addon" "network" {
  for_each                    = toset(["vpc-cni", "kube-proxy"])
  cluster_name                = aws_eks_cluster.lab.name
  addon_name                  = each.value
  addon_version               = data.aws_eks_addon_version.core[each.value].version
  resolve_conflicts_on_create = "OVERWRITE"
  resolve_conflicts_on_update = "OVERWRITE"
}

resource "aws_eks_node_group" "single" {
  cluster_name    = aws_eks_cluster.lab.name
  node_group_name = "single-worker"
  node_role_arn   = aws_iam_role.node.arn
  subnet_ids      = [for subnet in aws_subnet.public : subnet.id]
  version         = aws_eks_cluster.lab.version
  ami_type        = "AL2023_x86_64_STANDARD"
  capacity_type   = "ON_DEMAND"
  instance_types  = [var.node_instance_type]
  disk_size       = 20
  scaling_config {
    desired_size = 1
    min_size     = 1
    max_size     = 1
  }
  update_config { max_unavailable = 1 }
  tags       = { Name = "${var.cluster_name}-worker" }
  depends_on = [aws_iam_role_policy_attachment.node, aws_eks_addon.network]
}

resource "aws_eks_addon" "dns" {
  cluster_name                = aws_eks_cluster.lab.name
  addon_name                  = "coredns"
  addon_version               = data.aws_eks_addon_version.core["coredns"].version
  resolve_conflicts_on_create = "OVERWRITE"
  resolve_conflicts_on_update = "OVERWRITE"
  depends_on                  = [aws_eks_node_group.single]
}
